"""Model LightGBM untuk aplikasi web: fitur yang bisa diisi orang Indonesia, risiko terkalibrasi, dan grafik.

Bedanya dengan latih.py (perbandingan 4 model, semua 21 fitur):
  - Empat fitur yang konteksnya khas Amerika Serikat dikeluarkan: pendapatan (kategori dolar AS),
    pendidikan (kategori sekolah AS), punya asuransi kesehatan, dan batal ke dokter karena biaya.
    Penurunan ROC-AUC-nya diukur dan dilaporkan.
  - Skor LightGBM (dilatih dengan pembobotan kelas) dikalibrasi dengan regresi isotonik yang dipasang
    pada prediksi validasi silang, supaya angka "risiko 30%" mendekati proporsi sebenarnya di data.
  - Ambang tetap dipilih dari validasi silang untuk recall >= 80%.

Pemakaian: python model_app.py
"""
import json
from datetime import date

import joblib
import lightgbm as lgb
import matplotlib
import numpy as np
import shap
from sklearn.calibration import calibration_curve
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss, precision_recall_curve, roc_auc_score, roc_curve
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold

from fitur import NAMA
from latih import ACAK, HASIL, MODEL, TARGET_RECALL, ambang_untuk_recall, metrik, muat

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KELUAR = ["Income", "Education", "AnyHealthcare", "NoDocbcCost"]
GRAFIK = HASIL / "grafik"


PARAM_AWAL = {"n_estimators": 600, "learning_rate": 0.03, "num_leaves": 31, "min_child_samples": 50,
              "subsample": 0.8, "colsample_bytree": 0.8}


def param_lgbm():
    """Parameter hasil tuning.py jika lolos aturan keputusannya, selain itu parameter awal."""
    f = HASIL / "tuning.json"
    if f.exists():
        t = json.loads(f.read_text(encoding="utf-8"))
        if t["dipakai"]:
            return t["terbaik"]["param"]
    return PARAM_AWAL


def buat_lgbm():
    return lgb.LGBMClassifier(**param_lgbm(), subsample_freq=1, is_unbalance=True, random_state=ACAK, verbose=-1)


def oof_auc(X, y, lipat):
    oof = np.zeros(len(y))
    for a, b in lipat:
        oof[b] = buat_lgbm().fit(X.iloc[a], y[a]).predict_proba(X.iloc[b])[:, 1]
    return oof


