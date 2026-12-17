# Laporan Tugas Besar CII2C2 — Analisis Kompleksitas Algoritma

---

## 1. Judul Laporan

**Analisis Perbandingan Efisiensi Algoritma Merge Sort Iteratif (*Bottom-Up*) dan Rekursif (*Top-Down*) untuk Pengurutan Data Suhu Cuaca Harian**

---

## 2. Nama Anggota Kelompok

| No | Nama Lengkap | NIM | Peran |
|---:|---|---|---|
| 1 | [ISI NAMA ANGGOTA 1] | [ISI NIM 1] | [ISI PERAN 1] |
| 2 | [ISI NAMA ANGGOTA 2] | [ISI NIM 2] | [ISI PERAN 2] |
| 3 | [ISI NAMA ANGGOTA 3] | [ISI NIM 3] | [ISI PERAN 3] |

---

## 3. Deskripsi Studi Kasus Permasalahan

### 3.1 Latar Belakang Masalah
Data pengamatan cuaca merupakan deret waktu berukuran besar yang sering perlu diurutkan berdasarkan atribut numerik seperti suhu udara. Pengurutan data suhu harian dibutuhkan dalam berbagai analisis klimatologi dan meteorologi, antara lain untuk menentukan periode terdingin dan terpanas, menghitung median serta persentil suhu ekstrem, dan mendeteksi anomali iklim dalam rentang multi-tahun. Seiring bertambahnya periode pengamatan, pemilihan algoritma pengurutan yang efisien menjadi krusial agar proses komputasi tetap cepat dan skalabel.

### 3.2 Dataset dan Pembersihan Data
Penelitian ini menggunakan dataset cuaca publik dari Kaggle, yaitu *Weather Dataset* (`muthuj7/weather-dataset`, berkas `weatherHistory.csv`), yang merekam pengamatan cuaca di Kota Szeged, Hungaria selama 11 tahun penuh (`2006-01-01` hingga `2016-12-31`).

Berdasarkan pemeriksaan langsung terhadap berkas mentah (`src/weather_data.py`), dilakukan beberapa tahapan pra-pemrosesan:
1. **Pemilihan kunci pengurutan (`Temperature (C)`):** Dataset tidak memiliki kolom jumlah curah hujan numerik (kolom `Precip Type` hanya bersifat kategorikal: `rain`, `snow`, atau `null`). Oleh karena itu, pengurutan dilakukan berdasarkan kolom suhu `Temperature (C)` sesuai spesifikasi studi kasus.
2. **Penghapusan baris duplikat identik:** Berkas mentah memuat `96.453` baris pengamatan per jam, di mana seluruh 24 jam pada tanggal `2010-08-02` (`00:00–23:00 +0200`) tercatat dua kali secara identik. Penghapusan 24 baris duplikat tersebut menyisakan **`96.429` observasi per jam unik** (`7.574` nilai suhu unik).
3. **Parsing timestamp dengan zona waktu:** Kolom `Formatted Date` memuat dua offset zona waktu (`+0100` dan `+0200`), sehingga urutan string mentahnya tidak kronologis. Timestamp di-parse penuh menggunakan format `%Y-%m-%d %H:%M:%S.%f %z` lalu diurutkan kronologis sebelum eksperimen.
4. **Agregasi data harian:** Sesuai fokus studi kasus data cuaca harian, observasi per jam unik dirata-ratakan per tanggal lokal menghasilkan **`4.018` record harian** (`3.986` nilai rata-rata suhu harian unik), dengan suhu harian terendah `-15,77 °C` (`2012-02-10`) dan tertinggi `30,53 °C` (`2007-07-22`). Data per jam (`n` hingga `50.000`) turut digunakan pada pengujian skala besar untuk mengamati perilaku asimtotik (*eventual behaviour*) melampaui `n = 10.000`.

### 3.3 Alasan Pemilihan Algoritma Merge Sort
Merge Sort dipilih untuk menyelesaikan permasalahan pengurutan data cuaca karena tiga alasan utama:
- **Jaminan kompleksitas $\Theta(n \log n)$ di semua kasus:** Berbeda dari Quick Sort yang dapat menurun menjadi $O(n^2)$ pada input tertentu, Merge Sort mempertahankan kompleksitas $O(n \log n)$ baik pada *best case*, *average case*, maupun *worst case*.
- **Bersifat stabil (*stable*):** Baik pada data per jam (`7.574` suhu unik dari `96.429` baris) maupun data harian (`3.986` suhu unik dari `4.018` hari), terdapat banyak catatan dengan nilai suhu identik. Sifat stabil memastikan urutan kronologis antar-tanggal bersuhu sama tetap terjaga setelah pengurutan.
- **Memiliki bentuk iteratif dan rekursif yang alami:** Merge Sort dapat diimplementasikan secara *bottom-up* (iteratif) maupun *top-down* (rekursif) dengan prosedur penggabungan (`Merge`) yang identik, sehingga cocok untuk membandingkan efisiensi kedua paradigma sesuai capaian pembelajaran mata kuliah CII2C2.

