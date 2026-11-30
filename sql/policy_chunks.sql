CREATE TABLE IF NOT EXISTS workspace.brightleaf.policy_chunks (
  chunk_id       STRING NOT NULL COMMENT 'Section code from the ## heading, e.g. POL-RET-4. Unique; used as the citation and the vector index key',
  policy_id      STRING NOT NULL COMMENT 'Policy the section belongs to, e.g. POL-RET',
  doc_title      STRING NOT NULL COMMENT 'Title from the doc''s # line, e.g. Returns Policy',
  section_title  STRING NOT NULL COMMENT 'Rest of the ## heading after the code',
  content        STRING NOT NULL COMMENT 'Text that gets embedded: "<doc_title> > <chunk_id> <section_title>" + blank line + section body',
  source_file    STRING NOT NULL COMMENT 'File name in the policy_docs Volume',
  CONSTRAINT policy_chunks_pk PRIMARY KEY (chunk_id)
)
COMMENT 'Policy docs split into one row per ## section. Source table for the policy vector search index.'
TBLPROPERTIES (
  'delta.enableChangeDataFeed' = 'true'
);
