import sys
from decimal import Decimal

import psycopg
from openai import OpenAIError

from demo_config import DB_USER
from generate_sql import ask_october_metric
from validate_sql import identify_october_metric


# Expected values come from the hand-checked five-row fixture.
EXPECTED = {
    "north_app": {
        "units": 11,
        "transactions": 4,
        "gross_sales": Decimal("1800.00"),
    },
    "national_app": {
        "units": 19,
        "transactions": 5,
        "gross_sales": Decimal("2600.00"),
    },
}

# Only the question is sent to the app. The metric is used for scoring.
QUESTIONS = [
    ("How many units did we sell in October 2026?", "units"),
    ("What was the total quantity sold during October 2026?", "units"),
    ("How many items did we sell in October 2026?", "units"),
    ("Across all October 2026 transactions, how many individual items were sold?", "units"),
    ("Add up the quantities on the sales records for October 2026.", "units"),

    ("How many sales transactions were there in October 2026?", "transactions"),
    ("How many individual sales records are there for October 2026?", "transactions"),
    ("How many times did a sale occur during October 2026?", "transactions"),
    ("In October 2026, how many sales do we get if each transaction counts once?", "transactions"),
    ("Count the sales records for October 2026, regardless of the quantity on each one.", "transactions"),

    ("What were our gross sales in October 2026?", "gross_sales"),
    ("What was the total rupee value of items sold in October 2026?", "gross_sales"),
    ("How much did October 2026 sales amount to before any deductions?", "gross_sales"),
    ("What was the combined selling value of all units sold during October 2026?", "gross_sales"),
    ("For October 2026, what do we get if we multiply each quantity by its unit price and sum the results?", "gross_sales"),
]


def main():
    print(f"Database login: {DB_USER}")
    passed = 0

    for number, (question, expected_metric) in enumerate(QUESTIONS, start=1):
        expected_value = EXPECTED[DB_USER][expected_metric]
        print(f"\n{number:02}. {question}")

        try:
            value, executed_sql = ask_october_metric(question)
            metric = identify_october_metric(executed_sql)
        except ValueError as error:
            print(f"REVIEW: {error}")
            continue
        except (OpenAIError, psycopg.Error) as error:
            print(f"ERROR: {type(error).__name__}")
            continue

        if metric == expected_metric and value == expected_value:
            passed += 1
            print(f"PASS: {metric} = {value}")
        else:
            print(f"FAIL: expected {expected_metric} = {expected_value}")
            print(f"      received {metric} = {value}")

    print(f"\n{DB_USER}: {passed}/{len(QUESTIONS)} passed")
    return 0 if passed == len(QUESTIONS) else 1


if __name__ == "__main__":
    sys.exit(main())