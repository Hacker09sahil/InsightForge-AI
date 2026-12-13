{{ config(materialized='table') }}

SELECT
    r.review_id,
    r.order_id,
    r.user_id AS customer_id,
    r.restaurant_id,
    r.rating,
    r.comment,
    r.review_date,

    o.order_date,
    o.restaurant_city,
    o.cuisine,
    o.order_status

FROM {{ ref('stg_reviews') }} r

LEFT JOIN {{ ref('fct_orders') }} o
    ON r.order_id = o.order_id