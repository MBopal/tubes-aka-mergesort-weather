"""Unit test untuk generator 4 grafik inti dan tabel ringkasan otomatis."""

import tempfile
import unittest
from pathlib import Path

from bench.generate_outputs import format_id_int, generate_all
from bench.run_benchmark import run_suite, write_csv


class TestOutputs(unittest.TestCase):
    def test_format_id_int_preserves_punctuation(self):
        self.assertEqual(format_id_int(1), "1")
        self.assertEqual(format_id_int(4018), "4.018")
        self.assertEqual(format_id_int(50000), "50.000")
        title = f"Perbandingan skenario, n = {format_id_int(50000)}"
        self.assertIn("skenario, n = 50.000", title)
        self.assertNotIn("skenario.", title)

    def test_generate_outputs_from_csv(self):
        recs = [(float(i % 7), i, f"2010-01-{i + 1:02d}") for i in range(30)]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            d_csv = tmp_path / "daily.csv"
            h_csv = tmp_path / "hourly.csv"
            write_csv(run_suite(recs, sizes=(1, 10, 20), reps=2), d_csv)
            write_csv(run_suite(recs, sizes=(1, 10, 20, 30), reps=2), h_csv)
            fig_dir = tmp_path / "figures"
            tbl = tmp_path / "summary_tables.md"

            created = generate_all(d_csv, h_csv, fig_dir, tbl)
            self.assertEqual(len(created), 4)
            expected_names = {
                "fig1_running_time.png",
                "fig2_best_avg_worst.png",
                "fig3_operasi_dasar.png",
                "fig4_asymptotic_ratio.png",
            }
            self.assertEqual({p.name for p in created}, expected_names)
            for p in created:
                self.assertTrue(p.exists() and p.stat().st_size > 1000)

            text = tbl.read_text(encoding="utf-8")
            self.assertIn("Data Harian", text)
            self.assertIn("Data Per Jam", text)
            self.assertIn("c_op", text)
            self.assertIn("Contoh Stability", text)


if __name__ == "__main__":
    unittest.main()
