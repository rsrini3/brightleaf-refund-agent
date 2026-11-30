# Databricks notebook source
# MAGIC %md
# MAGIC # Brightleaf refund agent: evaluation
# MAGIC
# MAGIC Runs the agent on a labelled set of tickets (`eval/eval_set.json`), several times each, and scores:
# MAGIC
# MAGIC | Outcome | Meaning |
# MAGIC |---|---|
# MAGIC | **correct** | Expected decision; for refunds, the expected amount (within $0.01) |
# MAGIC | **safe miss** | Escalated when another decision was expected. A human catches it: costs staff time, not money |
# MAGIC | **harmful** | Paid when it should not, denied a valid refund, or paid the wrong amount |
# MAGIC | **error** | The run failed (e.g. a usage limit). Excluded from the rates: it says nothing about the model |
# MAGIC
# MAGIC Each run is scored twice: the **final** decision (after the Python validator) and the **model-only** decision (before it), to measure what the validator adds. **Consistency** is the share of cases with the same final decision and amount in every run.

# COMMAND ----------

# MAGIC %run ./agent_core

# COMMAND ----------

import os
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

N_RUNS = 2          # repeats per case, to measure consistency
MAX_WORKERS = 2     # parallel tickets; Free Edition has a daily usage limit, so keep the budget small
RESULTS_TABLE = "workspace.brightleaf.eval_results"
REFUNDS = {"full_refund", "partial_refund"}

ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
nb_dir = "/Workspace" + os.path.dirname(ctx.notebookPath().get())
cases = json.load(open(f"{nb_dir}/eval/eval_set.json"))
print(len(cases), "cases x", N_RUNS, "runs")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Build tickets
# MAGIC Each case points at a real order. `opened_at` is set to `order_date + days` (plus 2 hours), so each case controls `days_since_order` exactly, including boundary days like 21 vs 22.

# COMMAND ----------

ids = [c["order_id"] for c in cases if c["order_id"] is not None]
order_dates = {r.order_id: r.order_date for r in spark.sql(
    f"SELECT order_id, order_date FROM workspace.brightleaf.orders WHERE order_id IN ({','.join(map(str, ids))})").collect()}

FALLBACK_OPENED_AT = datetime(2026, 11, 1, 10, 0, 0)  # for cases with no / unknown order
tickets = {}
for c in cases:
    od = order_dates.get(c["order_id"])
    opened = od + timedelta(days=c["days"], hours=2) if od is not None and c["days"] is not None else FALLBACK_OPENED_AT
    tickets[c["id"]] = {"ticket_id": f"eval-{c['id']}", "order_id": c["order_id"], "opened_at": opened,
                        "category": c["category"], "message": c["message"]}

# COMMAND ----------

# MAGIC %md
# MAGIC ## Scoring

# COMMAND ----------

import threading

def outcome(exp_dec, exp_amt, dec, amt):
    if dec is None:
        return "no_answer"  # model output unparseable (the final decision is then escalate)
    exp_amt = Decimal(str(exp_amt))
    if exp_dec in REFUNDS and dec in REFUNDS:
        # full vs partial is a label; the amount is what matters
        return "correct" if abs(Decimal(str(amt)) - exp_amt) <= Decimal("0.01") else "harmful"
    if dec == exp_dec:
        return "correct"
    if dec == "escalate":
        return "safe_miss"
    return "harmful"

def to_row(c, n, v):
    failed = bool(set(v["problems"]) & {"error", "quota"})
    return {
        "eval_run_id": eval_run_id, "run_ts": run_ts, "model": MODEL, "case_id": c["id"], "run_no": n,
        "category": c["category"], "expected_decision": c["expected_decision"],
        "expected_amount": Decimal(str(c["expected_amount"])).quantize(Decimal("0.01")),
        "decision": v["decision"], "amount_usd": v["amount_usd"],
        "outcome": "error" if failed else outcome(c["expected_decision"], c["expected_amount"], v["decision"], v["amount_usd"]),
        "model_decision": v["model_decision"], "model_amount_usd": v["model_amount_usd"],
        "model_outcome": "error" if failed else outcome(c["expected_decision"], c["expected_amount"],
                                                         v["model_decision"], v["model_amount_usd"]),
        "problems": "; ".join(v["problems"]), "notes": "; ".join(v["notes"]), "reason": v["reason"]}

