CREATE TABLE IF NOT EXISTS workspace.brightleaf.refund_proposals (
  ticket_id    STRING        NOT NULL COMMENT 'FK to support_tickets_raw.ticket_id; one proposal per ticket (MERGE key for the streaming job)',
  order_id     BIGINT        COMMENT 'FK to orders.order_id, as validated by the agent; NULL if the order could not be found',
  decision     STRING        COMMENT 'Agent recommendation: full_refund | partial_refund | deny | escalate',
  amount_usd   DECIMAL(10,2) COMMENT 'Proposed refund amount in USD; 0 for deny/escalate',
  reason       STRING        COMMENT 'Short justification citing the policy section(s) the agent retrieved',
  draft_reply  STRING        COMMENT 'Draft message to the customer, sent only after staff approval',
  model        STRING        COMMENT 'Model / agent version that produced the proposal (for audit and evals)',
  status       STRING        COMMENT 'pending_review | approved | rejected',
  created_at   TIMESTAMP     DEFAULT current_timestamp() COMMENT 'When the agent wrote the proposal (UTC)',
  reviewed_by  STRING        COMMENT 'Staff member who approved or rejected it; NULL while pending',
  reviewed_at  TIMESTAMP     COMMENT 'When the review happened (UTC); NULL while pending',
  CONSTRAINT refund_proposals_pk PRIMARY KEY (ticket_id),
  CONSTRAINT refund_proposals_tickets_fk FOREIGN KEY (ticket_id) REFERENCES workspace.brightleaf.support_tickets_raw (ticket_id),
  CONSTRAINT refund_proposals_orders_fk FOREIGN KEY (order_id) REFERENCES workspace.brightleaf.orders (order_id)
)
COMMENT 'Agent refund proposals awaiting human review. Rows are updated when staff approve or reject. PK/FKs are informational.'
TBLPROPERTIES (
  'delta.feature.allowColumnDefaults' = 'supported'
);
