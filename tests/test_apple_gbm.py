import unittest
from math import exp
import numpy as np
from experiments.apple_gbm import analytic_risk, empirical_risk, monte_carlo


class AppleRisk(unittest.TestCase):
    def test_deterministic(self):
        q,es=analytic_risk(.03,0,.99)
        self.assertAlmostEqual(q,1-exp(.03))
        self.assertAlmostEqual(q,es)

    def test_empirical_fractional_tail(self):
        _,es=empirical_risk(np.arange(10.),.85)
        self.assertAlmostEqual(es,(9+.5*8)/1.5)

    def test_exact_simulation(self):
        a,s=.0002,.015
        sample,_=monte_carlo(a,s)
        for h,(wealth,euler,nonpositive) in sample.items():
            self.assertEqual(nonpositive,0)
            self.assertTrue(np.all(wealth>0))
            truth=exp((a+s*s/2)*h)
            se=truth*np.sqrt(np.expm1(s*s*h)/len(wealth))
            self.assertLess(abs(wealth.mean()-truth),5*se)
            q,es=analytic_risk(a*h,s*np.sqrt(h),.95)
            mcq,mces=empirical_risk(1-wealth,.95)
            self.assertGreaterEqual(es,q)
            self.assertLess(abs(q-mcq),.04*s*np.sqrt(h))
            self.assertLess(abs(es-mces),.04*s*np.sqrt(h))

