"""Evaluasi: tipologi, fairness, explainability, sensitivitas, prioritas, dan grafik.

Jalankan setelah train: python -m src.evaluate
"""
import json

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from src.config import BATAS_TERISOLASI_KM, FIGURES, FITUR_PROVINSI, MODELS, REPORTS, SEED
from src.pipeline import pipeline_provinsi
from src.train import KOLOM_SPASIAL, muat

TINTA, REDUP, GRID = "#191919", "#666666", "#e6e6e6"
WARNA = ["#257de0", "#f47230", "#00b894"]  # urutan tetap, lolos uji buta warna semua pasangan
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": REDUP, "xtick.color": REDUP, "ytick.color": TINTA,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
                     "axes.titlelocation": "left", "axes.titleweight": "bold", "savefig.dpi": 200,
                     "savefig.bbox": "tight"})


def simpan(fig, nama):
    fig.savefig(FIGURES / f"{nama}.png")
    plt.close(fig)


def gini_berbobot(nilai, bobot):
    """Gini dari cakupan per kapita antarprovinsi, dibobot penduduk (0 = merata)."""
    i = np.argsort(nilai)
    v, w = np.asarray(nilai, float)[i], np.asarray(bobot, float)[i]
    x = np.r_[0, np.cumsum(w) / w.sum()]
    y = np.r_[0, np.cumsum(v * w) / (v * w).sum()]
    return float(1 - np.sum((x[1:] - x[:-1]) * (y[1:] + y[:-1])))


def label_tipe(pv, label):
    """Nomori ulang klaster: 1 = rata-rata cakupan per kapita (log) tertinggi."""
    urut = np.log(pv["stations_per_100k"]).groupby(label).mean().sort_values(ascending=False).index
    return pd.Series(label).map({lama: i + 1 for i, lama in enumerate(urut)}).to_numpy()


def cakupan_kelompok(pv, kunci):
    g = pv.groupby(kunci)[["n_stations", "population_sp2020", "grdp_current_idr_billion"]].sum()
    g["per_100k"] = g.n_stations / g.population_sp2020 * 1e5
    g["per_triliun_pdrb"] = g.n_stations / g.grdp_current_idr_billion * 1e3
    return g


def kepentingan_permutasi(model, X, ulang=200):
    """Seberapa banyak keanggotaan klaster berubah (1 - ARI) bila satu fitur diacak."""
    rng = np.random.default_rng(SEED)
    asli = model.predict(X)
    hasil = {}
    for f in X.columns:
        skor = []
        for _ in range(ulang):
            A = X.copy()
            A[f] = rng.permutation(A[f].to_numpy())
            skor.append(1 - adjusted_rand_score(asli, model.predict(A)))
        hasil[f] = {"rata2": float(np.mean(skor)), "sd": float(np.std(skor))}
    return hasil


