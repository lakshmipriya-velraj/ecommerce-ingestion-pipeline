USE ecommerce_dw;
SET SESSION cte_max_recursion_depth = 5000;

INSERT INTO dim_date
    (date_key, full_date, calendar_year, calendar_quarter, calendar_month,
     month_name, day_of_month, day_of_week, day_name, is_weekend)
WITH RECURSIVE d AS (
    SELECT DATE('2025-01-01') AS dt
    UNION ALL
    SELECT dt + INTERVAL 1 DAY FROM d WHERE dt < '2030-12-31'
)
SELECT YEAR(dt) * 10000 + MONTH(dt) * 100 + DAY(dt),
       dt, YEAR(dt), QUARTER(dt), MONTH(dt), MONTHNAME(dt),
       DAY(dt), DAYOFWEEK(dt), DAYNAME(dt), DAYOFWEEK(dt) IN (1, 7)
FROM d;