# Refunds Policy
Policy ID: POL-REF · Applies to: every approved refund · Related: POL-RET, POL-CRD, POL-APR

## POL-REF-1 Refund method and timing
Approved refunds go back to the customer's original payment method within 5–7 business days after staff approval. Customers may choose store credit instead (POL-CRD-1). Refunds are never paid in cash or by check.

## POL-REF-2 Maximum refund amount for an order
The total refunded for an order can never be more than `orders.total_usd`. Before proposing an amount, the agent must subtract any refunds already issued for the same `order_id` in the `refunds` table. If nothing is left to refund, the agent proposes `deny`.

## POL-REF-3 Calculating a refund amount
A refund for returned items is the sum of `qty * unit_price` from `order_items` for the returned SKUs, minus the $7.95 return shipping fee when POL-RET-4 applies. Tax and original shipping are not refunded separately; they are already inside `total_usd`.

## POL-REF-4 Full versus partial refunds
Use `full_refund` when every item in the order is refunded. Use `partial_refund` when only some SKUs or some units are refunded, or when a fee is deducted. Use `deny` when no policy allows a refund, and `escalate` when the rules in POL-APR-3 apply.

## POL-REF-5 Missing parts on a delivered item
If a delivered item is missing a part but is otherwise usable, the customer may keep it and receive a partial refund of 25% of that item's `unit_price`, or return it under POL-DMG for a full refund of that item.
