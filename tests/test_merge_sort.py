"""Unit test untuk Merge Sort iteratif (bottom-up) dan rekursif (top-down)."""

import math
import random
import unittest
from operator import itemgetter

from src.merge_sort import (
    ALGORITHMS,
    count_comparisons,
    merge_sort_iterative,
    merge_sort_recursive,
)


def make_worst_case(sorted_items):
    """Susun list terurut menjadi adversarial input untuk Merge Sort top-down."""
    if len(sorted_items) <= 1:
        return list(sorted_items)
    return make_worst_case(sorted_items[1::2]) + make_worst_case(sorted_items[0::2])


class TestMergeSort(unittest.TestCase):
    def test_edge_cases_empty_and_single(self):
        for fn in ALGORITHMS.values():
            self.assertEqual(fn([]), [])
            single = [(20.5, 0, "2010-01-01")]
            self.assertEqual(fn(list(single)), single)
            self.assertEqual(count_comparisons(fn, []), 0)
            self.assertEqual(count_comparisons(fn, single), 0)

    def test_stability_with_duplicates(self):
        rng = random.Random(7)
        for n in (2, 3, 7, 16, 17, 250):
            data = [(float(rng.randint(0, 5)), i, f"d{i}") for i in range(n)]
            expected = sorted(data, key=itemgetter(0))
            for fn in ALGORITHMS.values():
                self.assertEqual(fn(list(data)), expected)

    def test_exact_comparison_bounds_power_and_non_power_of_two(self):
        # n = 2^k: best = (n/2)*log2(n), worst = n*log2(n) - n + 1 untuk kedua versi
        for k in (4, 10):
            n = 2**k
            asc = [(float(i), i, "") for i in range(n)]
            wc = make_worst_case(asc)
            for fn in ALGORITHMS.values():
                self.assertEqual(count_comparisons(fn, asc), n * k // 2)
                self.assertEqual(count_comparisons(fn, wc), n * k - n + 1)

        # n bukan pangkat dua: rumus eksak worst case top-down = n*ceil(log2 n) - 2^ceil(log2 n) + 1
        for n in (10, 50, 1000, 4018):
            asc = [(float(i), i, "") for i in range(n)]
            wc = make_worst_case(asc)
            k = math.ceil(math.log2(n))
            self.assertEqual(
                count_comparisons(merge_sort_recursive, wc),
                n * k - (2**k) + 1,
            )
            self.assertEqual(merge_sort_iterative(list(wc)), asc)

    def test_count_comparisons_does_not_mutate_input(self):
        original = [(3.0, 0, "a"), (1.0, 1, "b"), (2.0, 2, "c")]
        snapshot = list(original)
        for fn in ALGORITHMS.values():
            cmp_count = count_comparisons(fn, original)
            self.assertGreater(cmp_count, 0)
            self.assertEqual(original, snapshot)


if __name__ == "__main__":
    unittest.main()