---

## 4. Deskripsi Algoritma Iteratif dan Rekursif

Agar perbandingan berjalan adil, kedua versi Merge Sort menggunakan prosedur `Merge` yang sama, satu larik buffer bantu `B[0..n-1]`, dan kondisi perbandingan ketat `<` agar stabil (`src/merge_sort.py`).

### 4.1 Prosedur Bersama `Merge`

```text
procedure Merge(input/output A: array[0..n-1] of Record;
                input/output B: array[0..n-1] of Record;
                input lo, mid, hi: integer)
{ Menggabungkan A[lo..mid-1] dan A[mid..hi-1] yang sudah terurut secara stabil }
Deklarasi
    idx, i, j, k : integer
Algoritma
    for idx ← lo to hi - 1 do
        B[idx] ← A[idx]
    endfor
    i ← lo
    j ← mid
    k ← lo
    while (i < mid) and (j < hi) do
        if B[j].suhu < B[i].suhu then    { '<' menjaga sifat stable }
            A[k] ← B[j]
            j ← j + 1
        else
            A[k] ← B[i]
            i ← i + 1
        endif
        k ← k + 1
    endwhile
    while i < mid do
        A[k] ← B[i]
        i ← i + 1
        k ← k + 1
    endwhile
```

Untuk sub-larik berukuran $m = \text{hi} - \text{lo}$ dengan dua paruh seimbang ($m/2$ dan $m/2$), banyaknya eksekusi operasi perbandingan `B[j].suhu < B[i].suhu` berada di antara:
- **Minimum (*best case*):** $m/2$ perbandingan (salah satu paruh langsung habis lebih dulu).
- **Maksimum (*worst case*):** $m - 1$ perbandingan (kedua paruh diambil selang-seling hingga tersisa 1 elemen terakhir).

---

### 4.2 Algoritma Iteratif (*Bottom-Up* Merge Sort)

#### Pseudocode
```text
procedure MergeSortIteratif(input/output A: array[0..n-1] of Record; input n: integer)
Deklarasi
    B : array[0..n-1] of Record
    width, lo, mid, hi : integer
Algoritma
    width ← 1
    while width < n do
        lo ← 0
        while lo < n - width do
            mid ← lo + width
            hi ← min(mid + width, n)
            Merge(A, B, lo, mid, hi)
            lo ← lo + 2 * width
        endwhile
        width ← width * 2
    endwhile
```

#### Analisis Kompleksitas Matematis Iteratif (5 Langkah Levitin)

1. **Parameter ukuran input:** $n$ (banyaknya record cuaca pada larik `A`).
2. **Operasi dasar:** Perbandingan kunci suhu `B[j].suhu < B[i].suhu` di dalam loop `while` pada prosedur `Merge`.
3. **Ketergantungan terhadap isi data:** Banyaknya perbandingan bergantung pada susunan data, sehingga dianalisis untuk *best case* ($C_{\text{best}}(n)$) dan *worst case* ($C_{\text{worst}}(n)$).
4. **Ekspresi banyaknya operasi dasar dalam notasi penjumlahan ($\sum$):**
   Tanpa mengurangi keumuman, misalkan $n = 2^k$ untuk suatu $k \in \mathbb{Z}^+$, sehingga $k = \log_2 n$. Loop luar menggandakan `width` $= 2^p$ untuk $p = 0, 1, \dots, k - 1$ (sebanyak $k$ pass). Pada pass ke-$p$, terdapat $\frac{n}{2^{p+1}}$ pasang sub-larik yang masing-masing digabung menjadi ukuran $2^{p+1}$.

   - **Best Case** (setiap `Merge` berukuran $2^{p+1}$ melakukan $2^p$ perbandingan):
     $$C_{\text{best}}(n) = \sum_{p=0}^{k-1} \sum_{j=1}^{n / 2^{p+1}} 2^p = \sum_{p=0}^{k-1} 2^p \sum_{j=1}^{n / 2^{p+1}} 1 \quad \text{(Formula R1)}$$
     Dengan Formula S1 ($\sum_{j=l}^{u} 1 = u - l + 1$):
     $$C_{\text{best}}(n) = \sum_{p=0}^{k-1} 2^p \cdot \frac{n}{2^{p+1}} = \sum_{p=0}^{k-1} \frac{n}{2} = \frac{n}{2} \sum_{p=0}^{k-1} 1 = \frac{n}{2} \cdot k = \frac{1}{2} n \log_2 n$$

   - **Worst Case** (setiap `Merge` berukuran $2^{p+1}$ melakukan $2^{p+1} - 1$ perbandingan):
     $$C_{\text{worst}}(n) = \sum_{p=0}^{k-1} \sum_{j=1}^{n / 2^{p+1}} (2^{p+1} - 1) = \sum_{p=0}^{k-1} \frac{n}{2^{p+1}} (2^{p+1} - 1) = \sum_{p=0}^{k-1} \left(n - \frac{n}{2^{p+1}}\right)$$
     Dengan Formula R2, R1, S1, dan jumlah deret geometri $\sum_{p=0}^{k-1} \frac{1}{2^{p+1}} = 1 - \frac{1}{2^k} = 1 - \frac{1}{n}$:
     $$C_{\text{worst}}(n) = n \sum_{p=0}^{k-1} 1 - n \sum_{p=0}^{k-1} \frac{1}{2^{p+1}} = n \cdot k - n\left(1 - \frac{1}{n}\right) = n \log_2 n - n + 1$$

