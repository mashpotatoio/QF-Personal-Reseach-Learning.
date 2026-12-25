import unittest
from copy import deepcopy
import numpy as np
from experiments.apple_option_cross_section import number,rate_curve,split,fit,intersection,metrics,price,sensitivity,check_input_dates
from experiments.implied_volatility import bsm


class OptionCrossSectionTests(unittest.TestCase):
    def rows(self):
        result=[]
        for expiry,t in [('2027-01-29',.1),('2027-03-19',.23)]:
            for strike in (97,99,101,103):
                mid=bsm(100,strike,.04,.01,.25,t)
                result.append(dict(id=expiry+str(strike),expiry=expiry,kind='call',spot=100,strike=strike,
                    t=t,rate=.04,dividend=.01,x=np.log(strike/(100*np.exp(.03*t))),mid=mid,
                    bid=mid-.02,ask=mid+.02,iv_bid=.24,iv_ask=.26,calibration=False))
        return result

    def test_fit_is_disjoint_from_validation_prices(self):
        rows=split(self.rows());vol=fit(rows)
        self.assertAlmostEqual(vol,.25,7)
        changed=deepcopy(rows)
        for row in changed:
            if not row['calibration']:row['mid']+=10
        self.assertEqual(fit(changed),vol)
        self.assertTrue(any(not r['calibration'] for r in rows))

    def test_intersection_is_not_individual_repricing(self):
        rows=self.rows();self.assertTrue(intersection(rows)['compatible'])
        rows[0]['iv_bid']=.3;rows[0]['iv_ask']=.35
        self.assertFalse(intersection(rows)['compatible'])
        self.assertIsNone(intersection([])['compatible'])
        rows[0]['iv_bid']=None
        self.assertEqual(intersection(rows)['n'],7)

    def test_metrics_and_curve(self):
        rows=self.rows();out=metrics(rows,[r['mid'] for r in rows])
        self.assertEqual(out['within_spread'],1);self.assertEqual(out['mae'],0)
        nodes=dict(tenor_months=[1,3,6],par_yields_percent=[4,5,6])
        self.assertAlmostEqual(rate_curve(2/12,nodes),2*np.log1p(.045/2))
        self.assertIsNone(number('--'));self.assertIsNone(number('nan'));self.assertEqual(number('1,200'),1200)

    def test_scenarios_keep_membership_and_labels(self):
        rows=split(self.rows());before=deepcopy(rows)
        base=sensitivity(rows,'base');shift=sensitivity(rows,'rate',rate_shift=.01)
        self.assertEqual(rows,before);self.assertEqual(base['n'],shift['n'])
        self.assertNotEqual(base['common_vol'],shift['common_vol'])

    def test_future_rate_release_and_dividend_are_rejected(self):
        rates=dict(date='2026-12-22',release_date='2026-12-23')
        dividends=dict(dividends=dict(rows=[dict(declarationDate='11/02/2026')]))
        check_input_dates(rates,dividends)
        with self.assertRaises(ValueError):check_input_dates(dict(rates,release_date='2026-12-26'),dividends)
        dividends['dividends']['rows'][0]['declarationDate']='01/01/2027'
        with self.assertRaises(ValueError):check_input_dates(rates,dividends)
