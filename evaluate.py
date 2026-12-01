import psycopg
from openai import OpenAIError

from generate_sql import ask_october_metric
from validate_sql import identify_october_metric


CASES = [
    ("How many units did we sell in October 2026?", "units", 11),
    ("What was the total quantity sold during October 2026?", "units", 11),
    ("How many sales transactions were there in October 2026?", "transactions", 4),
    ("How many individual sales records are there for October 2026?", "transactions", 4),
    ("What were our gross sales in October 2026?", "gross_sales", 1800),
]


def main():
    passed = 0

    for question, expected_metric, expected_value in CASES:
        print(f"\nQuestion: {question}")

        try:
            # The app receives only the question. Expected answers stay in the test.
            actual_value, executed_sql = ask_october_metric(question)
            actual_metric = identify_october_metric(executed_sql)
        except ValueError as error:
            print(f"REVIEW — {error}")
            continue
        except (OpenAIError, psycopg.Error) as error:
            print(f"ERROR — {type(error).__name__}")
            continue

        if actual_metric == expected_metric and actual_value == expected_value:
            passed += 1
            print(f"PASS — {actual_value} {actual_metric}")
        else:
            print(
                f"FAIL — expected {expected_value} {expected_metric}, "
                f"received {actual_value} {actual_metric}"
            )

    print(f"\nResult: {passed}/{len(CASES)} questions answered correctly.")


if __name__ == "__main__":
    main()