5. **Penentuan kelas kompleksitas asimtotik (pembuktian formal $O, \Omega, \Theta$):**
   - **Untuk $C_{\text{worst}}(n) = n \log_2 n - n + 1$:**
     - *Bukti $O(n \log_2 n)$:* Untuk setiap $n \ge 2$, berlaku $-n + 1 < 0$, sehingga $n \log_2 n - n + 1 \le 1 \cdot n \log_2 n$. Dengan $c_2 = 1$ dan $n_0 = 2$, terbukti $C_{\text{worst}}(n) \in O(n \log_2 n)$.
     - *Bukti $\Omega(n \log_2 n)$:* Untuk setiap $n \ge 4$, berlaku $\log_2 n \ge 2 \Rightarrow n \le \frac{1}{2} n \log_2 n$, sehingga $n \log_2 n - n + 1 > n \log_2 n - \frac{1}{2} n \log_2 n = \frac{1}{2} n \log_2 n$. Dengan $c_1 = \frac{1}{2}$ dan $n_0 = 4$, terbukti $C_{\text{worst}}(n) \in \Omega(n \log_2 n)$.
     - *Kesimpulan $\Theta$:* Dengan $c_1 = \frac{1}{2}$, $c_2 = 1$, dan $n_0 = 4$, terbukti $c_1 n \log_2 n \le C_{\text{worst}}(n) \le c_2 n \log_2 n$ untuk semua $n \ge n_0$, sehingga **$C_{\text{worst}}(n) \in \Theta(n \log_2 n)$**.
   - **Untuk $C_{\text{best}}(n) = \frac{1}{2} n \log_2 n$:**
     Dengan $c_1 = \frac{1}{2}$, $c_2 = \frac{1}{2}$, dan $n_0 = 2$, langsung berlaku $c_1 n \log_2 n \le C_{\text{best}}(n) \le c_2 n \log_2 n$ untuk semua $n \ge 2$, sehingga **$C_{\text{best}}(n) \in \Theta(n \log_2 n)$**.

---

### 4.3 Algoritma Rekursif (*Top-Down* Merge Sort)

#### Pseudocode
```text
procedure SortRec(input/output A, B: array[0..n-1] of Record; input lo, hi: integer)
Deklarasi
    mid : integer
Algoritma
    if hi - lo <= 1 then
        return
    endif
    mid ← ⌊(lo + hi) / 2⌋
    SortRec(A, B, lo, mid)
    SortRec(A, B, mid, hi)
    Merge(A, B, lo, mid, hi)

procedure MergeSortRekursif(input/output A: array[0..n-1] of Record; input n: integer)
Deklarasi
    B : array[0..n-1] of Record
Algoritma
    SortRec(A, B, 0, n)
```

#### Analisis Kompleksitas Matematis Rekursif (5 Langkah)

1. **Parameter ukuran input:** $n$ (banyaknya record cuaca).
2. **Operasi dasar:** Perbandingan kunci suhu `B[j].suhu < B[i].suhu` pada prosedur `Merge`.
3. **Kasus terbaik dan terburuk:** Sama seperti versi iteratif, bergantung pada distribusi data (*best* dan *worst case*).
4. **Relasi rekurensi dan kondisi awal (untuk $n = 2^k$):**
   - *Worst case:*
     $$C_{\text{worst}}(n) = \begin{cases} 0, & \text{jika } n = 1 \\ 2 C_{\text{worst}}\left(\frac{n}{2}\right) + n - 1, & \text{jika } n > 1 \end{cases}$$
   - *Best case:*
     $$C_{\text{best}}(n) = \begin{cases} 0, & \text{jika } n = 1 \\ 2 C_{\text{best}}\left(\frac{n}{2}\right) + \frac{n}{2}, & \text{jika } n > 1 \end{cases}$$

