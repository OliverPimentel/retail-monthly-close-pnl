-- =============================================================================
-- 15_store_pnl.sql
-- Business question:
--   What is the 2025 result of each store, as the system shows it and as
--   accounting closed it?
-- How it works:
--   Revenue and cost of goods sold from sales_daily, expenses from the ledger
--   (system) and from official_close (official). Percentages are of revenue.
-- =============================================================================
WITH rev AS (
    SELECT store_id, SUM(sales_amount) AS revenue, SUM(cost_amount) AS cogs
    FROM sales_daily GROUP BY store_id
), sys_exp AS (
    SELECT store_id, SUM(amount) AS expenses FROM expenses GROUP BY store_id
), off_exp AS (
    SELECT store_id, SUM(amount) AS expenses
    FROM official_close WHERE line_id LIKE 'G%' GROUP BY store_id
)
SELECT s.store_id,
       s.store_name,
       r.revenue,
       CAST((r.revenue - r.cogs) / r.revenue * 100 AS DECIMAL(9,2))   AS gross_margin_pct,
       CAST(se.expenses / r.revenue * 100 AS DECIMAL(9,2))            AS expense_pct_system,
       CAST(oe.expenses / r.revenue * 100 AS DECIMAL(9,2))            AS expense_pct_official,
       r.revenue - r.cogs - se.expenses                               AS operating_result_system,
       r.revenue - r.cogs - oe.expenses                               AS operating_result_official,
       CAST((r.revenue - r.cogs - se.expenses) / r.revenue * 100 AS DECIMAL(9,2)) AS operating_pct_system,
       CAST((r.revenue - r.cogs - oe.expenses) / r.revenue * 100 AS DECIMAL(9,2)) AS operating_pct_official
FROM stores s
JOIN rev     r  ON r.store_id  = s.store_id
JOIN sys_exp se ON se.store_id = s.store_id
JOIN off_exp oe ON oe.store_id = s.store_id
ORDER BY s.store_id;
