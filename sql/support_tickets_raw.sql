CREATE TABLE IF NOT EXISTS workspace.brightleaf.support_tickets_raw (
  ticket_id    STRING    NOT NULL COMMENT 'UUID assigned by the source (form, generator, later Kafka); idempotency key downstream',
  order_id     BIGINT    COMMENT 'Order the customer refers to, as submitted; may be missing or wrong (not validated here)',
  opened_at    TIMESTAMP COMMENT 'When the customer opened the ticket (UTC), per the source',
  category     STRING    COMMENT 'Customer-chosen category, e.g. damaged | late | wrong_item | changed_mind',
  message      STRING    COMMENT 'Free-text message from the customer; may contain PII',
  source       STRING    COMMENT 'Where the ticket came from: app_form | generator',
  ingested_at  TIMESTAMP DEFAULT current_timestamp() COMMENT 'When the row landed in this table (UTC)',
  CONSTRAINT support_tickets_raw_pk PRIMARY KEY (ticket_id)
)
COMMENT 'Raw landing table for refund tickets from every source. Append-only; read by the scheduled streaming job.'
TBLPROPERTIES (
  'delta.appendOnly' = 'true',
  'delta.feature.allowColumnDefaults' = 'supported'
);