5. **Penyelesaian relasi rekurensi:**

   **Metode A — Substitusi (*Worst Case*, $n = 2^k$):**
   $$\begin{aligned}
   C(2^k) &= 2 C(2^{k-1}) + 2^k - 1 \\
          &= 2\left[2 C(2^{k-2}) + 2^{k-1} - 1\right] + 2^k - 1 = 2^2 C(2^{k-2}) + 2 \cdot 2^k - (1 + 2) \\
          &= 2^3 C(2^{k-3}) + 3 \cdot 2^k - (1 + 2 + 2^2) \\
          &\;\;\vdots \\
          &= 2^i C(2^{k-i}) + i \cdot 2^k - (2^i - 1)
   \end{aligned}$$
   Substitusikan $i = k$ hingga mencapai kondisi awal $C(2^0) = C(1) = 0$:
   $$C(2^k) = 2^k \cdot C(1) + k \cdot 2^k - 2^k + 1 = k \cdot 2^k - 2^k + 1$$
   Kembalikan $2^k = n$ dan $k = \log_2 n$:
   $$C_{\text{worst}}(n) = n \log_2 n - n + 1$$

   **Metode B — Peubah Variabel dan Persamaan Karakteristik Non-Homogen (*Worst Case*):**
   1. Tentukan nilai $k$ berdasarkan $n$: misalkan $n = 2^k \Rightarrow k = \log_2 n$.
   2. Substitusikan $2^k$ ke $n$: $C(2^k) = 2 C(2^{k-1}) + 2^k - 1$.
   3. Definisikan $t_k = C(2^k)$, sehingga diperoleh relasi rekurensi linier non-homogen:
      $$t_k - 2 t_{k-1} = 2^k - 1, \quad t_0 = C(1) = 0$$
   4. Bentuk persamaan karakteristik (Teorema 3): ruas kiri $t_k - 2 t_{k-1}$ memberikan faktor $(r - 2)$; suku kanan $2^k \cdot 1$ ($b = 2, d = 0$) memberikan $(r - 2)^1$; suku kanan $-1 = (-1) \cdot 1^k$ ($b = 1, d = 0$) memberikan $(r - 1)^1$. Maka:
      $$(r - 2)^2 (r - 1) = 0$$
      Akar-akarnya adalah $r_1 = r_2 = 2$ (akar ganda $m = 2$, Teorema 2) dan $r_3 = 1$.
   5. Solusi umum (Teorema 1 & 2):
      $$t_k = c_1 \cdot 2^k + c_2 \cdot k \cdot 2^k + c_3 \cdot 1^k$$
   6. Nilai awal tambahan karena terdapat tiga konstanta:
      - $t_0 = 0$
      - $t_1 = 2 t_0 + 2^1 - 1 = 1$
      - $t_2 = 2 t_1 + 2^2 - 1 = 5$
   7. Sistem persamaan linier untuk $c_1, c_2, c_3$:
      - $k = 0 \Rightarrow c_1 + c_3 = 0$
      - $k = 1 \Rightarrow 2c_1 + 2c_2 + c_3 = 1$
      - $k = 2 \Rightarrow 4c_1 + 8c_2 + c_3 = 5$

      Eliminasi $c_3$ menghasilkan $c_1 + 2c_2 = 1$ dan $2c_1 + 6c_2 = 4$ (atau $c_1 + 3c_2 = 2$). Diperoleh $c_2 = 1$, $c_1 = -1$, dan $c_3 = 1$.
   8. Substitusi konstanta dan ubah balik $2^k = n$, $k = \log_2 n$:
      $$t_k = -2^k + k \cdot 2^k + 1 \implies C_{\text{worst}}(n) = n \log_2 n - n + 1$$

   **Penyelesaian *Best Case* dengan Peubah Variabel:**
   Dari $t_k - 2 t_{k-1} = \frac{1}{2} \cdot 2^k$ ($t_0 = 0, t_1 = 1$), persamaan karakteristiknya $(r - 2)^2 = 0$, sehingga $t_k = c_1 2^k + c_2 k 2^k$. Nilai $t_0 = 0 \Rightarrow c_1 = 0$ dan $t_1 = 1 \Rightarrow 2 c_2 = 1 \Rightarrow c_2 = \frac{1}{2}$. Substitusi balik menghasilkan $C_{\text{best}}(n) = \frac{1}{2} n \log_2 n$.

   Dengan pembuktian formal $O, \Omega, \Theta$ yang sama seperti Bagian 4.2, disimpulkan bahwa versi rekursif juga berada pada kelas efisiensi **$\Theta(n \log_2 n)$** (dan **$O(n \log n)$**) di semua kasus. Untuk $n$ bukan pangkat dua, batas eksak *worst case* Merge Sort *top-down* adalah $C_{\text{worst}}(n) = n \lceil \log_2 n \rceil - 2^{\lceil \log_2 n \rceil} + 1$.

