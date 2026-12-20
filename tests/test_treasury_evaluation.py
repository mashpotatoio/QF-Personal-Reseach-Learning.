import csv
from pathlib import Path
import unittest

import numpy as np
from experiments.treasury_evaluation import hac_se, scores


class ForecastTests(unittest.TestCase):
    def test_constant_loss(self):
        self.assertEqual(hac_se(np.ones(100),21),0)

    def test_benchmark_identity_and_tail_accounting(self):
        error=np.array([-4.,-1.,0.,1.,4.])
        row=scores(error,error,1,1)
        self.assertEqual(row["r2"],0)
        self.assertEqual(row["loss_gain"],0)
        self.assertAlmostEqual(row["lower95"]+row["cover95"]+row["upper95"],1)
        self.assertEqual(sum(row[f"pit_bin_{i}"] for i in range(10)),5)

    @unittest.skipUnless(Path("data/phase03c_forecasts.csv").exists(),"local evaluation ledger required")
    def test_local_ledger(self):
        with open("data/phase03c_forecasts.csv",newline="") as stream:
            rows=list(csv.DictReader(stream))
        for series in ("T10Y2Y","T10Y3M"):
            for h in (1,5,21,63):
                group=[r for r in rows if r["series"]==series and int(r["h"])==h]
                self.assertEqual(len(group),1501-h)
                self.assertEqual(len({r["target"] for r in group}),len(group))
                for r in group:
                    self.assertLess(r["origin"],r["target"])
                    self.assertLessEqual("2020-01-01",r["target"])
                    self.assertLessEqual(r["target"],"2025-12-31")
                    self.assertAlmostEqual(float(r["observed_bp"])-float(r["abm_bp"]),float(r["abm_error_bp"]),10)
