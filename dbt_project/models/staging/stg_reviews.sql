SELECT
    TRY_CAST(NULLIF(TRIM(review_id), '') AS BIGINT) AS review_id,
    TRY_CAST(NULLIF(TRIM(order_id), '') AS BIGINT) AS order_id,
    TRY_CAST(NULLIF(TRIM(user_id), '') AS BIGINT) AS user_id,
    TRY_CAST(NULLIF(TRIM(restaurant_id), '') AS BIGINT) AS restaurant_id,
    TRY_CAST(NULLIF(TRIM(rating), '') AS INTEGER) AS rating,
    TRIM(comment) AS comment,
    TRY_CAST(NULLIF(TRIM(review_date), '') AS DATE) AS review_date
FROM read_parquet('../data/bronze/reviews.parquet')
WHERE NULLIF(TRIM(review_id), '') IS NOT NULL