# ReviewLens — AI-Powered Restaurant Review Intelligence Platform

ReviewLens is an end-to-end data analytics and AI application that transforms restaurant order and review data into business insights. It combines a modern analytics warehouse, machine-learning-based review analysis, hybrid retrieval-augmented generation (RAG), and natural-language-to-SQL capabilities in an interactive Streamlit application.

The platform helps users explore restaurant performance, understand customer complaints, retrieve relevant review evidence, and query business metrics using natural language.

> **Dataset disclosure:** This project uses synthetic restaurant transaction and review data. Results demonstrate the implemented engineering and analytical workflows and should not be interpreted as real-world customer or restaurant performance.

## Key Features

### 1. Business Analytics
- Restaurant-level revenue, order volume, average order value and ratings.
- Daily revenue and city-level performance analysis.
- Interactive business performance visualizations.

### 2. Review Intelligence
- AI-generated sentiment and topic classification.
- Analysis of negative-review rates across topics and cities.
- Restaurant-level operational risk ranking using negative-review, cancellation and delivery indicators.

### 3. AI Review Assistant — Hybrid RAG
- Semantic retrieval using Sentence Transformers and Qdrant.
- Keyword retrieval using BM25.
- Reciprocal Rank Fusion (RRF) for hybrid retrieval.
- Groq-powered responses grounded in retrieved review examples.

### 4. Natural Language to SQL
- Converts natural-language questions into DuckDB SQL.
- SQL parsing and validation using SQLGlot.
- Restricts queries to approved analytical marts.
- Executes validated queries against the local DuckDB warehouse.
- Displays generated SQL and query results in Streamlit.

## Architecture

