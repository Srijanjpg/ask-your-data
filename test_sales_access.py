import os
import unittest
from decimal import Decimal

import psycopg


class SalesAccessTest(unittest.TestCase):
    def test_october_clothing_sales_by_role(self):
        database = os.getenv("PGDATABASE", "ask_your_data_test")

        query = """
            SELECT SUM(quantity * unit_price)
            FROM public.sales
            WHERE category = 'Clothing'
              AND sale_date >= DATE '2026-10-01'
              AND sale_date < DATE '2026-11-01'
        """

        expected_by_login = {
            "north_app": Decimal("600.00"),
            "national_app": Decimal("1400.00"),
        }

        for login, expected in expected_by_login.items():
            with self.subTest(login=login):
                with psycopg.connect(dbname=database, user=login) as conn:
                    with conn.cursor() as cur:
                        cur.execute("SET TRANSACTION READ ONLY")
                        cur.execute(query)
                        actual = cur.fetchone()[0]

                self.assertEqual(actual, expected)