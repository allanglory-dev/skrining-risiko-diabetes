"""Tuning hyperparameter LightGBM untuk model aplikasi (17 fitur) dengan random search.

Aturan supaya data uji tetap bersih:
  - Pencarian hanya memakai data latih (pembagian GroupShuffleSplit yang sama dengan latih.py).
  - Setiap kombinasi parameter dinilai dengan validasi silang 5 lipatan per kombinasi jawaban
    (StratifiedGroupKFold, lipatan yang sama dengan model_app.py), dengan ROC-AUC sebagai ukuran utama.
  - Aturan keputusan ditulis sebelum pencarian dijalankan: parameter hasil tuning dipakai hanya jika ROC-AUC
    validasi silangnya naik minimal 0,001 dibanding parameter awal. Kalau tidak, parameter awal tetap dipakai.

Hasil: hasil/tuning.json, dibaca oleh model_app.py.
Pemakaian: python tuning.py
"""
import json
import time

import lightgbm as lgb
import numpy as np
from scipy.stats import loguniform, randint, uniform
from sklearn.model_selection import GroupShuffleSplit, RandomizedSearchCV, StratifiedGroupKFold

from latih import ACAK, HASIL, muat
from model_app import KELUAR, PARAM_AWAL

JUMLAH_COBA = 40
BATAS_NAIK = 0.001

RUANG = {
    "n_estimators": randint(200, 1500),
    "learning_rate": loguniform(0.01, 0.1),
    "num_leaves": randint(8, 128),
    "min_child_samples": randint(20, 400),
    "subsample": uniform(0.6, 0.4),
    "colsample_bytree": uniform(0.5, 0.5),
    "reg_lambda": loguniform(1e-3, 10),
}


def main():
    X, y, grup, fitur_semua = muat()
    latih, _ = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=ACAK).split(X, y, grup))
    fitur = [f for f in fitur_semua if f not in KELUAR]
    Xl, yl, gl = X.iloc[latih][fitur], y[latih], grup[latih]
    lipat = list(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=ACAK).split(Xl, yl, gl))
    skor = {"roc_auc": "roc_auc", "pr_auc": "average_precision"}
    dasar = lgb.LGBMClassifier(subsample_freq=1, is_unbalance=True, random_state=ACAK, verbose=-1)

    mulai = time.time()
    awal = RandomizedSearchCV(dasar, {k: [v] for k, v in PARAM_AWAL.items()}, n_iter=1, scoring=skor,
                              refit=False, cv=lipat, random_state=ACAK).fit(Xl, yl)
    cari = RandomizedSearchCV(dasar, RUANG, n_iter=JUMLAH_COBA, scoring=skor, refit=False, cv=lipat,
                              random_state=ACAK, verbose=1).fit(Xl, yl)
    detik = round(time.time() - mulai)

    def ringkas(hasil, i):
        return {"param": {k: (round(float(v), 4) if isinstance(v, float) else int(v))
                          for k, v in hasil.cv_results_["params"][i].items()},
                "roc_auc": round(float(hasil.cv_results_["mean_test_roc_auc"][i]), 4),
                "roc_auc_sd": round(float(hasil.cv_results_["std_test_roc_auc"][i]), 4),
                "pr_auc": round(float(hasil.cv_results_["mean_test_pr_auc"][i]), 4)}

    r_awal = ringkas(awal, 0)
    urut = np.argsort(-cari.cv_results_["mean_test_roc_auc"])
    semua = [ringkas(cari, i) for i in urut]
    terbaik = semua[0]
    naik = round(terbaik["roc_auc"] - r_awal["roc_auc"], 4)
    dipakai = naik >= BATAS_NAIK
    print(f"awal  ROC-AUC {r_awal['roc_auc']:.4f}  PR-AUC {r_awal['pr_auc']:.4f}")
    print(f"tuning ROC-AUC {terbaik['roc_auc']:.4f}  PR-AUC {terbaik['pr_auc']:.4f}  naik {naik:+.4f}")
    print("dipakai:", dipakai, terbaik["param"])
    print(f"{detik} detik")

    (HASIL / "tuning.json").write_text(json.dumps({
        "metode": f"RandomizedSearchCV, {JUMLAH_COBA} kombinasi, validasi silang 5 lipatan per kombinasi jawaban "
                  "(StratifiedGroupKFold) di data latih",
        "ruang": {"n_estimators": "200–1499", "learning_rate": "0,01–0,1 (log)", "num_leaves": "8–127",
                  "min_child_samples": "20–399", "subsample": "0,6–1,0", "colsample_bytree": "0,5–1,0",
                  "reg_lambda": "0,001–10 (log)"},
        "aturan": f"dipakai jika ROC-AUC validasi silang naik >= {BATAS_NAIK}",
        "awal": r_awal, "terbaik": terbaik, "naik_roc_auc": naik, "dipakai": bool(dipakai),
        "lima_teratas": semua[:5], "jumlah_coba": JUMLAH_COBA, "detik": detik,
    }, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
