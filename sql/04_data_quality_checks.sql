-- =====================================================================
-- 04  Data quality checks
-- "Blocking" checks must return 0. "Flag" checks report facts about the
-- source that stay visible in the report.
-- =====================================================================
SELECT 'Blocking' AS level, 'Row count matches staging' AS check_name,
       ABS((SELECT COUNT(*) FROM fact_order_line) - (SELECT COUNT(*) FROM stg_pizza_sales)) AS failures
UNION ALL
SELECT 'Blocking', 'Duplicate order line IDs', COUNT(*) - COUNT(DISTINCT order_line_id) FROM fact_order_line
UNION ALL
SELECT 'Blocking', 'Line revenue differs from quantity x price',
       COUNT(*) FROM fact_order_line WHERE ABS(line_revenue - quantity * unit_price) > 0.005
UNION ALL
SELECT 'Blocking', 'Pizza codes with more than one price',
       COUNT(*) FROM (SELECT pizza_name_id FROM stg_pizza_sales GROUP BY 1 HAVING COUNT(DISTINCT unit_price) > 1) x
UNION ALL
SELECT 'Blocking', 'Revenue reconciles to staging (cents)',
       CAST(ABS((SELECT SUM(line_revenue) FROM fact_order_line) - (SELECT SUM(total_price) FROM stg_pizza_sales)) * 100 AS INTEGER)
UNION ALL
SELECT 'Blocking', 'Orders dated outside 2015',
       COUNT(*) FROM stg_pizza_sales WHERE year(order_date) <> 2015
UNION ALL
SELECT 'Flag', 'Days in 2015 with no orders', COUNT(*) FROM dim_date WHERE NOT is_trading_day
UNION ALL
SELECT 'Flag', 'Order lines with quantity above 1', COUNT(*) FROM fact_order_line WHERE quantity > 1;
