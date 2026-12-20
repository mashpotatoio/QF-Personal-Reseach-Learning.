import unittest
from math import exp, log
from pathlib import Path
import numpy as np
from experiments.yields_vix import CASES, LEDGER, CHAPTER, HORIZONS, original_mean, read, score
from experiments.treasury_spreads import calibration_rows


class YieldVixChecks(unittest.TestCase):
    def test_units_and_mean(self):
        sample="#2018-01-02| 1.23\n#2018-01-03| .\n#2018-01-04| 2.34"
        self.assertEqual(calibration_rows(sample)[0][0][1],123.)
        self.assertEqual(calibration_rows(sample,factor=1)[0][0][1],1.23)
        self.assertAlmostEqual(original_mean(log(20),.04,"log"),20*exp(.02))

    @unittest.skipUnless(LEDGER.exists(),"private Phase 05C ledger unavailable")
    def test_ledger_reproduces_scores(self):
        ledger=read(LEDGER)
        table=read(CHAPTER/"yields_vix_scores.csv")
        keyed={(r["series"],r["scale"],int(r["h"]),r["model"],r["sample"]):r for r in table}
        self.assertEqual(len(keyed),len(table))
        for series,scale in CASES:
            for h in HORIZONS:
                rows=[r for r in ledger if (r["series"],r["scale"],int(r["h"]))==(series,scale,h)]
                for r in score(rows):
                    stored=keyed.pop((series,scale,h,r["model"],r["sample"]))
                    for key,value in r.items():
                        if value is None: self.assertEqual(stored[key],"")
                        elif isinstance(value,str): self.assertEqual(value,stored[key])
                        else: np.testing.assert_allclose(float(stored[key]),value,atol=1e-10,rtol=1e-10)
        self.assertFalse(keyed)