```text
              Synthetic Restaurant Dataset
                         |
                         v
                 Raw CSV Data
                         |
                         v
                 Bronze Parquet
                         |
                         v
                 DuckDB + dbt
                         |
                         v
                 Silver Staging
                         |
                         v
                  Gold Marts
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
     Business       Review ML       Restaurant
     Analytics      Labelling       Risk Analysis
                         |
                         v
                 Hybrid RAG Pipeline
                 /              \
          SentenceTransformers   BM25
                 \              /
                  Qdrant + RRF
                         |
                         v
                    Groq LLM

             DuckDB Analytical Marts
                         |
                         v
                 SQLGlot Validation
                         |
                         v
                 Natural Language SQL

          All modules integrated in Streamlit
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python |
| Data processing | Pandas, NumPy |
| Data warehouse | DuckDB |
| Data transformation | dbt Core, dbt-duckdb |
| Storage | Parquet |
| Machine learning | Scikit-learn, TF-IDF, Logistic Regression |
| Embeddings | Sentence Transformers, MiniLM |
| Vector database | Qdrant Cloud |
| Retrieval | BM25, Reciprocal Rank Fusion |
| LLM | Groq API |
| SQL validation | SQLGlot |
| Visualization | Plotly |
| Application | Streamlit |

## Data Engineering

The project processes approximately 2.45 GB of source CSV data into Parquet-based analytical layers.

| Dataset | Rows |
|---|---:|
| Food | 371,561 |
| Menu | 1,179,936 |
| Order items | 22,998,179 |
| Orders | 10,000,000 |
| Restaurants | 148,541 |
| Reviews | 300,000 |
| Users | 100,000 |

### Warehouse and dbt
- Created Bronze Parquet datasets.
- Developed staging models and analytical dimensions.
- Built fact tables for orders, order items and reviews.
- Developed business marts for restaurant performance, daily city revenue, delivery SLA, review insights and restaurant risk.
- Implemented data-quality tests for uniqueness, non-null values and accepted order statuses.

**dbt build result:** 33 passed, 0 warnings, 0 errors, 0 skipped.

Sensitive user information such as email addresses and passwords is excluded from the analytical warehouse.

## AI and Machine Learning

### Review Labelling
- Identified 294 distinct review comments from 300,000 review records.
- Used Groq to generate sentiment and topic labels for distinct comments.
- Expanded the distinct-comment labels to 300,000 review-level records.
- Used a SQLite cache to avoid repeated LLM requests.

The expanded records represent repeated synthetic comment occurrences, not 300,000 independent LLM classifications.

### Model Evaluation

Models were compared using a user-reviewed evaluation set of 150 comments.

| Model | Sentiment Accuracy | Sentiment Macro-F1 | Topic Accuracy | Topic Macro-F1 |
|---|---:|---:|---:|---:|
| Groq LLM | 1.0000 | 1.0000 | 0.6067 | 0.5189 |
| TF-IDF + Logistic Regression | 0.9867 | 0.6622 | 0.4267 | 0.3155 |
| MiniLM + Logistic Regression | 0.9933 | 0.8867 | 0.4867 | 0.3345 |

**Evaluation limitation:** The user-reviewed labels originated from LLM-proposed labels that were subsequently reviewed and approved. They are not an independent, blind human-annotated benchmark. The evaluation set is small, and some topic classes have very limited support. The perfect sentiment agreement should therefore not be interpreted as independently established model accuracy.

## Business Insights

The project includes analysis of:
- Negative-review rates by complaint topic.
- Restaurant risk rankings across cities.
- Relationships between restaurant review ratings and cancellation rates.
- Delivery-time performance across city and hourly groups.

Example finding: the Pearson correlation between restaurant average rating and cancellation rate was approximately -0.0037, indicating no meaningful linear association in this synthetic dataset. This is descriptive, not causal.

The restaurant risk score is a relative ranking based on standardized negative-review, cancellation and delivery indicators. It is not a probability of restaurant failure.

## Testing and Validation

### Text-to-SQL
- 30/30 benchmark questions successfully executed after a targeted retest of one aggregation query.
- SQL generation, validation and execution were tested separately.
- Implemented restrictions for unauthorized tables, destructive SQL, multiple statements, external file functions and schema-qualified tables.
- Eight targeted security regression cases passed.

These tests establish successful execution and rejection of the tested cases; they do not prove semantic correctness for every generated query or guarantee complete security.

### RAG
- Validated semantic retrieval.
- Validated BM25 keyword retrieval.
- Tested hybrid retrieval using RRF.
- Tested Groq answer generation using retrieved review context.

RAG frequency claims are limited by the retrieved evidence pool. Retrieved examples should not be interpreted as complete dataset-wide complaint rankings.

### Streamlit
All four application modules were manually tested:
- Business Analytics
- Review Intelligence
- AI Review Assistant
- Natural Language to SQL

## Project Structure

```text
ReviewLens/
│
├── app/
│   └── streamlit_app.py
│
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   └── dbt_project.yml
│
├── scripts/
│   ├── 11_label_all_reviews.py
│   ├── 15_train_tfidf.py
│   ├── 16_train_minilm.py
│   ├── 19_build_review_labels.py
│   ├── 29_generate_embeddings.py
│   ├── 30_upload_to_qdrant.py
│   ├── 33_hybrid_retrieval.py
│   ├── 34_rag_pipeline.py
│   ├── 36_text_to_sql.py
│   └── 38_run_text_to_sql_benchmark.py
│
├── src/
│   └── reviewlens/
│
├── eval/
│   ├── results/
│   └── gold_reviews.csv
│
├── models/
├── notebooks/
├── docs/
├── tests/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Note: Local data, model artifacts, API credentials and database files are excluded from version control.*

## Local Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ReviewLens
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and configure the required API credentials and service settings.

Required configuration includes:
- Groq API key and model.
- Qdrant Cloud URL and API key.

Never commit `.env` or expose API credentials.

### 5. Prepare the data and warehouse

Follow the data preparation, Parquet generation and dbt build instructions documented in the repository's setup scripts and documentation.

### 6. Launch the application

```powershell
streamlit run app/streamlit_app.py
```

## Dataset Attribution

The project uses the Zomato AI Data Engineering End-to-End dataset by Darshil Parmar as its source dataset:

`darshilparmar/zomato-ai-data-engineering-end-to-end`

Transaction and review data used in this project include synthetic/generated records. Refer to the original dataset source for its licensing and usage terms.

## Limitations

- Synthetic data does not establish real-world restaurant behaviour.
- Repeated comments reduce the effective diversity of review text.
- AI-generated labels can contain classification errors.
- The evaluation set is small and not an independent gold-standard benchmark.
- RAG retrieves a limited set of examples and cannot independently establish global complaint rankings.
- Restaurant risk scores are relative indicators, not failure probabilities.
- Generated SQL requires semantic verification even when it passes validation and executes successfully.

## Future Improvements

- Independent human-annotated review evaluation dataset.
- More robust complaint-frequency aggregation.
- Improved topic classification for rare categories.
- Expanded SQL semantic evaluation and security testing.
- Deployment with production-grade monitoring and access controls.

---

**ReviewLens — From Restaurant Data to Actionable Intelligence.**