def prioritas(pv, bobot=(1, 1, 1)):
    """Skor 0-1: rata-rata peringkat persentil dari tiga kekurangan. Bobot bawaan setara."""
    r = pd.DataFrame({"kapita": pv.stations_per_100k.rank(ascending=False, pct=True),
                      "pdrb": pv.stations_per_trillion_gdp.rank(ascending=False, pct=True),
                      "isolasi": pv.porsi_terisolasi.rank(pct=True)})
    return (r * np.asarray(bobot) / sum(bobot)).sum(axis=1)


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    st, pv = muat()
    km = joblib.load(MODELS / "kmeans_provinsi.joblib")
    dg = joblib.load(MODELS / "dbscan_global.joblib")
    da = joblib.load(MODELS / "dbscan_adaptif.joblib")

    # ---------- tipologi provinsi ----------
    X = pv[FITUR_PROVINSI]
    pv["tipe"] = label_tipe(pv, km.predict(X))
    st["klaster_global"] = dg.named_steps["dbscan"].labels_
    st["klaster_adaptif"] = da.named_steps["dbscan"].labels_
    st["terisolasi"] = st.nearest_road_km > BATAS_TERISOLASI_KM
    pv["porsi_terisolasi"] = pv.bps_province_code.map(st.groupby("bps_province_code").terisolasi.mean())
    nasional = pv.n_stations.sum() / pv.population_sp2020.sum()
    pv["kekurangan_ke_rerata"] = np.ceil(nasional * pv.population_sp2020 - pv.n_stations).clip(lower=0).astype(int)
    pv["skor_prioritas"] = prioritas(pv)
    pv["peringkat_prioritas"] = pv.skor_prioritas.rank(ascending=False, method="min").astype(int)
    profil = cakupan_kelompok(pv, "tipe").assign(n_provinsi=pv.groupby("tipe").size())

    # ---------- fairness akses ----------
    pv["wilayah"] = np.where(pv.pulau.eq("Jawa") | pv.province_name.eq("Bali"), "Jawa-Bali", "Luar Jawa-Bali")
    per_pulau, per_wil = cakupan_kelompok(pv, "pulau"), cakupan_kelompok(pv, "wilayah")
    st["wilayah"] = st.bps_province_code.map(pv.set_index("bps_province_code").wilayah)
    per_pulau["porsi_terisolasi"] = st.groupby("pulau").terisolasi.mean()
    per_wil["porsi_terisolasi"] = st.groupby("wilayah").terisolasi.mean()

    # ---------- fairness model: siapa yang dibuang sebagai noise? ----------
    inklusi = pd.DataFrame({"n_stasiun": st.groupby("pulau").size(),
                            "global": (st.klaster_global >= 0).groupby(st.pulau).mean(),
                            "adaptif": (st.klaster_adaptif >= 0).groupby(st.pulau).mean()})

    # ---------- explainability dan sensitivitas ----------
    penting = kepentingan_permutasi(km, X)
    k = km.named_steps["klaster"].n_clusters
    X1 = pv[[f + "_v1" for f in FITUR_PROVINSI]].set_axis(FITUR_PROVINSI, axis=1)
    ari_v1 = adjusted_rand_score(pv.tipe, pipeline_provinsi(k).fit_predict(X1))
    tanpa_jkt = pv.province_name != "DKI Jakarta"
    ari_jkt = adjusted_rand_score(pv.tipe[tanpa_jkt], pipeline_provinsi(k).fit_predict(X[tanpa_jkt]))
    atas = set(pv.nlargest(10, "skor_prioritas").province_name)
    iris = {str(b): len(atas & set(pv.assign(s=prioritas(pv, b)).nlargest(10, "s").province_name))
            for b in ((2, 1, 1), (1, 2, 1), (1, 1, 2))}

    tinggi, rendah = pv.stations_per_100k.max(), pv.stations_per_100k.min()
    metrik = {
        "nasional_per_100k": nasional * 1e5,
        "rasio_tertinggi_terendah_v2": tinggi / rendah,
        "rasio_tertinggi_terendah_v1": pv.stations_per_100k_v1.max() / pv.stations_per_100k_v1.min(),
        "gini_v2": gini_berbobot(pv.stations_per_100k, pv.population_sp2020),
        "gini_v1": gini_berbobot(pv.stations_per_100k_v1, pv.population_sp2020),
        "paritas_luar_vs_jawabali": per_wil.per_100k["Luar Jawa-Bali"] / per_wil.per_100k["Jawa-Bali"],
        "rasio_inklusi_global": inklusi["global"].min() / inklusi["global"].max(),
        "rasio_inklusi_adaptif": inklusi["adaptif"].min() / inklusi["adaptif"].max(),
        "eps_adaptif_km": {str(a): round(b, 1) for a, b in da.named_steps["dbscan"].eps_per_wilayah_.items()},
        "kepentingan_permutasi": penting,
        "ari_tipe_v1_vs_v2": ari_v1, "ari_tipe_tanpa_dki": ari_jkt,
        "irisan_top10_bila_bobot_diubah": iris,
        "total_kekurangan_ke_rerata": int(pv.kekurangan_ke_rerata.sum()),
        "stasiun_terisolasi": int(st.terisolasi.sum()),
    }
    (REPORTS / "metrik.json").write_text(json.dumps(metrik, indent=2, ensure_ascii=False), encoding="utf-8")
    kolom = ["province_name", "pulau", "tipe", "n_stations", "population_sp2020", "stations_per_100k",
             "stations_per_trillion_gdp", "porsi_terisolasi", "kekurangan_ke_rerata", "skor_prioritas",
             "peringkat_prioritas"]
    pv.sort_values("peringkat_prioritas")[kolom].round(4).to_csv(REPORTS / "prioritas_provinsi.csv", index=False)
    for t, n in ((per_pulau, "fairness_pulau"), (per_wil, "fairness_wilayah"),
                 (inklusi, "fairness_model"), (profil, "profil_tipe")):
        t.round(4).to_csv(REPORTS / f"{n}.csv")
    hs = (st[st.klaster_adaptif >= 0].groupby("klaster_adaptif")
          .agg(pulau=("pulau", "first"), n_stasiun=("station_id", "size"),
               kabkota_utama=("regency_city_clean", lambda s: s.mode()[0]),
               lat=("latitude", "mean"), lon=("longitude", "mean"))
          .sort_values("n_stasiun", ascending=False))
    hs.round(4).to_csv(REPORTS / "klaster_spasial.csv")
    st.to_csv(REPORTS / "stasiun_berlabel.csv", index=False)

    # ---------- grafik ----------
    u = pv.sort_values("stations_per_100k")
    fig, ax = plt.subplots(figsize=(7, 8))
    ax.barh(u.province_name, u.stations_per_100k, color=WARNA[0], height=.7)
    ax.axvline(nasional * 1e5, color=REDUP, lw=1, ls="--")
    ax.text(nasional * 1e5 + .05, 2, f"rerata nasional {nasional*1e5:.2f}".replace(".", ","), color=REDUP, va="center")
    for y, v in enumerate(u.stations_per_100k):
        if y in (0, len(u) - 1):
            ax.text(v + .05, y, f"{v:.2f}".replace(".", ","), va="center", color=TINTA)
    ax.set(title="SPKLU per 100 ribu penduduk", xlabel="stasiun per 100 ribu penduduk")
    ax.tick_params(length=0)
    simpan(fig, "01_cakupan_provinsi")

    fig, ax = plt.subplots(figsize=(8, 5.5))
    for t in sorted(pv.tipe.unique()):
        d = pv[pv.tipe == t]
        ax.scatter(d.stations_per_100k, d.stations_per_trillion_gdp, s=60, color=WARNA[t - 1],
                   edgecolor="white", lw=1.5, label=f"Tipe {t} ({len(d)} provinsi)")
    for _, r in pv[pv.province_name.isin(["DKI Jakarta", "Bali", "Papua", "Kepulauan Riau", "Jawa Barat",
                                         "Jawa Timur", "Kalimantan Timur", "Banten", "Maluku"])].iterrows():
        ax.annotate(r.province_name, (r.stations_per_100k, r.stations_per_trillion_gdp), xytext=(6, -12 if r.province_name == "Jawa Timur" else 5),
                    textcoords="offset points", fontsize=9, color=TINTA)
    ax.set(xscale="log", yscale="log", title="Tipologi provinsi (K-Means)",
           xlabel="stasiun per 100 ribu penduduk (skala log)", ylabel="stasiun per Rp1 triliun PDRB (skala log)")
    ax.set_xticks([.3, .5, 1, 2, 5], ["0,3", "0,5", "1", "2", "5"])
    ax.set_yticks([.03, .05, .1, .2, .3], ["0,03", "0,05", "0,1", "0,2", "0,3"])
    ax.minorticks_off()
    ax.grid(color=GRID, lw=.6)
    ax.legend(frameon=False)
    simpan(fig, "02_tipologi_provinsi")

    fig, sumbu = plt.subplots(2, 1, figsize=(10, 7.6), sharex=True, layout="constrained")
    for ax, kol, judul in ((sumbu[0], "klaster_global", "DBSCAN global: satu radius untuk seluruh Indonesia"),
                           (sumbu[1], "klaster_adaptif", "DBSCAN adaptif: radius mengikuti kepadatan tiap pulau")):
        n = st[kol] < 0
        # Urutan gambar diacak supaya noise dan klaster tidak saling menutupi secara sistematis.
        acak = st.sample(frac=1, random_state=SEED)
        ax.scatter(acak.longitude, acak.latitude, s=4, c=np.where(acak[kol] < 0, WARNA[1], WARNA[0]))
        ax.scatter([], [], color=WARNA[0], label=f"masuk klaster ({(~n).sum()})")
        ax.scatter([], [], color=WARNA[1], label=f"noise ({n.sum()})")
        ax.set(title=judul, ylabel="lintang", aspect="equal")
        ax.legend(frameon=False, loc="upper right")
        ax.grid(color=GRID, lw=.6)
    sumbu[1].set_xlabel("bujur")
    simpan(fig, "03_peta_dbscan")

    d = inklusi.sort_values("global")
    y = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for geser, kol, c, nama in ((.2, "global", WARNA[1], "DBSCAN global"), (-.2, "adaptif", WARNA[0], "DBSCAN adaptif")):
        ax.barh(y + geser, d[kol] * 100, height=.36, color=c, label=nama)
        for i, v in enumerate(d[kol]):
            ax.text(v * 100 + 1, i + geser, f"{v*100:.0f}%", va="center", color=TINTA, fontsize=9)
    ax.set_yticks(y, d.index)
    ax.set(title="Stasiun yang masuk klaster, menurut pulau", xlabel="% stasiun", xlim=(0, 100))
    ax.tick_params(length=0)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.15), ncol=2)
    simpan(fig, "04_fairness_model")

    fig, ax = plt.subplots(figsize=(7, 2.4))
    nama = {"stations_per_100k": "per 100 ribu penduduk", "stations_per_trillion_gdp": "per Rp1 triliun PDRB"}
    v = pd.Series({nama[a]: b["rata2"] for a, b in penting.items()}).sort_values()
    ax.barh(v.index, v, color=WARNA[0], height=.5)
    for i, a in enumerate(v):
        ax.text(a + .01, i, f"{a:.2f}".replace(".", ","), va="center")
    ax.set(title="Pentingnya fitur K-Means (permutasi)", xlabel="perubahan klaster bila fitur diacak (1 - ARI)")
    ax.tick_params(length=0)
    simpan(fig, "05_kepentingan_fitur")
    print(json.dumps(metrik, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
