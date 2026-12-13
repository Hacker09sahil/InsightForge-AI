{{ config(materialized='table') }}

SELECT
    oi.order_item_id,
    oi.order_id,
    oi.restaurant_id,
    oi.food_id,
    oi.price,
    oi.quantity,
    oi.line_amount,

    o.customer_id,
    o.order_date,
    o.payment_method,
    o.order_status

FROM {{ ref('stg_order_items') }} oi

LEFT JOIN {{ ref('fct_orders') }} o
    ON oi.order_id = o.order_id