{{ config(materialized='table') }}

SELECT
    o.order_id,
    o.order_timestamp,
    o.order_date,
    o.user_id AS customer_id,
    o.restaurant_id,
    o.restaurant_city,
    o.cuisine,
    o.items_count,
    o.sales_qty,
    o.subtotal,
    o.discount,
    o.delivery_fee,
    o.gst,
    o.sales_amount,
    o.currency,
    o.payment_method,
    o.order_status,
    o.customer_rating,
    o.delivery_time_min,

    CASE
        WHEN LOWER(TRIM(o.order_status)) = 'delivered' THEN TRUE
        ELSE FALSE
    END AS is_delivered,

    CASE
        WHEN LOWER(TRIM(o.order_status)) = 'cancelled' THEN TRUE
        ELSE FALSE
    END AS is_cancelled

FROM {{ ref('stg_orders') }} o