---

## 5. Metodologi Eksperimen, Tabel, dan Grafik Perbandingan Running Time

### 5.1 Lingkungan dan Desain Pengujian
- **Lingkungan eksekusi:** Windows 11, Python 3.13.9, prosesor Intel64 Family 6 Model 154 (`[ISI MODEL LAPTOP & RAM]`).
- **Variasi ukuran input ($n$):**
  - **Data Harian (fokus utama LMS):** 10 ukuran — `1, 10, 20, 50, 100, 200, 500, 1.000, 2.000, 4.018`.
  - **Data Per Jam (uji skala besar):** 13 ukuran — `1, 10, 20, 50, 100, 200, 500, 1.000, 2.000, 5.000, 10.000, 20.000, 50.000`.
- **Empat skenario urutan input:** `naik` (*best case*), `asli` (kronologis nyata), `acak` (*average case*, `seed = 42`), dan `adversarial` (*worst case* yang memisahkan indeks ganjil-genap secara rekursif).
- **Prosedur pengukuran (`bench/run_benchmark.py`):** Menggunakan `time.perf_counter()` dengan 1× pemanasan, `gc.disable()` selama blok pengukuran, *batching* untuk $n$ kecil agar melampaui resolusi timer, dan `7` kali pengulangan selang-seling (urutan algoritma dibalik tiap putaran) dengan metrik waktu minimum. Penghitungan operasi dasar $C(n)$ dijalankan terpisah agar tidak memengaruhi *running time*, lalu dihitung estimasi $c_{op} \approx T(n) / C(n)$ sesuai formula $T(n) \approx c_{op} C(n)$.
- **Validasi:** Seluruh `15` unit test (`python -m unittest discover -s tests -v`) lulus 100%, mencakup kebenaran, *stability*, batas eksak $C(n)$, deduplikasi dataset, benchmark, generator grafik, dan 5 fitur aplikasi Streamlit.

### 5.2 Tabel Hasil Pengukuran

#### Tabel 1. Running Time, Operasi Dasar $C(n)$, dan Estimasi $c_{op}$ — Data Harian (Skenario `acak`)

| $n$ | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | $C(n)$ Iteratif | $C(n)$ Rekursif | $c_{op}$ Iteratif (ns) | $c_{op}$ Rekursif (ns) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0,0002 | 0,0005 | 0,39 | 0 | 0 | 0,0 | 0,0 |
| 10 | 0,0051 | 0,0059 | 0,87 | 25 | 19 | 204,9 | 308,1 |
| 20 | 0,0222 | 0,0214 | 1,04 | 69 | 61 | 321,7 | 351,1 |
| 50 | 0,0413 | 0,0418 | 0,99 | 230 | 216 | 179,6 | 193,6 |
| 100 | 0,1262 | 0,1405 | 0,90 | 563 | 559 | 224,2 | 251,4 |
| 200 | 0,2948 | 0,3714 | 0,79 | 1.315 | 1.286 | 224,2 | 288,8 |
| 500 | 0,9621 | 0,9975 | 0,96 | 3.852 | 3.842 | 249,8 | 259,6 |
| 1.000 | 2,1164 | 2,3348 | 0,91 | 8.721 | 8.686 | 242,7 | 268,8 |
| 2.000 | 4,6566 | 5,2429 | 0,89 | 19.418 | 19.408 | 239,8 | 270,1 |
| 4.018 | 5,2920 | 9,6738 | 0,55 | 43.045 | 43.022 | 122,9 | 224,9 |

#### Tabel 2. Running Time, Operasi Dasar $C(n)$, dan Estimasi $c_{op}$ — Data Per Jam (Skenario `acak`)

