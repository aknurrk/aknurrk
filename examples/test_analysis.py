"""Offline regression tests. No downloads or real customer records required."""
import sqlite3
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from credit.risk import features, odds
from product.experiment import holm, retention, rounds_summary, wilson
from retention.run import repeat_curve


class RiskChecks(unittest.TestCase):
    def test_no_target_or_demographics(self):
        row = dict(ID=99, AGE=27, SEX=2, EDUCATION=2, MARRIAGE=1, LIMIT_BAL=500,
                   **{"default payment next month": 1})
        for i in range(1,7):
            row["PAY_"+str(0 if i==1 else i)] = [-2,-1,0,1,2,3][i-1]
            row["BILL_AMT"+str(i)] = 600
            row["PAY_AMT"+str(i)] = 0
        x, _ = features(pd.DataFrame([row]))
        self.assertFalse(set(x) & {"ID","AGE","SEX","EDUCATION","MARRIAGE","default payment next month"})
        self.assertEqual(x.late_months.iloc[0], 3)
        self.assertEqual(x.over_limit.iloc[0], 6)
        self.assertEqual(x.zero_months.iloc[0], 6)

    def test_boundary_logits(self):
        self.assertTrue(np.isfinite(odds(np.array([0., .5, 1.]))).all())


class CohortChecks(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE lines(customer, day, invoice, sku, units, cents, uk)")
        # Days 0, 0, 30, 31, 60 and 61 after acquisition.
        self.db.executemany("INSERT INTO lines VALUES(?,date('2011-01-01',?),?,'A',1,100,1)",
            [(1, f"+{day} days",i) for i,day in enumerate([0,0,30,31,60,61])]
            +[(2,"+0 days",7),(2,"+61 days",8),(3,"+332 days",9)])
        self.db.executescript((Path(__file__).parent/"retention/cohorts.sql").read_text())

    def test_same_day_orders_and_zero_months(self):
        row = self.db.execute("SELECT orders,spend,gap FROM first_day WHERE customer=1").fetchone()
        self.assertEqual(row,(2,2.0,30))
        jan = self.db.execute("SELECT active,gross_gbp FROM cohorts WHERE cohort='2011-01-01' AND age=0").fetchone()
        self.assertEqual(jan,(2,4.0))
        self.assertEqual(self.db.execute("SELECT count(*) FROM cohorts WHERE age=4 AND active=0").fetchone()[0],1)

    def test_future_data_excluded(self):
        rows = self.db.execute("SELECT customer,frequency,monetary,return_next FROM landmark ORDER BY customer").fetchall()
        self.assertEqual(rows,[(1,2,3.0,1),(2,1,1.0,0)])

    def test_censoring(self):
        a = pd.DataFrame({"gap":[1.,np.nan,3.,np.nan],"followup":[5,2,5,5]})
        km = repeat_curve(a)
        self.assertAlmostEqual(km.loc[3,"repeat"],.625)
        self.assertEqual(km.loc[3,"at_risk"],2)


class ExperimentChecks(unittest.TestCase):
    def test_holm_unsorted(self):
        np.testing.assert_allclose(holm(np.array([.04,.001,.03])),[.06,.003,.06])

    def test_wilson_limits(self):
        low, high = wilson(0,100)
        self.assertAlmostEqual(low,0)
        self.assertTrue(.03 < high < .04)

    def test_reversing_arms(self):
        a,b = np.arange(100)<30,np.arange(100)<50
        f = retention(a,b,np.random.default_rng(21))
        g = retention(b,a,np.random.default_rng(21))
        self.assertAlmostEqual(f["delta"],-g["delta"])
        self.assertAlmostEqual(f["high"],-g["low"])
        self.assertAlmostEqual(f["p"],g["p"])

    def test_matched_caps(self):
        x = np.arange(101)
        self.assertTrue((rounds_summary(x,x).delta == 0).all())


if __name__ == "__main__":
    unittest.main()
