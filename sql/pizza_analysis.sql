-- Pizza Sales Analysis (SQL Server)
-- Table: pizza_sales (one row per pizza line on an order), Jan to Dec 2015

-- 1. Headline KPIs
SELECT
    SUM(total_price)                                        AS total_revenue,
    COUNT(DISTINCT order_id)                                AS total_orders,
    SUM(quantity)                                           AS pizzas_sold,
    SUM(total_price) / COUNT(DISTINCT order_id)             AS avg_order_value,
    CAST(SUM(quantity) * 1.0 / COUNT(DISTINCT order_id) AS DECIMAL(10,2)) AS pizzas_per_order
FROM pizza_sales;

-- 2. Revenue share by hour of day
SELECT
    DATEPART(HOUR, order_time)                              AS order_hour,
    COUNT(DISTINCT order_id)                                AS orders,
    CAST(SUM(total_price) * 100.0 / (SELECT SUM(total_price) FROM pizza_sales) AS DECIMAL(5,1)) AS revenue_pct
FROM pizza_sales
GROUP BY DATEPART(HOUR, order_time)
ORDER BY order_hour;

-- 3. Average orders per trading day, by weekday
SELECT
    DATENAME(WEEKDAY, order_date)                           AS weekday,
    COUNT(DISTINCT order_id)                                AS orders,
    COUNT(DISTINCT order_date)                              AS trading_days,
    CAST(COUNT(DISTINCT order_id) * 1.0 / COUNT(DISTINCT order_date) AS DECIMAL(6,1)) AS orders_per_day
FROM pizza_sales
GROUP BY DATENAME(WEEKDAY, order_date)
ORDER BY orders_per_day DESC;

-- 4. Revenue share by pizza size
SELECT
    pizza_size,
    SUM(total_price)                                        AS revenue,
    CAST(SUM(total_price) * 100.0 / (SELECT SUM(total_price) FROM pizza_sales) AS DECIMAL(5,1)) AS revenue_pct
FROM pizza_sales
GROUP BY pizza_size
ORDER BY revenue DESC;

-- 5. Revenue share by category
SELECT
    pizza_category,
    SUM(total_price)                                        AS revenue,
    CAST(SUM(total_price) * 100.0 / (SELECT SUM(total_price) FROM pizza_sales) AS DECIMAL(5,1)) AS revenue_pct
FROM pizza_sales
GROUP BY pizza_category
ORDER BY revenue DESC;

-- 6. Top 5 and bottom 5 pizzas by revenue
SELECT TOP 5 pizza_name, SUM(total_price) AS revenue
FROM pizza_sales GROUP BY pizza_name ORDER BY revenue DESC;

SELECT TOP 5 pizza_name, SUM(total_price) AS revenue
FROM pizza_sales GROUP BY pizza_name ORDER BY revenue ASC;

-- 7. Sizes each pizza is actually sold in (menu simplification check)
SELECT pizza_name, STRING_AGG(pizza_size, ', ') AS sizes_sold
FROM (SELECT DISTINCT pizza_name, pizza_size FROM pizza_sales) s
GROUP BY pizza_name
ORDER BY pizza_name;
