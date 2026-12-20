import unittest
import numpy as np
from experiments.treasury_ou import fit, index_unique


class HistoricalOU(unittest.TestCase):
    def test_fit_against_design_matrix(self):
        data=np.array([3.,4.,2.,4.,5.,3.])
        design=np.column_stack((np.ones(len(data)-1),data[:-1]))
        b=np.linalg.lstsq(design,data[1:],rcond=None)[0]
        c,f,q=fit(data)
        np.testing.assert_allclose([c,f],b)
        self.assertAlmostEqual(q,np.mean((data[1:]-design@b)**2))

    def test_reject_duplicate_forecast(self):
        row=dict(series="X",h="1",origin="a",target="b")
        with self.assertRaises(ValueError):
            index_unique([row,row],tuple(row))
