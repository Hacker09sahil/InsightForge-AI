{{ config(materialized='table') }}

SELECT
    restaurant_id,
    restaurant_name,
    city,
    rating,
    rating_count,
    cost,
    cuisine,
    license_number,
    restaurant_url,
    address
FROM {{ ref('stg_restaurants') }}
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY restaurant_id
    ORDER BY restaurant_name
) = 1