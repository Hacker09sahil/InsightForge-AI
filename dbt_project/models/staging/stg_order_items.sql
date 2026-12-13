SELECT
    TRY_CAST(NULLIF(TRIM(order_item_id), '') AS BIGINT) AS order_item_id,
    TRY_CAST(NULLIF(TRIM(order_id), '') AS BIGINT) AS order_id,
    TRY_CAST(NULLIF(TRIM(r_id), '') AS BIGINT) AS restaurant_id,
    TRIM(f_id) AS food_id,
    TRY_CAST(NULLIF(TRIM(price), '') AS BIGINT) AS price,
    TRY_CAST(NULLIF(TRIM(quantity), '') AS BIGINT) AS quantity,
    TRY_CAST(NULLIF(TRIM(line_amount), '') AS BIGINT) AS line_amount
FROM read_parquet('../data/bronze/order_items.parquet')
WHERE NULLIF(TRIM(order_item_id), '') IS NOT NULL