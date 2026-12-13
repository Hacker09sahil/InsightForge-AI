SELECT
    TRY_CAST(NULLIF(TRIM(id), '') AS BIGINT) AS restaurant_id,
    TRIM(name) AS restaurant_name,
    TRIM(city) AS city,
    TRY_CAST(NULLIF(TRIM(rating), '--') AS DOUBLE) AS rating,
    TRY_CAST(NULLIF(TRIM(rating_count), '') AS BIGINT) AS rating_count,
    TRIM(cost) AS cost,
    TRIM(cuisine) AS cuisine,
    TRIM(lic_no) AS license_number,
    TRIM(link) AS restaurant_url,
    TRIM(address) AS address,
    TRIM(menu) AS menu
FROM read_parquet('../data/bronze/restaurant.parquet')
WHERE NULLIF(TRIM(id), '') IS NOT NULL