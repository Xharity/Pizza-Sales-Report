-- =====================================================================
-- 03  Analysis views: one per business question
-- =====================================================================

-- Q1. Headline figures for the year
CREATE OR REPLACE VIEW vw_headline AS
SELECT
    SUM(f.line_revenue)                                              AS revenue,
    COUNT(DISTINCT f.order_id)                                       AS orders,
    SUM(f.quantity)                                                  AS pizzas_sold,
    ROUND(SUM(f.line_revenue) / COUNT(DISTINCT f.order_id), 2)       AS avg_order_value,
    ROUND(SUM(f.quantity) * 1.0 / COUNT(DISTINCT f.order_id), 2)     AS pizzas_per_order,
    (SELECT COUNT(*) FROM dim_date WHERE is_trading_day)             AS trading_days,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / (SELECT COUNT(*) FROM dim_date WHERE is_trading_day), 1) AS orders_per_day,
    ROUND(SUM(f.line_revenue) / (SELECT COUNT(*) FROM dim_date WHERE is_trading_day), 2)               AS revenue_per_day
FROM fact_order_line f;

-- Q2. Month by month, with per trading day rates so short months compare fairly
CREATE OR REPLACE VIEW vw_monthly AS
WITH td AS (SELECT month_no, COUNT(*) FILTER (WHERE is_trading_day) AS trading_days FROM dim_date GROUP BY month_no)
SELECT
    d.month_no, d.month_name,
    SUM(f.line_revenue)                                              AS revenue,
    COUNT(DISTINCT f.order_id)                                       AS orders,
    SUM(f.quantity)                                                  AS pizzas_sold,
    td.trading_days,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / td.trading_days, 1)     AS orders_per_day,
    ROUND(SUM(f.line_revenue) / td.trading_days, 2)                  AS revenue_per_day
FROM fact_order_line f
JOIN dim_date d ON d.date_key = f.date_key
JOIN td ON td.month_no = d.month_no
GROUP BY d.month_no, d.month_name, td.trading_days;

-- Q3. Day of the week, per trading day
CREATE OR REPLACE VIEW vw_orders_by_day AS
WITH td AS (SELECT day_of_week, COUNT(*) FILTER (WHERE is_trading_day) AS trading_days FROM dim_date GROUP BY day_of_week)
SELECT
    d.day_name, d.day_of_week,
    COUNT(DISTINCT f.order_id)                                       AS orders,
    td.trading_days,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / td.trading_days, 1)     AS orders_per_day,
    ROUND(SUM(f.line_revenue) / td.trading_days, 2)                  AS revenue_per_day
FROM fact_order_line f
JOIN dim_date d ON d.date_key = f.date_key
JOIN td ON td.day_of_week = d.day_of_week
GROUP BY d.day_name, d.day_of_week, td.trading_days;

-- Q4. Hour of the day
CREATE OR REPLACE VIEW vw_orders_by_hour AS
SELECT
    h.hour_key, h.hour_label, h.daypart,
    COUNT(DISTINCT f.order_id)                                       AS orders,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / SUM(COUNT(DISTINCT f.order_id)) OVER (), 4) AS share_of_orders,
    SUM(f.quantity)                                                  AS pizzas_sold
FROM fact_order_line f
JOIN dim_hour h ON h.hour_key = f.hour_key
GROUP BY h.hour_key, h.hour_label, h.daypart;

-- Q5. Weekday by hour: average orders per trading day (the rota view)
CREATE OR REPLACE VIEW vw_weekday_hour AS
WITH td AS (SELECT day_of_week, COUNT(*) FILTER (WHERE is_trading_day) AS trading_days FROM dim_date GROUP BY day_of_week)
SELECT
    d.day_of_week, d.day_name, f.hour_key,
    COUNT(DISTINCT f.order_id)                                       AS orders,
    ROUND(COUNT(DISTINCT f.order_id) * 1.0 / td.trading_days, 2)     AS orders_per_day
FROM fact_order_line f
JOIN dim_date d ON d.date_key = f.date_key
JOIN td ON td.day_of_week = d.day_of_week
GROUP BY d.day_of_week, d.day_name, f.hour_key, td.trading_days;

-- Q6. Category mix
CREATE OR REPLACE VIEW vw_category AS
SELECT
    p.category,
    COUNT(DISTINCT p.pizza_name)                                     AS pizza_types,
    SUM(f.quantity)                                                  AS pizzas_sold,
    SUM(f.line_revenue)                                              AS revenue,
    ROUND(SUM(f.quantity) * 1.0 / SUM(SUM(f.quantity)) OVER (), 4)   AS share_of_pizzas,
    ROUND(SUM(f.line_revenue) / SUM(SUM(f.line_revenue)) OVER (), 4) AS share_of_revenue,
    ROUND(SUM(f.line_revenue) / SUM(f.quantity), 2)                  AS avg_price
