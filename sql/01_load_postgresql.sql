-- =============================================================================
-- 01_load_postgresql.sql
-- Loads the CSV files into PostgreSQL. Run with psql from the repository root:
--     psql -d freshmart -f sql/00_create_tables.sql
--     psql -d freshmart -f sql/01_load_postgresql.sql
-- =============================================================================
\copy calendar_months   FROM 'data/calendar_months.csv'   WITH (FORMAT csv, HEADER true)
\copy stores            FROM 'data/stores.csv'            WITH (FORMAT csv, HEADER true)
\copy departments       FROM 'data/departments.csv'       WITH (FORMAT csv, HEADER true)
\copy products          FROM 'data/products.csv'          WITH (FORMAT csv, HEADER true)
\copy sales_daily       FROM 'data/sales_daily.csv'       WITH (FORMAT csv, HEADER true)
\copy chart_of_accounts FROM 'data/chart_of_accounts.csv' WITH (FORMAT csv, HEADER true)
\copy expense_vendors   FROM 'data/expense_vendors.csv'   WITH (FORMAT csv, HEADER true)
\copy expenses          FROM 'data/expenses.csv'          WITH (FORMAT csv, HEADER true)
\copy allocations       FROM 'data/allocations.csv'       WITH (FORMAT csv, HEADER true)
\copy official_close    FROM 'data/official_close.csv'    WITH (FORMAT csv, HEADER true)
