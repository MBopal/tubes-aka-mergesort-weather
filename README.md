# Perbandingan Merge Sort Iteratif vs Rekursif pada Data Suhu Cuaca

Tugas Besar mata kuliah **CII2C2 Analisis Kompleksitas Algoritma** (Semester Ganjil 2026/2027).

Proyek ini membandingkan efisiensi **Merge Sort Iteratif (*Bottom-Up*)** dan **Merge Sort Rekursif (*Top-Down*)** untuk mengurutkan data suhu cuaca harian (dan per jam untuk uji skala besar) dari Kaggle `muthuj7/weather-dataset`. Kedua versi memakai fungsi `merge` yang sama, bersifat stabil, dan dianalisis menggunakan metode perkuliahan CII2C2 (notasi $\sum$ Levitin, substitusi, peubah variabel + persamaan karakteristik, serta $T(n) \approx c_{op} C(n)$).

## Struktur Folder

```text
app/
  streamlit_app.py       Aplikasi web Streamlit (5 fitur wajib PDF)
bench/
  run_benchmark.py       Benchmark T(n), C(n), dan c_op -> results/benchmark_*.csv
  generate_outputs.py    Generator 4 grafik inti & tabel ringkasan -> results/
data/
  raw/weatherHistory.csv Dataset cuaca Kaggle (Szeged, 2006–2016)
report/
  LAPORAN.md             Laporan akhir utuh 7 bagian sesuai PDF & materi CII2C2
results/
  benchmark_daily.csv    Hasil benchmark data harian (n = 1..4.018)
  benchmark_hourly.csv   Hasil benchmark data per jam (n = 1..50.000)
  summary_tables.md      Tabel dan ringkasan statistik otomatis dari CSV
  figures/               4 grafik inti (fig1..fig4.png)
src/
  merge_sort.py          merge bersama, Merge Sort iteratif, rekursif, counter C(n)
  weather_data.py        Pemuat data cuaca, deduplikasi, 4 skenario, parser input
tests/
  test_merge_sort.py     Tes kebenaran, stability, edge case, batas eksak C(n)
  test_weather_data.py   Tes deduplikasi 2010-08-02, urutan kronologis, parser input
  test_benchmark.py      Tes modul benchmark & keamanan n = 1
  test_outputs.py        Tes format angka Indonesia & generator grafik/tabel
  test_app.py            AppTest otomatis untuk 5 fitur aplikasi Streamlit
requirements.txt         Daftar dependensi Python
```

## Instalasi

Diuji pada **Python 3.13.9** (Windows 11).

```powershell
python -m pip install -r requirements.txt
```

## Cara Menjalankan

Jalankan seluruh perintah dari folder utama proyek:

1. **Menjalankan seluruh unit test (15 pengujian):**
   ```powershell
   python -m unittest discover -s tests -v
   ```
2. **Menjalankan benchmark lengkap (~30 detik):**
   ```powershell
   python bench/run_benchmark.py
   ```
3. **Menghasilkan 4 grafik inti dan tabel ringkasan:**
   ```powershell
   python bench/generate_outputs.py
   ```
4. **Menjalankan aplikasi web Streamlit:**
   ```powershell
   python -m streamlit run app/streamlit_app.py
   ```

## Ringkasan Dataset & Metodologi

- **Dataset:** [Weather Dataset (muthuj7)](https://www.kaggle.com/datasets/muthuj7/weather-dataset) (`weatherHistory.csv`). Dari `96.453` baris mentah, `24` baris duplikat identik pada `2010-08-02` dihapus sehingga tersisa `96.429` observasi per jam unik dan `4.018` record rata-rata suhu harian.
- **Skenario uji:** `naik` (*best case*), `asli` (kronologis), `acak` (*average case*, `seed=42`), dan `adversarial` (*worst case*).
- **Pengukuran waktu:** `time.perf_counter()`, 1× pemanasan, `gc.disable()`, 7 pengulangan selang-seling, dan *batching* untuk $n$ kecil. Ringkasan angka lengkap ada di [results/summary_tables.md](results/summary_tables.md) dan laporan akhir di [report/LAPORAN.md](report/LAPORAN.md).
