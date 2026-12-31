"""Konfigurasi tunggal: seed, path, dan parameter yang dipakai semua skrip."""
from pathlib import Path

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

# Fitur K-Means provinsi, sesuai kartu katalog no. 20 (per kapita dan per PDRB).
FITUR_PROVINSI = ["stations_per_100k", "stations_per_trillion_gdp"]

# Ruang pencarian parameter.
GRID_EPS_KM = [2, 3, 5, 8, 10, 15, 20, 25, 30]
GRID_MIN_SAMPLES = [5, 8, 10]
MAKS_NOISE = 0.40  # konfigurasi yang membuang >40% stasiun tidak dipertimbangkan
GRID_K = range(2, 8)

BATAS_TERISOLASI_KM = 20  # jarak jalan ke SPKLU terdekat
RADIUS_BUMI_KM = 6371.0088

# Digit pertama kode BPS provinsi -> kelompok pulau.
PULAU = {1: "Sumatera", 2: "Sumatera", 3: "Jawa", 5: "Bali-Nusa Tenggara",
         6: "Kalimantan", 7: "Sulawesi", 8: "Maluku-Papua", 9: "Maluku-Papua"}