def main():
    GRAFIK.mkdir(parents=True, exist_ok=True)
    X, y, grup, fitur_semua = muat()
    latih, uji = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=ACAK).split(X, y, grup))
    fitur = [f for f in fitur_semua if f not in KELUAR]
    Xl, yl, gl, Xu, yu = X.iloc[latih], y[latih], grup[latih], X.iloc[uji], y[uji]
    lipat = list(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=ACAK).split(Xl, yl, gl))

    oof_penuh = oof_auc(Xl, yl, lipat)
    oof = oof_auc(Xl[fitur], yl, lipat)
    print(f"ROC-AUC validasi silang: 21 fitur {roc_auc_score(yl, oof_penuh):.4f}, "
          f"{len(fitur)} fitur {roc_auc_score(yl, oof):.4f}")

    kal = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(oof, yl)
    ambang = ambang_untuk_recall(yl, oof, TARGET_RECALL)
    model = buat_lgbm().fit(Xl[fitur], yl)
    mentah = model.predict_proba(Xu[fitur])[:, 1]
    risiko = kal.predict(mentah)
    hasil = metrik(yu, mentah, ambang)
    hasil["brier_mentah"] = round(brier_score_loss(yu, mentah), 4)
    hasil["brier_kalibrasi"] = round(brier_score_loss(yu, risiko), 4)
    ambang_risiko = float(kal.predict([ambang])[0])
    print(f"ambang skor {ambang:.3f} = risiko terkalibrasi {ambang_risiko * 100:.1f}%")
    print("UJI:", json.dumps(hasil))

    # penjelasan global (SHAP) pada 3.000 sampel uji
    penjelas = shap.TreeExplainer(model)
    sampel = Xu[fitur].sample(3000, random_state=ACAK)
    nilai = penjelas.shap_values(sampel)
    nilai = nilai[1] if isinstance(nilai, list) else nilai
    pengaruh = dict(sorted(zip(fitur, np.abs(nilai).mean(0).round(4).tolist()), key=lambda t: -t[1]))
    print("rata-rata |SHAP|:", pengaruh)

    nama_file = f"diabetes_app_lgbm_{date.today():%Y%m%d}.joblib"
    joblib.dump({"model": model, "kalibrasi": kal, "fitur": fitur, "ambang_skor": ambang,
                 "ambang_risiko": ambang_risiko, "prevalensi_latih": float(yl.mean())}, MODEL / nama_file)
    (HASIL / "evaluasi_app.json").write_text(json.dumps({
        "file_model": nama_file, "fitur": fitur, "fitur_dikeluarkan": KELUAR,
        "roc_auc_cv_21_fitur": round(roc_auc_score(yl, oof_penuh), 4),
        "roc_auc_cv_app": round(roc_auc_score(yl, oof), 4),
        "ambang_skor": round(ambang, 4), "ambang_risiko": round(ambang_risiko, 4),
        "jumlah_uji": int(len(yu)), "uji": hasil, "shap_rata_abs": pengaruh,
    }, indent=1), encoding="utf-8")

    # grafik untuk buku
    plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
    fpr, tpr, _ = roc_curve(yu, mentah)
    plt.figure(figsize=(4.5, 4))
    plt.plot(fpr, tpr, color="black", label=f"LightGBM (AUC {hasil['roc_auc']:.3f})")
    plt.plot([0, 1], [0, 1], "--", color="grey", label="Tebakan acak")
    plt.xlabel("False positive rate (1 - spesifisitas)"), plt.ylabel("True positive rate (recall)")
    plt.legend(loc="lower right"), plt.tight_layout(), plt.savefig(GRAFIK / "roc.png", dpi=200), plt.close()

    pr, rc, _ = precision_recall_curve(yu, mentah)
    plt.figure(figsize=(4.5, 4))
    plt.plot(rc, pr, color="black", label=f"LightGBM (AP {hasil['pr_auc']:.3f})")
    plt.axhline(yu.mean(), ls="--", color="grey", label=f"Proporsi positif ({yu.mean():.3f})")
    plt.scatter([hasil["recall"]], [hasil["precision"]], color="black", zorder=3, label="Ambang terpilih")
    plt.xlabel("Recall"), plt.ylabel("Precision"), plt.legend()
    plt.tight_layout(), plt.savefig(GRAFIK / "pr.png", dpi=200), plt.close()

    plt.figure(figsize=(4.5, 4))
    for p, gaya, label in [(mentah, ":", "Skor mentah"), (risiko, "-", "Setelah kalibrasi isotonik")]:
        nyata, tebak = calibration_curve(yu, p, n_bins=10, strategy="quantile")
        plt.plot(tebak, nyata, gaya, marker="o", color="black", label=label)
    plt.plot([0, 1], [0, 1], "--", color="grey", label="Kalibrasi sempurna")
    plt.xlabel("Risiko yang ditebak model"), plt.ylabel("Proporsi diabetes sebenarnya")
    plt.legend(), plt.tight_layout(), plt.savefig(GRAFIK / "kalibrasi.png", dpi=200), plt.close()

    plt.figure()
    shap.summary_plot(nilai, sampel, feature_names=[NAMA[f] for f in fitur], show=False, max_display=13)
    plt.tight_layout(), plt.savefig(GRAFIK / "shap.png", dpi=200, bbox_inches="tight"), plt.close()

    m = hasil["matriks"]
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    tabel = np.array([[m["tn"], m["fp"]], [m["fn"], m["tp"]]])
    ax.imshow(tabel, cmap="Greys", alpha=0.35)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{tabel[i, j]:,}".replace(",", "."), ha="center", va="center", fontsize=13)
    ax.set_xticks([0, 1], ["Tidak berisiko", "Berisiko"]), ax.set_yticks([0, 1], ["Tidak", "Diabetes/\npradiabetes"])
    ax.set_xlabel("Prediksi model"), ax.set_ylabel("Label sebenarnya")
    plt.tight_layout(), plt.savefig(GRAFIK / "matriks.png", dpi=200), plt.close()
    print("grafik di", GRAFIK)


if __name__ == "__main__":
    main()
