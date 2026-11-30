# Loyalty Tiers Policy
Policy ID: POL-LOY · Applies to: all customers · Overrides: POL-RET-1 and POL-RET-4 for silver and gold

## POL-LOY-1 Loyalty tier values
Every customer has a tier in `customers.loyalty_tier`: `bronze`, `silver` or `gold`. The agent finds it by joining `orders.customer_id` to `customers.customer_id`. Tier benefits depend on the tier at the time of the ticket.

## POL-LOY-2 Return window by loyalty tier
The changed-mind return window, counted from `orders.order_date`, is 30 days for bronze, 45 days for silver and 60 days for gold. This overrides the base window in POL-RET-1.

## POL-LOY-3 Free return shipping for gold customers
Gold customers never pay the $7.95 return shipping fee from POL-RET-4. Bronze and silver customers do pay it on changed-mind returns.

## POL-LOY-4 Loyalty benefits do not apply to final-sale items
Loyalty extensions and free return shipping do not make final-sale items returnable (POL-FS-2). Damaged final-sale items are still covered by POL-DMG-4.
