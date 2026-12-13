# ReviewLens — Business Insights & Analytical Findings

## 1. Project Overview

ReviewLens is an AI-powered restaurant review analytics project designed to transform customer review data into structured insights using data engineering, machine learning, and natural language processing.

The project uses a synthetic Zomato dataset sourced from [Darshil Parmar's Zomato AI Data Engineering Project](https://github.com/darshilparmar).

**Important data disclaimer:** The dataset is synthetic. The findings in this document demonstrate analytical methods and project capabilities; they should not be interpreted as verified real-world Zomato business performance.

### Dataset Overview

| Metric | Value |
|---|---:|
| Total orders | 10,000,000 |
| Total reviews | 300,000 |
| Total restaurants | 148,541 |
| Total customers | 100,000 |
| Distinct review comments | 294 |
| Review records matched with labels | 300,000 |

The review dataset contains 300,000 records but only 294 distinct review comments. Consequently, repeated comments represent a significant limitation when interpreting review-level patterns.

---

## 2. Review Topic Analysis

### Business Question

Which review topics contribute most to negative customer feedback?

### Methodology

Review sentiment and topic labels were generated using an LLM-based classification pipeline.

Distinct review comments were labelled and subsequently mapped back to the corresponding review records.

The negative-review rate was calculated as:

`Negative Review Rate (%) = (Negative Reviews / Total Topic Reviews) × 100`

### Results

| Topic | Total Reviews | Negative Reviews | Negative Rate |
|---|---:|---:|---:|
| Delivery | 58,986 | 19,490 | 33.04% |
| Pricing | 43,055 | 13,306 | 30.90% |
| Packaging | 64,480 | 15,540 | 24.10% |
| Service | 24,772 | 5,208 | 21.02% |
| Food Quality | 64,909 | 6,526 | 10.05% |
| Other | 34,018 | 0 | 0.00% |
| App | 9,780 | 0 | 0.00% |

### Key Findings

- Delivery recorded the highest negative-review rate at 33.04%.
- Pricing followed closely at 30.90%.
- Packaging had a negative-review rate of 24.10%.
- Food quality recorded a comparatively lower negative-review rate of 10.05%.
- The Other and App categories recorded no negative labels. These results should be interpreted cautiously because they may reflect classification limitations rather than actual customer satisfaction.

### Business Implications

The analysis identifies delivery and pricing as the leading areas of negative feedback in this synthetic dataset.

A restaurant analytics team could use these categories to prioritize further investigation into delivery operations, pricing transparency, and packaging processes.

**Visualization:** `eval/results/topic_negative_rate.png`

---

## 3. City-Level Restaurant Risk Analysis

### Business Question

Which cities contain restaurants with comparatively higher operational risk scores?

### Methodology

The `mart_restaurant_risk` mart combines three restaurant-level indicators:

1. Negative-review rate.
2. Order cancellation rate.
3. 90th-percentile delivery time (P90).

Each indicator is standardized using a z-score across the eligible restaurant population.

The weighted risk score is calculated as:

`Risk Score = (0.40 × Negative Review Z-Score) + (0.30 × Cancellation Z-Score) + (0.30 × Delivery P90 Z-Score)`

Restaurants with at least 30 orders are included in the risk mart.

The city analysis includes cities with at least 30 eligible restaurants and ranks the top 20 by average restaurant risk score.

### Results — Top 20 Cities

| Rank | City | Restaurants | Average Risk Score |
|---:|---|---:|---:|
| 1 | Bettiah | 33 | 0.2776 |
| 2 | Palani | 37 | 0.2349 |
| 3 | Modinagar | 37 | 0.2233 |
| 4 | Sangrur | 56 | 0.2077 |
| 5 | Pilibhit | 49 | 0.1956 |
| 6 | Darbhanga | 78 | 0.1900 |
| 7 | Jaunpur | 60 | 0.1712 |
| 8 | Chitradurga | 70 | 0.1611 |
| 9 | Ramanathapuram,Coimbatore | 125 | 0.1587 |
| 10 | Thakurpukur,Kolkata | 74 | 0.1469 |
| 11 | Korba | 45 | 0.1446 |
| 12 | Jhunjhunu | 39 | 0.1411 |
| 13 | Imphal | 82 | 0.1386 |
| 14 | Siwan | 41 | 0.1381 |
| 15 | Etawah | 62 | 0.1292 |
| 16 | Eluru | 90 | 0.1268 |
| 17 | Basti | 48 | 0.1252 |
| 18 | Banda | 42 | 0.1235 |
| 19 | Alipurduar | 40 | 0.1213 |
| 20 | Tumakuru | 93 | 0.1213 |

### Key Findings

- Bettiah recorded the highest average restaurant risk score among the 20 cities analysed.
- Palani and Modinagar ranked second and third.
- The top-ranked cities have different restaurant counts, so their average scores should be considered alongside sample sizes.
- The risk score represents relative operational risk within the eligible restaurant population.

### Business Implications

A restaurant analytics platform could use this ranking to identify geographic areas that warrant further operational investigation.

The composite score can help prioritize restaurants and locations for deeper analysis of customer feedback, cancellations, and delivery performance.

**Visualization:** `eval/results/city_restaurant_risk.png`

---

## 4. Negative Reviews vs. Order Cancellations

### Business Question

Do restaurants with higher negative-review rates also experience higher order cancellation rates?

### Methodology

The analysis was conducted at the restaurant level using:

- Negative-review rate (%)
- Order cancellation rate (%)

The analysis included restaurants satisfying the following conditions:

- At least 30 orders.
- At least one review.
- Non-null negative-review and cancellation rates.

A total of 111,974 restaurants were analysed.

Two correlation measures were calculated:

- **Pearson correlation:** Measures the strength and direction of linear association.
- **Spearman correlation:** Measures the strength and direction of monotonic rank association.

### Results

| Metric | Correlation |
|---|---:|
| Restaurants Analysed | 111,974 |
| Pearson Correlation | -0.0037 |
| Spearman Correlation | -0.0048 |

### Key Findings

- Both correlation coefficients are extremely close to zero.
- No meaningful linear or monotonic association is evident between restaurant-level negative-review rates and cancellation rates in this dataset.
- The scatter plot shows substantial variation in cancellation rates across restaurants.

### Business Implications

Customer dissatisfaction and order cancellations may represent different operational dimensions.

A restaurant analytics system should therefore monitor customer feedback and order cancellations as separate performance indicators rather than assuming that an increase in one necessarily predicts an increase in the other.

**Visualization:** `eval/results/review_cancellation_scatter.png`

---

## 5. Risk Score Methodology and Limitations

The restaurant risk score is a relative composite indicator based on standardized operational metrics.

| Component | Weight |
|---|---:|
| Negative-review rate | 40% |
| Cancellation rate | 30% |
| P90 delivery time | 30% |

### Interpretation

- A higher score indicates comparatively higher risk relative to the restaurants used to calculate the standardized metrics.
- A score of zero is not equivalent to zero operational risk.
- A negative score does not necessarily mean that a restaurant is performing poorly.
- The score is not a probability of business failure.
- The city-level results represent averages of eligible restaurant scores.

### Data and Modelling Limitations

1. The underlying dataset is synthetic.
2. The review dataset contains only 294 distinct comments across 300,000 review records.
3. Multiple review records share the same text, so their labels are not independent classifications.
4. AI-generated labels were reviewed and approved by the project author. They are not independently annotated blind ground-truth labels.
5. Topic classification performance varies by category, particularly for categories with limited evaluation examples.
6. The risk score uses selected indicators and does not capture every factor affecting restaurant operations.
7. Correlation does not establish causation.
8. City rankings depend on the eligible restaurant population and minimum-count thresholds.

---

## 6. Overall Conclusion

ReviewLens demonstrates an end-to-end analytical workflow that converts restaurant review data into structured business insights.

The project combines:

- Large-scale data processing using DuckDB and Parquet.
- Data transformation and modelling using dbt.
- LLM-based sentiment and topic classification.
- Machine learning model evaluation.
- Restaurant-level operational risk scoring.
- Business insight generation through SQL and Python visualizations.

The three analytical findings demonstrate how review topics, geographic restaurant risk, and cancellation behaviour can be investigated through a unified analytics workflow.

**The results are illustrative findings from synthetic data and should not be generalized to actual restaurant operations.**
