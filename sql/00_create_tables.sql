-- =============================================================================
-- FreshMart Retail Group - monthly close case
-- 00_create_tables.sql
-- Creates the tables. Runs unchanged on SQL Server and PostgreSQL.
-- =============================================================================

CREATE TABLE calendar_months (
    month_start     DATE          NOT NULL PRIMARY KEY,
    month_end       DATE          NOT NULL,
    month_label     VARCHAR(7)    NOT NULL
);

CREATE TABLE stores (
    store_id        VARCHAR(3)    NOT NULL PRIMARY KEY,
    store_name      VARCHAR(40)   NOT NULL,
    city            VARCHAR(40)   NOT NULL,
    sales_area_m2   INT           NOT NULL,
    opening_date    DATE          NOT NULL
);

CREATE TABLE departments (
    department_id   VARCHAR(2)    NOT NULL PRIMARY KEY,
    department_name VARCHAR(40)   NOT NULL,
    has_sales       INT           NOT NULL
);

CREATE TABLE products (
    product_id      VARCHAR(6)    NOT NULL PRIMARY KEY,
    product_name    VARCHAR(80)   NOT NULL,
    department_id   VARCHAR(2)    NOT NULL,
    sales_unit      VARCHAR(4)    NOT NULL,
    reference_cost  DECIMAL(12,2) NOT NULL
);

CREATE TABLE sales_daily (
    sales_date      DATE          NOT NULL,
    store_id        VARCHAR(3)    NOT NULL,
    department_id   VARCHAR(2)    NOT NULL,
    sales_amount    DECIMAL(14,2) NOT NULL,
    quantity        DECIMAL(14,3) NOT NULL,
    cost_amount     DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (sales_date, store_id, department_id)
);

CREATE TABLE chart_of_accounts (
    account_id      VARCHAR(6)    NOT NULL PRIMARY KEY,
    account_name    VARCHAR(60)   NOT NULL,
    group_id        VARCHAR(2)    NOT NULL,
    group_name      VARCHAR(40)   NOT NULL,
    cost_behavior   VARCHAR(12)   NOT NULL
);

CREATE TABLE expense_vendors (
    vendor_id          VARCHAR(4)  NOT NULL PRIMARY KEY,
    vendor_name        VARCHAR(60) NOT NULL,
    default_account_id VARCHAR(6)  NOT NULL
);

CREATE TABLE expenses (
    entry_id          VARCHAR(7)    NOT NULL PRIMARY KEY,
    store_id          VARCHAR(3)    NOT NULL,   -- cost center the entry was posted to
    document_store_id VARCHAR(3)    NOT NULL,   -- store named on the invoice
    competence_month  DATE          NOT NULL,
    posting_date      DATE          NOT NULL,
    account_id        VARCHAR(6)    NOT NULL,
    vendor_id         VARCHAR(4)    NOT NULL,
    document_number   VARCHAR(40)   NOT NULL,
    description       VARCHAR(100)  NOT NULL,
    amount            DECIMAL(14,2) NOT NULL
);

CREATE TABLE allocations (
    allocation_month  DATE          NOT NULL,
    pool_id           VARCHAR(12)   NOT NULL,
    pool_name         VARCHAR(40)   NOT NULL,
    account_id        VARCHAR(6)    NOT NULL,
    store_id          VARCHAR(3)    NOT NULL,
    pool_amount       DECIMAL(14,2) NOT NULL,
    basis_sales       DECIMAL(14,2) NOT NULL,
    allocation_pct    DECIMAL(9,6)  NOT NULL,
    allocated_amount  DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (allocation_month, pool_id, store_id)
);

CREATE TABLE official_close (
    store_id     VARCHAR(3)    NOT NULL,
    close_month  DATE          NOT NULL,
    line_id      VARCHAR(4)    NOT NULL,
    line_name    VARCHAR(40)   NOT NULL,
    amount       DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (store_id, close_month, line_id)
);
