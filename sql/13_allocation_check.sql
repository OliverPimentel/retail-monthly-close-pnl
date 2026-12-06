-- =============================================================================
-- 13_allocation_check.sql
-- Business question:
--   Was the head-office cost split across the stores with the right
--   percentages, and do the percentages add up to 100%?
-- How it works:
--   The rule is: each store's share of the pool = its share of that month's
--   sales. The query recalculates the correct share from basis_sales and
--   compares it with the recorded percentage. It also shows the total of the
--   recorded percentages for the month and pool.
-- Fix: reverse excess_amount from the store and recalculate the allocation.
-- =============================================================================
WITH a AS (
    SELECT al.*,
           SUM(al.allocation_pct) OVER (PARTITION BY al.allocation_month, al.pool_id) AS total_pct,
           SUM(al.basis_sales)    OVER (PARTITION BY al.allocation_month, al.pool_id) AS total_basis
    FROM allocations al
)
SELECT allocation_month,
       pool_name,
       store_id,
       CAST(allocation_pct * 100 AS DECIMAL(9,2))                AS recorded_pct,
       CAST(basis_sales / total_basis * 100 AS DECIMAL(9,2))     AS correct_pct,
       CAST(total_pct * 100 AS DECIMAL(9,2))                     AS month_total_pct,
       allocated_amount,
       CAST(pool_amount * basis_sales / total_basis AS DECIMAL(14,2)) AS correct_amount,
       allocated_amount
         - CAST(pool_amount * basis_sales / total_basis AS DECIMAL(14,2)) AS excess_amount
FROM a
WHERE ABS(allocation_pct - basis_sales / total_basis) > 0.0001
ORDER BY allocation_month, pool_name, store_id;
