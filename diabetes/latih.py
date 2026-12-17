"""Melatih dan membandingkan model prediksi risiko diabetes/pradiabetes dari data CDC (UCI id 891).

Langkah:
  1. Bagi data 80/20 per KOMBINASI JAWABAN (GroupShuffleSplit). Banyak responden punya jawaban persis sama;
     kalau dibagi acak biasa, jawaban yang sama bisa muncul di data latih dan data uji sekaligus.
  2. Bandingkan 4 model dengan validasi silang 5 lipatan (StratifiedGroupKFold) di data latih saja.
  3. Model terbaik dilatih ulang di seluruh data latih. Ambang keputusan dipilih dari prediksi validasi silang
     (bukan dari data uji) supaya recall kelas diabetes minimal 80%, karena ini alat skrining:
     lebih baik banyak orang disarankan cek gula darah daripada penderita terlewat.
  4. Data uji dipakai SEKALI di akhir.

Pemakaian: python latih.py
"""
import json
import time
from datetime import date
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

FOLDER = Path(__file__).parent
HASIL = FOLDER / "hasil"
MODEL = FOLDER / "model"
ACAK = 42
TARGET_RECALL = 0.80


def muat():
    df = pd.read_csv(FOLDER / "data" / "cdc_diabetes_uci891.csv")
    fitur = [c for c in df.columns if c not in ("ID", "Diabetes_binary")]
    grup = pd.util.hash_pandas_object(df[fitur], index=False).values
    return df[fitur], df["Diabetes_binary"].values, grup, fitur


def calon_model(rasio):
    return {
        "Regresi logistik": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")),
        "Random forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=20, class_weight="balanced",
                                                n_jobs=-1, random_state=ACAK),
        "XGBoost": XGBClassifier(n_estimators=500, learning_rate=0.05, max_depth=5, subsample=0.8,
                                 colsample_bytree=0.8, scale_pos_weight=rasio, eval_metric="logloss",
                                 n_jobs=-1, random_state=ACAK),
        "LightGBM": lgb.LGBMClassifier(n_estimators=600, learning_rate=0.03, num_leaves=31, min_child_samples=50,
                                       subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                                       is_unbalance=True, random_state=ACAK, verbose=-1),
    }


def metrik(y, p, ambang):
    yh = (p >= ambang).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, yh).ravel()
    return {
        "roc_auc": round(roc_auc_score(y, p), 4),
        "pr_auc": round(average_precision_score(y, p), 4),
        "recall": round(recall_score(y, yh), 4),
        "precision": round(precision_score(y, yh), 4),
        "f1": round(f1_score(y, yh), 4),
        "spesifisitas": round(tn / (tn + fp), 4),
        "matriks": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def ambang_untuk_recall(y, p, target):
    """Ambang tertinggi yang masih memberi recall >= target."""
    urut = np.sort(p[y == 1])
    k = int(np.floor((1 - target) * len(urut)))
    return float(urut[k])


def main():
    HASIL.mkdir(exist_ok=True)
    MODEL.mkdir(exist_ok=True)
    X, y, grup, fitur = muat()
    latih, uji = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=ACAK).split(X, y, grup))
    Xl, yl, gl = X.iloc[latih], y[latih], grup[latih]
    Xu, yu = X.iloc[uji], y[uji]
    assert not set(gl) & set(grup[uji]), "ada kombinasi jawaban yang bocor ke data uji"
    rasio = float((yl == 0).sum() / (yl == 1).sum())
    print(f"latih {len(Xl)} baris ({yl.mean() * 100:.1f}% positif), uji {len(Xu)} baris ({yu.mean() * 100:.1f}% positif)")

    lipat = list(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=ACAK).split(Xl, yl, gl))
    banding, oof_semua = {}, {}
    for nama, model in calon_model(rasio).items():
        mulai = time.time()
        oof = np.zeros(len(yl))
        auc = []
        for a, b in lipat:
            model.fit(Xl.iloc[a], yl[a])
            oof[b] = model.predict_proba(Xl.iloc[b])[:, 1]
            auc.append(roc_auc_score(yl[b], oof[b]))
        oof_semua[nama] = oof
        amb = ambang_untuk_recall(yl, oof, TARGET_RECALL)
        m = metrik(yl, oof, amb)
        banding[nama] = {"roc_auc_rata": round(float(np.mean(auc)), 4), "roc_auc_sd": round(float(np.std(auc)), 4),
                         "pr_auc": m["pr_auc"], "precision_pada_recall_80": m["precision"],
                         "spesifisitas_pada_recall_80": m["spesifisitas"], "detik": round(time.time() - mulai)}
        print(f"{nama:17s} ROC-AUC {np.mean(auc):.4f} ± {np.std(auc):.4f}  PR-AUC {m['pr_auc']:.4f}  "
              f"precision@recall80 {m['precision']:.3f}  ({time.time() - mulai:.0f} dtk)")

    terbaik = max(banding, key=lambda n: banding[n]["pr_auc"])
    ambang = ambang_untuk_recall(yl, oof_semua[terbaik], TARGET_RECALL)
    model = calon_model(rasio)[terbaik].fit(Xl, yl)
    pu = model.predict_proba(Xu)[:, 1]
    hasil_uji = metrik(yu, pu, ambang)
    hasil_uji["ambang_05"] = metrik(yu, pu, 0.5)
    hasil_uji["brier"] = round(brier_score_loss(yu, pu), 4)
    print(f"\nterbaik: {terbaik}, ambang {ambang:.3f} (dari validasi silang)")
    print("UJI:", json.dumps({k: v for k, v in hasil_uji.items() if k != "ambang_05"}))

    nama_file = f"diabetes_{terbaik.lower().replace(' ', '_')}_{date.today():%Y%m%d}.joblib"
    joblib.dump(model, MODEL / nama_file)
    np.savez_compressed(HASIL / "prediksi_uji.npz", p=pu, y=yu, idx=uji)
    (HASIL / "evaluasi.json").write_text(json.dumps({
        "data": "CDC Diabetes Health Indicators (UCI id 891), 253.680 responden BRFSS",
        "label": "1 = pradiabetes atau diabetes, 0 = tidak",
        "pembagian": "GroupShuffleSplit 80/20 per kombinasi jawaban, acak 42",
        "jumlah_latih": int(len(Xl)), "jumlah_uji": int(len(Xu)),
        "validasi_silang": banding, "model_terpilih": terbaik, "file_model": nama_file,
        "dasar_pemilihan": "PR-AUC validasi silang tertinggi",
        "ambang": round(ambang, 4), "target_recall": TARGET_RECALL, "uji": hasil_uji, "fitur": fitur,
    }, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
