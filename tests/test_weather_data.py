"""Unit test untuk pemuat data cuaca, deduplikasi, 4 skenario, dan parser ukuran."""

import unittest
from operator import itemgetter

from src.merge_sort import ALGORITHMS
from src.weather_data import (
    SCENARIOS,
    load_daily,
    load_hourly,
    make_scenario,
    parse_sizes,
)


class TestWeatherData(unittest.TestCase):
    def test_real_dataset_dedup_and_chronological(self):
        hourly = load_hourly()
        daily = load_daily()
        self.assertEqual(len(hourly), 96429)  # 96453 - 24 baris duplikat identik 2010-08-02
        self.assertEqual(len(daily), 4018)
        aug2 = [r for r in hourly if r[2].startswith("2010-08-02")]
        self.assertEqual(len(aug2), 24)
        self.assertEqual([r[1] for r in hourly[:5]], [0, 1, 2, 3, 4])
        self.assertEqual([r[1] for r in daily[:5]], [0, 1, 2, 3, 4])
        # Pastikan urutan harian benar-benar kronologis dari awal hingga akhir
        self.assertTrue(all(a[2] < b[2] for a, b in zip(daily, daily[1:])))

    def test_scenarios_and_sort_compatibility(self):
        daily = load_daily()
        self.assertEqual(SCENARIOS, ("asli", "acak", "naik", "adversarial"))
        for sc in SCENARIOS:
            sample = make_scenario(daily, 200, sc)
            self.assertEqual(len(sample), 200)
            expected = sorted(sample, key=itemgetter(0))
            for fn in ALGORITHMS.values():
                self.assertEqual(fn(list(sample)), expected)

    def test_parse_sizes_valid_and_invalid(self):
        self.assertEqual(parse_sizes(" 100, 10; 10 ,, 4018 ", 4018), [10, 100, 4018])
        for bad in ("", " , ; ", "0", "-5", "4019", "4.018", "abc", "10, 20x"):
            with self.assertRaises(ValueError):
                parse_sizes(bad, 4018)
        sample_10 = load_daily()[:10]
        with self.assertRaises(ValueError):
            make_scenario(sample_10, 11, "acak")
        with self.assertRaises(ValueError):
            make_scenario(sample_10, -1, "acak")
        with self.assertRaises(ValueError):
            make_scenario(sample_10, 5, "tidak_ada")


if __name__ == "__main__":
    unittest.main()
