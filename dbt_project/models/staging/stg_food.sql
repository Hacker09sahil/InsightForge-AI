SELECT
    TRIM(f_id) AS food_id,
    TRIM(item) AS food_name,
    UPPER(TRIM(veg_or_non_veg)) AS veg_or_non_veg
FROM read_parquet('../data/bronze/food.parquet')
WHERE NULLIF(TRIM(f_id), '') IS NOT NULL