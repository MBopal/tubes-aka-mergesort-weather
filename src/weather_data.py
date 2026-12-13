"""Pemuat data cuaca Kaggle (weatherHistory.csv), generator 4 skenario, dan parser input.

Format record = ``(suhu_c, idx_kronologis, label_tanggal)``:
- ``suhu_c``         : float, kunci pengurutan (Temperature (C))
- ``idx_kronologis`` : int 0..n-1, urutan kronologis untuk memverifikasi stability
- ``label_tanggal``  : str, timestamp per jam atau tanggal harian (YYYY-MM-DD)
"""

import csv
import random
from datetime import datetime
from operator import itemgetter
from pathlib import Path

Record = tuple[float, int, str]

DATA_PATH: Path = Path(__file__).resolve().parents[1] / "data" / "raw" / "weatherHistory.csv"
SCENARIOS: tuple[str, ...] = ("asli", "acak", "naik", "adversarial")
_KEY = itemgetter(0)


def _read_unique_rows(path: Path = DATA_PATH):
    """Baca pasangan (Formatted Date, Temperature) sambil menghapus baris duplikat identik.

    Dataset mentah memiliki 96.453 baris termasuk 24 baris duplikat identik pada
    tanggal 2010-08-02 (00:00-23:00 +0200). Setelah deduplikasi tersisa 96.429 baris.
    """
    seen: set[tuple[str, float]] = set()
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            pair = (row["Formatted Date"], float(row["Temperature (C)"]))
            if pair in seen:
                continue
            seen.add(pair)
            yield pair


def load_hourly(path: Path = DATA_PATH) -> list[Record]:
    """Muat observasi suhu per jam unik (96.429 record) dalam urutan kronologis."""
    rows = [
        (datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S.%f %z"), date_str, temp)
        for date_str, temp in _read_unique_rows(path)
    ]
    # Offset +0100/+0200 wajib di-parse karena urutan string mentah tidak kronologis.
    rows.sort(key=itemgetter(0))
    return [(temp, idx, label) for idx, (_, label, temp) in enumerate(rows)]


def load_daily(path: Path = DATA_PATH) -> list[Record]:
    """Muat rata-rata suhu harian per tanggal lokal (4.018 hari) dalam urutan kronologis."""
    days: dict[str, list[float]] = {}
    for date_str, temp in _read_unique_rows(path):
        days.setdefault(date_str[:10], []).append(temp)
    return [
        (sum(temps) / len(temps), idx, day)
        for idx, (day, temps) in enumerate(sorted(days.items()))
    ]


def worst_case(sorted_records: list[Record]) -> list[Record]:
    """Susun ulang list terurut menjadi input worst case untuk Merge Sort top-down.

    Elemen berindeks ganjil diletakkan di paruh kiri (panjang floor(n/2), sama dengan
    mid = (lo + hi) // 2) dan indeks genap di paruh kanan secara rekursif agar tiap
    proses merge membandingkan elemen secara selang-seling hingga akhir.
    """
    if len(sorted_records) <= 1:
        return list(sorted_records)
    return worst_case(sorted_records[1::2]) + worst_case(sorted_records[0::2])


def make_scenario(
    records: list[Record],
    n: int,
    scenario: str,
    seed: int = 42,
) -> list[Record]:
    """Ambil ``n`` record pertama lalu susun ulang sesuai skenario (mengembalikan list baru)."""
    if scenario not in SCENARIOS:
        raise ValueError(
            f"skenario tidak dikenal: {scenario!r}, pilih salah satu dari {SCENARIOS}"
        )
    if not 0 <= n <= len(records):
        raise ValueError(f"n harus berada pada rentang 0..{len(records)}, didapat {n}")

    sample = list(records[:n])
    if scenario == "acak":
        random.Random(seed).shuffle(sample)
    elif scenario == "naik":
        sample.sort(key=_KEY)
    elif scenario == "adversarial":
        sample = worst_case(sorted(sample, key=_KEY))
    return sample


def parse_sizes(text: str, n_max: int) -> list[int]:
    """Ubah input pengguna (mis. '10, 100, 1000') menjadi list ukuran unik terurut 1..n_max."""
    sizes: set[int] = set()
    for part in text.replace(";", ",").split(","):
        token = part.strip()
        if not token:
            continue
        if not token.isdigit():
            raise ValueError(
                f"'{token}' bukan bilangan bulat positif (tulis tanpa pemisah ribuan)"
            )
        n = int(token)
        if not 1 <= n <= n_max:
            raise ValueError(f"{n} di luar rentang 1..{n_max}")
        sizes.add(n)
    if not sizes:
        raise ValueError("isi minimal satu ukuran input")
    return sorted(sizes)
