"""Demo Streamlit. Jalankan dari root repo: streamlit run app/app.py"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import pydeck as pdk
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import FITUR_PROVINSI, MODELS, REPORTS  # noqa: E402
from src.evaluate import label_tipe  # noqa: E402
from src.train import muat  # noqa: E402

st.set_page_config(page_title="Kesenjangan akses SPKLU", layout="wide")


@st.cache_data
def data():
    return (pd.read_csv(REPORTS / "stasiun_berlabel.csv"), pd.read_csv(REPORTS / "prioritas_provinsi.csv"),
            json.loads((REPORTS / "rekomendasi_llm.json").read_text(encoding="utf-8")))


@st.cache_resource
def model():
    return joblib.load(MODELS / "kmeans_provinsi.joblib"), joblib.load(MODELS / "dbscan_adaptif.joblib")


stasiun, prov, llm = data()
km, db = model()
_, pv = muat()

st.title("Kesenjangan akses SPKLU di Indonesia")
st.caption("Potret 16 Juni 2026: 2.454 lokasi SPKLU, 34 provinsi. Sumber: Wiputra, Mendeley Data v2, CC BY-NC 3.0.")
tab1, tab2, tab3 = st.tabs(["Prioritas provinsi", "Peta klaster", "Simulasi penambahan"])

with tab1:
    pilih = st.selectbox("Provinsi", prov.province_name)
    r = prov.set_index("province_name").loc[pilih]
    a, b, c, d = st.columns(4)
    a.metric("Peringkat prioritas", f"{r.peringkat_prioritas} dari 34")
    b.metric("Stasiun per 100 ribu penduduk", f"{r.stations_per_100k:.2f}".replace(".", ","))
    c.metric("Stasiun terisolasi (>20 km)", f"{r.porsi_terisolasi:.0%}")
    d.metric("Tambahan menuju rerata nasional", int(r.kekurangan_ke_rerata))
    if pilih in llm["rekomendasi"]:
        st.info(llm["rekomendasi"][pilih])
        st.caption(f"Teks dibuat LLM ({llm['model']}) dari hasil klaster; angkanya diperiksa otomatis.")
    st.dataframe(prov, hide_index=True)

with tab2:
    mode = st.radio("Model", ["Adaptif per pulau", "Global (satu radius)"], horizontal=True)
    kol = "klaster_adaptif" if mode.startswith("Adaptif") else "klaster_global"
    d = stasiun[["location_name", "province_name", "latitude", "longitude", kol]].copy()
    d["warna"] = [[37, 125, 224] if k >= 0 else [244, 114, 48] for k in d[kol]]
    d["status"] = ["klaster " + str(k) if k >= 0 else "noise" for k in d[kol]]
    st.write(f"Biru: masuk klaster ({(d[kol] >= 0).sum()}). Oranye: noise ({(d[kol] < 0).sum()}).")
    st.pydeck_chart(pdk.Deck(
        initial_view_state=pdk.ViewState(latitude=-2.5, longitude=118, zoom=4),
        layers=[pdk.Layer("ScatterplotLayer", d, get_position="[longitude, latitude]", get_fill_color="warna",
                          radius_min_pixels=3, get_radius=800, pickable=True)],
        tooltip={"text": "{location_name}\n{province_name}\n{status}"}))

with tab3:
    st.write("Bagaimana tipe provinsi berubah bila SPKLU ditambah? Model tidak dilatih ulang.")
    nama = st.selectbox("Provinsi yang ditambah", pv.province_name, index=int(pv.province_name.eq("Papua").argmax()))
    tambah = st.slider("Tambahan stasiun", 0, 200, 25)
    x = pv[pv.province_name == nama].iloc[0]
    n = x.n_stations + tambah
    baru = pd.DataFrame([[n / x.population_sp2020 * 1e5, n / x.grdp_current_idr_billion * 1e3]], columns=FITUR_PROVINSI)
    lama = km.predict(pv[FITUR_PROVINSI])
    peta = dict(zip(lama, label_tipe(pv, lama)))
    a, b = st.columns(2)
    a.metric("Stasiun per 100 ribu", f"{baru.iloc[0, 0]:.2f}".replace(".", ","),
             f"{baru.iloc[0, 0] - x.stations_per_100k:+.2f}".replace(".", ","))
    b.metric("Tipe", f"{peta[lama[pv.province_name.eq(nama).argmax()]]} → {peta[km.predict(baru)[0]]}")
