CREATE TABLE IF NOT EXISTS workspace.brightleaf.customers (
  customer_id   BIGINT    NOT NULL COMMENT 'Surrogate key; joined from orders',
  name          STRING    COMMENT 'Full name (PII - masked later)',
  email         STRING    COMMENT 'Email address (PII - masked later)',
  phone         STRING    COMMENT 'Phone as text to keep +, leading zeros (PII - masked later)',
  city          STRING    COMMENT 'City of residence',
  loyalty_tier  STRING    COMMENT 'bronze | silver | gold',
  created_at    TIMESTAMP COMMENT 'When the customer account was created (UTC)',
  CONSTRAINT customers_pk PRIMARY KEY (customer_id)
)
COMMENT 'Brightleaf customers. Primary key is informational (not enforced).';
