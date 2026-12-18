"""Memuat model LightGBM aplikasi, menghitung risiko terkalibrasi, dan faktor SHAP satu orang."""
import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
import shap

from fitur import kategori_bmi, keterangan, kode_umur

FOLDER = Path(__file__).resolve().parent.parent
EVAL = json.loads((FOLDER / "hasil" / "evaluasi_app.json").read_text(encoding="utf-8"))
CEK = json.loads((FOLDER / "hasil" / "cek_data.json").read_text(encoding="utf-8"))
# arah pengaruh dua fitur ini di data survei bukan sebab-akibat, jadi tidak pernah
# ditampilkan sebagai faktor yang "menurunkan risiko"
JANGAN_DISARANKAN = {"HvyAlcoholConsump", "CholCheck"}
JUMLAH_FAKTOR = 6


@lru_cache(maxsize=1)
def paket():
    p = joblib.load(FOLDER / "model" / EVAL["file_model"])
    return p, shap.TreeExplainer(p["model"])


def hitung(j: dict) -> dict:
    """j: jawaban formulir (umur, tinggi, berat, dan 15 fitur lain dengan nama kolom BRFSS)."""
    p, penjelas = paket()
    bmi = j["berat"] / (j["tinggi"] / 100) ** 2
    isian = {k: v for k, v in j.items() if k not in ("umur", "tinggi", "berat")}
    isian.update({"BMI": round(bmi), "Age": kode_umur(j["umur"])})
    x = pd.DataFrame([isian])[p["fitur"]]
    skor = float(p["model"].predict_proba(x)[0, 1])
    risiko = float(p["kalibrasi"].predict([skor])[0])
    nilai = penjelas.shap_values(x)
    nilai = (nilai[1] if isinstance(nilai, list) else nilai)[0]

    urut = sorted(zip(p["fitur"], nilai), key=lambda t: -abs(t[1]))
    tampil = [(f, float(v)) for f, v in urut if not (f in JANGAN_DISARANKAN and v < 0)][:JUMLAH_FAKTOR]
    faktor = [{"fitur": f, "teks": keterangan(f, isian[f]), "shap": round(v, 4),
               "arah": "naik" if v > 0 else "turun"} for f, v in tampil]
    return {"bmi": round(bmi, 1), "skor": skor, "risiko": risiko,
            "waspada": skor >= p["ambang_skor"], "faktor": faktor}


def lengkapi(bmi: float, risiko: float) -> dict:
    """Keterangan tambahan yang dihitung ulang saat ditampilkan (tidak disimpan)."""
    return {"kategori_bmi": kategori_bmi(bmi), "catatan_bmi_asia": 23 <= bmi < 25,
            "orang_per_100": round(risiko * 100), "ambang_risiko": EVAL["ambang_risiko"],
            "rata_data": CEK["persen_positif"] / 100}


def info_model() -> dict:
    u = EVAL["uji"]
    return {"file_model": EVAL["file_model"], "baris_data": CEK["baris"], "persen_positif": CEK["persen_positif"],
            "duplikat": CEK["baris_duplikat_persis"], "jumlah_uji": EVAL["jumlah_uji"],
            "roc_auc_cv_21": EVAL["roc_auc_cv_21_fitur"], "roc_auc_cv_app": EVAL["roc_auc_cv_app"],
            "ambang_risiko": EVAL["ambang_risiko"], "uji": u, "fitur_dikeluarkan": EVAL["fitur_dikeluarkan"]}
