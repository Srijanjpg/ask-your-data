import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError


def _october_query(aggregate):
    return sqlglot.parse_one(
        f"""
        SELECT {aggregate}
        FROM public.sales
        WHERE sale_date >= DATE '2026-10-01'
          AND sale_date < DATE '2026-11-01'
        """,
        read="postgres",
    )


# These expressions are defined here by the application.
EXPECTED = _october_query("COALESCE(SUM(quantity), 0)")
EXPECTED_TRANSACTIONS = _october_query("COUNT(*)")
EXPECTED_GROSS_SALES = _october_query("COALESCE(SUM(quantity * unit_price), 0)")

APPROVED_METRICS = {
    "units": EXPECTED,
    "transactions": EXPECTED_TRANSACTIONS,
    "gross_sales": EXPECTED_GROSS_SALES,
}


def identify_october_metric(sql):
    try:
        statements = sqlglot.parse(sql, read="postgres")
    except ParseError as error:
        raise ValueError("Could not parse the generated SQL.") from error

    if len(statements) != 1:
        raise ValueError("Expected exactly one SQL statement.")

    query = statements[0]
    if not isinstance(query, exp.Select) or len(query.expressions) != 1:
        raise ValueError("Expected a SELECT with one metric.")

    # A column label can vary without changing the calculation.
    column = query.expressions[0]
    if isinstance(column, exp.Alias):
        query.set("expressions", [column.this])

    for metric, template in APPROVED_METRICS.items():
        if query == template:
            return metric

    raise ValueError("The query did not match a supported October metric.")


def is_october_units_query(sql):
    try:
        return identify_october_metric(sql) == "units"
    except ValueError:
        return False


def is_october_transactions_query(sql):
    try:
        return identify_october_metric(sql) == "transactions"
    except ValueError:
        return False