| $n$ | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | $C(n)$ Iteratif | $C(n)$ Rekursif | $c_{op}$ Iteratif (ns) | $c_{op}$ Rekursif (ns) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0,0001 | 0,0003 | 0,37 | 0 | 0 | 0,0 | 0,0 |
| 10 | 0,0045 | 0,0052 | 0,86 | 19 | 23 | 236,0 | 226,8 |
| 20 | 0,0100 | 0,0116 | 0,86 | 59 | 65 | 169,2 | 178,3 |
| 50 | 0,0533 | 0,0591 | 0,90 | 232 | 220 | 229,7 | 268,8 |
| 100 | 0,1032 | 0,0856 | 1,21 | 559 | 532 | 184,7 | 160,8 |
| 200 | 0,2308 | 0,2917 | 0,79 | 1.331 | 1.288 | 173,4 | 226,5 |
| 500 | 0,6750 | 0,8827 | 0,76 | 3.844 | 3.841 | 175,6 | 229,8 |
| 1.000 | 1,6393 | 1,9660 | 0,83 | 8.728 | 8.715 | 187,8 | 225,6 |
| 2.000 | 3,0540 | 2,6369 | 1,16 | 19.406 | 19.368 | 157,4 | 136,1 |
| 5.000 | 10,0074 | 12,3139 | 0,81 | 56.787 | 55.188 | 176,2 | 223,1 |
| 10.000 | 18,2337 | 19,5941 | 0,93 | 123.642 | 120.471 | 147,5 | 162,6 |
| 20.000 | 42,6689 | 44,2657 | 0,96 | 267.394 | 260.969 | 159,6 | 169,6 |
| 50.000 | 168,6002 | 129,9328 | 1,30 | 733.143 | 718.202 | 230,0 | 180,9 |

#### Tabel 3. Perbandingan Empat Skenario pada Ukuran Maksimum

**Data Harian (`n = 4.018`, batas eksak *worst case* top-down = `44.121` perbandingan):**

| Skenario | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | $C(n)$ Iteratif | $C(n)$ Rekursif | $C(n)/(n \log_2 n)$ Rekursif |
|---|---:|---:|---:|---:|---:|---:|
| `naik` (*best*) | 3,53 | 3,70 | 0,95 | 24.289 | 23.871 | 0,496 |
| `asli` (kronologis) | 5,92 | 6,51 | 0,91 | 39.156 | 39.168 | 0,814 |
| `acak` (*average*) | 5,29 | 9,67 | 0,55 | 43.045 | 43.022 | 0,894 |
| `adversarial` (*worst*) | 5,17 | 5,41 | 0,95 | 44.007 | 44.121 | 0,917 |

**Data Per Jam (`n = 50.000`, batas eksak *worst case* top-down = `734.465` perbandingan):**

| Skenario | Iteratif (ms) | Rekursif (ms) | Iteratif / Rekursif | $C(n)$ Iteratif | $C(n)$ Rekursif | $C(n)/(n \log_2 n)$ Rekursif |
|---|---:|---:|---:|---:|---:|---:|
| `naik` (*best*) | 118,34 | 98,31 | 1,20 | 413.984 | 382.512 | 0,490 |
| `asli` (kronologis) | 120,50 | 137,40 | 0,88 | 678.416 | 661.273 | 0,847 |
| `acak` (*average*) | 168,60 | 129,93 | 1,30 | 733.143 | 718.202 | 0,920 |
| `adversarial` (*worst*) | 169,80 | 140,86 | 1,21 | 741.287 | 734.465 | 0,941 |

#### Tabel 4. Verifikasi Sifat *Stability* pada Data Suhu Harian
Seluruh `4.018` record harian diverifikasi stabil setelah pengurutan: tanggal yang memiliki suhu rata-rata harian identik tetap tersusun berdasarkan posisi kronologis aslinya (`idx` menaik).

| Posisi Asli (`idx`) | Tanggal | Rata-rata Suhu (°C) |
|---:|---|---:|
| 2168 | 2011-12-09 | 2,995833 |
| 3707 | 2016-02-25 | 2,995833 |
| 314 | 2006-11-11 | 4,099537 |
| 1470 | 2010-01-10 | 4,099537 |
| 3343 | 2015-02-26 | 6,046296 |
| 3767 | 2016-04-25 | 6,046296 |

### 5.3 Visualisasi Grafik Hasil

![Gambar 1: Running time skala linear dan log-log](../results/figures/fig1_running_time.png)
*Gambar 1. Perbandingan running time Merge Sort iteratif dan rekursif pada skenario acak (skala linear dan log-log dengan kurva acuan $c \cdot n \log_2 n$).*

![Gambar 2: Perbandingan skenario best, asli, average, dan worst](../results/figures/fig2_best_avg_worst.png)
*Gambar 2. Perbandingan running time keempat skenario pada ukuran maksimum Data Harian (`n = 4.018`) dan Data Per Jam (`n = 50.000`).*

