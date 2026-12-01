import unittest

from validate_sql import is_october_transactions_query, is_october_units_query

class TestOctoberUnitsValidation(unittest.TestCase):
    def test_rejects_transaction_count(self):
        sql = """
            SELECT COUNT(*) AS units_sold
            FROM public.sales
            WHERE sale_date >= DATE '2026-10-01'
              AND sale_date < DATE '2026-11-01'
        """
        self.assertFalse(is_october_units_query(sql))
        self.assertTrue(is_october_transactions_query(sql))