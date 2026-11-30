-- CHECK constraints are ENFORCED by Delta: a write that makes the expression FALSE fails.
-- NULL passes (NULL IN (...) is NULL, not FALSE); use NOT NULL where a value is required.
-- support_tickets_raw has none on purpose: the landing table accepts anything; validation happens downstream.

ALTER TABLE workspace.brightleaf.customers
  ADD CONSTRAINT customers_loyalty_tier_chk CHECK (loyalty_tier IN ('bronze', 'silver', 'gold'));

ALTER TABLE workspace.brightleaf.orders
  ADD CONSTRAINT orders_status_chk CHECK (status IN ('placed', 'shipped', 'delivered', 'cancelled', 'returned'));

ALTER TABLE workspace.brightleaf.orders
  ADD CONSTRAINT orders_total_chk CHECK (total_usd >= 0);

ALTER TABLE workspace.brightleaf.order_items
  ADD CONSTRAINT order_items_qty_chk CHECK (qty > 0);

ALTER TABLE workspace.brightleaf.order_items
  ADD CONSTRAINT order_items_unit_price_chk CHECK (unit_price >= 0);

ALTER TABLE workspace.brightleaf.refund_proposals
  ADD CONSTRAINT refund_proposals_decision_chk CHECK (decision IN ('full_refund', 'partial_refund', 'deny', 'escalate'));

ALTER TABLE workspace.brightleaf.refund_proposals
  ADD CONSTRAINT refund_proposals_status_chk CHECK (status IN ('pending_review', 'approved', 'rejected'));

ALTER TABLE workspace.brightleaf.refund_proposals
  ADD CONSTRAINT refund_proposals_amount_chk CHECK (amount_usd >= 0);

ALTER TABLE workspace.brightleaf.refund_proposals
  ADD CONSTRAINT refund_proposals_reviewed_chk CHECK (status = 'pending_review' OR reviewed_by IS NOT NULL);

ALTER TABLE workspace.brightleaf.refunds
  ADD CONSTRAINT refunds_amount_chk CHECK (amount_usd > 0);
