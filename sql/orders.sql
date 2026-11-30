CREATE TABLE IF NOT EXISTS workspace.brightleaf.orders (
  order_id     BIGINT        NOT NULL COMMENT 'Surrogate key; referenced by order_items and support tickets',
  customer_id  BIGINT        NOT NULL COMMENT 'FK to customers.customer_id',
  order_date   TIMESTAMP     COMMENT 'When the order was placed (UTC); return window is measured from here',
  status       STRING        COMMENT 'placed | shipped | delivered | cancelled | returned',
  total_usd    DECIMAL(10,2) COMMENT 'Order total in USD; should equal sum(qty * unit_price) in order_items',
  CONSTRAINT orders_pk PRIMARY KEY (order_id),
  CONSTRAINT orders_customers_fk FOREIGN KEY (customer_id) REFERENCES workspace.brightleaf.customers (customer_id)
)
COMMENT 'Brightleaf orders. PK and FK are informational (not enforced).';
