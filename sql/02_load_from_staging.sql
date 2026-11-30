-- =====================================================================
-- 02  Load the star schema from stg_pizza_sales
-- =====================================================================

INSERT INTO dim_pizza
SELECT
    ROW_NUMBER() OVER (ORDER BY category, pizza_name, size_order),
    pizza_name_id, pizza_name, pizza_size, size_order, category, ingredients,
    len(string_split(ingredients, ',')),
    price
FROM (
    SELECT DISTINCT
        pizza_name_id,
        TRIM(pizza_name)            AS pizza_name,
        pizza_size,
        CASE pizza_size WHEN 'S' THEN 1 WHEN 'M' THEN 2 WHEN 'L' THEN 3 WHEN 'XL' THEN 4 ELSE 5 END AS size_order,
        pizza_category              AS category,
        TRIM(pizza_ingredients)     AS ingredients,
        unit_price                  AS price
    FROM stg_pizza_sales
) p;

INSERT INTO dim_date
SELECT
    CAST(strftime(d, '%Y%m%d') AS INTEGER),
    d, month(d), strftime(d, '%b'), quarter(d), dayname(d), isodow(d),
    d IN (SELECT order_date FROM stg_pizza_sales)
FROM (SELECT CAST(r AS DATE) AS d FROM range(DATE '2015-01-01', DATE '2016-01-01', INTERVAL 1 DAY) t(r)) c;

INSERT INTO dim_hour
SELECT h,
       lpad(CAST(h AS VARCHAR), 2, '0') || ':00',
       CASE WHEN h < 11 THEN 'Morning'
            WHEN h BETWEEN 11 AND 13 THEN 'Lunch'
            WHEN h BETWEEN 14 AND 16 THEN 'Afternoon'
            WHEN h BETWEEN 17 AND 20 THEN 'Dinner'
            ELSE 'Late' END
FROM range(0, 24) t(h);

INSERT INTO fact_order_line
SELECT
    s.pizza_id,
    s.order_id,
    CAST(strftime(s.order_date, '%Y%m%d') AS INTEGER),
    hour(s.order_time),
    p.pizza_key,
    s.quantity,
    s.unit_price,
    s.total_price
FROM stg_pizza_sales s
JOIN dim_pizza p ON p.pizza_name_id = s.pizza_name_id;
