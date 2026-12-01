import os
import unittest
from decimal import Decimal

import psycopg

from validate_sql import APPROVED_METRICS


class MetricAccessTest(unittest.TestCase):
    def test_october_metrics_by_login(self):
        database = os.getenv("PGDATABASE", "ask_your_data_test")

        # The South sale adds 8 units, 1 transaction, and ₹800.
        expected_by_login = {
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

        for login, expected_metrics in expected_by_login.items():
            with psycopg.connect(dbname=database, user=login) as conn:
                with conn.cursor() as cur:
                    cur.execute("SET TRANSACTION READ ONLY")

                    for metric, expected in expected_metrics.items():
                        with self.subTest(login=login, metric=metric):
                            sql = APPROVED_METRICS[metric].sql(dialect="postgres")
                            cur.execute(sql)
                            actual = cur.fetchone()[0]
                            self.assertEqual(actual, expected)