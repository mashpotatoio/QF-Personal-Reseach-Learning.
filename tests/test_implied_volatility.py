import unittest
import numpy as np
from experiments.implied_volatility import bsm, bounds, implied_vol, vega, quote_mid, total_variance_iv, american_iv
from experiments.binomial import black_scholes, crr_price


class ImpliedVolatilityTests(unittest.TestCase):
    def test_benchmark_parity_roundtrip(self):
        for t in (.001,.1,1.):
            for k in (60,90,100,110,160):
                for kind in ('call','put'):
                    p=bsm(100,k,.03,.01,.3,t,kind)
                    self.assertAlmostEqual(p,black_scholes(100,k,.03,.01,.3,t,kind),10)
                    lo,hi=bounds(100,k,.03,.01,t,kind)
                    self.assertGreaterEqual(p,lo-1e-12); self.assertLessEqual(p,hi)
                    if p-lo>1e-8 and hi-p>1e-8:
                        result=implied_vol(p,100,k,.03,.01,t,kind)
                        self.assertAlmostEqual(result.volatility,.3,6)
        self.assertAlmostEqual(bsm(100,100,.05,0,.2,1),10.450583572,8)

    def test_monotonicity_and_vega(self):
        for kind in ('call','put'):
            prices=[bsm(100,110,.04,.01,v,.2,kind) for v in (.1,.2,.4,.8)]
            self.assertTrue(np.all(np.diff(prices)>0))
        h=1e-5
        numerical=(bsm(100,110,.04,.01,.3+h,.2)-bsm(100,110,.04,.01,.3-h,.2))/(2*h)
        self.assertAlmostEqual(numerical,vega(100,110,.04,.01,.3,.2),7)
        result=implied_vol(bsm(100,120,.04,0,.3,.02),100,120,.04,0,.02)
        self.assertTrue(result.low_vega)

    def test_boundaries_and_invalid(self):
        self.assertEqual(bsm(110,100,.03,0,.2,0),10)
        self.assertAlmostEqual(bsm(100,100,.03,0,0,1),100-100*np.exp(-.03))
        for p in (-1,0,100,101,float('nan')):
            with self.assertRaises(ValueError): implied_vol(p,100,100,.03,0,1)
        with self.assertRaises(ValueError): implied_vol(20,100,100,.03,0,1,max_vol=.01)
        with self.assertRaises(ValueError): implied_vol(10,100,100,.03,0,0)
        with self.assertRaises(ValueError): bsm(100,100,.03,0,float('nan'),1)

    def test_quotes_and_variance_interpolation(self):
        self.assertEqual(quote_mid(1,1.1,100,60,0),1.05)
        for args in ((0,1,100,0,0),(2,1,100,0,0),(1,1.1,10,0,0),(1,1.1,100,61,0),(1,np.nan,100,0,0),(1,2,100,0,0)):
            with self.assertRaises(ValueError): quote_mid(*args)
        self.assertAlmostEqual(total_variance_iv([.1,.3],[.2,.4],.2)**2*.2,(.2**2*.1+.4**2*.3)/2)
        for t in (.01,.5,float('nan')):
            with self.assertRaises(ValueError): total_variance_iv([.1,.3],[.2,.4],t)

    def test_american_exercise(self):
        for kind in ('call','put'):
            eu=crr_price(100,110,.04,.01,.25,.5,500,kind)
            am=crr_price(100,110,.04,.01,.25,.5,500,kind,american=True)
            self.assertGreaterEqual(am,eu)
        eu=crr_price(100,100,.04,0,.25,1,500,'call')
        self.assertAlmostEqual(eu,crr_price(100,100,.04,0,.25,1,500,'call',american=True))
        price=crr_price(100,120,.04,.01,.25,.5,800,'put',american=True)
        self.assertAlmostEqual(american_iv(price,100,120,.04,.01,.5,'put'),.25,7)
        for steps in (0,-1,2.5):
            with self.assertRaises(ValueError): american_iv(price,100,120,.04,.01,.5,'put',steps=steps)