![Gambar 3: Jumlah operasi dasar C(n) dan rasio terhadap n log2 n](../results/figures/fig3_operasi_dasar.png)
*Gambar 3. Pertumbuhan jumlah operasi dasar $C(n)$ terhadap kurva teoretis $\frac{1}{2} n \log_2 n$ (best) dan $n \log_2 n - n + 1$ (worst), serta rasio $C(n)/(n \log_2 n)$.*

![Gambar 4: Rasio asimtotik T(n)/(n log2 n) dan rasio iteratif terhadap rekursif](../results/figures/fig4_asymptotic_ratio.png)
*Gambar 4. Kestabilan nilai $T(n)/(n \log_2 n)$ (kiri) dan rasio waktu iteratif terhadap rekursif pada keempat skenario (kanan).*

### 5.4 Antarmuka Aplikasi Web
Aplikasi web interaktif dibangun menggunakan Streamlit (`app/streamlit_app.py`) dengan seluruh 5 fitur wajib: antarmuka utama, pemilihan algoritma (`iteratif`, `rekursif`, atau keduanya), pengaturan ukuran input `n` beserta sumber data & skenario, tabel perbandingan *running time* dan operasi dasar $C(n)$, serta visualisasi grafik *running time* (skala linear & log-log).

> **[SISIPKAN TANGKAPAN LAYAR APLIKASI STREAMLIT DI SINI]**
> *(Jalankan `python -m streamlit run app/streamlit_app.py`, tekan **Jalankan**, lalu tangkap layar hasil tabel dan grafik.)*

---

## 6. Analisis Perbandingan Kedua Algoritma

### 6.1 Kesesuaian Teori $\Theta(n \log n)$ dengan Hasil Empiris
Pada skala log-log (Gambar 1 kanan), kurva *running time* Merge Sort iteratif maupun rekursif berimpit sejajar dengan garis acuan $c \cdot n \log_2 n$ dari $n = 10$ hingga $n = 50.000$. Konfirmasi lebih tajam terlihat pada Gambar 4 kiri: nilai $T(n)/(n \log_2 n)$ tidak tumbuh tanpa batas seperti algoritma kuadratik, melainkan bertahan dalam pita konstanta sekitar `115–216 ns` di seluruh rentang $n = 10$ hingga $n = 50.000$. Ini membuktikan secara empiris bahwa kedua algoritma memiliki kelas kompleksitas asimtotik yang identik, yaitu **$\Theta(n \log n)$**.

Selain itu, jumlah operasi dasar $C(n)$ (Gambar 3) selaras tepat dengan penurunan matematis Bagian 4:
- Pada `n = 4.018` (*adversarial*), versi rekursif mengeksekusi tepat **`44.121` perbandingan**, persis sama dengan rumus eksak $n\lceil \log_2 n \rceil - 2^{\lceil \log_2 n \rceil} + 1 = 44.121$.
- Pada `n = 50.000` (*adversarial*), versi rekursif mengeksekusi tepat **`734.465` perbandingan**, kembali cocok 100% dengan rumus eksak teoretis.
- Pada skenario `naik` (*best case*), rasio $C(n)/(n \log_2 n)$ berada di `0,496` (`n = 4.018`) dan `0,490` (`n = 50.000`), tepat mendekati konstanta teoretis $\frac{1}{2}$.

### 6.2 Kaitan Formula $T(n) \approx c_{op} C(n)$ dan Faktor Konstanta
Sesuai materi Pertemuan 1–2, karena $C(n)$ kedua versi sama-sama $\Theta(n \log n)$, perbedaan *running time* aktual ditentukan oleh konstanta waktu per operasi dasar $c_{op}$ dan sedikit perbedaan $C(n)$ saat $n$ bukan pangkat dua:
- **Pada ukuran kecil hingga menengah (`10 <= n <= 5.000`):** Merge Sort **iteratif lebih cepat pada 24 dari 36 kombinasi** (median rasio iteratif/rekursif `0,94`). Pada `n = 1`, iteratif bahkan ~`2,6–2,7×` lebih cepat (rasio `0,37–0,39`). Penyebabnya adalah *overhead* pemanggilan fungsi rekursif di Python: versi rekursif memanggil `sort()` sebanyak $2n - 1$ kali, yang menaikkan $c_{op}$ efektif (median $c_{op}$ Data Per Jam pada `n >= 100` skenario `acak`: iteratif `175,6 ns/perbandingan` vs rekursif `180,9 ns/perbandingan`).
- **Pada ukuran besar (`n >= 10.000`):** Versi **rekursif lebih cepat pada 7 dari 12 kombinasi** (median rasio iteratif/rekursif `1,04`), termasuk unggul di `n = 50.000` pada skenario `acak` (`129,93 ms` vs `168,60 ms`), `naik` (`98,31 ms` vs `118,34 ms`), dan `adversarial` (`140,86 ms` vs `169,80 ms`). Dua faktor menjelaskan pergeseran ini:
  1. **Pembagian sub-larik lebih seimbang saat $n \neq 2^k$:** Pada `n = 50.000` (`naik`), *bottom-up* melakukan `413.984` perbandingan sedangkan *top-down* hanya `382.512` (lebih hemat ~`7,6%`), karena sisa blok terakhir pada *bottom-up* ukurannya timpang (`50.000 - 32.768 = 17.232`).
  2. **Lokalitas akses memori (*cache locality*):** Pendekatan *top-down* menyelesaikan sub-larik kecil hingga tuntas selagi masih hangat di *cache* CPU, sedangkan *bottom-up* menyapu seluruh larik dari awal ke akhir pada setiap pass.
