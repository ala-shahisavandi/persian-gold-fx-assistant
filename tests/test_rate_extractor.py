import json
import unittest
from datetime import datetime, timedelta
from decimal import Decimal

from src.tools.rate_extractor import ROOT, extract, parse_price


class RateTests(unittest.TestCase):
    def setUp(self):
        data = json.loads((ROOT / 'data/fixtures/phase0_rates_demo.json').read_text(encoding='utf-8'))
        self.rows = [extract({**data['defaults'], **case}, datetime.fromisoformat(data['as_of']),
                             timedelta(minutes=30)) for case in data['cases']]

    def test_digits_and_units(self):
        self.assertEqual([r['value_irr'] for r in self.rows[:2]], ['123450', '123450'])
        self.assertEqual(parse_price('۱۲٫۵'), Decimal('12.5'))

    def test_statuses(self):
        self.assertEqual([r['parse_status'] for r in self.rows],
                         ['ok', 'ok', 'missing', 'ambiguous', 'invalid', 'stale',
                          'unknown_time', 'invalid_time'])

    def test_reject_invalid(self):
        for raw in ['0', '-1', '12,34', '1e3', 'NaN', '100 / 200']:
            with self.assertRaises(ValueError):
                parse_price(raw)