FROM fact_order_line f
JOIN dim_pizza p ON p.pizza_key = f.pizza_key
GROUP BY p.category;

-- Q7. Size mix
CREATE OR REPLACE VIEW vw_size AS
SELECT
    p.pizza_size, p.size_order,
    COUNT(DISTINCT p.pizza_name)                                     AS pizza_types_offered,
    SUM(f.quantity)                                                  AS pizzas_sold,
    SUM(f.line_revenue)                                              AS revenue,
    ROUND(SUM(f.quantity) * 1.0 / SUM(SUM(f.quantity)) OVER (), 4)   AS share_of_pizzas,
    ROUND(SUM(f.line_revenue) / SUM(SUM(f.line_revenue)) OVER (), 4) AS share_of_revenue,
    ROUND(SUM(f.line_revenue) / SUM(f.quantity), 2)                  AS avg_price
FROM fact_order_line f
JOIN dim_pizza p ON p.pizza_key = f.pizza_key
GROUP BY p.pizza_size, p.size_order;

-- Q8. Each of the 32 pizza types: volume, revenue, average price and rank
CREATE OR REPLACE VIEW vw_pizza_type AS
SELECT
    p.pizza_name, p.category,
    MIN(p.ingredient_count)                                          AS ingredient_count,
    COUNT(DISTINCT p.pizza_size)                                     AS sizes_offered,
    SUM(f.quantity)                                                  AS pizzas_sold,
    COUNT(DISTINCT f.order_id)                                       AS orders,
    SUM(f.line_revenue)                                              AS revenue,
    ROUND(SUM(f.line_revenue) / SUM(f.quantity), 2)                  AS avg_price,
    ROUND(SUM(f.line_revenue) / SUM(SUM(f.line_revenue)) OVER (), 4) AS share_of_revenue,
    RANK() OVER (ORDER BY SUM(f.line_revenue) DESC)                  AS revenue_rank,
    RANK() OVER (ORDER BY SUM(f.quantity) DESC, p.pizza_name)        AS volume_rank,
    RANK() OVER (ORDER BY COUNT(DISTINCT f.order_id) DESC, p.pizza_name) AS orders_rank
FROM fact_order_line f
JOIN dim_pizza p ON p.pizza_key = f.pizza_key
GROUP BY p.pizza_name, p.category;

-- Q9. Menu benchmarks: each pizza type against the median volume and median average price
CREATE OR REPLACE VIEW vw_menu_matrix AS
WITH t AS (SELECT * FROM vw_pizza_type),
     med AS (SELECT MEDIAN(pizzas_sold) AS med_sold, MEDIAN(avg_price) AS med_price FROM t)
SELECT
    t.*, med.med_sold, med.med_price,
    CASE WHEN t.pizzas_sold >= med.med_sold AND t.avg_price >= med.med_price THEN 'Above both'
         WHEN t.pizzas_sold >= med.med_sold THEN 'Popular, lower price'
         WHEN t.avg_price  >= med.med_price THEN 'Higher price, fewer sold'
         ELSE 'Below both' END                                       AS menu_group
FROM t CROSS JOIN med;

-- Q10. Pizzas per order: how big orders are and what each size brings in
CREATE OR REPLACE VIEW vw_basket_size AS
WITH o AS (
    SELECT order_id, SUM(quantity) AS pizzas, SUM(line_revenue) AS spend
    FROM fact_order_line GROUP BY order_id
)
SELECT
    CASE WHEN pizzas >= 4 THEN '4 or more' ELSE CAST(pizzas AS VARCHAR) END AS basket,
    MIN(pizzas)                                                      AS sort_order,
    COUNT(*)                                                         AS orders,
    ROUND(COUNT(*) * 1.0 / SUM(COUNT(*)) OVER (), 4)                 AS share_of_orders,
    SUM(spend)                                                       AS revenue,
    ROUND(SUM(spend) / SUM(SUM(spend)) OVER (), 4)                   AS share_of_revenue
FROM o
GROUP BY 1;

-- Q11. Days with no orders
CREATE OR REPLACE VIEW vw_closed_days AS
SELECT full_date, day_name, month_name FROM dim_date WHERE NOT is_trading_day;
