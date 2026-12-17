# Ringkasan Hasil Benchmark

## Tabel 1: Running Time & Operasi Dasar — Data Harian (skenario `acak`, waktu minimum)

| n | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | C(n) Iteratif | C(n) Rekursif | c_op Iteratif (ns) | c_op Rekursif (ns) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.0002 | 0.0005 | 0.39 | 0 | 0 | 0.0 | 0.0 |
| 10 | 0.0051 | 0.0059 | 0.87 | 25 | 19 | 204.9 | 308.1 |
| 20 | 0.0222 | 0.0214 | 1.04 | 69 | 61 | 321.7 | 351.1 |
| 50 | 0.0413 | 0.0418 | 0.99 | 230 | 216 | 179.6 | 193.6 |
| 100 | 0.1262 | 0.1405 | 0.90 | 563 | 559 | 224.2 | 251.4 |
| 200 | 0.2948 | 0.3714 | 0.79 | 1.315 | 1.286 | 224.2 | 288.8 |
| 500 | 0.9621 | 0.9975 | 0.96 | 3.852 | 3.842 | 249.8 | 259.6 |
| 1.000 | 2.1164 | 2.3348 | 0.91 | 8.721 | 8.686 | 242.7 | 268.8 |
| 2.000 | 4.6566 | 5.2429 | 0.89 | 19.418 | 19.408 | 239.8 | 270.1 |
| 4.018 | 5.2920 | 9.6738 | 0.55 | 43.045 | 43.022 | 122.9 | 224.9 |

## Tabel 2: Running Time & Operasi Dasar — Data Per Jam (skenario `acak`, waktu minimum)

| n | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | C(n) Iteratif | C(n) Rekursif | c_op Iteratif (ns) | c_op Rekursif (ns) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.0001 | 0.0003 | 0.37 | 0 | 0 | 0.0 | 0.0 |
| 10 | 0.0045 | 0.0052 | 0.86 | 19 | 23 | 236.0 | 226.8 |
| 20 | 0.0100 | 0.0116 | 0.86 | 59 | 65 | 169.2 | 178.3 |
| 50 | 0.0533 | 0.0591 | 0.90 | 232 | 220 | 229.7 | 268.8 |
| 100 | 0.1032 | 0.0856 | 1.21 | 559 | 532 | 184.7 | 160.8 |
| 200 | 0.2308 | 0.2917 | 0.79 | 1.331 | 1.288 | 173.4 | 226.5 |
| 500 | 0.6750 | 0.8827 | 0.76 | 3.844 | 3.841 | 175.6 | 229.8 |
| 1.000 | 1.6393 | 1.9660 | 0.83 | 8.728 | 8.715 | 187.8 | 225.6 |
| 2.000 | 3.0540 | 2.6369 | 1.16 | 19.406 | 19.368 | 157.4 | 136.1 |
| 5.000 | 10.0074 | 12.3139 | 0.81 | 56.787 | 55.188 | 176.2 | 223.1 |
| 10.000 | 18.2337 | 19.5941 | 0.93 | 123.642 | 120.471 | 147.5 | 162.6 |
| 20.000 | 42.6689 | 44.2657 | 0.96 | 267.394 | 260.969 | 159.6 | 169.6 |
| 50.000 | 168.6002 | 129.9328 | 1.30 | 733.143 | 718.202 | 230.0 | 180.9 |

## Tabel 3: Perbandingan Skenario (Best, Asli, Average, Worst)

### Data Harian (n = 4.018)

Batas teoretis eksak worst case top-down: $n\lceil\log_2 n\rceil - 2^{\lceil\log_2 n\rceil} + 1 = 44.121$ perbandingan.

| Skenario | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | C(n) Iteratif | C(n) Rekursif | C(n)/(n log₂ n) Rekursif |
|---|---:|---:|---:|---:|---:|---:|
| naik | 3.53 | 3.70 | 0.95 | 24.289 | 23.871 | 0.496 |
| asli | 5.92 | 6.51 | 0.91 | 39.156 | 39.168 | 0.814 |
| acak | 5.29 | 9.67 | 0.55 | 43.045 | 43.022 | 0.894 |
| adversarial | 5.17 | 5.41 | 0.95 | 44.007 | 44.121 | 0.917 |

### Data Per Jam (n = 50.000)

Batas teoretis eksak worst case top-down: $n\lceil\log_2 n\rceil - 2^{\lceil\log_2 n\rceil} + 1 = 734.465$ perbandingan.

| Skenario | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | C(n) Iteratif | C(n) Rekursif | C(n)/(n log₂ n) Rekursif |
|---|---:|---:|---:|---:|---:|---:|
| naik | 118.34 | 98.31 | 1.20 | 413.984 | 382.512 | 0.490 |
| asli | 120.50 | 137.40 | 0.88 | 678.416 | 661.273 | 0.847 |
| acak | 168.60 | 129.93 | 1.30 | 733.143 | 718.202 | 0.920 |
| adversarial | 169.80 | 140.86 | 1.21 | 741.287 | 734.465 | 0.941 |

## Ringkasan Statistik Otomatis

- **Data Per Jam (`10 <= n <= 5.000`):** iteratif lebih cepat pada **24/36** kombinasi (median rasio iteratif/rekursif = `0.94`).
- **Data Per Jam (`n >= 10.000`):** rekursif lebih cepat pada **7/12** kombinasi (median rasio iteratif/rekursif = `1.04`).
- **Data Harian (`n = 4.018`, iteratif):** skenario `naik` menghemat **43.6%** operasi dasar dan **33.3%** waktu dibanding `acak`.
- **Data Harian (`n = 4.018`, rekursif):** skenario `naik` menghemat **44.5%** operasi dasar dan **61.7%** waktu dibanding `acak`.
- **Data Per Jam (`n = 50.000`, iteratif):** skenario `naik` menghemat **43.5%** operasi dasar dan **29.8%** waktu dibanding `acak`.
- **Data Per Jam (`n = 50.000`, rekursif):** skenario `naik` menghemat **46.7%** operasi dasar dan **24.3%** waktu dibanding `acak`.
- **Estimasi median c_op Data Per Jam (`n >= 100`, skenario `acak`, iteratif):** `175.6 ns/perbandingan`.
- **Estimasi median c_op Data Per Jam (`n >= 100`, skenario `acak`, rekursif):** `180.9 ns/perbandingan`.

## Contoh Stability pada Data Suhu Harian

Seluruh `4.018` record harian telah diverifikasi stabil: hari dengan suhu rata-rata identik tetap berurutan kronologis (`idx` naik).

| Posisi Asli (idx) | Tanggal | Rata-rata Suhu (°C) |
|---:|---|---:|
| 2168 | 2011-12-09 | 2.995833 |
| 3707 | 2016-02-25 | 2.995833 |
| 314 | 2006-11-11 | 4.099537 |
| 1470 | 2010-01-10 | 4.099537 |
| 3343 | 2015-02-26 | 6.046296 |
| 3767 | 2016-04-25 | 6.046296 |
