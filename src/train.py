"""Latih baseline dan model kandidat, catat semua eksperimen, simpan model terpilih.

Jalankan: python -m src.train
Keluaran: reports/eksperimen_*.csv, reports/pilihan_model.json, models/*.joblib
"""
import json
from datetime import date

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, silhouette_score)
from sklearn.metrics.pairwise import haversine_distances
from threadpoolctl import threadpool_limits

from src.config import (FITUR_PROVINSI, GRID_EPS_KM, GRID_K, GRID_MIN_SAMPLES, MAKS_NOISE,
                        MODELS, PROCESSED, RADIUS_BUMI_KM, REPORTS, SEED)
from src.pipeline import DBSCANSpasial, pipeline_provinsi, pipeline_spasial

KOLOM_SPASIAL = ["latitude", "longitude", "pulau"]


def muat():
    return pd.read_csv(PROCESSED / "stations.csv"), pd.read_csv(PROCESSED / "provinces.csv")


def nilai_spasial(label, D, pulau):
    """Silhouette hanya pada titik non-noise, jadi selalu dibaca bersama porsi noise."""
    ok = label >= 0
    n = len(set(label[ok]))
    sil = silhouette_score(D[np.ix_(ok, ok)], label[ok], metric="precomputed") if n > 1 else np.nan
    masuk = pd.Series(ok).groupby(np.asarray(pulau)).mean()
    return {"n_klaster": n, "porsi_noise": 1 - ok.mean(), "silhouette": sil,
            "inklusi_terendah": masuk.min(), "inklusi_tertinggi": masuk.max(),
            "rasio_inklusi": masuk.min() / masuk.max()}


def eksperimen_spasial(st):
    X = st[KOLOM_SPASIAL]
    D = haversine_distances(np.radians(st[["latitude", "longitude"]])) * RADIUS_BUMI_KM
    baris = []

    # Baseline: aturan administratif tanpa ML, kabupaten/kota dengan >= 8 stasiun = hotspot.
    kode = st["bps_regency_code"]
    ramai = kode.map(kode.value_counts()) >= 8
    dasar = np.where(ramai, pd.factorize(kode.where(ramai))[0], -1)
    baris.append({"model": "baseline_kabkota>=8", **nilai_spasial(dasar, D, st["pulau"])})

    for ms in GRID_MIN_SAMPLES:
        for eps in GRID_EPS_KM:
            m = DBSCANSpasial(eps_km=eps, min_samples=ms).fit(X)
            baris.append({"model": "dbscan_global", "min_samples": ms, "eps_km": eps,
                          **nilai_spasial(m.labels_, D, st["pulau"])})
    for ms in (5, 8):
        for ps in (50, 60, 70, 75, 80):
            m = DBSCANSpasial(adaptif=True, min_samples=ms, persentil=ps).fit(X)
            baris.append({"model": "dbscan_adaptif", "min_samples": ms, "persentil": ps,
                          **nilai_spasial(m.labels_, D, st["pulau"])})
    t = pd.DataFrame(baris)

    # Aturan pilih ditetapkan di muka: global -> silhouette tertinggi;
    # adaptif -> inklusi pulau terendah yang paling tinggi, seri diputus silhouette.
    layak = t[t["porsi_noise"] <= MAKS_NOISE]
    g = layak[layak.model == "dbscan_global"].sort_values("silhouette", ascending=False).iloc[0]
    a = layak[layak.model == "dbscan_adaptif"].sort_values(
        ["inklusi_terendah", "silhouette"], ascending=False).iloc[0]
    p_global = {"eps_km": float(g.eps_km), "min_samples": int(g.min_samples)}
    p_adaptif = {"adaptif": True, "min_samples": int(a.min_samples), "persentil": int(a.persentil)}

    # Kandidat kedua: K-Means pada koordinat bola satuan, k disamakan dengan DBSCAN global.
    r = np.radians(st[["latitude", "longitude"]].to_numpy())
    bola = np.c_[np.cos(r[:, 0]) * np.cos(r[:, 1]), np.cos(r[:, 0]) * np.sin(r[:, 1]), np.sin(r[:, 0])]
    km = KMeans(int(g.n_klaster), n_init=10, random_state=SEED).fit(bola)
    t = pd.concat([t, pd.DataFrame([{"model": "kmeans_koordinat", "k": int(g.n_klaster),
                                     **nilai_spasial(km.labels_, D, st["pulau"])}])], ignore_index=True)
    return t, p_global, p_adaptif


