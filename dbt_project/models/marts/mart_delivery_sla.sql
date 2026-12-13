{{ config(materialized='table') }}

SELECT
    restaurant_city,
    DATE_PART('hour', order_timestamp)::INTEGER AS order_hour,

    COUNT(*) AS delivered_orders,

    ROUND(
        QUANTILE_CONT(delivery_time_min, 0.50),
        2
    ) AS p50_delivery_minutes,

    ROUND(
        QUANTILE_CONT(delivery_time_min, 0.90),
        2
    ) AS p90_delivery_minutes,

    ROUND(
        AVG(delivery_time_min),
        2
    ) AS average_delivery_minutes

FROM {{ ref('fct_orders') }}

WHERE
    is_delivered = TRUE
    AND delivery_time_min IS NOT NULL

GROUP BY
    restaurant_city,
    order_hour