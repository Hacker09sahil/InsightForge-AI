SELECT
    TRIM(menu_id) AS menu_id,
    TRY_CAST(NULLIF(TRIM(r_id), '') AS BIGINT) AS restaurant_id,
    TRIM(f_id) AS food_id,
    TRIM(cuisine) AS cuisine,
    TRY_CAST(NULLIF(TRIM(price), '') AS DECIMAL(12, 2)) AS price
FROM read_parquet('../data/bronze/menu.parquet')
WHERE NULLIF(TRIM(menu_id), '') IS NOT NULL