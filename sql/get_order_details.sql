CREATE OR REPLACE FUNCTION workspace.brightleaf.get_order_details(
  order_id BIGINT    COMMENT 'The Brightleaf order number from the ticket, e.g. 100397.',
  as_of    TIMESTAMP DEFAULT current_timestamp() COMMENT 'When the ticket was opened (ticket opened_at). days_since_order is measured up to this time. Defaults to now.'
)
RETURNS TABLE (
  order_id         BIGINT,
  order_date       TIMESTAMP,
  status           STRING,
  total_usd        DECIMAL(10,2),
  loyalty_tier     STRING,
  days_since_order INT,
  sku              STRING,
  qty              INT,
  unit_price       DECIMAL(10,2),
  line_total_usd   DECIMAL(10,2)
)
COMMENT 'Look up a Brightleaf order: status, total, the customer''s loyalty tier, days since the order (up to as_of), and one row per item. Returns no rows if the order does not exist. Contains no customer contact details.'
RETURN
  SELECT o.order_id,
         o.order_date,
         o.status,
         o.total_usd,
         c.loyalty_tier,
         CAST(datediff(DAY, o.order_date, get_order_details.as_of) AS INT) AS days_since_order,
         i.sku,
         i.qty,
         i.unit_price,
         CAST(i.qty * i.unit_price AS DECIMAL(10,2)) AS line_total_usd
  FROM workspace.brightleaf.orders o
  JOIN workspace.brightleaf.customers c ON c.customer_id = o.customer_id
  JOIN workspace.brightleaf.order_items i ON i.order_id = o.order_id
  WHERE o.order_id = get_order_details.order_id
  ORDER BY i.sku;
