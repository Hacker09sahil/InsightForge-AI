{{ config(materialized='table') }}

WITH date_range AS (
    SELECT
        MIN(order_date) AS min_date,
        MAX(order_date) AS max_date
    FROM {{ ref('stg_orders') }}
),
calendar AS (
    SELECT
        unnest(generate_series(min_date, max_date, INTERVAL 1 DAY))::DATE AS date_day
    FROM date_range
)

SELECT
    date_day,
    YEAR(date_day) AS year,
    QUARTER(date_day) AS quarter,
    MONTH(date_day) AS month,
    MONTHNAME(date_day) AS month_name,
    WEEK(date_day) AS week,
    DAY(date_day) AS day,
    DAYOFWEEK(date_day) AS day_of_week,
    DAYNAME(date_day) AS day_name,
    CASE
        WHEN DAYOFWEEK(date_day) IN (0, 6) THEN TRUE
        ELSE FALSE
    END AS is_weekend
FROM calendar