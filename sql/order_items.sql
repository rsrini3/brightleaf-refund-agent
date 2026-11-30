CREATE TABLE IF NOT EXISTS workspace.brightleaf.order_items (
  order_id    BIGINT        NOT NULL COMMENT 'FK to orders.order_id',
  sku         STRING        NOT NULL COMMENT 'Product SKU, e.g. BH-LAMP-001',
  qty         INT           COMMENT 'Units ordered (positive)',
  unit_price  DECIMAL(10,2) COMMENT 'Price per unit in USD at time of order',
  CONSTRAINT order_items_pk PRIMARY KEY (order_id, sku),
  CONSTRAINT order_items_orders_fk FOREIGN KEY (order_id) REFERENCES workspace.brightleaf.orders (order_id)
)
COMMENT 'Brightleaf order lines: one row per SKU per order. PK and FK are informational (not enforced).';
