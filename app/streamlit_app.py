"""Aplikasi web perbandingan Merge Sort Iteratif (Bottom-Up) vs Rekursif (Top-Down).

Jalankan: python -m streamlit run app/streamlit_app.py
"""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bench.run_benchmark import REPS, measure_times  # noqa: E402
from src.merge_sort import ALGORITHMS, count_comparisons  # noqa: E402
from src.weather_data import (  # noqa: E402
    SCENARIOS,
    load_daily,
    load_hourly,
    make_scenario,
    parse_sizes,
)

SOURCES = {
    "Harian (rata-rata, 4.018 hari)": load_daily,
    "Per jam (96.429 observasi unik)": load_hourly,
}
DEFAULT_SIZES = {
    "Harian (rata-rata, 4.018 hari)": "1, 10, 20, 50, 100, 200, 500, 1000, 2000, 4018",
    "Per jam (96.429 observasi unik)": "1, 10, 20, 100, 500, 1000, 5000, 10000",
}
STYLE = {
    "iteratif": {"color": "tab:orange", "marker": "s", "label": "Iteratif (Bottom-Up)"},
    "rekursif": {"color": "tab:blue", "marker": "o", "label": "Rekursif (Top-Down)"},
}


@st.cache_resource
def get_records(source: str):
    return SOURCES[source]()


st.set_page_config(page_title="Merge Sort: Iteratif vs Rekursif", layout="wide")
st.title("Perbandingan Merge Sort Iteratif vs Rekursif")
st.caption(
    "Studi kasus pengurutan data suhu cuaca Szeged 2006–2016 (Kaggle `muthuj7/weather-dataset`). "
    "Kedua versi memakai fungsi `merge` yang sama dan bersifat stabil."
)

with st.sidebar:
    st.header("Pengaturan")
    source = st.radio("Sumber data", list(SOURCES))
    records = get_records(source)
    algos = st.multiselect("Algoritma", list(ALGORITHMS), default=list(ALGORITHMS))
    scenario = st.selectbox(
        "Urutan input",
        SCENARIOS,
        help="asli = kronologis, acak = average case, naik = best case, adversarial = worst case",
    )
    sizes_text = st.text_input(
        f"Ukuran input n (pisahkan dengan koma, 1–{len(records)})",
        DEFAULT_SIZES[source],
        key=f"sizes-{source}",
    )
    run = st.button("Jalankan", type="primary", width="stretch")

if run:
    if not algos:
        st.error("Pilih minimal satu algoritma.")
        st.stop()
    try:
        sizes = parse_sizes(sizes_text, len(records))
    except ValueError as err:
        st.error(f"Ukuran input tidak valid: {err}")
        st.stop()

    chosen = {a: ALGORITHMS[a] for a in algos}
    rows = []
    bar = st.progress(0.0, text="Mengukur...")
    for idx, n in enumerate(sizes):
        data = make_scenario(records, n, scenario)
        timings = measure_times(chosen, data)
        row = {"n": n}
        for a in algos:
            row[f"{a} (ms)"] = timings[a][0] * 1e3
        if len(algos) == 2:
            row["iteratif / rekursif"] = row["iteratif (ms)"] / row["rekursif (ms)"]
        for a in algos:
            row[f"C(n) {a}"] = count_comparisons(chosen[a], data)
        rows.append(row)
        bar.progress((idx + 1) / len(sizes), text=f"n = {n} selesai")
    bar.empty()

    df = pd.DataFrame(rows).set_index("n")
    n_max = sizes[-1]
    result = chosen[algos[0]](make_scenario(records, n_max, scenario))
    k = min(5, n_max)
    st.session_state["hasil"] = {
        "df": df,
        "algos": list(algos),
        "source": source,
        "scenario": scenario,
        "n_max": n_max,
        "k": k,
        "head": result[:k],
        "tail": result[-k:][::-1],
    }

hasil = st.session_state.get("hasil")
if hasil is None:
    st.info(
        "Atur sumber data, algoritma, urutan input, dan ukuran n di sidebar, lalu tekan **Jalankan**."
    )
    st.stop()

df = hasil["df"]
st.subheader("Tabel Perbandingan Running Time & Operasi Dasar C(n)")
caption = (
    f"Waktu minimum dari {REPS} pengulangan · sumber: {hasil['source']} · "
    f"urutan input: {hasil['scenario']}."
)
if len(hasil["algos"]) == 2:
    caption += " Rasio > 1 berarti rekursif lebih cepat."
st.caption(caption)

col_cfg = {
    c: (
        st.column_config.NumberColumn(format="%d")
        if c.startswith("C(n)")
        else st.column_config.NumberColumn(format="%.4f")
    )
    for c in df.columns
}
st.dataframe(df, column_config=col_cfg, width="stretch")

st.subheader("Grafik Running Time")
use_log = st.checkbox(
    "Skala log-log",
    help="Berguna bila ukuran n berbeda jauh (misal 1 sampai 10.000)",
)
fig, ax = plt.subplots(figsize=(9, 4))
for a in hasil["algos"]:
    ax.plot(df.index, df[f"{a} (ms)"], **STYLE[a])
if use_log:
    ax.set_xscale("log")
    ax.set_yscale("log")
ax.set(xlabel="Ukuran input (n)", ylabel="Waktu minimum (ms)")
ax.grid(True, which="both", alpha=0.3)
ax.legend()
st.pyplot(fig)
plt.close(fig)

k = hasil["k"]
st.subheader(f"Contoh Hasil Pengurutan (n = {hasil['n_max']}, {hasil['algos'][0]})")
columns = ["Suhu (°C)", "Posisi kronologis", "Tanggal / Waktu"]
left, right = st.columns(2)
left.markdown(f"**{k} suhu terendah**")
left.dataframe(pd.DataFrame(hasil["head"], columns=columns), hide_index=True)
right.markdown(f"**{k} suhu tertinggi**")
right.dataframe(pd.DataFrame(hasil["tail"], columns=columns), hide_index=True)
