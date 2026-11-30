# Price Matching Policy
Policy ID: POL-PM · Applies to: requests to match a lower price found after purchase

## POL-PM-1 Price match window
A customer may ask for a price match within 14 days of `orders.order_date`. Requests after 14 days are denied.

## POL-PM-2 Products that qualify for a price match
The lower price must be for the identical product (same SKU in `order_items`) from Brightleaf's own website or a US retailer selling it new. Marketplace sellers, used items and coupon codes do not qualify. Final-sale SKUs never qualify (POL-FS-3).

## POL-PM-3 Maximum price match amount
Brightleaf refunds the difference between the paid `unit_price` and the lower price, times `qty`, up to $100 per order. The agent proposes `partial_refund` for that amount.
