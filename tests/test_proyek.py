"""Jalankan: python -m unittest discover tests"""
import json
import unittest

import joblib
import numpy as np
import pandas as pd

from src.config import FITUR_PROVINSI, MODELS, REPORTS
from src.evaluate import gini_berbobot
from src.llm_rekomendasi import JAWABAN, cek, fakta
from src.pipeline import DBSCANSpasial
from src.train import KOLOM_SPASIAL, muat


class TesProyek(unittest.TestCase):
    def test_cakupan_dihitung_ulang(self):
        st, pv = muat()
        n = pv.bps_province_code.map(st.groupby("bps_province_code").size())
        np.testing.assert_allclose(n / pv.population_sp2020 * 1e5, pv.stations_per_100k, atol=6e-4)
        np.testing.assert_allclose(n / pv.grdp_current_idr_billion * 1e3, pv.stations_per_trillion_gdp, atol=6e-4)

    def test_gini(self):
        self.assertAlmostEqual(gini_berbobot([2, 2, 2], [1, 5, 9]), 0)
        self.assertAlmostEqual(gini_berbobot([0, 1], [1, 1]), 0.5)

    def test_dbscan_jarak_km(self):
        # 0,01 derajat lintang = 1,11 km; lima titik rapat dan satu titik jauh.
        X = [[i * 0.01, 110.0] for i in range(5)] + [[3.0, 110.0]]
        m = DBSCANSpasial(eps_km=1.2, min_samples=3).fit(X)
        self.assertEqual(list(m.labels_), [0, 0, 0, 0, 0, -1])
        self.assertEqual(list(DBSCANSpasial(eps_km=1.0, min_samples=3).fit(X).labels_), [-1] * 6)
        self.assertEqual(list(m.predict([[0.02, 110.001], [2.0, 110.0]])), [0, -1])

    def test_model_tersimpan_cocok_dengan_laporan(self):
        st, pv = muat()
        lap = pd.read_csv(REPORTS / "stasiun_berlabel.csv")
        m = joblib.load(MODELS / "dbscan_adaptif.joblib")
        np.testing.assert_array_equal(m.named_steps["dbscan"].labels_, lap.klaster_adaptif)
        self.assertGreater((m.predict(st[KOLOM_SPASIAL]) == lap.klaster_adaptif).mean(), 0.99)
        t = pd.Series(joblib.load(MODELS / "kmeans_provinsi.joblib").predict(pv[FITUR_PROVINSI]), pv.province_name)
        tipe = pd.read_csv(REPORTS / "prioritas_provinsi.csv").set_index("province_name").tipe
        self.assertEqual(pd.crosstab(t, tipe.reindex(t.index)).gt(0).sum().sum(), 3)

    def test_ablasi_cocok_dengan_eksperimen(self):
        a = pd.read_csv(REPORTS / "ablasi_dbscan.csv").set_index(["radius", "min_samples"]).silhouette
        e = pd.read_csv(REPORTS / "eksperimen_spasial.csv")
        g = e[(e.model == "dbscan_global") & (e.eps_km == 10) & (e.min_samples == 8)].silhouette.iloc[0]
        p = e[(e.model == "dbscan_adaptif") & (e.persentil == 80) & (e.min_samples == 5)].silhouette.iloc[0]
        self.assertEqual((a["global", 8], a["per pulau", 5]), (g, p))

    def test_rekomendasi_llm(self):
        f = fakta()
        self.assertEqual(cek(json.loads(JAWABAN.read_text(encoding="utf-8"))["rekomendasi"], f), {})
        p = next(iter(f))
        self.assertIn(p, cek({**{k: "" for k in f}, p: "butuh 999 stasiun"}, f))


if __name__ == "__main__":
    unittest.main()
