{{ config(materialized='table') }}

SELECT
    order_date,
    restaurant_city,

    COUNT(*) AS total_orders,

    SUM(
        CASE WHEN is_delivered THEN 1 ELSE 0 END
    ) AS delivered_orders,

    SUM(
        CASE WHEN is_cancelled THEN 1 ELSE 0 END
    ) AS cancelled_orders,

    SUM(sales_amount) AS gmv,

    AVG(sales_amount) AS average_order_value,

    ROUND(
        100.0 * SUM(CASE WHEN is_cancelled THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate_pct

FROM {{ ref('fct_orders') }}

GROUP BY
    order_date,
    restaurant_city