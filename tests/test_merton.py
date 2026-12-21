import unittest
import numpy as np
from experiments.merton import NORMAL, SIGMA, MU, cdf, increment, mixture, risk


class MertonControls(unittest.TestCase):
    def test_zero_intensity_control(self):
        z=np.random.default_rng(17).normal(size=(128,252))
        actual=np.cumsum(increment(z,np.zeros_like(z),np.ones_like(z),SIGMA,0),axis=1)
        expected=(MU-SIGMA**2/2)*np.arange(1,253)/252+SIGMA*np.cumsum(z,axis=1)/np.sqrt(252)
        np.testing.assert_allclose(np.exp(actual),np.exp(expected),atol=1e-12,rtol=1e-12)
        self.assertAlmostEqual(cdf(0,mixture(1,SIGMA,0)),NORMAL.cdf(-(MU-SIGMA**2/2)/SIGMA))

    def test_mixture_controls(self):
        for h in (1,5,21,63,252):
            parts=mixture(h/252,SIGMA,3)
            self.assertLess(abs(1-sum(p[0] for p in parts)),1e-12)
            values=[cdf(x,parts) for x in np.linspace(-4,4,101)]
            self.assertTrue(np.all(np.diff(values)>=0))
            for confidence in (.95,.99):
                q,es=risk(parts,confidence)
                self.assertAlmostEqual(cdf(np.log1p(-q),parts),1-confidence,12)
                self.assertGreaterEqual(es,q)
