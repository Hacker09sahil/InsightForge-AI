SELECT
    TRY_CAST(NULLIF(TRIM(user_id), '') AS BIGINT) AS user_id,
    TRIM(name) AS user_name,
    LOWER(TRIM(email)) AS email,
    TRY_CAST(NULLIF(TRIM(Age), '') AS INTEGER) AS age,
    TRIM(Gender) AS gender,
    TRIM("Marital Status") AS marital_status,
    TRIM(Occupation) AS occupation,
    TRIM("Monthly Income") AS monthly_income,
    TRIM("Educational Qualifications") AS educational_qualifications,
    TRY_CAST(NULLIF(TRIM("Family size"), '') AS INTEGER) AS family_size
FROM read_parquet('../data/bronze/users.parquet')
WHERE NULLIF(TRIM(user_id), '') IS NOT NULL