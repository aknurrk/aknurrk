"""Run with python -m unittest retention.test_sales from examples/."""
import csv
import sqlite3
import unittest
from retention.dashboard import HERE, render, summarize


class SalesTests(unittest.TestCase):
    def setUp(self):
        with (HERE / "monthly.csv").open(encoding="utf-8", newline="") as data:
            self.rows = list(csv.DictReader(data))

    def test_november_in_pence(self):
        report = summarize(reversed(self.rows))
        self.assertIsNone(report[0]["change"])
        self.assertEqual(len(report), 12)
        last = report[-1]
        self.assertEqual(last["change"], 12056316)
        self.assertEqual(last["repeat_change"], 15885702)
        self.assertEqual(last["first_change"], -3829386)
        self.assertEqual(render(report).count("<option "), 11)

    def test_duplicate_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            summarize(self.rows + self.rows[:1])

    def test_missing_cell_rejected(self):
        with self.assertRaises(ValueError):
            summarize(self.rows[:2] + self.rows[3:])

    def test_active_cannot_exceed_cohort(self):
        self.rows[1]["active"] = "99999"
        with self.assertRaises(ValueError):
            summarize(self.rows)
