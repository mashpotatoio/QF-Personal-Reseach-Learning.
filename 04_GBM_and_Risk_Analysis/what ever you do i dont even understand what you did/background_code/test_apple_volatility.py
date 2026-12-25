from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import unittest
import numpy as np
from scipy.special import ndtri
from apple_volatility import estimates,targets,distribution,scores,paired_interval,matched_iv_variance


class AppleVolatilityTests(unittest.TestCase):
    def test_no_lookahead_and_annualization(self):
        r=np.random.default_rng(42).normal(0,.02,500)
        first=estimates(r,.09); changed=r.copy(); changed[350:]=10
        later=estimates(changed,.09)
        for name in first:
            np.testing.assert_allclose(first[name][:350],later[name][:350],equal_nan=True)
        self.assertAlmostEqual(first['rolling60'][300],252*np.var(r[241:301],ddof=1))
        self.assertAlmostEqual(first['EWMA'][300],.94*first['EWMA'][299]+.06*252*r[300]**2)
        with self.assertRaises(ValueError): estimates(np.r_[r[:300],np.nan],.09)
        with self.assertRaises(ValueError): estimates(r,float('nan'))

    def test_calendar_targets(self):
        d=np.array(['2024-01-05','2024-01-08','2024-01-09','2024-01-12'],dtype='datetime64[D]')
        np.testing.assert_array_equal(targets(d,3),[1,3,3,4])
        self.assertAlmostEqual((.3*np.sqrt(252/365))**2*30/252,.3**2*30/365)
        with self.assertRaises(ValueError): targets(d[::-1],30)
        with self.assertRaises(ValueError): targets(np.array(['NaT'],dtype='datetime64[D]'),30)

    def test_exact_gbm_and_scores(self):
        z=np.random.default_rng(42).standard_normal(100000)
        for sigma in (.2,.4):
            v=sigma*sigma*30/365; t=30/365
            y=distribution(100,.1,v,t,z); truth=100*np.exp(.1*t)
            variance=truth**2*np.expm1(v)
            self.assertLess(abs(y.mean()-truth),5*np.sqrt(variance/len(y)))
            self.assertLess(abs(y.var(ddof=1)-variance)/variance,.03)
            expected=distribution(100,.1,v,t,ndtri([.025,.5,.975]))
            np.testing.assert_allclose(np.quantile(y,[.025,.5,.975]),expected,rtol=.003)
            sc=scores(y,100,.1,v,t)
            self.assertLess(abs(sc['coverage95'].mean()-.95),.005)
            self.assertLess(abs(sc['pit'].mean()-.5),.005)
        a=distribution(100,.1,.01,.2,0); b=distribution(100,.1,.04,.2,0)
        self.assertGreater(a,b)  # Median changes even though analytic mean does not.
        with self.assertRaises(ValueError): scores(100,100,.1,0,.1)

    def test_dependence_bootstrap(self):
        np.testing.assert_array_equal(paired_interval(np.ones(30),10),[1,1])
        a=paired_interval(np.arange(30),5)
        np.testing.assert_array_equal(a,paired_interval(np.arange(30),5))

    def test_iv_alignment_no_retrospective_quotes(self):
        origin=['2024-01-02T21:00:00']; end=['2024-02-01T21:00:00']
        obs=[(origin[0],[14/365,60/365],[.3,.3])]
        np.testing.assert_allclose(matched_iv_variance(origin,end,obs),[.09*30/365])
        with self.assertRaises(ValueError):
            matched_iv_variance(origin,end,[('2024-01-03T21:00:00',[.01,.2],[.3,.3])])
        with self.assertRaises(ValueError): matched_iv_variance(origin,end,[])
        with self.assertRaises(ValueError): matched_iv_variance(origin,end,[(origin[0],[.01,.02],[.3,.3])])
