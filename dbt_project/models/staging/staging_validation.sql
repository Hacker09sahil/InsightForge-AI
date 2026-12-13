SELECT 'stg_food' AS model, COUNT(*) AS row_count,
       COUNT(*) FILTER (WHERE food_id IS NULL) AS null_ids
FROM {{ ref('stg_food') }}

UNION ALL

SELECT 'stg_menu', COUNT(*),
       COUNT(*) FILTER (WHERE menu_id IS NULL)
FROM {{ ref('stg_menu') }}

UNION ALL

SELECT 'stg_order_items', COUNT(*),
       COUNT(*) FILTER (WHERE order_item_id IS NULL)
FROM {{ ref('stg_order_items') }}

UNION ALL

SELECT 'stg_orders', COUNT(*),
       COUNT(*) FILTER (WHERE order_id IS NULL)
FROM {{ ref('stg_orders') }}

UNION ALL

SELECT 'stg_restaurants', COUNT(*),
       COUNT(*) FILTER (WHERE restaurant_id IS NULL)
FROM {{ ref('stg_restaurants') }}

UNION ALL

SELECT 'stg_reviews', COUNT(*),
       COUNT(*) FILTER (WHERE review_id IS NULL)
FROM {{ ref('stg_reviews') }}

UNION ALL

SELECT 'stg_users', COUNT(*),
       COUNT(*) FILTER (WHERE user_id IS NULL)
FROM {{ ref('stg_users') }}
