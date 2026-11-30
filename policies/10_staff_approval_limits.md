# Staff Approval Limits and Escalation Policy
Policy ID: POL-APR · Applies to: every refund proposal and every staff approval

## POL-APR-1 All agent proposals need human review
The refund agent never issues money. Every proposal is written to `refund_proposals` with status `pending_review`. A refund is only issued after a staff member approves it, and the approval is recorded in `refunds`.

## POL-APR-2 Approval limits by staff role
A support agent may approve refunds up to $50.00. A support lead may approve refunds from $50.01 to $250.00. A support manager must approve any refund over $250.00. The limit applies to the proposed `amount_usd`, not to the order total.

## POL-APR-3 When the agent must escalate
The agent proposes `escalate` (amount 0.00) instead of a refund when any of these is true: the refund would be over $250.00; the customer has already received 2 or more refunds in the last 90 days (counted in `refunds` across all their orders); the `order_id` cannot be found or belongs to a different customer; or a policy says to escalate, such as POL-DMG-2 or POL-INT-4.

## POL-APR-4 Writing the reason for a proposal
Every proposal's `reason` must cite the policy section codes used (for example, "POL-LOY-2, POL-RET-4"), and the order facts checked, such as days since `order_date`, `status` and `loyalty_tier`.
