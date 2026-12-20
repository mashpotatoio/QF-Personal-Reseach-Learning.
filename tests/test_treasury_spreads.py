import unittest
from experiments.treasury_spreads import calibration_rows


class TreasuryCalibration(unittest.TestCase):
    def test_boundary_units_and_missing(self):
        sample="#2009-12-31| 5\n#2010-01-01| .\n#2010-01-04| -0.01\n#2019-12-31| 0\n#2020-01-01| 9"
        self.assertEqual(calibration_rows(sample),([("2010-01-04",-1.),("2019-12-31",0.)],1))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            calibration_rows("#2010-01-04| 1\n#2010-01-04| 2")
