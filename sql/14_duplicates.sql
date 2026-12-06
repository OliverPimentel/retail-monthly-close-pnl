-- =============================================================================
-- 14_duplicates.sql
-- Business question:
--   Which documents were posted more than once?
-- How it works:
--   Same vendor + same document number + same amount = the same invoice.
--   Every copy after the first is an expense that does not exist.
-- Fix: reverse the extra copies (all entries except first_entry_id).
-- =============================================================================
SELECT e.vendor_id,
       v.vendor_name,
       e.document_number,
       MIN(e.store_id)         AS store_id,
       MIN(e.competence_month) AS competence_month,
       e.amount,
       COUNT(*)                AS times_posted,
       MIN(e.entry_id)         AS first_entry_id,
       MAX(e.entry_id)         AS last_entry_id,
       e.amount * (COUNT(*) - 1) AS extra_amount
FROM expenses e
JOIN expense_vendors v ON v.vendor_id = e.vendor_id
GROUP BY e.vendor_id, v.vendor_name, e.document_number, e.amount
HAVING COUNT(*) > 1
ORDER BY extra_amount DESC;
