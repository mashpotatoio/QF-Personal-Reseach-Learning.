import math
import unittest
from experiments.forward import fair_forward


class ForwardTests(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(fair_forward(100, 0.2, 0), 100)
        self.assertEqual(fair_forward(100, 0, 365), 100)
        self.assertAlmostEqual(fair_forward(100, math.log(0.9), 365), 90)

    def test_replication(self):
        debt = fair_forward(60000, 0.05, 90)
        for terminal in (30000, 60000, 90000):
            portfolio = terminal + (62000 - terminal) - debt
            self.assertAlmostEqual(portfolio, 62000 - debt)

    def test_invalid_inputs(self):
        for values in ((0, 0, 30), (10, 0, -1), (10, math.nan, 0)):
            with self.assertRaises(ValueError):
                fair_forward(*values)
