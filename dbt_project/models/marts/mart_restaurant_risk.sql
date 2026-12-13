
{{ config(materialized='table') }}

WITH order_metrics AS (

    SELECT
        restaurant_id,
        COUNT(*) AS total_orders,

        COUNT(*) FILTER (
            WHERE is_cancelled
        ) AS cancelled_orders,

        ROUND(
            100.0 * COUNT(*) FILTER (WHERE is_cancelled)
            / NULLIF(COUNT(*), 0),
            2
        ) AS cancellation_rate_pct,

        PERCENTILE_CONT(0.90) WITHIN GROUP (
            ORDER BY delivery_time_min
        ) FILTER (
            WHERE is_delivered = TRUE
              AND delivery_time_min IS NOT NULL
        ) AS p90_delivery_minutes

    FROM {{ ref('fct_orders') }}
    GROUP BY restaurant_id

),

review_metrics AS (

    SELECT
        r.restaurant_id,
        COUNT(*) AS total_reviews,

        COUNT(*) FILTER (
            WHERE l.sentiment = 'negative'
        ) AS negative_reviews,

        100.0 * COUNT(*) FILTER (
            WHERE l.sentiment = 'negative'
        ) / NULLIF(COUNT(*), 0) AS negative_review_rate_pct

    FROM {{ ref('fct_reviews') }} r

    INNER JOIN {{ source('reviewlens_gold', 'review_labels') }} l
        ON r.review_id = TRY_CAST(l.review_id AS BIGINT)

    GROUP BY r.restaurant_id

),

combined AS (

    SELECT
        o.restaurant_id,
        d.restaurant_name,
        d.city,
        d.cuisine,

        o.total_orders,
        o.cancelled_orders,
        o.cancellation_rate_pct,
        o.p90_delivery_minutes,

        COALESCE(r.total_reviews, 0) AS total_reviews,
        COALESCE(r.negative_reviews, 0) AS negative_reviews,
        COALESCE(r.negative_review_rate_pct, 0)
            AS negative_review_rate_pct

    FROM order_metrics o

    LEFT JOIN review_metrics r
        ON o.restaurant_id = r.restaurant_id

    LEFT JOIN {{ ref('dim_restaurants') }} d
        ON o.restaurant_id = d.restaurant_id

    WHERE o.total_orders >= 30

),

standardized AS (

    SELECT
        *,

        (negative_review_rate_pct - AVG(negative_review_rate_pct) OVER ())
        / NULLIF(STDDEV_POP(negative_review_rate_pct) OVER (), 0)
            AS negative_z,

        (cancellation_rate_pct - AVG(cancellation_rate_pct) OVER ())
        / NULLIF(STDDEV_POP(cancellation_rate_pct) OVER (), 0)
            AS cancellation_z,

        (p90_delivery_minutes - AVG(p90_delivery_minutes) OVER ())
        / NULLIF(STDDEV_POP(p90_delivery_minutes) OVER (), 0)
            AS delivery_z

    FROM combined

)

SELECT
    *,

    ROUND(
        0.4 * COALESCE(negative_z, 0)
        + 0.3 * COALESCE(cancellation_z, 0)
        + 0.3 * COALESCE(delivery_z, 0),
        4
    ) AS restaurant_risk_score

FROM standardized
