"""Split the Brightleaf policy docs on ## headings and load them into workspace.brightleaf.policy_chunks.

One ## section = one chunk = one row. Embedding is NOT done here: the vector search index
(next step) embeds the `content` column itself.

Usage:
  python3 scripts/chunk_policies.py --dry-run   # read docs from the Volume, print the chunks, write nothing
  python3 scripts/chunk_policies.py             # create the table if needed, then MERGE the chunks in

Re-running is safe. MERGE only touches rows whose text changed and deletes sections that no
longer exist, so Change Data Feed (and the index) sees only real changes.
"""

import argparse
import subprocess

# Reuse the SQL helpers from the sample-data script (same profile, warehouse and escaping rules).
from generate_sample_data import PROFILE, SCHEMA, run_sql, sql_str

VOLUME = "dbfs:/Volumes/workspace/brightleaf/policy_docs"
TABLE = SCHEMA + ".policy_chunks"
COLUMNS = ["chunk_id", "policy_id", "doc_title", "section_title", "content", "source_file"]


# ---------- read ----------

def list_docs():
    out = subprocess.run(["databricks", "fs", "ls", VOLUME, "-p", PROFILE],
                         capture_output=True, text=True, check=True)
    return sorted(name for name in out.stdout.split() if name.endswith(".md"))


def read_doc(name):
    out = subprocess.run(["databricks", "fs", "cat", VOLUME + "/" + name, "-p", PROFILE],
                         capture_output=True, text=True, check=True)
    return out.stdout


# ---------- split ----------

def chunk_doc(text, source_file):
    """Return one dict per ## section of a doc."""
    doc_title = None
    chunks = []
    current = None  # the section being collected

    for line in text.splitlines():
        if line.startswith("# "):
            doc_title = line[2:].strip()
        elif line.startswith("## "):
            if current:
                chunks.append(current)
            chunk_id, _, section_title = line[3:].strip().partition(" ")
            current = {"chunk_id": chunk_id, "section_title": section_title.strip(), "body": []}
        elif current is not None:
            current["body"].append(line)
        # Lines before the first ## (the "Policy ID: ..." line) are doc metadata, not a chunk.
    if current:
        chunks.append(current)

    if not doc_title:
        raise ValueError("%s has no '# ' title line" % source_file)

    rows = []
    for c in chunks:
        body = "\n".join(c["body"]).strip()
        if not body:
            raise ValueError("%s: section %s is empty" % (source_file, c["chunk_id"]))
        rows.append({
            "chunk_id": c["chunk_id"],
            "policy_id": c["chunk_id"].rsplit("-", 1)[0],  # POL-RET-4 -> POL-RET
            "doc_title": doc_title,
            "section_title": c["section_title"],
            "content": "%s > %s %s\n\n%s" % (doc_title, c["chunk_id"], c["section_title"], body),
            "source_file": source_file,
        })
    return rows


# ---------- write ----------

def merge(rows):
    values = ",\n".join("(%s)" % ", ".join(sql_str(r[c]) for c in COLUMNS) for r in rows)
    set_all = ", ".join("t.%s = s.%s" % (c, c) for c in COLUMNS[1:])
    changed = " OR ".join("t.%s <> s.%s" % (c, c) for c in COLUMNS[1:])
    run_sql("""
MERGE INTO {table} t
USING (SELECT * FROM VALUES
{values}
AS s({cols})) s
ON t.chunk_id = s.chunk_id
WHEN MATCHED AND ({changed}) THEN UPDATE SET {set_all}
WHEN NOT MATCHED THEN INSERT ({cols}) VALUES ({s_cols})
WHEN NOT MATCHED BY SOURCE THEN DELETE
""".format(table=TABLE, values=values, cols=", ".join(COLUMNS), changed=changed,
           set_all=set_all, s_cols=", ".join("s." + c for c in COLUMNS)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true", help="read and split only; write nothing")
    args = p.parse_args()

    rows = []
    for name in list_docs():
        doc_rows = chunk_doc(read_doc(name), name)
        print("  %-30s %d chunks" % (name, len(doc_rows)))
        rows.extend(doc_rows)

    ids = [r["chunk_id"] for r in rows]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit("Duplicate chunk_ids (must be unique for the index): %s" % ", ".join(dupes))
    words = [len(r["content"].split()) for r in rows]
    print("\n%d chunks total; content length %d-%d words (avg %d)"
          % (len(rows), min(words), max(words), sum(words) // len(words)))

    if args.dry_run:
        print("\nExample chunk:\n" + "-" * 60)
        print(rows[3]["content"])
        print("-" * 60 + "\nDry run: nothing written.")
        return

    with open("sql/policy_chunks.sql") as f:
        run_sql(f.read())
    merge(rows)
    count = run_sql("SELECT count(*) FROM %s" % TABLE)["result"]["data_array"][0][0]
    print("\nMerged into %s; table now has %s rows." % (TABLE, count))


if __name__ == "__main__":
    main()
