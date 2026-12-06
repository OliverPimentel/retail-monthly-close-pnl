-- =============================================================================
-- 12_wrong_account.sql
-- Business question:
--   Which expenses were posted to the wrong account of the chart of accounts?
--   (Example: a refrigeration repair posted as operating supplies.)
-- How it works:
--   Each expense vendor has a default account (what it sells). An entry posted
--   to any other account is flagged for review. The store total does not
--   change, but the expense group does: maintenance looks low and
--   administrative looks high.
-- Fix: move the entry to the vendor's default account.
-- =============================================================================
SELECT e.entry_id,
       e.competence_month,
       e.store_id,
       v.vendor_name,
       e.document_number,
       e.account_id   AS posted_account,
       cp.account_name AS posted_account_name,
       cp.group_name  AS posted_group,
       v.default_account_id AS expected_account,
       cd.account_name AS expected_account_name,
       cd.group_name  AS expected_group,
       e.amount
FROM expenses e
JOIN expense_vendors   v  ON v.vendor_id   = e.vendor_id
JOIN chart_of_accounts cp ON cp.account_id = e.account_id
JOIN chart_of_accounts cd ON cd.account_id = v.default_account_id
WHERE e.account_id <> v.default_account_id
ORDER BY e.competence_month, e.store_id;
