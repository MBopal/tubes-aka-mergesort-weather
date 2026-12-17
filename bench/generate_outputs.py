"""Generator 4 grafik inti dan tabel ringkasan otomatis dari hasil benchmark CSV.

Jalankan: python bench/generate_outputs.py
Hasil   : results/figures/fig1..fig4.png dan results/summary_tables.md
"""

from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
import statistics
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.merge_sort import merge_sort_iterative  # noqa: E402
from src.weather_data import load_daily  # noqa: E402

RESULTS_DIR: Path = ROOT / "results"
DAILY_CSV: Path = RESULTS_DIR / "benchmark_daily.csv"
HOURLY_CSV: Path = RESULTS_DIR / "benchmark_hourly.csv"
FIG_DIR: Path = RESULTS_DIR / "figures"
TABLE_PATH: Path = RESULTS_DIR / "summary_tables.md"

ALGOS: tuple[str, ...] = ("iteratif", "rekursif")
SCENARIO_ORDER: tuple[str, ...] = ("naik", "asli", "acak", "adversarial")
SCENARIO_LABELS: dict[str, str] = {
    "naik": "naik\n(best)",
    "asli": "asli",
    "acak": "acak\n(avg)",
    "adversarial": "adversarial\n(worst)",
}
STYLE: dict[str, dict] = {
    "iteratif": {"color": "tab:orange", "marker": "s", "label": "Iteratif (Bottom-Up)"},
    "rekursif": {"color": "tab:blue", "marker": "o", "label": "Rekursif (Top-Down)"},
}
MAIN_SCENARIO: str = "acak"


def format_id_int(value: int) -> str:
    """Format bilangan bulat dengan pemisah ribuan titik ala Indonesia (mis. 50000 -> '50.000')."""
    return f"{int(value):,}".replace(",", ".")


def _nlogn(n: int) -> float:
    return n * math.log2(n)


def _load_csv(path: Path) -> dict[tuple[str, str], dict[int, dict[str, float]]]:
    data: dict[tuple[str, str], dict[int, dict[str, float]]] = defaultdict(dict)
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            n = int(row["n"])
            data[(row["skenario"], row["algoritma"])][n] = {
                "waktu_min_s": float(row["waktu_min_s"]),
                "waktu_median_s": float(row["waktu_median_s"]),
                "perbandingan": int(row["perbandingan"]),
                "c_op_ns": float(row["c_op_ns"]),
            }
    return data


def _series(data: dict, sc: str, algo: str, field: str, min_n: int = 1) -> tuple[list[int], list[float]]:
    rows = data[(sc, algo)]
    ns = sorted(n for n in rows if n >= min_n)
    return ns, [rows[n][field] for n in ns]


