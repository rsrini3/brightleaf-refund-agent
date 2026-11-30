# Final Sale Items Policy
Policy ID: POL-FS · Applies to: specific SKUs · Overridden by: POL-DMG, POL-WRG

## POL-FS-1 List of final-sale SKUs
These SKUs are final sale: `BH-CANDLE-001` (Soy candle, cedar) and `BH-VASE-001` (Glass bud vase). The agent checks `order_items.sku` for the order to see if a final-sale item is involved.

## POL-FS-2 Final-sale items cannot be returned for a changed mind
Final-sale items cannot be returned or refunded for a changed mind for any loyalty tier, including gold. Store credit under POL-CRD-2 does not apply to them either. The agent proposes `deny` for that item.

## POL-FS-3 Final-sale items cannot be price matched
Final-sale SKUs are not eligible for price matching under POL-PM.

## POL-FS-4 Exceptions for damaged or wrong final-sale items
A final-sale item that arrived damaged or defective (POL-DMG-4), or a final-sale item sent by mistake (POL-WRG-4), is still refunded. Only changed-mind returns are blocked.

## POL-FS-5 Orders that mix final-sale and regular items
In an order with both kinds of items, only the final-sale lines are blocked. The other lines follow the normal rules, so the agent proposes `partial_refund` for them.
