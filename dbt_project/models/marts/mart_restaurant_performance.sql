{{ config(materialized='table') }}

WITH order_metrics AS (
    SELECT
        restaurant_id,
        COUNT(*) AS total_orders,
        SUM(sales_amount) AS total_revenue,
        AVG(sales_amount) AS average_order_value
    FROM {{ ref('fct_orders') }}
    GROUP BY restaurant_id
),

review_metrics AS (
    SELECT
        restaurant_id,
        COUNT(*) AS total_reviews,
        AVG(rating) AS average_rating
    FROM {{ ref('fct_reviews') }}
    GROUP BY restaurant_id
)

SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.cuisine,
    COALESCE(o.total_orders, 0) AS total_orders,
    COALESCE(o.total_revenue, 0) AS total_revenue,
    o.average_order_value,
    COALESCE(rv.total_reviews, 0) AS total_reviews,
    rv.average_rating

FROM {{ ref('dim_restaurants') }} r

LEFT JOIN order_metrics o
    ON r.restaurant_id = o.restaurant_id

LEFT JOIN review_metrics rv
    ON r.restaurant_id = rv.restaurant_id