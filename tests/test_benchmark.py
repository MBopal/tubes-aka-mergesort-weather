"""Unit test untuk modul benchmark (T(n), C(n), dan c_op)."""

import csv
import tempfile
import unittest
from pathlib import Path

from bench.run_benchmark import FIELDS, measure_times, run_suite, write_csv
from src.merge_sort import ALGORITHMS


class TestBenchmark(unittest.TestCase):
    def test_measure_single_element_no_div_zero(self):
        records = [(float(i), i, f"2010-01-{i + 1:02d}") for i in range(25)]
        rows = run_suite(
            records,
            sizes=(1, 10, 20),
            scenarios=("acak", "naik", "adversarial"),
            reps=2,
        )
        self.assertEqual(len(rows), 3 * 3 * 2)
        for row in rows:
            self.assertEqual(list(row.keys()), FIELDS)
            self.assertGreater(row["waktu_min_s"], 0.0)
            self.assertGreaterEqual(row["waktu_median_s"], row["waktu_min_s"])
            if row["n"] == 1:
                self.assertEqual(row["perbandingan"], 0)
                self.assertEqual(row["c_op_ns"], 0.0)
            else:
                self.assertGreater(row["perbandingan"], 0)
                self.assertGreater(row["c_op_ns"], 0.0)

    def test_measure_times_subset_algorithms(self):
        data = [(float(10 - i), i, "") for i in range(10)]
        res = measure_times({"iteratif": ALGORITHMS["iteratif"]}, data, reps=2)
        self.assertEqual(list(res.keys()), ["iteratif"])
        self.assertLessEqual(res["iteratif"][0], res["iteratif"][1])

    def test_write_csv_roundtrip(self):
        records = [(float(i), i, f"2010-01-{i + 1:02d}") for i in range(12)]
        rows = run_suite(records, sizes=(1, 10), scenarios=("acak",), reps=2)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sub" / "bench.csv"
            write_csv(rows, out)
            self.assertTrue(out.exists())
            with open(out, encoding="utf-8", newline="") as f:
                loaded = list(csv.DictReader(f))
            self.assertEqual(len(loaded), 4)
            self.assertEqual(list(loaded[0].keys()), FIELDS)


if __name__ == "__main__":
    unittest.main()
