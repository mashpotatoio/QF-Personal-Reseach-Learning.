import unittest
import numpy as np
from experiments.abm import moments, simulate, PATHS


class BrownianControls(unittest.TestCase):
    def test_horizon_controls(self):
        mean,var=moments(np.array([.25,.5,1.,2.]))
        np.testing.assert_allclose(mean,[55,60,70,90])
        np.testing.assert_allclose(var,[400,800,1600,3200])

    def test_frozen_run(self):
        r,t,w,var,end=simulate()
        self.assertTrue(np.all(w[:,0]==0))
        self.assertLess(abs(end.mean()-70),5*40/np.sqrt(PATHS))
        self.assertLess(abs(end.var(ddof=1)-1600),5*1600*np.sqrt(2/(PATHS-1)))
        self.assertLess(r["max_euler_error_bp"],1e-10)
        self.assertLess(abs(r["covariance_half_one"]-.5),5*np.sqrt(.75/PATHS))
        np.testing.assert_allclose(r["qv_rmse"],np.sqrt(2/np.array(r["qv_steps"])),rtol=.025)
