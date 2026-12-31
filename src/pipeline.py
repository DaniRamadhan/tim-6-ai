"""Pipeline scikit-learn untuk dua task: hotspot spasial dan tipologi provinsi."""
import numpy as np
from sklearn.base import BaseEstimator, ClusterMixin
from sklearn.cluster import DBSCAN, KMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from src.config import RADIUS_BUMI_KM, SEED


class DBSCANSpasial(ClusterMixin, BaseEstimator):
    """DBSCAN pada [lintang, bujur] (derajat) dengan jarak haversine.

    X boleh punya kolom ketiga berisi label wilayah. Jika `adaptif=True`, eps dihitung
    per wilayah dari persentil jarak ke tetangga ke-(min_samples - 1), dibatasi
    [eps_min_km, eps_maks_km]. Titik baru diberi label klaster titik inti terdekat
    di wilayahnya bila jaraknya <= eps, selain itu -1 (noise).
    """

    def __init__(self, eps_km=10.0, min_samples=8, adaptif=False,
                 persentil=60, eps_min_km=5.0, eps_maks_km=60.0):
        self.eps_km = eps_km
        self.min_samples = min_samples
        self.adaptif = adaptif
        self.persentil = persentil
        self.eps_min_km = eps_min_km
        self.eps_maks_km = eps_maks_km

    @staticmethod
    def _pisah(X):
        X = np.asarray(X, dtype=object)
        rad = np.radians(X[:, :2].astype(float))
        wil = X[:, 2].astype(str) if X.shape[1] > 2 else np.full(len(X), "semua")
        return rad, wil

    def fit(self, X, y=None):
        rad, wil = self._pisah(X)
        if not self.adaptif:
            wil = np.full(len(rad), "semua")
        self.labels_ = np.full(len(rad), -1)
        self.eps_per_wilayah_, self._inti = {}, {}
        berikut = 0
        for w in sorted(set(wil)):
            idx = np.flatnonzero(wil == w)
            eps = self.eps_km
            if self.adaptif:
                k = min(self.min_samples, len(idx))
                jarak, _ = NearestNeighbors(n_neighbors=k, metric="haversine").fit(rad[idx]).kneighbors(rad[idx])
                eps = float(np.clip(np.percentile(jarak[:, -1] * RADIUS_BUMI_KM, self.persentil),
                                    self.eps_min_km, self.eps_maks_km))
            db = DBSCAN(eps=eps / RADIUS_BUMI_KM, min_samples=self.min_samples,
                        metric="haversine", algorithm="ball_tree").fit(rad[idx])
            lab = np.where(db.labels_ >= 0, db.labels_ + berikut, -1)
            self.labels_[idx] = lab
            berikut = max(berikut, lab.max() + 1)
            self.eps_per_wilayah_[w] = eps
            inti = db.core_sample_indices_
            self._inti[w] = (rad[idx][inti], lab[inti])
        self.n_clusters_ = berikut
        return self

    def predict(self, X):
        rad, wil = self._pisah(X)
        if not self.adaptif:
            wil = np.full(len(rad), "semua")
        hasil = np.full(len(rad), -1)
        for w in set(wil):
            if w not in self._inti or len(self._inti[w][0]) == 0:
                continue
            titik, lab = self._inti[w]
            idx = np.flatnonzero(wil == w)
            j, i = NearestNeighbors(n_neighbors=1, metric="haversine").fit(titik).kneighbors(rad[idx])
            hasil[idx] = np.where(j[:, 0] * RADIUS_BUMI_KM <= self.eps_per_wilayah_[w], lab[i[:, 0]], -1)
        return hasil


def pipeline_provinsi(k: int, model=None) -> Pipeline:
    """log -> standardisasi -> klaster. Log dipakai karena rasio cakupan sangat menceng."""
    return Pipeline([
        ("log", FunctionTransformer(np.log, feature_names_out="one-to-one")),
        ("skala", StandardScaler()),
        ("klaster", model if model is not None else KMeans(n_clusters=k, n_init=50, random_state=SEED)),
    ])


def pipeline_spasial(**param) -> Pipeline:
    return Pipeline([("dbscan", DBSCANSpasial(**param))])
