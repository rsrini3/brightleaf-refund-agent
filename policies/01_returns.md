# Returns Policy
Policy ID: POL-RET · Applies to: all Brightleaf Home orders · Related: POL-LOY, POL-FS, POL-REF

## POL-RET-1 Return window for standard items
A customer may return an item for any reason ("changed mind") within 30 days of the order date. The window is measured from `orders.order_date`, not from the delivery date. 30 days is the base window for bronze customers. Silver and gold customers get a longer window, defined in POL-LOY-2.

## POL-RET-2 Order status required for a return
A return is only possible when `orders.status` is `delivered`. Orders with status `placed` or `shipped` are handled under the shipping delays policy (POL-SHP). Orders with status `cancelled` or `returned` cannot be returned again; the agent should propose `deny` and explain why.

## POL-RET-3 Condition requirements for returns
Items returned because the customer changed their mind must be unused and in their original packaging. Items that arrived damaged or defective are covered by POL-DMG instead and do not need to be unused or in original packaging.

## POL-RET-4 Return shipping fee for changed-mind returns
For changed-mind returns, the customer pays a flat return shipping fee of $7.95, which is deducted from the refund (see POL-REF-3). Gold customers do not pay this fee (POL-LOY-3). There is no return shipping fee for damaged, defective or wrong items.

## POL-RET-5 Items that cannot be returned for a changed mind
Final-sale items cannot be returned for a changed mind, no matter the customer's loyalty tier. The list of final-sale SKUs is in POL-FS-1.
