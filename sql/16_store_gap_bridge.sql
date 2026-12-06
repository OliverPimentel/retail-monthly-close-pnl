-- =============================================================================
-- 16_store_gap_bridge.sql
-- Business question:
--   Store S04 (Cedro) and store S07 (Quaresmeira) have almost the same size and
--   sales, but S04 spends more on expenses as a share of sales. How many
--   points is the gap, and what explains each point?
-- How it works:
--   1. Expense as % of revenue for both stores, as the system shows it.
--   2. Remove each type of error found in scripts 11, 13 and 14:
--      wrong cost center (net in and out), duplicates, excess allocation.
--   3. What is left is the real gap. Check it against the official close.
--   4. Split the real gap into rent and everything else.
--   To compare another pair, change the two store ids in "pair".
-- =============================================================================
WITH pair AS (
    SELECT 'S04' AS store_a, 'S07' AS store_b FROM stores WHERE store_id = 'S01'
), rev AS (
    SELECT store_id, SUM(sales_amount) AS revenue FROM sales_daily GROUP BY store_id
), sys_exp AS (
    SELECT store_id, SUM(amount) AS amount FROM expenses GROUP BY store_id
), wrong_center AS (
    SELECT store_id, SUM(amount) AS amount
    FROM (SELECT store_id, amount FROM expenses WHERE store_id <> document_store_id
          UNION ALL
          SELECT document_store_id, -amount FROM expenses WHERE store_id <> document_store_id) x
    GROUP BY store_id
), dup AS (
    SELECT store_id, SUM(extra) AS amount
    FROM (SELECT MIN(store_id) AS store_id, amount * (COUNT(*) - 1) AS extra
          FROM expenses
          GROUP BY vendor_id, document_number, amount
          HAVING COUNT(*) > 1) d
    GROUP BY store_id
), alloc AS (
    SELECT store_id,
           SUM(allocated_amount - CAST(pool_amount * basis_sales / total_basis AS DECIMAL(14,2))) AS amount
    FROM (SELECT al.*, SUM(basis_sales) OVER (PARTITION BY allocation_month, pool_id) AS total_basis
          FROM allocations al) a
    GROUP BY store_id
), rent AS (
    SELECT store_id, SUM(amount) AS amount FROM expenses WHERE account_id = '6.2.01' GROUP BY store_id
), off_exp AS (
    SELECT store_id, SUM(amount) AS amount FROM official_close WHERE line_id LIKE 'G%' GROUP BY store_id
), store_pts AS (
    SELECT r.store_id,
           se.amount / r.revenue * 100                   AS system_pts,
           COALESCE(w.amount, 0) / r.revenue * 100       AS wrong_center_pts,
           COALESCE(d.amount, 0) / r.revenue * 100       AS duplicate_pts,
           COALESCE(a.amount, 0) / r.revenue * 100       AS allocation_pts,
           rt.amount / r.revenue * 100                   AS rent_pts,
           oe.amount / r.revenue * 100                   AS official_pts
    FROM rev r
    JOIN sys_exp se ON se.store_id = r.store_id
    JOIN rent rt    ON rt.store_id = r.store_id
    JOIN off_exp oe ON oe.store_id = r.store_id
    LEFT JOIN wrong_center w ON w.store_id = r.store_id
    LEFT JOIN dup   d ON d.store_id = r.store_id
    LEFT JOIN alloc a ON a.store_id = r.store_id
), gap AS (
    SELECT a.system_pts       - b.system_pts       AS system_gap,
           a.wrong_center_pts - b.wrong_center_pts AS wrong_center_gap,
           a.duplicate_pts    - b.duplicate_pts    AS duplicate_gap,
           a.allocation_pts   - b.allocation_pts   AS allocation_gap,
           a.rent_pts         - b.rent_pts         AS rent_gap,
           a.official_pts     - b.official_pts     AS official_gap
    FROM pair p
    JOIN store_pts a ON a.store_id = p.store_a
    JOIN store_pts b ON b.store_id = p.store_b
)
SELECT 1 AS step, 'Expense gap as the system shows it' AS component,
       CAST(system_gap AS DECIMAL(9,2)) AS points FROM gap
UNION ALL SELECT 2, 'Error: head-office allocation with wrong percentage',
       CAST(allocation_gap AS DECIMAL(9,2)) FROM gap
UNION ALL SELECT 3, 'Error: other stores'' invoices charged to this store',
       CAST(wrong_center_gap AS DECIMAL(9,2)) FROM gap
UNION ALL SELECT 4, 'Error: duplicate posting',
       CAST(duplicate_gap AS DECIMAL(9,2)) FROM gap
UNION ALL SELECT 5, 'Real gap after removing the errors',
       CAST(system_gap - allocation_gap - wrong_center_gap - duplicate_gap AS DECIMAL(9,2)) FROM gap
UNION ALL SELECT 6, '   of which: higher rent (newer lease)',
       CAST(rent_gap AS DECIMAL(9,2)) FROM gap
UNION ALL SELECT 7, '   of which: everything else',
       CAST(system_gap - allocation_gap - wrong_center_gap - duplicate_gap - rent_gap AS DECIMAL(9,2)) FROM gap
UNION ALL SELECT 8, 'Check: gap in the official close',
       CAST(official_gap AS DECIMAL(9,2)) FROM gap
ORDER BY step;
