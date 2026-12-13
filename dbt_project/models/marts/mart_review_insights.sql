
{{ config(materialized='table') }}

WITH labelled_reviews AS (

    SELECT
        r.review_id,
        r.restaurant_id,
        r.restaurant_city,
        r.cuisine,
        r.rating,
        l.sentiment,
        l.topic
    FROM {{ ref('fct_reviews') }} r
    INNER JOIN {{ source('reviewlens_gold', 'review_labels') }} l
        ON r.review_id = TRY_CAST(l.review_id AS BIGINT)

),

topic_aggregates AS (

    SELECT
        restaurant_city,
        cuisine,
        topic,

        COUNT(*) AS topic_review_count,

        COUNT(*) FILTER (
            WHERE sentiment = 'negative'
        ) AS negative_reviews,

        ROUND(AVG(rating), 2) AS average_rating

    FROM labelled_reviews
    GROUP BY
        restaurant_city,
        cuisine,
        topic

),

insights AS (

    SELECT
        restaurant_city,
        cuisine,
        topic,
        topic_review_count,
        negative_reviews,
        average_rating,

        SUM(topic_review_count) OVER (
            PARTITION BY restaurant_city, cuisine
        ) AS total_reviews,

        SUM(negative_reviews) OVER (
            PARTITION BY restaurant_city, cuisine
        ) AS total_negative_reviews,

        ROUND(
            100.0 * topic_review_count /
            NULLIF(
                SUM(topic_review_count) OVER (
                    PARTITION BY restaurant_city, cuisine
                ), 0
            ),
            2
        ) AS topic_share_pct

    FROM topic_aggregates

)

SELECT
    restaurant_city,
    cuisine,
    topic,
    total_reviews,
    total_negative_reviews,
    topic_review_count,
    negative_reviews,
    ROUND(
        100.0 * total_negative_reviews /
        NULLIF(total_reviews, 0),
        2
    ) AS negative_review_rate_pct,
    topic_share_pct,
    average_rating

FROM insights