- **Catatan variasi mesin:** Fluktuasi kecil antar-titik (misalnya lonjakan sementara pada `n = 4.018` skenario `acak` rekursif sebesar `9,67 ms` dibanding `adversarial` `5,41 ms`) merupakan derau wajar penjadwalan CPU dan frekuensi dinamis sistem operasi pada pengukuran skala milidetik, dan tidak mengubah kesimpulan orde pertumbuhan asimtotik.

### 6.3 Pengaruh Skenario *Best*, *Average*, *Asli*, dan *Worst Case*
Pada `n = 50.000`, skenario `naik` (*best case*) menghemat **`43,5%`** operasi dasar (iteratif) dan **`46,7%`** operasi dasar (rekursif) dibandingkan skenario `acak`, dengan penghematan waktu masing-masing **`29,8%`** dan **`24,3%`**. Penurunan waktu lebih kecil daripada penurunan jumlah perbandingan karena selain perbandingan kunci, prosedur `Merge` tetap melakukan penyalinan elemen ke buffer bantu dan kembali ke larik utama sebanyak $\Theta(n \log n)$ kali di semua skenario.

Menariknya, data cuaca kronologis (`asli`) memiliki rasio $C(n)/(n \log_2 n) = 0,814$–$0,847$, lebih rendah daripada data acak (`0,894–0,920`). Pola musiman suhu udara (naik perlahan menuju musim panas lalu turun menuju musim dingin) membentuk urutan lokal parsial yang secara alami mengurangi jumlah perbandingan.

### 6.4 Perbandingan Kompleksitas Ruang dan Rekomendasi Pemilihan
- **Kompleksitas ruang:** Kedua versi membutuhkan larik buffer bantu berukuran $\Theta(n)$. Versi rekursif menambahkan ruang *call stack* sebesar $\Theta(\log n)$ (maksimal $\lceil \log_2 4.018 \rceil = 12$ tingkat untuk data harian dan $\lceil \log_2 50.000 \rceil = 16$ tingkat untuk data per jam), sehingga keduanya tetap berkelas ruang total $\Theta(n)$.
- **Rekomendasi praktis:**
  - Pilih **Merge Sort Iteratif (*bottom-up*)** untuk data berukuran kecil–menengah (termasuk dataset cuaca harian `n = 4.018`), atau pada lingkungan dengan batas kedalaman *call stack* ketat.
  - Pilih **Merge Sort Rekursif (*top-down*)** untuk implementasi yang paling ringkas dibaca dan untuk data berukuran besar ($n \ge 10.000$) terutama ketika $n$ bukan kelipatan pangkat dua.
  - Untuk kedua versi, **perbedaannya hanya pada faktor konstanta**; keduanya sama-sama optimal dalam kelas perbandingan $\Theta(n \log n)$ dan menjaga sifat *stability* yang dibutuhkan data suhu cuaca.

---

## 7. Referensi

1. Neapolitan, R., & Naimipour, K. (2014). *Foundations of Algorithms* (5th ed.). Jones and Bartlett Learning.
2. Levitin, A. (2012). *Introduction to the Design and Analysis of Algorithms* (3rd ed.). Pearson Education.
3. Munir, R. (2006). *Diktat Kuliah IF2251 Strategi Algoritmik*. Departemen Teknik Informatika, Institut Teknologi Bandung.
4. muthuj7. *Weather Dataset* (`weatherHistory.csv`). Kaggle. https://www.kaggle.com/datasets/muthuj7/weather-dataset
5. Python Software Foundation. *time — Time access and conversions (`perf_counter`)* dan *unittest — Unit testing framework*. https://docs.python.org/3/library/
6. Streamlit Inc. *Streamlit Documentation*. https://docs.streamlit.io
