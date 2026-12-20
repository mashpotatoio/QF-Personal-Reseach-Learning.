import unittest
from math import exp
import numpy as np
from experiments.binomial import black_scholes, crr_price, tree


class BinomialTests(unittest.TestCase):
    def test_every_rebalancing_node(self):
        for n,controls in ((1,(9.523809524,4.761904762)),(2,(13.605442177,4.308390023))):
            prices = []
            for kind,control in zip(("call","put"),controls):
                stock,value,delta,cash = tree(100,100,1.2,.9,1.05,n,kind)
                prices.append(value[0][0])
                self.assertAlmostEqual(prices[-1],control,8)
                for i in range(n):
                    for side in (0,1):
                        child = slice(side,side+i+1)
                        np.testing.assert_allclose(delta[i]*stock[i+1][child]+1.05*cash[i],value[i+1][child],atol=1e-10)
                    np.testing.assert_allclose(delta[i]*stock[i]+cash[i],value[i],atol=1e-10)
            self.assertAlmostEqual(prices[0]-prices[1],100-100/1.05**n,10)

    def test_physical_probabilities(self):
        pstar=(1.05-.9)/(1.2-.9)
        self.assertAlmostEqual((pstar*120+(1-pstar)*90)/1.05,100)
        for physical_p in (.1,.3,.5,.7,.9):
            expected_payoff=physical_p*20
            self.assertAlmostEqual(expected_payoff/physical_p*pstar/1.05,9.523809524,8)

    def test_analytic_benchmark_and_bounds(self):
        for k,control in (("call",10.450583572),("put",5.573526022)):
            self.assertAlmostEqual(black_scholes(100,100,.05,0,.2,1,k),control,8)
            for n in (1,2,5,10,25,50,100,200,500,1000):
                price=crr_price(100,100,.05,0,.2,1,n,k)
                self.assertGreaterEqual(price,max(0,100-100*exp(-.05)) if k=="call" else 0)
                self.assertLessEqual(price,100 if k=="call" else 100*exp(-.05))
            self.assertLess(abs(price-control),.005)

    def test_degenerate_and_invalid(self):
        self.assertEqual(crr_price(110,100,.05,0,.2,0,2,"call"),10)
        self.assertAlmostEqual(crr_price(100,100,.05,.02,0,1,1,"call"),100*exp(-.02)-100*exp(-.05))
        for n in (0,-1,2.5,True):
            with self.assertRaises(ValueError):
                crr_price(100,100,.05,0,.2,1,n,"put")
        with self.assertRaises(ValueError):
            crr_price(100,100,.05,0,-.1,1,2,"put")
        with self.assertRaises(ValueError):
            tree(100,100,1.2,.9,1.2,2,"put")
