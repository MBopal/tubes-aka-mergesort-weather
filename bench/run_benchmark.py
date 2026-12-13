"""Benchmark Merge Sort iteratif vs rekursif pada data suhu harian dan per jam.

Jalankan: python bench/run_benchmark.py
Hasil   : results/benchmark_daily.csv dan results/benchmark_hourly.csv
"""

from collections.abc import Sequence
import csv
import gc
from pathlib import Path
import platform
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.merge_sort import ALGORITHMS, count_comparisons  # noqa: E402
from src.weather_data import SCENARIOS, load_daily, load_hourly, make_scenario  # noqa: E402

DAILY_SIZES: tuple[int, ...] = (1, 10, 20, 50, 100, 200, 500, 1000, 2000, 4018)
HOURLY_SIZES: tuple[int, ...] = (
    1,
    10,
    20,
    50,
    100,
    200,
    500,
    1000,
    2000,
    5000,
    10000,
    20000,
    50000,
)
REPS: int = 7
FIELDS: list[str] = [
    "n",
    "skenario",
    "algoritma",
    "waktu_min_s",
    "waktu_median_s",
    "perbandingan",
    "c_op_ns",
]
RESULTS_DIR: Path = ROOT / "results"


def measure_times(
    sorts: dict,
    data: list,
    reps: int = REPS,
) -> dict[str, tuple[float, float]]:
    """Ukur waktu eksekusi per sort untuk tiap algoritma: ``{nama: (min_s, median_s)}``.

    Algoritma diukur selang-seling dengan urutan dibalik tiap putaran agar beban mesin
    adil. Untuk ``n`` kecil, sort diulang ``number`` kali dalam satu pengukuran agar
    berada di atas resolusi timer.
    """
    number = max(1, 5_000 // max(len(data), 1))
    names = list(sorts)
    times: dict[str, list[float]] = {name: [] for name in names}

    for sort_fn in sorts.values():
        sort_fn(list(data))  # pemanasan

    gc_was_enabled = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        for rep in range(reps):
            order = names if rep % 2 == 0 else names[::-1]
            for name in order:
                copies = [list(data) for _ in range(number)]
                sort_fn = sorts[name]
                t0 = time.perf_counter()
                for arr in copies:
                    sort_fn(arr)
                times[name].append((time.perf_counter() - t0) / number)
    finally:
        if gc_was_enabled:
            gc.enable()

    return {name: (min(vals), statistics.median(vals)) for name, vals in times.items()}


def run_suite(
    records: list,
    sizes: Sequence[int],
    scenarios: Sequence[str] = SCENARIOS,
    reps: int = REPS,
    verbose: bool = False,
) -> list[dict]:
    """Jalankan seluruh kombinasi ukuran ``n`` x skenario x algoritma."""
    rows: list[dict] = []
    for n in sizes:
        for sc in scenarios:
            data = make_scenario(records, n, sc)
            timings = measure_times(ALGORITHMS, data, reps=reps)
            for name, sort_fn in ALGORITHMS.items():
                best, median = timings[name]
                cmp_count = count_comparisons(sort_fn, data)
                c_op_ns = (best / cmp_count * 1e9) if cmp_count > 0 else 0.0
                row = {
                    "n": n,
                    "skenario": sc,
                    "algoritma": name,
                    "waktu_min_s": best,
                    "waktu_median_s": median,
                    "perbandingan": cmp_count,
                    "c_op_ns": c_op_ns,
                }
                rows.append(row)
                if verbose:
                    print(
                        f"{n:>6} {sc:<11} {name:<8} "
                        f"{best * 1e3:9.4f} ms  {cmp_count:>8} cmp  "
                        f"{c_op_ns:7.1f} ns/cmp",
                        flush=True,
                    )
    return rows


def write_csv(rows: list[dict], out_path: Path) -> None:
    """Simpan hasil benchmark ke file CSV dengan kolom standar ``FIELDS``."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    print(
        f"Python {platform.python_version()} | {platform.platform()} | {platform.processor()}"
    )

    print("\n=== Benchmark Data Harian (1..4.018) ===")
    daily_rows = run_suite(load_daily(), DAILY_SIZES, verbose=True)
    daily_out = RESULTS_DIR / "benchmark_daily.csv"
    write_csv(daily_rows, daily_out)
    print("Tersimpan:", daily_out)

    print("\n=== Benchmark Data Per Jam (1..50.000) ===")
    hourly_rows = run_suite(load_hourly(), HOURLY_SIZES, verbose=True)
    hourly_out = RESULTS_DIR / "benchmark_hourly.csv"
    write_csv(hourly_rows, hourly_out)
    print("Tersimpan:", hourly_out)


if __name__ == "__main__":
    main()
