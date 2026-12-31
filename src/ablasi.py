"""Ablasi mitigasi DBSCAN: pisahkan pengaruh radius per pulau dan min_samples.

Jalankan setelah train: python -m src.ablasi
"""
import json

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import haversine_distances

from src.config import RADIUS_BUMI_KM, REPORTS
from src.pipeline import DBSCANSpasial
from src.train import KOLOM_SPASIAL, muat, nilai_spasial


def main():
    st, _ = muat()
    pilihan = json.loads((REPORTS / "pilihan_model.json").read_text(encoding="utf-8"))
    g, a = pilihan["dbscan_global"], pilihan["dbscan_adaptif"]
    D = haversine_distances(np.radians(st[["latitude", "longitude"]])) * RADIUS_BUMI_KM
    baris = []
    for radius, param in (("global", {"eps_km": g["eps_km"]}),
                          ("per pulau", {"adaptif": True, "persentil": a["persentil"]})):
        for ms in (g["min_samples"], a["min_samples"]):
            label = DBSCANSpasial(min_samples=ms, **param).fit(st[KOLOM_SPASIAL]).labels_
            masuk = pd.Series(label >= 0).groupby(st["pulau"]).mean()
            baris.append({"radius": radius, "min_samples": ms, **nilai_spasial(label, D, st["pulau"]),
                          "inklusi_maluku_papua": masuk["Maluku-Papua"]})
    t = pd.DataFrame(baris).round(4)
    t.to_csv(REPORTS / "ablasi_dbscan.csv", index=False)
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
