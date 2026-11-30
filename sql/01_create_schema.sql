-- =====================================================================
-- Pizza Sales Analytics
-- 01  Star schema (grain: one row per pizza line on an order)
-- Engine: DuckDB (ANSI SQL; ports to SQL Server with minor type changes)
-- =====================================================================

DROP TABLE IF EXISTS fact_order_line;
DROP TABLE IF EXISTS dim_pizza;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_hour;

CREATE TABLE dim_pizza (
    pizza_key         INTEGER PRIMARY KEY,
    pizza_name_id     VARCHAR(20) NOT NULL UNIQUE,   -- source code, e.g. hawaiian_m
    pizza_name        VARCHAR(50) NOT NULL,
    pizza_size        VARCHAR(3)  NOT NULL,          -- S, M, L, XL, XXL
    size_order        SMALLINT    NOT NULL,
    category          VARCHAR(10) NOT NULL,          -- Classic, Chicken, Supreme, Veggie
    ingredients       VARCHAR(200) NOT NULL,
    ingredient_count  SMALLINT    NOT NULL,
    price             DECIMAL(6,2) NOT NULL
);

CREATE TABLE dim_date (
    date_key          INTEGER PRIMARY KEY,           -- yyyymmdd, every day of 2015
    full_date         DATE NOT NULL,
    month_no          SMALLINT NOT NULL,
    month_name        VARCHAR(3) NOT NULL,
    quarter_no        SMALLINT NOT NULL,
    day_name          VARCHAR(9) NOT NULL,
    day_of_week       SMALLINT NOT NULL,             -- 1 = Monday
    is_trading_day    BOOLEAN NOT NULL               -- at least one order that day
);

CREATE TABLE dim_hour (
    hour_key          SMALLINT PRIMARY KEY,
    hour_label        VARCHAR(5) NOT NULL,
    daypart           VARCHAR(12) NOT NULL           -- Morning / Lunch / Afternoon / Dinner / Late
);

CREATE TABLE fact_order_line (
    order_line_id     INTEGER PRIMARY KEY,
    order_id          INTEGER NOT NULL,
    date_key          INTEGER NOT NULL REFERENCES dim_date(date_key),
    hour_key          SMALLINT NOT NULL REFERENCES dim_hour(hour_key),
    pizza_key         INTEGER NOT NULL REFERENCES dim_pizza(pizza_key),
    quantity          SMALLINT NOT NULL,
    unit_price        DECIMAL(6,2) NOT NULL,
    line_revenue      DECIMAL(8,2) NOT NULL
);