def _save(fig, out_path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def _plot_fig1_running_time(hourly: dict, fig_dir: Path) -> Path:
    fig, (ax_lin, ax_log) = plt.subplots(1, 2, figsize=(12, 4.6))
    for algo in ALGOS:
        ns, ts = _series(hourly, MAIN_SCENARIO, algo, "waktu_min_s")
        ms = [t * 1e3 for t in ts]
        ax_lin.plot(ns, ms, **STYLE[algo])
        ax_log.loglog(ns, ms, **STYLE[algo])

    ns_ref, ts_ref = _series(hourly, MAIN_SCENARIO, "rekursif", "waktu_min_s", min_n=2)
    c_scale = ts_ref[-1] / _nlogn(ns_ref[-1])
    ax_log.loglog(
        ns_ref,
        [c_scale * _nlogn(n) * 1e3 for n in ns_ref],
        "k--",
        label="c · n log₂ n",
    )

    ax_lin.set(
        title=f"Running Time — Skala Linear (skenario {MAIN_SCENARIO})",
        xlabel="Ukuran input (n)",
        ylabel="Waktu minimum (ms)",
    )
    ax_log.set(
        title=f"Running Time — Skala Log-Log (skenario {MAIN_SCENARIO})",
        xlabel="Ukuran input (n)",
        ylabel="Waktu minimum (ms)",
    )
    for ax in (ax_lin, ax_log):
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    return _save(fig, fig_dir / "fig1_running_time.png")


def _plot_fig2_best_avg_worst(daily: dict, hourly: dict, fig_dir: Path) -> Path:
    fig, (ax_d, ax_h) = plt.subplots(1, 2, figsize=(12.5, 4.6))
    width = 0.36
    xs = list(range(len(SCENARIO_ORDER)))
    xlabels = [SCENARIO_LABELS[sc] for sc in SCENARIO_ORDER]

    for ax, dataset, label in (
        (ax_d, daily, "Data Harian"),
        (ax_h, hourly, "Data Per Jam"),
    ):
        n_max = max(dataset[(MAIN_SCENARIO, "iteratif")])
        for idx, algo in enumerate(ALGOS):
            vals = [dataset[(sc, algo)][n_max]["waktu_min_s"] * 1e3 for sc in SCENARIO_ORDER]
            positions = [x + (idx - 0.5) * width for x in xs]
            bars = ax.bar(
                positions,
                vals,
                width,
                color=STYLE[algo]["color"],
                label=STYLE[algo]["label"],
            )
            ax.bar_label(bars, fmt="%.1f", padding=2, fontsize=8)
        ax.set_xticks(xs, xlabels)
        ax.set(
            title=f"{label}, n = {format_id_int(n_max)}",
            ylabel="Waktu minimum (ms)",
        )
        ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
        ax.grid(True, axis="y", alpha=0.3)
        ax.legend()

    return _save(fig, fig_dir / "fig2_best_avg_worst.png")


def _plot_fig3_operasi_dasar(hourly: dict, fig_dir: Path) -> Path:
    fig, (ax_abs, ax_ratio) = plt.subplots(1, 2, figsize=(12, 4.6))
    for sc in SCENARIO_ORDER:
        ns, cmps = _series(hourly, sc, "rekursif", "perbandingan", min_n=2)
        ax_abs.loglog(ns, cmps, marker=".", label=sc)
        ax_ratio.semilogx(ns, [c / _nlogn(n) for n, c in zip(ns, cmps)], marker=".", label=sc)

    ns_ref, _ = _series(hourly, MAIN_SCENARIO, "rekursif", "perbandingan", min_n=2)
    ax_abs.loglog(
        ns_ref,
        [_nlogn(n) - n + 1 for n in ns_ref],
        "k--",
        label="n log₂ n − n + 1 (worst)",
    )
    ax_abs.loglog(
        ns_ref,
        [0.5 * _nlogn(n) for n in ns_ref],
        "k:",
        label="½ n log₂ n (best)",
    )
    for y in (0.5, 1.0):
        ax_ratio.axhline(y, color="gray", linestyle=":")

    ax_abs.set(
        title="Jumlah Operasi Dasar C(n) vs n (Rekursif)",
        xlabel="Ukuran input (n)",
        ylabel="Jumlah perbandingan C(n)",
    )
    ax_ratio.set(
        title="Rasio C(n) / (n log₂ n)",
        xlabel="Ukuran input (n)",
        ylabel="Rasio",
        ylim=(0, 1.1),
    )
    for ax in (ax_abs, ax_ratio):
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    return _save(fig, fig_dir / "fig3_operasi_dasar.png")


def _plot_fig4_asymptotic_ratio(hourly: dict, fig_dir: Path) -> Path:
    fig, (ax_asym, ax_ratio) = plt.subplots(1, 2, figsize=(12, 4.6))
    for algo in ALGOS:
        ns, ts = _series(hourly, MAIN_SCENARIO, algo, "waktu_min_s", min_n=10)
        ax_asym.semilogx(
            ns,
            [t / _nlogn(n) * 1e9 for n, t in zip(ns, ts)],
            **STYLE[algo],
        )

    for sc in SCENARIO_ORDER:
        ns, t_it = _series(hourly, sc, "iteratif", "waktu_min_s", min_n=10)
        _, t_rek = _series(hourly, sc, "rekursif", "waktu_min_s", min_n=10)
        ax_ratio.semilogx(ns, [i / r for i, r in zip(t_it, t_rek)], marker=".", label=sc)

    ax_ratio.axhline(1.0, color="k", linestyle="--")
    ax_asym.set(
        title=f"T(n) / (n log₂ n) — skenario {MAIN_SCENARIO}",
        xlabel="Ukuran input (n)",
        ylabel="ns per (n log₂ n)",
        ylim=(0, None),
    )
    ax_ratio.set(
        title="Rasio Waktu Iteratif / Rekursif (> 1: rekursif lebih cepat)",
        xlabel="Ukuran input (n)",
        ylabel="Rasio",
    )
    for ax in (ax_asym, ax_ratio):
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    return _save(fig, fig_dir / "fig4_asymptotic_ratio.png")


def _table_by_n(data: dict, title: str) -> list[str]:
    ns = sorted(data[(MAIN_SCENARIO, "iteratif")])
    lines = [
        f"## {title} (skenario `{MAIN_SCENARIO}`, waktu minimum)",
        "",
        "| n | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | C(n) Iteratif | C(n) Rekursif | c_op Iteratif (ns) | c_op Rekursif (ns) |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for n in ns:
        it = data[(MAIN_SCENARIO, "iteratif")][n]
        rk = data[(MAIN_SCENARIO, "rekursif")][n]
        t_it = it["waktu_min_s"] * 1e3
        t_rk = rk["waktu_min_s"] * 1e3
        lines.append(
            f"| {format_id_int(n)} | {t_it:.4f} | {t_rk:.4f} | {t_it / t_rk:.2f} | "
            f"{format_id_int(it['perbandingan'])} | {format_id_int(rk['perbandingan'])} | "
            f"{it['c_op_ns']:.1f} | {rk['c_op_ns']:.1f} |"
        )
    return lines


def _table_by_scenario(data: dict, label: str) -> list[str]:
    n_max = max(data[(MAIN_SCENARIO, "iteratif")])
    k_ceil = math.ceil(math.log2(n_max))
    exact_wc = n_max * k_ceil - (2**k_ceil) + 1
    lines = [
        f"### {label} (n = {format_id_int(n_max)})",
        "",
        f"Batas teoretis eksak worst case top-down: $n\\lceil\\log_2 n\\rceil - 2^{{\\lceil\\log_2 n\\rceil}} + 1 = {format_id_int(exact_wc)}$ perbandingan.",
        "",
        "| Skenario | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | C(n) Iteratif | C(n) Rekursif | C(n)/(n log₂ n) Rekursif |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for sc in SCENARIO_ORDER:
        it = data[(sc, "iteratif")][n_max]
        rk = data[(sc, "rekursif")][n_max]
        t_it = it["waktu_min_s"] * 1e3
        t_rk = rk["waktu_min_s"] * 1e3
        ratio_cmp = rk["perbandingan"] / _nlogn(n_max)
        lines.append(
            f"| {sc} | {t_it:.2f} | {t_rk:.2f} | {t_it / t_rk:.2f} | "
            f"{format_id_int(it['perbandingan'])} | {format_id_int(rk['perbandingan'])} | {ratio_cmp:.3f} |"
        )
    return lines


def _summary_stats(daily: dict, hourly: dict) -> list[str]:
    lines = ["## Ringkasan Statistik Otomatis", ""]

    def count_wins(dataset: dict, lo: int, hi: int) -> tuple[int, int, float]:
        ratios = [
            dataset[(sc, "iteratif")][n]["waktu_min_s"]
            / dataset[(sc, "rekursif")][n]["waktu_min_s"]
            for n in sorted(dataset[(MAIN_SCENARIO, "iteratif")])
            if lo <= n <= hi
            for sc in SCENARIO_ORDER
        ]
        if not ratios:
            return 0, 0, 0.0
        it_faster = sum(1 for r in ratios if r < 1.0)
        return it_faster, len(ratios), statistics.median(ratios)

    it_s, tot_s, med_s = count_wins(hourly, 10, 5000)
    it_l, tot_l, med_l = count_wins(hourly, 10000, 10**9)
    lines.append(
        f"- **Data Per Jam (`10 <= n <= 5.000`):** iteratif lebih cepat pada **{it_s}/{tot_s}** kombinasi "
        f"(median rasio iteratif/rekursif = `{med_s:.2f}`)."
    )
    if tot_l:
        lines.append(
            f"- **Data Per Jam (`n >= 10.000`):** rekursif lebih cepat pada **{tot_l - it_l}/{tot_l}** kombinasi "
            f"(median rasio iteratif/rekursif = `{med_l:.2f}`)."
        )

    for label, ds in (("Data Harian", daily), ("Data Per Jam", hourly)):
        n_max = max(ds[(MAIN_SCENARIO, "iteratif")])
        for algo in ALGOS:
            t_avg = ds[("acak", algo)][n_max]["waktu_min_s"]
            t_best = ds[("naik", algo)][n_max]["waktu_min_s"]
            c_avg = ds[("acak", algo)][n_max]["perbandingan"]
            c_best = ds[("naik", algo)][n_max]["perbandingan"]
            dt = (1 - t_best / t_avg) * 100
            dc = (1 - c_best / c_avg) * 100 if c_avg > 0 else 0.0
            lines.append(
                f"- **{label} (`n = {format_id_int(n_max)}`, {algo}):** skenario `naik` menghemat "
                f"**{dc:.1f}%** operasi dasar dan **{dt:.1f}%** waktu dibanding `acak`."
            )

    for algo in ALGOS:
        cops = [
            hourly[(MAIN_SCENARIO, algo)][n]["c_op_ns"]
            for n in hourly[(MAIN_SCENARIO, algo)]
            if n >= 100
        ]
        if cops:
            lines.append(
                f"- **Estimasi median c_op Data Per Jam (`n >= 100`, skenario `acak`, {algo}):** "
                f"`{statistics.median(cops):.1f} ns/perbandingan`."
            )
    return lines


def _stability_section() -> list[str]:
    records = merge_sort_iterative(load_daily())
    for a, b in zip(records, records[1:]):
        assert a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]), "stability dilanggar"

    counts = Counter(r[0] for r in records)
    repeated_temps = [temp for temp, cnt in counts.most_common(3) if cnt > 1]
    sample_rows = [r for temp in repeated_temps for r in records if r[0] == temp]
    lines = [
        "## Contoh Stability pada Data Suhu Harian",
        "",
        "Seluruh `4.018` record harian telah diverifikasi stabil: hari dengan suhu rata-rata identik tetap berurutan kronologis (`idx` naik).",
        "",
        "| Posisi Asli (idx) | Tanggal | Rata-rata Suhu (°C) |",
        "|---:|---|---:|",
    ]
    for temp, idx, day in sample_rows:
        lines.append(f"| {idx} | {day} | {temp:.6f} |")
    return lines


def generate_all(
    daily_csv: Path = DAILY_CSV,
    hourly_csv: Path = HOURLY_CSV,
    fig_dir: Path = FIG_DIR,
    table_path: Path = TABLE_PATH,
) -> list[Path]:
    """Hasilkan 4 grafik inti dan 1 file tabel ringkasan markdown dari CSV benchmark."""
    daily = _load_csv(daily_csv)
    hourly = _load_csv(hourly_csv)
    fig_dir.mkdir(parents=True, exist_ok=True)
    table_path.parent.mkdir(parents=True, exist_ok=True)

    figs = [
        _plot_fig1_running_time(hourly, fig_dir),
        _plot_fig2_best_avg_worst(daily, hourly, fig_dir),
        _plot_fig3_operasi_dasar(hourly, fig_dir),
        _plot_fig4_asymptotic_ratio(hourly, fig_dir),
    ]

    sections: list[str] = [
        "# Ringkasan Hasil Benchmark",
        "",
        *_table_by_n(daily, "Tabel 1: Running Time & Operasi Dasar — Data Harian"),
        "",
        *_table_by_n(hourly, "Tabel 2: Running Time & Operasi Dasar — Data Per Jam"),
        "",
        "## Tabel 3: Perbandingan Skenario (Best, Asli, Average, Worst)",
        "",
        *_table_by_scenario(daily, "Data Harian"),
        "",
        *_table_by_scenario(hourly, "Data Per Jam"),
        "",
        *_summary_stats(daily, hourly),
        "",
        *_stability_section(),
        "",
    ]
    table_path.write_text("\n".join(sections), encoding="utf-8")
    return figs


def main() -> None:
    for path in (DAILY_CSV, HOURLY_CSV):
        if not path.exists():
            sys.exit(f"{path} belum ada. Jalankan dulu: python bench/run_benchmark.py")
    figs = generate_all()
    for p in figs:
        print("Grafik:", p)
    print("Tabel :", TABLE_PATH)


if __name__ == "__main__":
    main()
