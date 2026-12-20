import unittest
import numpy as np
from experiments.ou import DT, HORIZONS, OU, from_ar


class OUControls(unittest.TestCase):
    def test_round_trip(self):
        for k in (4,.25,1e-9):
            m=OU(k,50,30)
            recovered=from_ar(*m.transition(DT))
            np.testing.assert_allclose([recovered.speed,recovered.level,recovered.diffusion],
                [k,50,30],rtol=2e-5 if k<1e-6 else 1e-12)
        near=OU(1e-9,50,30)
        self.assertAlmostEqual(near.transition(DT)[2],900*DT,9)

    def test_composition(self):
        m=OU(4,50,30)
        c,f,q=m.transition(DT)
        mean,var=20,0
        for i in range(1,64):
            mean,var=c+f*mean,q+f*f*var
            if i in HORIZONS:
                np.testing.assert_allclose([mean,var],m.moments(20,i*DT),atol=1e-11)

    def test_invalid_slopes_and_half_life(self):
        for slope in (-1,0,1,1.1):
            with self.assertRaises(ValueError):
                from_ar(1,slope,1)
        m=OU(4,50,30)
        self.assertAlmostEqual(m.moments(20,m.half_life)[0],35)
        self.assertEqual(m.moments(20,0),(20,0))

