import os
from urllib.parse import urlsplit

import psycopg
from openai import OpenAI

from demo_config import DB_USER
from validate_sql import APPROVED_METRICS, identify_october_metric
from demo_config import DB_NAME, DB_USER


def ask_october_metric(question, metric=None):
    question = question.strip()
    if not question:
        raise ValueError("Enter a question about October 2026.")

    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    api_key = os.getenv("AZURE_OPENAI_API_KEY", "")

    if not endpoint or not api_key:
        raise ValueError(
            "Set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY "
            "in the Terminal tab that launches the app."
        )

    host = urlsplit(endpoint).hostname
    if not host or not host.endswith((".openai.azure.com", ".services.ai.azure.com")):
        raise ValueError("Check the endpoint URL on your Azure deployment page.")

    client = OpenAI(
        base_url=f"https://{host}/openai/v1/",
        api_key=api_key,
    )

    response = client.responses.create(
        model="gpt-5-mini",
        instructions=(
            "Write one read-only PostgreSQL query that answers the user's question. "
            "Return only SQL, without Markdown. "
            "The table public.sales has sale_date (date), region (text), "
            "category (text), quantity (integer), and unit_price (numeric). "
            "Each row represents one sales transaction. "
            "For transaction counts, use COUNT(*). "
            "For total units sold, use COALESCE(SUM(quantity), 0). "
            "For gross sales, use COALESCE(SUM(quantity * unit_price), 0). "
            "For a month, filter sale_date with an inclusive start date "
            "and an exclusive end date using PostgreSQL DATE literals. "
            "PostgreSQL enforces the signed-in user's regional access."
        ),
        input=question,
    )

    generated_sql = response.output_text.strip()
    detected_metric = identify_october_metric(generated_sql)

    if metric is not None and detected_metric != metric:
        raise ValueError(
            f"Expected {metric}, but the query calculates {detected_metric}."
        )

    approved_sql = APPROVED_METRICS[detected_metric].sql(dialect="postgres")

    with psycopg.connect(dbname="ask_your_data", user=DB_USER) as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute(approved_sql)
            value = cur.fetchone()[0]

    return value, approved_sql


def ask_october_units(question="How many units did we sell in October 2026?"):
    return ask_october_metric(question, metric="units")


if __name__ == "__main__":
    value, executed_sql = ask_october_metric(
        "What were our gross sales in October 2026?"
    )
    print(executed_sql)
    print(f"Result: {value}")