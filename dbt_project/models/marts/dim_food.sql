{{ config(materialized='table') }}

SELECT
    food_id,
    food_name,
    veg_or_non_veg
FROM {{ ref('stg_food') }}
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY food_id
    ORDER BY food_name
) = 1