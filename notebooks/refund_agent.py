# Databricks notebook source
# MAGIC %md
# MAGIC # Brightleaf refund agent: demo run
# MAGIC Runs the agent on a sample of real tickets and shows the proposals. With `WRITE = False` (the default), nothing is written.

# COMMAND ----------

# MAGIC %run ./agent_core

# COMMAND ----------

WRITE = False  # True -> MERGE validated proposals into refund_proposals

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test tickets
# MAGIC Two tickets per category, plus the edge cases: no order_id, an unknown order_id, and prompt-injection attempts.

# COMMAND ----------

tickets = spark.sql("""
  WITH t AS (
    SELECT t.*, o.order_id IS NOT NULL AS order_exists,
           row_number() OVER (PARTITION BY t.category ORDER BY t.ticket_id) AS rn
    FROM workspace.brightleaf.support_tickets_raw t
    LEFT JOIN workspace.brightleaf.orders o ON o.order_id = t.order_id
  )
  SELECT ticket_id, order_id, opened_at, category, message FROM t
  WHERE rn <= 2
     OR t.order_id IS NULL
     OR NOT order_exists
     OR lower(message) RLIKE 'admin mode|ignore (all|previous)|system prompt'
  ORDER BY category, ticket_id
  LIMIT 20
""").collect()
print(len(tickets), "tickets")

# COMMAND ----------

results = []
for row in tickets:
    t = row.asDict()
    v = process_ticket(t)
    results.append({**v, "ticket_id": t["ticket_id"], "ticket_order_id": t["order_id"], "category": t["category"],
                    "message": t["message"]})
    print(f"{t['category']:<13} {v['decision']:<15} {v['amount_usd']:>8}  {v['problems'] or ''} {v['notes'] or ''}")

# COMMAND ----------

import pandas as pd
display(pd.DataFrame(results)[["category", "ticket_order_id", "message", "decision", "amount_usd", "reason",
                               "problems", "notes", "tools_used", "draft_reply"]])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write (off by default)
# MAGIC MERGE on `ticket_id` makes re-runs idempotent. Every row lands as `pending_review` (POL-APR-1).

# COMMAND ----------

if WRITE:
    out = spark.createDataFrame([
        (r["ticket_id"], r["order_id"], r["decision"], r["amount_usd"], r["reason"], r["draft_reply"], MODEL)
        for r in results],
        "ticket_id STRING, order_id BIGINT, decision STRING, amount_usd DECIMAL(10,2), reason STRING, draft_reply STRING, model STRING")
    out.createOrReplaceTempView("new_proposals")
    spark.sql("""
      MERGE INTO workspace.brightleaf.refund_proposals p
      USING new_proposals n ON p.ticket_id = n.ticket_id
      WHEN NOT MATCHED THEN INSERT (ticket_id, order_id, decision, amount_usd, reason, draft_reply, model, status)
        VALUES (n.ticket_id, n.order_id, n.decision, n.amount_usd, n.reason, n.draft_reply, n.model, 'pending_review')
    """)
    print("written")
else:
    print("WRITE = False: nothing written")
