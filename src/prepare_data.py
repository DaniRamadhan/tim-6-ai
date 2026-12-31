"""Unduh dataset Mendeley (v1 dan v2) lalu bentuk tabel siap pakai di data/processed.

Jalankan: python -m src.prepare_data
Hanya perlu diulang bila ingin membangun ulang data; hasilnya sudah ada di repo.
"""
import io
import urllib.request
import zipfile

import pandas as pd

from src.config import PROCESSED, PULAU, RAW

URL = "https://data.mendeley.com/public-api/zip/z2bvd5r574/download/{v}"
KOLOM_STASIUN = [
    "station_id", "location_name", "provider_type", "location_group",
    "province_name", "bps_province_code", "regency_city_clean", "bps_regency_code",
    "latitude", "longitude", "station_power_kW", "station_power_tier",
    "total_chargers", "n_merged", "nearest_road_km", "quality_flags",
]


def unduh(versi: int):
    """Unduh dan ekstrak satu versi bila belum ada; kembalikan foldernya."""
    tujuan = RAW / f"v{versi}" / "isi"
    if not tujuan.exists():
        tujuan.mkdir(parents=True)
        with urllib.request.urlopen(URL.format(v=versi), timeout=120) as r:
            arsip = zipfile.ZipFile(io.BytesIO(r.read()))
        for nama in arsip.namelist():
            relatif = nama.split("/", 1)[1]  # buang nama folder induk
            target = (tujuan / relatif).resolve()
            if not relatif or nama.endswith("/") or tujuan.resolve() not in target.parents:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(arsip.read(nama))
    return tujuan


def main():
    v1, v2 = unduh(1), unduh(2)
    st = pd.read_csv(v2 / "data" / "spklu_stations.csv")[KOLOM_STASIUN]
    st["pulau"] = (st["bps_province_code"] // 10).map(PULAU)

    pv = pd.read_csv(v2 / "reference" / "spklu_province_coverage.csv")
    pv = pv.drop(columns=["bev_registered", "chargers_per_1000_bev"])  # kosong seluruhnya
    pv["pulau"] = (pv["bps_province_code"] // 10).map(PULAU)
    lama = pd.read_csv(v1 / "reference" / "spklu_province_coverage.csv")
    lama = lama[["bps_province_code", "n_stations", "stations_per_100k", "stations_per_trillion_gdp"]]
    pv = pv.merge(lama, on="bps_province_code", suffixes=("", "_v1"), validate="one_to_one")

    # Audit: jumlah stasiun per provinsi harus sama dengan hitungan dari tabel stasiun.
    hitung = st.groupby("bps_province_code").size()
    assert (pv.set_index("bps_province_code")["n_stations"] == hitung).all()
    assert st["station_id"].is_unique and not st.duplicated(["latitude", "longitude"]).any()

    PROCESSED.mkdir(parents=True, exist_ok=True)
    st.to_csv(PROCESSED / "stations.csv", index=False)
    pv.to_csv(PROCESSED / "provinces.csv", index=False)
    print(f"stations.csv {st.shape}, provinces.csv {pv.shape}")


if __name__ == "__main__":
    main()
