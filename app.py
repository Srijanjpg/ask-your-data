import psycopg
import streamlit as st
from openai import OpenAIError

from generate_sql import ask_october_metric
from validate_sql import identify_october_metric
from demo_config import DB_NAME, DB_USER, SCOPE_LABEL


CATEGORY_QUERY = """
SELECT category, SUM(quantity * unit_price) AS gross_sales
FROM public.sales
WHERE sale_date >= DATE '2026-10-01'
  AND sale_date < DATE '2026-11-01'
GROUP BY category
ORDER BY gross_sales DESC, category;
""".strip()

METRIC_LABELS = {
    "units": f"Units sold ({SCOPE_LABEL})",
    "transactions": f"Sales transactions ({SCOPE_LABEL})",
    "gross_sales": f"Gross sales ({SCOPE_LABEL})",
}


st.title("Ask your data")
st.caption(f"{SCOPE_LABEL} demo · October 2026")

st.subheader("Which categories had the highest gross sales?")

if st.button("Run question"):
    try:
        with psycopg.connect(dbname=DB_NAME, user=DB_USER) as conn:
            with conn.cursor() as cur:
                cur.execute(CATEGORY_QUERY)
                rows = cur.fetchall()
    except psycopg.Error:
        st.error(
            "Could not load the category rankings. "
            "Check the PostgreSQL connection."
        )
    else:
        if rows:
            st.table([
                {"Category": category, "Gross sales (₹)": f"{total:,.2f}"}
                for category, total in rows
            ])
        else:
            st.info("No October sales are visible for this account.")

        with st.expander("View SQL"):
            st.code(CATEGORY_QUERY, language="sql")


st.subheader("Ask about October 2026")

question = st.text_input(
    "Ask about units sold, sales transactions, or gross sales",
    value="What were our gross sales in October 2026?",
)

if st.button("Ask Azure", disabled=not question.strip()):
    try:
        with st.spinner("Checking sales…"):
            value, executed_sql = ask_october_metric(question)
            metric = identify_october_metric(executed_sql)
    except ValueError as error:
        st.warning(str(error))
    except OpenAIError as error:
        st.error(f"Azure model request failed ({type(error).__name__}).")
    except psycopg.Error:
        st.error(
            "Could not run the approved query. "
            "Check the PostgreSQL connection."
        )
    else:
        display_value = f"₹{value:,.2f}" if metric == "gross_sales" else value
        st.metric(METRIC_LABELS[metric], display_value)

        with st.expander("View executed SQL"):
            st.code(executed_sql, language="sql")