# Kartu data

**Sumber:** Wiputra, R. (2026). Dataset SPKLU Indonesia, Mendeley Data, `z2bvd5r574` versi 2 (25 Agustus 2026).
Data asal: petaspklu.id, diambil pembuat dataset pada 16 Juni 2026. Diunduh kelompok 31 Desember 2026.
**Lisensi:** CC BY-NC 3.0 (nonkomersial, wajib atribusi). Jarak jalan memakai OpenStreetMap (ODbL).
**Perubahan dari data asli:** kolom dipilih, kolom kosong BEV dibuang, kolom pulau dan angka versi 1 ditambahkan.

## processed/stations.csv (2.454 baris)

| Kolom | Arti |
|---|---|
| station_id, location_name | identitas lokasi |
| provider_type, location_group | tipe operator dan lokasi, hasil tebakan kata kunci dari nama |
| province_name, bps_province_code, regency_city_clean, bps_regency_code, pulau | wilayah |
| latitude, longitude | koordinat WGS84 |
| station_power_kW, station_power_tier, total_chargers | daya dan jumlah charger |
| n_merged | jumlah catatan mentah yang digabung |
| nearest_road_km | jarak jalan ke SPKLU terdekat (OSRM) |
| quality_flags | tanda mutu dari pembuat dataset |

## processed/provinces.csv (34 baris)

Penduduk SP2020, PDRB nominal 2025 (Rp miliar), jumlah stasiun/charger/konektor, daya terpasang, dan rasio cakupan.
Akhiran `_v1` = angka dari dataset versi 1. PDRB di dataset berasal dari kompilasi sekunder, dan sudah
dicocokkan dengan tabel BPS (31 Desember 2026); selisihnya hanya pembulatan. Angka BPS 2025 bertanda sangat sementara (**).

`raw/` tidak di-commit; unduh dengan `python -m src.prepare_data`.
