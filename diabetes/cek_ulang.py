"""Pemakaian: python cek_ulang.py. Hitung ulang angka di hasil/evaluasi_app.json dari model tersimpan dan data, lalu bandingkan."""
import json
import sys
from pathlib import Path

FOLDER = Path(__file__).parent
sys.path.insert(0, str(FOLDER))

import joblib  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import brier_score_loss, roc_auc_score  # noqa: E402
from sklearn.model_selection import GroupShuffleSplit  # noqa: E402

from latih import ACAK, metrik, muat  # noqa: E402

ev = json.loads((FOLDER / "hasil" / "evaluasi_app.json").read_text(encoding="utf-8"))
paket = joblib.load(FOLDER / "model" / ev["file_model"])
X, y, grup, _ = muat()
latih, uji = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=ACAK).split(X, y, grup))
print("baris latih/uji:", len(latih), len(uji))
print("kombinasi jawaban yang muncul di latih DAN uji:", len(set(grup[latih]) & set(grup[uji])))

Xu, yu = X.iloc[uji][paket["fitur"]], y[uji]
skor = paket["model"].predict_proba(Xu)[:, 1]
risiko = paket["kalibrasi"].predict(skor)
h = metrik(yu, skor, paket["ambang_skor"])
h["brier_kalibrasi"] = round(brier_score_loss(yu, risiko), 4)
h["brier_mentah"] = round(brier_score_loss(yu, skor), 4)
print("positif di data uji:", int(yu.sum()), f"({yu.mean() * 100:.2f}%)")
print("rata-rata risiko terkalibrasi di uji:", f"{risiko.mean() * 100:.2f}%")

beda = []
for k in ["roc_auc", "pr_auc", "recall", "precision", "f1", "spesifisitas", "brier_mentah", "brier_kalibrasi"]:
    ok = abs(h[k] - ev["uji"][k]) < 0.0006
    print(f"{k:16s} hitung ulang {h[k]:.4f}  file {ev['uji'][k]:.4f}  {'COCOK' if ok else 'BEDA'}")
    beda += [] if ok else [k]
print("matriks hitung ulang:", h["matriks"], "file:", ev["uji"]["matriks"])
print("ambang risiko di model:", paket["ambang_risiko"], "file:", ev["ambang_risiko"])
print("SEMUA COCOK" if not beda and h["matriks"] == ev["uji"]["matriks"] else f"ADA YANG BEDA: {beda}")
