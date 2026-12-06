-- =============================================================================
-- 11_wrong_cost_center.sql
-- Business question:
--   Which expenses were charged to one store but belong to another?
-- How it works:
--   Every invoice names the store it was issued to (document_store_id). The
--   entry is charged to a cost center (store_id). When the two differ, the
--   expense is in the wrong store's P&L.
-- Fix: move the entry to document_store_id.
-- =============================================================================
SELECT e.entry_id,
       e.competence_month,
       e.store_id          AS charged_to_store,
       e.document_store_id AS belongs_to_store,
       c.account_name,
       v.vendor_name,
       e.document_number,
       e.description,
       e.amount
FROM expenses e
JOIN chart_of_accounts c ON c.account_id = e.account_id
JOIN expense_vendors  v ON v.vendor_id  = e.vendor_id
WHERE e.store_id <> e.document_store_id
ORDER BY e.competence_month, e.entry_id;