def stabil_provinsi(pv, k, ulang=100):
    """ARI rata-rata antara klaster penuh dan klaster dari 80% provinsi (tanpa pengembalian)."""
    rng = np.random.default_rng(SEED)
    X = pv[FITUR_PROVINSI]
    penuh = pipeline_provinsi(k).fit_predict(X)
    n = round(0.8 * len(X))
    skor = []
    for _ in range(ulang):
        i = rng.choice(len(X), n, replace=False)
        m = pipeline_provinsi(k, KMeans(k, n_init=10, random_state=SEED))
        skor.append(adjusted_rand_score(penuh[i], m.fit_predict(X.iloc[i])))
    return float(np.mean(skor))


def eksperimen_provinsi(pv):
    with threadpool_limits(1):  # data 34 baris: banyak thread justru memperlambat
        return _eksperimen_provinsi(pv)


def _eksperimen_provinsi(pv):
    X = pv[FITUR_PROVINSI]
    Z = pipeline_provinsi(2)[:-1].fit_transform(X)

    def nilai(label):
        return {"silhouette": silhouette_score(Z, label), "davies_bouldin": davies_bouldin_score(Z, label),
                "calinski_harabasz": calinski_harabasz_score(Z, label),
                "ukuran": "/".join(map(str, sorted(np.bincount(label), reverse=True)))}

    # Baseline: bagi tiga sama banyak menurut stasiun per 100 ribu penduduk.
    dasar = pd.qcut(pv["stations_per_100k"], 3, labels=False).to_numpy()
    baris = [{"model": "baseline_tersil", "k": 3, **nilai(dasar)}]
    for k in GRID_K:
        baris.append({"model": "kmeans", "k": k, **nilai(pipeline_provinsi(k).fit_predict(X)),
                      "stabilitas_ari": stabil_provinsi(pv, k)})
        ag = pipeline_provinsi(k, AgglomerativeClustering(k))
        baris.append({"model": "agglomerative", "k": k, **nilai(ag.fit_predict(X))})
    t = pd.DataFrame(baris)
    km = t[t.model == "kmeans"].sort_values("silhouette", ascending=False).iloc[0]
    return t, int(km.k)


def main():
    st, pv = muat()
    MODELS.mkdir(exist_ok=True)
    # Dua eksperimen ini tidak saling bergantung, jadi dijalankan di dua proses.
    (t_sp, p_global, p_adaptif), (t_pv, k) = joblib.Parallel(n_jobs=2)(
        [joblib.delayed(eksperimen_spasial)(st), joblib.delayed(eksperimen_provinsi)(pv)])
    for t, nama in ((t_sp, "spasial"), (t_pv, "provinsi")):
        t.insert(0, "tanggal", date.today().isoformat())
        t.round(4).to_csv(REPORTS / f"eksperimen_{nama}.csv", index=False)

    joblib.dump(pipeline_spasial(**p_global).fit(st[KOLOM_SPASIAL]), MODELS / "dbscan_global.joblib")
    joblib.dump(pipeline_spasial(**p_adaptif).fit(st[KOLOM_SPASIAL]), MODELS / "dbscan_adaptif.joblib")
    joblib.dump(pipeline_provinsi(k).fit(pv[FITUR_PROVINSI]), MODELS / "kmeans_provinsi.joblib")
    pilihan = {"dbscan_global": p_global, "dbscan_adaptif": p_adaptif, "kmeans_provinsi": {"k": k}, "seed": SEED}
    (REPORTS / "pilihan_model.json").write_text(json.dumps(pilihan, indent=2), encoding="utf-8")
    print(json.dumps(pilihan, indent=2))
    print(t_pv.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
