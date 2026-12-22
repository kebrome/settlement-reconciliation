-- Compare expected transactions with settled transactions.
-- Amounts are stored as integer minor units to avoid floating-point errors.

WITH expected AS (
    SELECT transaction_id, order_id, amount_cents, currency
    FROM expected_transactions
),
settled AS (
    SELECT transaction_id, settlement_ref, amount_cents, currency
    FROM settled_transactions
),
all_ids AS (
    SELECT transaction_id FROM expected
    UNION
    SELECT transaction_id FROM settled
)
SELECT
    ids.transaction_id,
    expected.order_id,
    settled.settlement_ref,
    expected.amount_cents AS expected_amount_cents,
    settled.amount_cents AS settled_amount_cents,
    CASE
        WHEN expected.transaction_id IS NULL THEN 'UNEXPECTED_SETTLEMENT'
        WHEN settled.transaction_id IS NULL THEN 'MISSING_SETTLEMENT'
        WHEN expected.amount_cents != settled.amount_cents THEN 'AMOUNT_MISMATCH'
        WHEN expected.currency != settled.currency THEN 'CURRENCY_MISMATCH'
        ELSE 'MATCHED'
    END AS reconciliation_status
FROM all_ids AS ids
LEFT JOIN expected ON expected.transaction_id = ids.transaction_id
LEFT JOIN settled ON settled.transaction_id = ids.transaction_id
ORDER BY ids.transaction_id;
