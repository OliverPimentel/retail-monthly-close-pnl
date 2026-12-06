-- =============================================================================
-- 10_close_reconciliation.sql
-- Business question:
--   Does what the system recorded match what accounting closed, for every
--   store, month and P&L line? Show only the lines that do not match.
-- How it works:
--   System side  = revenue and cost of goods sold from sales_daily, plus the
--                  expense ledger grouped by expense group.
--   Official side = official_close.
--   Full join on store, month and line; keep differences above 1 cent.
-- Reading the result: a pair of lines with the same value and opposite signs
--   in the same month means money in the wrong place (wrong store or wrong
--   group). A single line with no pair means money that should not be there
--   at all (duplicate or wrong allocation).
-- =============================================================================
WITH system_lines AS (
    SELECT s.store_id, m.month_start AS close_month, 'REV' AS line_id,
           SUM(s.sales_amount) AS amount
    FROM sales_daily s
    JOIN calendar_months m ON s.sales_date BETWEEN m.month_start AND m.month_end
    GROUP BY s.store_id, m.month_start
    UNION ALL
    SELECT s.store_id, m.month_start, 'COGS', SUM(s.cost_amount)
    FROM sales_daily s
    JOIN calendar_months m ON s.sales_date BETWEEN m.month_start AND m.month_end
    GROUP BY s.store_id, m.month_start
    UNION ALL
    SELECT e.store_id, e.competence_month, c.group_id, SUM(e.amount)
    FROM expenses e
    JOIN chart_of_accounts c ON c.account_id = e.account_id
    GROUP BY e.store_id, e.competence_month, c.group_id
)
SELECT COALESCE(s.store_id, o.store_id)       AS store_id,
       COALESCE(s.close_month, o.close_month) AS close_month,
       COALESCE(s.line_id, o.line_id)         AS line_id,
       COALESCE(s.amount, 0)                  AS system_amount,
       COALESCE(o.amount, 0)                  AS official_amount,
       COALESCE(s.amount, 0) - COALESCE(o.amount, 0) AS difference
FROM system_lines s
FULL OUTER JOIN official_close o
       ON o.store_id    = s.store_id
      AND o.close_month = s.close_month
      AND o.line_id     = s.line_id
WHERE ABS(COALESCE(s.amount, 0) - COALESCE(o.amount, 0)) > 0.01
ORDER BY close_month, store_id, line_id;
