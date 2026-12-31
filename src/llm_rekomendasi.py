"""Komponen LLM: penjelas hasil klaster, bukan model inti.

1. `python -m src.llm_rekomendasi prompt` menulis prompts/rekomendasi_v1.txt berisi fakta dari model.
2. Prompt dijalankan di LLM; jawabannya disimpan di reports/rekomendasi_llm.json.
3. `python -m src.llm_rekomendasi cek` memeriksa tiap angka di jawaban terhadap fakta.
"""
import json
import re
import sys

import pandas as pd

from src.config import REPORTS, ROOT

PROMPT = ROOT / "prompts" / "rekomendasi_v1.txt"
JAWABAN = REPORTS / "rekomendasi_llm.json"
N = 10

INSTRUKSI = """Kamu membantu analis kebijakan SPKLU. Untuk setiap provinsi pada FAKTA, tulis satu
rekomendasi 2-3 kalimat dalam Bahasa Indonesia: apa kekurangannya dan jenis tindakan yang masuk akal.

Aturan:
1. Pakai hanya angka yang ada di FAKTA provinsi itu. Jangan menghitung atau menambah angka baru.
2. Jangan menyebut nama jalan, lokasi, atau kabupaten yang tidak ada di FAKTA.
3. Jangan mengklaim sebab-akibat; data hanya potret 16 Juni 2026.
4. Tulis desimal dengan koma.
Jawab sebagai JSON: {"rekomendasi": {"<provinsi>": "<teks>"}}

FAKTA:
"""


def fakta():
    p = pd.read_csv(REPORTS / "prioritas_provinsi.csv").head(N)
    return {r.province_name: {
        "peringkat": int(r.peringkat_prioritas), "tipe": int(r.tipe), "jumlah_stasiun": int(r.n_stations),
        "stasiun_per_100_ribu_penduduk": round(r.stations_per_100k, 2),
        "stasiun_per_triliun_pdrb": round(r.stations_per_trillion_gdp, 3),
        "persen_stasiun_terisolasi_lebih_20_km": round(r.porsi_terisolasi * 100),
        "tambahan_stasiun_menuju_rerata_nasional": int(r.kekurangan_ke_rerata),
    } for r in p.itertuples()}


def angka(teks):
    return {float(a.replace(",", ".")) for a in re.findall(r"\d+(?:,\d+)?", teks)}


def cek(rekomendasi, f):
    """Kembalikan {provinsi: [masalah]}; kosong berarti semua angka berasal dari fakta."""
    # 100 ribu, 20 km, dan Rp1 triliun adalah satuan pada nama fakta, bukan klaim.
    satuan = {100.0, 20.0, 1.0}
    masalah = {p: ["tidak ada jawaban"] for p in f if p not in rekomendasi}
    for p, teks in rekomendasi.items():
        if p not in f:
            masalah[p] = ["provinsi di luar fakta"]
            continue
        asing = angka(teks) - {float(v) for v in f[p].values()} - satuan
        if asing:
            masalah[p] = [f"angka tidak ada di fakta: {sorted(asing)}"]
    return masalah


def main(perintah):
    f = fakta()
    if perintah == "prompt":
        PROMPT.write_text(INSTRUKSI + json.dumps(f, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"tertulis: {PROMPT.relative_to(ROOT)}")
        return
    m = cek(json.loads(JAWABAN.read_text(encoding="utf-8"))["rekomendasi"], f)
    print(f"{len(f) - len(m)}/{len(f)} provinsi lolos pemeriksaan angka")
    if m:
        sys.exit(json.dumps(m, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "cek")