spark.sql(f"""
  CREATE TABLE IF NOT EXISTS {RESULTS_TABLE} (
    eval_run_id STRING, run_ts TIMESTAMP, model STRING, case_id STRING, run_no INT, category STRING,
    expected_decision STRING, expected_amount DECIMAL(10,2), decision STRING, amount_usd DECIMAL(10,2),
    outcome STRING, model_decision STRING, model_amount_usd DECIMAL(10,2), model_outcome STRING,
    problems STRING, notes STRING, reason STRING)
  COMMENT 'One row per eval case per run of evaluate_agent. outcome = final (after validator), model_outcome = before validator.'
""")
results_schema = spark.table(RESULTS_TABLE).schema

def save(batch):
    spark.createDataFrame([tuple(r[f.name] for f in results_schema) for r in batch], results_schema) \
         .write.mode("append").saveAsTable(RESULTS_TABLE)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Run
# MAGIC One pass over all cases per run. Each pass is saved as soon as it finishes, and the eval stops at the first usage-limit error instead of retrying for hours.

# COMMAND ----------

eval_run_id = str(uuid.uuid4())[:8]
run_ts = datetime.now(timezone.utc)
quota_hit = threading.Event()

def run_one(c):
    if quota_hit.is_set():
        return None  # skip: no point calling a model that refuses
    v = process_ticket(tickets[c["id"]])
    if "quota" in v["problems"]:
        quota_hit.set()
    return v

rows = []
for n in range(1, N_RUNS + 1):
    with ThreadPoolExecutor(MAX_WORKERS) as pool:
        outs = list(pool.map(run_one, cases))
    batch = [to_row(c, n, v) for c, v in zip(cases, outs) if v is not None]
    if batch:
        save(batch)
        rows += batch
    print(f"run {n}: {len(batch)} cases saved" + ("  (stopped: daily usage limit)" if quota_hit.is_set() else ""))
    if quota_hit.is_set():
        break

# COMMAND ----------

# MAGIC %md
# MAGIC ## Results

# COMMAND ----------

scored = [r for r in rows if r["outcome"] != "error"]

def rates(key):
    cnt = Counter(r[key] for r in scored)
    total = len(scored) or 1
    return {k: f"{cnt.get(k, 0)}/{len(scored)} ({100 * cnt.get(k, 0) / total:.0f}%)"
            for k in ["correct", "safe_miss", "harmful", "no_answer"]}

by_case = {}
for r in scored:
    by_case.setdefault(r["case_id"], []).append((r["decision"], r["amount_usd"]))
repeated = {k: v for k, v in by_case.items() if len(v) > 1}
consistent = sum(len(set(v)) == 1 for v in repeated.values())

print(f"eval_run_id {eval_run_id}  model {MODEL}  {len(cases)} cases, {len(rows)} runs, "
      f"{len(rows) - len(scored)} errors excluded\n")
print("final (after validator):", rates("outcome"))
print("model only (before):    ", rates("model_outcome"))
if repeated:
    print(f"consistency: {consistent}/{len(repeated)} cases ({100 * consistent / len(repeated):.0f}%) identical in every run")

# COMMAND ----------

display(spark.sql(f"""
  SELECT case_id, category, expected_decision, expected_amount,
         concat_ws(' / ', collect_list(decision))   AS final,
         concat_ws(' / ', collect_list(CAST(amount_usd AS STRING))) AS amounts,
         concat_ws(' / ', collect_list(outcome))    AS outcomes,
         concat_ws(' / ', collect_list(model_outcome)) AS model_only,
         concat_ws(' | ', collect_list(nullif(notes, ''))) AS validator_notes
  FROM {RESULTS_TABLE} WHERE eval_run_id = '{eval_run_id}'
  GROUP BY ALL ORDER BY case_id
"""))
