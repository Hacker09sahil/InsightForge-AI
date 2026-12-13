
import sys
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "warehouse.duckdb"

st.set_page_config(
    page_title="ReviewLens | AI Review Intelligence",
    page_icon="🔎",
    layout="wide"
)


@st.cache_data(ttl=300)
def run_query(sql):
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        return con.execute(sql).fetchdf()
    finally:
        con.close()


def main():
    st.title("🔎 ReviewLens")
    st.caption(
        "AI-powered restaurant review intelligence "
        "and business analytics"
    )

    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Choose a module",
        [
            "Business Analytics",
            "Review Intelligence",
            "AI Review Assistant",
            "Natural Language to SQL"
        ]
    )

    if page == "Business Analytics":
        business_analytics()

    elif page == "Review Intelligence":
        review_intelligence()

    elif page == "AI Review Assistant":
        rag_assistant()

    elif page == "Natural Language to SQL":
        text_to_sql()


def business_analytics():
    st.header("Business Analytics")

    df = run_query("""
        SELECT
            SUM(total_orders) AS total_orders,
            SUM(total_revenue) AS total_revenue,
            AVG(average_order_value) AS avg_order_value,
            AVG(average_rating) AS avg_rating
        FROM mart_restaurant_performance
    """)

    row = df.iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Orders", f"{row['total_orders']:,.0f}")
    c2.metric(
    "Total Revenue",
    f"₹{row['total_revenue']/10000000:.2f} Cr"
)
    c3.metric("Average Order Value", f"₹{row['avg_order_value']:,.2f}")
    c4.metric("Average Rating", f"{row['avg_rating']:.2f}/5")

    st.divider()

    st.subheader("Restaurant Revenue Leaders")

    revenue = run_query("""
        SELECT
            restaurant_name,
            total_revenue,
            total_orders
        FROM mart_restaurant_performance
        ORDER BY total_revenue DESC
        LIMIT 10
    """)

    fig = px.bar(
        revenue,
        x="restaurant_name",
        y="total_revenue",
        title="Top 10 Restaurants by Revenue"
    )

    st.plotly_chart(fig, use_container_width=True)
    st.caption(
    "Note: Review topics and sentiment are AI-generated labels. "
    "Zero negative reviews in a topic should not be interpreted "
    "as proof that customers had no complaints. "
    "Dataset contains synthetic review data."
)
    st.dataframe(revenue, use_container_width=True)


def review_intelligence():
    st.header("Review Intelligence")

    topics = run_query("""
        SELECT
            topic,
            SUM(topic_review_count) AS reviews,
            SUM(negative_reviews) AS negative_reviews,
            SUM(negative_reviews) * 100.0
                / NULLIF(SUM(topic_review_count), 0)
                AS negative_rate
        FROM mart_review_insights
        GROUP BY topic
        ORDER BY reviews DESC
    """)

    fig = px.bar(
        topics,
        x="topic",
        y="negative_rate",
        title="Negative Review Rate by Topic (%)"
    )

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(topics, use_container_width=True)


def rag_assistant():
    st.header("AI Review Assistant")
    st.caption("Hybrid semantic + BM25 review retrieval")
    st.info(
    "Ask questions about customer feedback, food quality, "
    "delivery experience, packaging, pricing and service. "
    "For restaurant rankings, revenue, order volume or "
    "cancellation rates, use Natural Language to SQL."
)

    question = st.text_area(
        "Ask a question about restaurant reviews",
        placeholder="What problems are customers reporting about delivery?"
    )

    if st.button("Generate AI Answer", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
            return

        with st.spinner("Searching reviews and generating answer..."):
            import importlib.util

            script = ROOT / "scripts" / "34_rag_pipeline.py"
            spec = importlib.util.spec_from_file_location(
                "reviewlens_rag", script
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            answer, sources = module.generate_answer(question)

        st.subheader("AI Analysis")
        st.write(answer)

        st.subheader("Retrieved Review Evidence")
        for review in sources:
            with st.expander(review["comment"]):
                st.write("Topic:", review["topic"])
                st.write("Sentiment:", review["sentiment_label"])
                st.write("Occurrences:", review["occurrence_count"])


def text_to_sql():
    st.header("Natural Language to SQL")
    st.caption("Ask business questions in plain English")

    question = st.text_area(
        "Enter your business question",
        placeholder="Which are the top 10 restaurants by cancellation rate?"
    )

    if st.button("Generate SQL", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
            return

        try:
            import importlib.util

            script = ROOT / "scripts" / "36_text_to_sql.py"
            spec = importlib.util.spec_from_file_location(
                "reviewlens_sql", script
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            with st.spinner("Generating and validating SQL..."):
                raw_sql = module.generate_sql(question)
                safe_sql = module.validate_sql(raw_sql)
                result = module.execute_sql(safe_sql)

            st.subheader("Generated SQL")
            st.code(safe_sql, language="sql")

            st.subheader("Query Results")
            st.dataframe(result, use_container_width=True)

            st.success(f"Query executed successfully. Rows: {len(result)}")

        except Exception as exc:
            st.error(f"Query failed: {exc}")


if __name__ == "__main__":
    main()
