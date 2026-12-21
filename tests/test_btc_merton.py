import unittest
from datetime import timedelta

import numpy as np
from scipy.stats import norm, poisson

from experiments.btc_daily import START, END, returns
from experiments.btc_merton import SCALE, cdf, likelihood, objective


class BitcoinCalibration(unittest.TestCase):
    def test_calendar(self):
        rows = [(START+timedelta(days=i), 1.) for i in range(1827)]
        self.assertEqual(rows[-1][0], END)
        np.testing.assert_array_equal(returns(rows), np.zeros(1826))
        for bad in [rows[1:], rows[:-1], rows[:1]+rows, rows+[(END+timedelta(days=1), 1)],
                    [(START, np.nan)]+rows[1:], [(START, 0)]+rows[1:]]:
            with self.assertRaises(ValueError):
                returns(bad)

    def test_density_and_posterior(self):
        x = np.array([-.45, 0., .12])
        p = np.array([.3, .4, 365, -.01, .06])
        self.assertLess(poisson.sf(16, 1), 1e-14)
        logf, weights, _, _ = likelihood(p, x)
        mixture = np.array([poisson.pmf(n, 1)*norm.pdf(
            x, .3/365-.01*n, np.sqrt(.4**2/365+n*.06**2)) for n in range(35)])
        np.testing.assert_allclose(np.exp(logf), mixture.sum(axis=0), rtol=1e-9)
        np.testing.assert_allclose(weights[:, 0], mixture[0]/mixture.sum(axis=0))
        np.testing.assert_allclose(weights.sum(axis=1), 1)
        self.assertTrue(np.all(np.diff(cdf(x, p)) > 0))

    def test_gradient(self):
        x = np.array([-.2, -.04, .01, .03, .15])
        z = np.array([.5, .4, 100, -.01, .04])/SCALE
        eps = 1e-5
        numeric = [(objective(z+h, x)[0]-objective(z-h, x)[0])/(2*eps)
                   for h in eps*np.eye(5)]
        np.testing.assert_allclose(objective(z, x)[1], numeric, atol=1e-7)
