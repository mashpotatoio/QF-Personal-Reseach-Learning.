import unittest
from math import exp
from experiments.forward import fair_forward
from experiments.quarterly_comparison import fee_cost


class CarryAccountingTests(unittest.TestCase):
    def test_entry_fees_financed_once(self):
        days = 90
        expected = (100 + 51.5)*exp(.05*days/365) + 102 + 50
        self.assertAlmostEqual(fee_cost(100000,103000,102000,100000,days), expected)

    def test_review_control(self):
        gross = 103000 - fair_forward(100000,.05,90)
        self.assertEqual(round(gross-200,2),1559.49)
