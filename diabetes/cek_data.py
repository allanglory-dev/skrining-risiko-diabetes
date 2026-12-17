"""Memeriksa data CDC Diabetes Health Indicators sebelum dipakai melatih model.

Pemakaian: python cek_data.py   (ringkasan disimpan ke hasil/cek_data.json)
"""
import json
from pathlib import Path

import pandas as pd

FOLDER = Path(__file__).parent
HASIL = FOLDER / "hasil"


def main():
    HASIL.mkdir(exist_ok=True)
    df = pd.read_csv(FOLDER / "data" / "cdc_diabetes_uci891.csv")
    meta = json.loads((FOLDER / "data" / "uci891_metadata.json").read_text(encoding="utf-8-sig"))["data"]
    for v in meta["variables"]:
        print(f"{v['name']:22s} {v['type']:12s} {(v.get('description') or '')[:110]}")

    fitur = [c for c in df.columns if c not in ("ID", "Diabetes_binary")]
    dup_baris = df.duplicated(subset=fitur + ["Diabetes_binary"]).sum()
    dup_fitur_beda_label = df.groupby(fitur)["Diabetes_binary"].nunique().gt(1).sum()
    ringkas = {
        "baris": len(df),
        "kolom_fitur": len(fitur),
        "nilai_kosong": int(df.isna().sum().sum()),
        "label_positif": int(df["Diabetes_binary"].sum()),
        "persen_positif": round(float(df["Diabetes_binary"].mean()) * 100, 2),
        "baris_duplikat_persis": int(dup_baris),
        "kombinasi_fitur_sama_label_beda": int(dup_fitur_beda_label),
        "rentang": {c: [float(df[c].min()), float(df[c].max())] for c in fitur},
    }
    print(json.dumps({k: v for k, v in ringkas.items() if k != "rentang"}, indent=1))
    print("nilai unik:", {c: df[c].nunique() for c in fitur})
    (HASIL / "cek_data.json").write_text(json.dumps(ringkas, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
