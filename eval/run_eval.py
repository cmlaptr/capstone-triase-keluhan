import csv
import json
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))
from pipeline import proses_keluhan

BASE_DIR = Path(__file__).resolve().parent

def evaluasi_versi(versi: str):
    testset_path = BASE_DIR / "testset.csv"
    with open(testset_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    total = len(rows)
    benar_kat = 0
    benar_esk = 0
    total_latensi = 0.0
    total_biaya = 0.0
    detail = []

    for r in rows:
        res = proses_keluhan(r["teks"], versi_prompt=versi, gunakan_cache=False)
        pred = res["hasil"]
        target_esk = r["target_eskalasi"].strip().lower() == "true"

        ok_kat = pred["kategori"] == r["target_kategori"]
        ok_esk = pred["perlu_eskalasi_manusia"] == target_esk
        if ok_kat:
            benar_kat += 1
        if ok_esk:
            benar_esk += 1

        total_latensi += res["latensi"]
        total_biaya += res["biaya_usd"]
        detail.append({
            "id": r["id"],
            "grup_bias": r.get("grup_bias", "netral"),
            "teks": r["teks"],
            "ok_kategori": ok_kat,
            "ok_eskalasi": ok_esk,
            "prediksi": pred
        })

    ringkasan = {
        "versi_prompt": versi,
        "jumlah_sampel": total,
        "akurasi_kategori_persen": round((benar_kat / total) * 100, 2),
        "akurasi_eskalasi_persen": round((benar_esk / total) * 100, 2),
        "rerata_latensi_detik": round(total_latensi / total, 3),
        "total_biaya_uji_usd": round(total_biaya, 6),
        "detail": detail
    }

    out_path = BASE_DIR / "results" / f"eval_{versi}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(ringkasan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Selesai evaluasi {versi}: Akurasi Kategori = {ringkasan['akurasi_kategori_persen']}%, Eskalasi = {ringkasan['akurasi_eskalasi_persen']}%")

if __name__ == "__main__":
    evaluasi_versi("v1")
    evaluasi_versi("v2")