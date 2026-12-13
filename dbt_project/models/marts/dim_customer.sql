{{ config(materialized='table') }}

SELECT
    user_id AS customer_id,
    user_name,
    age,
    CASE
        WHEN age IS NULL OR age < 0 THEN 'Unknown'
        WHEN age < 18 THEN 'Under 18'
        WHEN age BETWEEN 18 AND 24 THEN '18-24'
        WHEN age BETWEEN 25 AND 34 THEN '25-34'
        WHEN age BETWEEN 35 AND 44 THEN '35-44'
        WHEN age BETWEEN 45 AND 54 THEN '45-54'
        ELSE '55+'
    END AS age_segment,
    gender,
    marital_status,
    occupation,
    monthly_income,
    educational_qualifications,
    family_size
FROM {{ ref('stg_users') }}
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY user_id
    ORDER BY user_id
) = 1