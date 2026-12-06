-- =============================================================================
-- 01_load_sqlserver.sql
-- Loads the CSV files into SQL Server 2017 or later.
-- Change @path to the folder where the data files are (keep the final backslash).
-- =============================================================================
DECLARE @path NVARCHAR(400) = N'C:\portfolio\retail-monthly-close-pnl\data\';
DECLARE @sql  NVARCHAR(MAX) = N'';
SET @sql = N'BULK INSERT calendar_months FROM ''' + @path + N'calendar_months.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT stores FROM ''' + @path + N'stores.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT departments FROM ''' + @path + N'departments.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT products FROM ''' + @path + N'products.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT sales_daily FROM ''' + @path + N'sales_daily.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT chart_of_accounts FROM ''' + @path + N'chart_of_accounts.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT expense_vendors FROM ''' + @path + N'expense_vendors.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT expenses FROM ''' + @path + N'expenses.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT allocations FROM ''' + @path + N'allocations.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
SET @sql = N'BULK INSERT official_close FROM ''' + @path + N'official_close.csv'' WITH (FORMAT = ''CSV'', FIRSTROW = 2, CODEPAGE = ''65001'');';
EXEC sp_executesql @sql;
