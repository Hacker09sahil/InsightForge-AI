SELECT
    TRY_CAST(NULLIF(TRIM(order_id), '') AS BIGINT) AS order_id,
    TRY_CAST(NULLIF(TRIM(order_timestamp), '') AS TIMESTAMP) AS order_timestamp,
    TRY_CAST(NULLIF(TRIM(order_date), '') AS DATE) AS order_date,
    TRY_CAST(NULLIF(TRIM(user_id), '') AS BIGINT) AS user_id,
    TRY_CAST(NULLIF(TRIM(r_id), '') AS BIGINT) AS restaurant_id,
    TRIM(restaurant_city) AS restaurant_city,
    TRIM(cuisine) AS cuisine,
    TRY_CAST(NULLIF(TRIM(items_count), '') AS BIGINT) AS items_count,
    TRY_CAST(NULLIF(TRIM(sales_qty), '') AS BIGINT) AS sales_qty,
    TRY_CAST(NULLIF(TRIM(subtotal), '') AS DECIMAL(14, 2)) AS subtotal,
    TRY_CAST(NULLIF(TRIM(discount), '') AS DECIMAL(14, 2)) AS discount,
    TRY_CAST(NULLIF(TRIM(delivery_fee), '') AS DECIMAL(14, 2)) AS delivery_fee,
    TRY_CAST(NULLIF(TRIM(gst), '') AS DECIMAL(14, 2)) AS gst,
    TRY_CAST(NULLIF(TRIM(sales_amount), '') AS DECIMAL(14, 2)) AS sales_amount,
    TRIM(currency) AS currency,
    TRIM(payment_method) AS payment_method,
    TRIM(order_status) AS order_status,
    TRY_CAST(NULLIF(TRIM(customer_rating), '') AS DOUBLE) AS customer_rating,
    TRY_CAST(NULLIF(TRIM(delivery_time_min), '') AS DOUBLE) AS delivery_time_min
FROM read_parquet('../data/bronze/orders.parquet')
WHERE NULLIF(TRIM(order_id), '') IS NOT NULL