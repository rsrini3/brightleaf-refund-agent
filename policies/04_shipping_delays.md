# Shipping and Delays Policy
Policy ID: POL-SHP · Applies to: tickets with category `late` · Related: POL-CRD, POL-INT

## POL-SHP-1 Normal delivery time
Standard US delivery takes 5–8 business days from the order date. Brightleaf does not offer express shipping.

## POL-SHP-2 When an order counts as late
An order counts as late when `orders.status` is `shipped` and more than 10 days have passed since `orders.order_date`. If the status is `delivered`, the order is not late, even if the customer says it is; the agent should check the status before applying this policy.

## POL-SHP-3 Compensation for late orders (10 to 20 days)
For a late order between 11 and 20 days after `order_date`, the customer gets a $10 store credit. This is a goodwill credit, not a refund, so the agent proposes `partial_refund` with amount 10.00 and says in the reason that it is paid as store credit.

## POL-SHP-4 Cancelling a very late order (21 days or more)
If an order still has status `shipped` 21 or more days after `order_date`, the customer may cancel it for a full refund of `orders.total_usd`. The agent proposes `full_refund`.

## POL-SHP-5 Orders that never shipped
If `orders.status` is still `placed` more than 5 days after `order_date`, the customer may cancel for a full refund of `orders.total_usd`.
