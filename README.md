# Kesenjangan Akses SPKLU di Indonesia

Proyek kelompok DAIML (IF52510031), topik katalog no. 20. Proyek ini memetakan ketimpangan akses Stasiun
Pengisian Kendaraan Listrik Umum (SPKLU) antarprovinsi dan menyusun daftar provinsi prioritas.

## Anggota

| Nama | Peran |
|---|---|
| Adrean Ramansah | DE + OPS |
| Arif Budi Prasetio | MLE |
| Muhamad Qeisha Kamil Ibrahim | RAI |
| Muhammad Dani Ramadhan | PL |
| Viro Raihan Indrajat | DOC |

## Hasil utama

| Task | Model | Hasil | Pembanding |
|---|---|---|---|
| Tipologi 34 provinsi | K-Means, k=3 | silhouette 0,474; stabilitas ARI 0,957 | baseline tersil 0,097; Agglomerative k=3 0,403 |
| Klaster 2.454 stasiun | DBSCAN adaptif per pulau | silhouette 0,642; noise 17,9% | baseline kab/kota 0,303; DBSCAN global 0,731 dengan noise 36,3% |

- DKI Jakarta punya 4,71 SPKLU per 100 ribu penduduk, Papua 0,35. Luar Jawa-Bali mendapat 0,62 kali cakupan Jawa-Bali.
- DBSCAN global membuang 100% stasiun Maluku-Papua sebagai noise. Versi adaptif menurunkannya menjadi 53%.
- Lima prioritas teratas: Sulawesi Tengah, Sumatera Selatan, Kalimantan Utara, Riau, Kepulauan Riau.

Angka katalog (Jakarta 6,92) berasal dari dataset versi 1 yang masih memuat 575 catatan ganda. Proyek ini memakai versi 2.

## Menjalankan

Diuji dengan Python 3.15.2 di Windows 10.

```
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m src.train               # latih semua model, sekitar 40 detik
python -m src.evaluate            # metrik, fairness, grafik
python -m src.ablasi              # pengaruh tiap perubahan DBSCAN
python -m unittest discover tests
python -m src.run_notebooks       # jalankan ulang ketiga notebook
streamlit run app/app.py          # demo
```

Data siap pakai sudah ada di `data/processed`. Untuk membangunnya ulang dari Mendeley: `python -m src.prepare_data`.

## Isi repo

- `src/pipeline.py`: Pipeline scikit-learn; `train.py`, `evaluate.py`; `llm_rekomendasi.py` (prompt dan pemeriksa angka)
- `notebooks/`: EDA, modeling, responsible AI
- `reports/`: log eksperimen, metrik, grafik, dan `dokumen/` dan `media/`
- `prompts/`, `models/`, `app/`, `tests/`, `ai_log.csv`

## Keterbatasan

- Potret satu waktu (16 Juni 2026), struktur 34 provinsi lama.
- ESDM mencatat 5.037 SPKLU per April 2026 dengan 78,44% di Jawa-Bali; dataset ini memuat 2.454 lokasi dengan 68,8% di Jawa-Bali. Cara hitung keduanya berbeda, jadi angkanya tidak bisa disandingkan langsung.
- Jakarta punya sekitar 60% kendaraan listrik nasional (Korlantas, dikutip Kompas.com 30 September 2026), tetapi 20% stasiun di data ini. Data lengkap per provinsi tidak tersedia. Skor prioritas mengukur kekurangan cakupan, bukan permintaan.

## Data dan lisensi

Wiputra, R. (2026), Mendeley Data v2, https://data.mendeley.com/datasets/z2bvd5r574/2, CC BY-NC 3.0. Rincian di `data/README.md`.

## Dokumen dan media

- [Laporan akhir](reports/dokumen/04_laporan_akhir_T14.pdf), [proposal T-11](reports/dokumen/02_proposal_T11.pdf), [laporan progres T-12](reports/dokumen/03_laporan_progres_T12.pdf), [project plan](reports/dokumen/01_project_plan.pdf)
- [Slide](reports/dokumen/05_slide_T14.pdf)
- [Video explainer](reports/media/video_explainer.mp4), [subtitle](reports/media/video_explainer.srt), [storyboard](reports/media/storyboard.md)
- [Poster A1](reports/media/poster_A1.pdf), [infografis](reports/media/infografis.png)

## Pernyataan penggunaan AI

Kerangka dan draf awal proyek ini (kode, notebook, dokumen, slide, poster, video, dan teks rekomendasi LLM) dibuat
dengan bantuan Claude Code (Claude Opus 5.6). Narasi video memakai suara sintetis Microsoft Andika. Revisi dan
pengembangan selanjutnya kami kerjakan sendiri dan tercatat di riwayat commit. Rincian penggunaan AI dan status
pemeriksaannya ada di `ai_log.csv`.
