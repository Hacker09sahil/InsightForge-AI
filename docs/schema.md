# ReviewLens - Verified Dataset Schema

Automatically generated using DuckDB.

| File | Rows | Size (MB) |
|---|---:|---:|

## food.csv

- Rows: 371,562
- Columns: 4
- Size: 16.41 MB

| Column name | Inferred data type |
|---|---|
| column0 | BIGINT |
| column1 | VARCHAR |
| column2 | VARCHAR |
| column3 | VARCHAR |

## menu.csv

- Rows: 1,179,936
- Columns: 6
- Size: 62.78 MB

| Column name | Inferred data type |
|---|---|
| column0 | BIGINT |
| menu_id | VARCHAR |
| r_id | BIGINT |
| f_id | VARCHAR |
| cuisine | VARCHAR |
| price | DOUBLE |

## order_items.csv

- Rows: 22,998,179
- Columns: 7
- Size: 910.87 MB

| Column name | Inferred data type |
|---|---|
| order_item_id | BIGINT |
| order_id | BIGINT |
| r_id | BIGINT |
| f_id | VARCHAR |
| price | BIGINT |
| quantity | BIGINT |
| line_amount | BIGINT |

## orders.csv

- Rows: 10,000,000
- Columns: 19
- Size: 1270.30 MB

| Column name | Inferred data type |
|---|---|
| order_id | BIGINT |
| order_timestamp | TIMESTAMP |
| order_date | DATE |
| user_id | BIGINT |
| r_id | BIGINT |
| restaurant_city | VARCHAR |
| cuisine | VARCHAR |
| items_count | BIGINT |
| sales_qty | BIGINT |
| subtotal | BIGINT |
| discount | BIGINT |
| delivery_fee | BIGINT |
| gst | BIGINT |
| sales_amount | BIGINT |
| currency | VARCHAR |
| payment_method | VARCHAR |
| order_status | VARCHAR |
| customer_rating | DOUBLE |
| delivery_time_min | DOUBLE |

## restaurant.csv

- Rows: 148,541
- Columns: 12
- Size: 44.57 MB

| Column name | Inferred data type |
|---|---|
| column00 | BIGINT |
| id | BIGINT |
| name | VARCHAR |
| city | VARCHAR |
| rating | VARCHAR |
| rating_count | VARCHAR |
| cost | VARCHAR |
| cuisine | VARCHAR |
| lic_no | VARCHAR |
| link | VARCHAR |
| address | VARCHAR |
| menu | VARCHAR |

## reviews.csv

- Rows: 300,000
- Columns: 7
- Size: 24.23 MB

| Column name | Inferred data type |
|---|---|
| review_id | BIGINT |
| order_id | BIGINT |
| user_id | BIGINT |
| restaurant_id | BIGINT |
| rating | BIGINT |
| comment | VARCHAR |
| review_date | DATE |

## users.csv

- Rows: 100,000
- Columns: 12
- Size: 10.72 MB

| Column name | Inferred data type |
|---|---|
| column00 | BIGINT |
| user_id | BIGINT |
| name | VARCHAR |
| email | VARCHAR |
| password | VARCHAR |
| Age | BIGINT |
| Gender | VARCHAR |
| Marital Status | VARCHAR |
| Occupation | VARCHAR |
| Monthly Income | VARCHAR |
| Educational Qualifications | VARCHAR |
| Family size | BIGINT |