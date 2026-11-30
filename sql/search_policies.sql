CREATE OR REPLACE FUNCTION workspace.brightleaf.search_policies(
  query STRING COMMENT 'What to look up in the policies. Include ticket specifics: SKUs, order context, and the customer''s reason.'
)
RETURNS TABLE (
  chunk_id      STRING,
  section_title STRING,
  content       STRING
)
COMMENT 'Search Brightleaf refund and return policies. Returns the 5 most relevant policy sections, best first. Cite the chunk_id of any section you rely on.'
RETURN
  SELECT chunk_id, section_title, content
  FROM vector_search(
    index       => 'workspace.brightleaf.policy_chunks_index',
    query_text  => query,
    query_type  => 'HYBRID',
    num_results => 5
  )
  ORDER BY search_score DESC;