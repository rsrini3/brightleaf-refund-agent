# Damaged and Defective Items Policy
Policy ID: POL-DMG · Applies to: tickets with category `damaged` · Overrides: POL-FS, POL-RET-3

## POL-DMG-1 Reporting window for damaged or defective items
A customer must report a damaged or defective item within 21 days of `orders.order_date`. This window is the same for every loyalty tier. Reports after 21 days are handled as normal returns under POL-RET.

## POL-DMG-2 Photo requirement for damaged items over $50
For any damaged item with a `unit_price` over $50, the customer must send a photo of the damage before a refund is approved. If the ticket does not mention a photo, the agent should propose `escalate` and ask for one in the draft reply.

## POL-DMG-3 Low-value damaged items do not need to be returned
If the damaged item's `unit_price` is under $25, the customer keeps the item and gets a full refund for it. The agent compares against `order_items.unit_price` for that SKU, not against the order total.

## POL-DMG-4 Damaged final-sale items
Damaged and defective items are always eligible for a refund or replacement, even if the SKU is final sale (POL-FS-1). This rule overrides the final-sale policy.

## POL-DMG-5 No fees on damaged item returns
Brightleaf pays all return shipping for damaged or defective items. The $7.95 fee in POL-RET-4 never applies.
