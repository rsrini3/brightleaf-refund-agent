# Wrong Item Received Policy
Policy ID: POL-WRG · Applies to: tickets with category `wrong_item` · Overrides: POL-FS

## POL-WRG-1 Reporting window for wrong items
A customer must report receiving the wrong item within 30 days of `orders.order_date`, for every loyalty tier.

## POL-WRG-2 Checking a wrong-item claim against the order
The agent checks the ordered SKUs in `order_items`. If the item the customer says they received is one they actually ordered, it is not a wrong item; the agent handles the ticket as a return under POL-RET instead.

## POL-WRG-3 Options for the customer
Brightleaf sends a prepaid return label for the wrong item. The customer then chooses either a reshipment of the correct item at no cost, or a refund of `qty * unit_price` for the ordered SKU. No return shipping fee applies.

## POL-WRG-4 Wrong final-sale items
If the item ordered was a final-sale SKU and the wrong item was sent, the customer still gets a reshipment or refund. This overrides POL-FS-2.
