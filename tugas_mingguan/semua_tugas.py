"""Menjalankan semua task tugas mingguan Vinix7 (Minggu 1-10) pada dataset aslinya.

Angka disimpan ke hasil/minggu.json, grafik ke buku_diabetes/gambar/, supaya buku tidak memakai angka ketikan.
Jalankan dari folder Demo App:  .venv\\Scripts\\python.exe tugas_mingguan\\semua_tugas.py
"""
import json
import sys
import time
import warnings
from datetime import date
from itertools import combinations
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy.cluster.hierarchy import dendrogram, linkage  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.compose import ColumnTransformer  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix, f1_score,  # noqa: E402
                             mean_squared_error, precision_score, r2_score, recall_score, silhouette_score)
from sklearn.model_selection import (GridSearchCV, KFold, RandomizedSearchCV, StratifiedKFold,  # noqa: E402
                                     cross_val_score, train_test_split)
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler  # noqa: E402
from sklearn.tree import DecisionTreeClassifier  # noqa: E402

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
D = HERE / "data"
HASIL = HERE / "hasil"
G = HERE.parent / "buku_diabetes" / "gambar"
G.mkdir(parents=True, exist_ok=True)
HASIL.mkdir(exist_ok=True)
ACAK = 42
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
BIRU, ABU, MERAH = "#1f4e8c", "#9aa5b1", "#b03a2e"
R = {}


def r(x, d=4):
    return round(float(x), d)


def simpan(nama):
    plt.savefig(G / nama, dpi=220, bbox_inches="tight")
    plt.close("all")


def laporan(y_true, y_pred, label):
    rep = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    return {k: {m: r(rep[str(k)][m]) for m in ("precision", "recall", "f1-score")} | {"n": int(rep[str(k)]["support"])}
            for k in label} | {"akurasi": r(rep["accuracy"]), "macro_f1": r(rep["macro avg"]["f1-score"])}


# ------------------------------------------------------------------ Minggu 1: Python murni
def minggu1():
    data = json.loads((D / "transaction_log.json").read_text(encoding="utf-8"))
    cleaned, buang = [], {"harga_null": 0, "harga_negatif": 0, "nama_kosong": 0}
    for t in data:
        harga, nama = t.get("price"), (t.get("item_name") or "").strip()
        if harga is None:
            buang["harga_null"] += 1
        elif harga < 0:
            buang["harga_negatif"] += 1
        elif not nama:
            buang["nama_kosong"] += 1
        else:
            baru = dict(t)
            baru["product_category"] = (t.get("product_category") or "").strip().lower()
            cleaned.append(baru)
    unique_customers = {t["customer_id"] for t in cleaned}
    revenue_per_category = {}
    for t in cleaned:
        k = t["product_category"] or "(kosong)"
        revenue_per_category[k] = revenue_per_category.get(k, 0) + t["price"]
    R["m1"] = {
        "baris_awal": len(data), "baris_bersih": len(cleaned), "buang": buang,
        "variasi_kategori_awal": len({t["product_category"] for t in data}),
        "kategori_bersih": sorted({t["product_category"] for t in cleaned}),
        "kategori_kosong": sum(1 for t in cleaned if not t["product_category"]),
        "pelanggan_unik": len(unique_customers),
        "pendapatan": dict(sorted(revenue_per_category.items(), key=lambda kv: -kv[1])),
    }


# ------------------------------------------------------------------ Minggu 2: logistik
def minggu2():
    df = pd.read_csv(D / "logistics_raw.csv")
    gudang = pd.read_csv(D / "warehouse_data.csv")
    awal = {"baris": len(df), "kolom": df.shape[1], "kosong": {k: int(v) for k, v in df.isna().sum().items() if v},
            "memori_mb": r(df.memory_usage(deep=True).sum() / 1024 ** 2, 2),
            "memori_dangkal_mb": r(df.memory_usage().sum() / 1024 ** 2, 2),
            "layanan": df["layanan"].value_counts().to_dict()}
    df = df[df["layanan"].isin(["Reguler", "Express"])].copy()
    setelah_filter = len(df)
    median_berat = df["berat_paket"].median()
    df["berat_paket"] = df["berat_paket"].fillna(median_berat)
    teks = df.select_dtypes(exclude="number").columns
    df = df.dropna(subset=teks)
    bersih = len(df)
    gab = df.merge(gudang, on="id_gudang", how="left", validate="many_to_one")
    gab["status_keterlambatan"] = np.where(gab["hari_pengiriman"] > gab["estimasi_hari"], "Terlambat", "Tepat Waktu")
    tabel_a = gab.groupby("wilayah")["berat_paket"].mean().round(3)
    tabel_b = pd.crosstab(gab["kota_asal"], gab["status_keterlambatan"])
    R["m2"] = awal | {
        "setelah_filter": setelah_filter, "median_berat": r(median_berat, 2), "bersih": bersih,
        "kosong_akhir": int(gab.isna().sum().sum()), "baris_gabung": len(gab),
        "status": gab["status_keterlambatan"].value_counts().to_dict(),
        "persen_terlambat": r((gab["status_keterlambatan"] == "Terlambat").mean() * 100, 2),
        "tabel_a": tabel_a.to_dict(),
        "tabel_b": {k: {s: int(v) for s, v in row.items()} for k, row in tabel_b.iterrows()},
    }


# ------------------------------------------------------------------ Minggu 3: pipeline data karyawan
def minggu3():
    df = pd.read_csv(D / "client_employee_dataset.csv")
    kosong = {k: int(v) for k, v in df.isna().sum().items() if v}
    df[["Department", "Region"]] = df["Department_Region"].str.split("-", n=1, expand=True)
    df["Join_Year"] = pd.to_datetime(df["Join_Date"], format="%m/%d/%Y").dt.year
    df["Remote_Work"] = df["Remote_Work"].astype(int)
    X = df.drop(columns=["Employee_ID", "First_Name", "Last_Name", "Email", "Phone", "Department_Region", "Join_Date"])
    num, nom = ["Age", "Salary", "Join_Year"], ["Department", "Region", "Status"]
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("ord", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("enc", OrdinalEncoder(categories=[["Poor", "Average", "Good", "Excellent"]]))]),
         ["Performance_Score"]),
        ("nom", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("enc", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), nom),
        ("bin", "passthrough", ["Remote_Work"]),
    ])
    hasil = pre.fit_transform(X)
    R["m3"] = {"baris": len(df), "kolom_awal": int(df.shape[1] - 3), "kosong": kosong,
               "median_age": r(df["Age"].median(), 1), "median_salary": r(df["Salary"].median(), 2),
               "phone_negatif": int((df["Phone"] < 0).sum()), "bentuk": list(hasil.shape),
               "nan_akhir": int(np.isnan(hasil).sum()), "ohe": int(len(pre.named_transformers_["nom"]
                                                                      .named_steps["enc"].get_feature_names_out()))}


# ------------------------------------------------------------------ Minggu 5: sklearn regresi + klasifikasi
def gd_regresi(Xtr, ytr, lr=0.1, epoch=200):
    Xb = np.c_[np.ones(len(Xtr)), Xtr]
    w = np.zeros(Xb.shape[1])
    for _ in range(epoch):
        w -= lr * Xb.T @ (Xb @ w - ytr) / len(ytr)
    return w


def minggu5():
    df = pd.read_csv(D / "Student_Performance.csv")
    df["Status_Kelulusan"] = (df["Performance Index"] >= 75).astype(int)
    fitur = ["Hours Studied", "Previous Scores", "Extracurricular Activities", "Sleep Hours",
             "Sample Question Papers Practiced"]
    num = [c for c in fitur if c != "Extracurricular Activities"]
    pre = lambda: ColumnTransformer([("num", StandardScaler(), num),  # noqa: E731
                                     ("cat", OneHotEncoder(drop="if_binary"), ["Extracurricular Activities"])])
    X = df[fitur]
    # regresi
    Xtr, Xte, ytr, yte = train_test_split(X, df["Performance Index"], test_size=0.2, random_state=ACAK)
    reg = Pipeline([("pre", pre()), ("model", LinearRegression())])
    t0 = time.perf_counter()
    reg.fit(Xtr, ytr)
    t_sk = time.perf_counter() - t0
    pr = reg.predict(Xte)
    # pembanding: gradient descent buatan sendiri (lr 0,1, 200 epoch) pada data dan skala yang sama
    p2 = pre().fit(Xtr)
    t0 = time.perf_counter()
    w = gd_regresi(p2.transform(Xtr), ytr.values)
    t_gd = time.perf_counter() - t0
    pg = np.c_[np.ones(len(Xte)), p2.transform(Xte)] @ w
    cv_r2 = cross_val_score(reg, X, df["Performance Index"], cv=KFold(5, shuffle=True, random_state=ACAK), scoring="r2")
    # klasifikasi
    y = df["Status_Kelulusan"]
    Xtr, Xte, ytr, yte2 = train_test_split(X, y, test_size=0.2, random_state=ACAK, stratify=y)
    clf = Pipeline([("pre", pre()), ("model", LogisticRegression(max_iter=1000))]).fit(Xtr, ytr)
    pc = clf.predict(Xte)
    cm = confusion_matrix(yte2, pc)
    cv_f1 = cross_val_score(clf, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=ACAK), scoring="f1")
    cv_acc = cross_val_score(clf, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=ACAK), scoring="accuracy")
    fig, ax = plt.subplots(figsize=(3.4, 3.0))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=13, color="white" if cm[i, j] > 800 else "black")
    ax.set_xticks([0, 1], ["Tidak lulus", "Lulus"])
    ax.set_yticks([0, 1], ["Tidak lulus", "Lulus"])
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Sebenarnya")
    simpan("m5_cm.png")
    R["m5"] = {
        "reg": {"rmse": r(mean_squared_error(yte, pr) ** 0.5), "r2": r(r2_score(yte, pr)), "detik": r(t_sk, 4),
                "gd_rmse": r(mean_squared_error(yte, pg) ** 0.5), "gd_r2": r(r2_score(yte, pg)), "gd_detik": r(t_gd, 4),
                "cv_r2": [r(v) for v in cv_r2], "cv_r2_rata": r(cv_r2.mean()), "cv_r2_sd": r(cv_r2.std())},
        "clf": laporan(yte2, pc, [0, 1]) | {"cm": cm.tolist(), "cv_f1": [r(v) for v in cv_f1],
                                            "cv_f1_rata": r(cv_f1.mean()), "cv_acc_rata": r(cv_acc.mean())},
    }


# ------------------------------------------------------------------ Minggu 6: multikelas stok
def minggu6():
    df = pd.read_csv(D / "inventory_data_client.csv")
    df.loc[df["Lead_Time"] == 999, "Lead_Time"] = np.nan
    df["Category"] = df["Category"].str.strip().str.title()
    df = df.drop_duplicates().reset_index(drop=True)
    num = ["Stock_Qty", "Daily_Sales", "Lead_Time", "Unit_Price"]
    cat = ["Promo_Status", "Location_Bin", "Category"]
    X, y = df[num + cat], df["Stock_Status"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=ACAK, stratify=y)
    pre = lambda: ColumnTransformer([  # noqa: E731  (imputasi median dihitung dari data latih saja)
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat)])
    # eksperimen kedalaman decision tree
    kedalaman = []
    for d in [None, 4, 6, 8, 12]:
        p = Pipeline([("pre", pre()), ("model", DecisionTreeClassifier(max_depth=d, random_state=ACAK))]).fit(Xtr, ytr)
        kedalaman.append({"max_depth": d or "tanpa batas",
                          "f1_latih": r(f1_score(ytr, p.predict(Xtr), average="macro")),
                          "f1_uji": r(f1_score(yte, p.predict(Xte), average="macro"))})
    model = {
        "Decision Tree": DecisionTreeClassifier(max_depth=6, min_samples_leaf=20, random_state=ACAK),
        "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=10, min_samples_leaf=5,
                                                random_state=ACAK, n_jobs=-1),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=200, learning_rate=0.05, max_depth=3,
                                                        subsample=0.8, random_state=ACAK),
    }
    hasil, pipe = {}, {}
    kelas = ["Aman", "Menipis", "Backorder"]
    for nama, m in model.items():
        p = Pipeline([("pre", pre()), ("model", m)]).fit(Xtr, ytr)
        pipe[nama] = p
        hasil[nama] = laporan(yte, p.predict(Xte), kelas) | {
            "f1_latih": r(f1_score(ytr, p.predict(Xtr), average="macro"))}
    terbaik = max(["Random Forest", "Gradient Boosting"], key=lambda k: hasil[k]["macro_f1"])
    p = pipe[terbaik]
    nama_fitur = [n.split("__", 1)[1] for n in p.named_steps["pre"].get_feature_names_out()]
    imp = pd.Series(p.named_steps["model"].feature_importances_, index=nama_fitur).sort_values(ascending=False)
    lima = imp.head(5)
    fig, ax = plt.subplots(figsize=(5.6, 2.6))
    ax.barh(lima.index[::-1], lima.values[::-1], color=BIRU)
    for i, v in enumerate(lima.values[::-1]):
        ax.text(v + 0.005, i, f"{v:.3f}".replace(".", ","), va="center", fontsize=9)
    ax.set_xlabel("Feature importance")
    ax.spines[["top", "right"]].set_visible(False)
    simpan("m6_fi.png")
    R["m6"] = {"baris": len(df), "kelas": y.value_counts().to_dict(), "uji": len(yte), "kedalaman": kedalaman,
               "model": hasil, "terbaik": terbaik, "lima": {k: r(v) for k, v in lima.items()}}


# ------------------------------------------------------------------ Minggu 7: tuning kopi
def minggu7():
    df = pd.read_csv(D / "qc_coffee.csv")
    X, y = df.drop(columns=["Status_QC"]), df["Status_QC"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=ACAK, stratify=y)
    num = ["Ketinggian_Tanam_mdpl", "Suhu_Roasting_C", "Waktu_Roasting_Menit", "Kelembapan_Persen", "Skor_Cacat"]
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["Jenis_Biji", "Asal_Daerah"])])
    cv = StratifiedKFold(5, shuffle=True, random_state=ACAK)

    def nilai(p):
        pu = p.predict(Xte)
        return {"latih": r(accuracy_score(ytr, p.predict(Xtr))), "uji": r(accuracy_score(yte, pu)),
                "cv": r(cross_val_score(p, Xtr, ytr, cv=cv, scoring="accuracy").mean()),
                "prec_rej": r(precision_score(yte, pu, pos_label="Rejected")),
                "rec_rej": r(recall_score(yte, pu, pos_label="Rejected")),
                "f1_rej": r(f1_score(yte, pu, pos_label="Rejected")),
                "macro_f1": r(f1_score(yte, pu, average="macro"))}

    base = Pipeline([("pre", pre), ("model", RandomForestClassifier(random_state=ACAK))]).fit(Xtr, ytr)
    grid = {"model__n_estimators": [200, 400], "model__max_depth": [4, 6, 8, 12, None],
            "model__min_samples_leaf": [1, 5, 10, 20], "model__max_features": ["sqrt", 0.5],
            "model__class_weight": [None, "balanced"]}
    gs = GridSearchCV(Pipeline([("pre", pre), ("model", RandomForestClassifier(random_state=ACAK))]), grid,
                      cv=cv, scoring="f1_macro", n_jobs=-1).fit(Xtr, ytr)
    R["m7"] = {"baris": len(df), "kelas": y.value_counts().to_dict(), "base": nilai(base),
               "tuned": nilai(gs.best_estimator_), "kombinasi": int(len(gs.cv_results_["params"])),
               "param": {k.replace("model__", ""): v for k, v in gs.best_params_.items()},
               "cv_f1_terbaik": r(gs.best_score_)}


# ------------------------------------------------------------------ Minggu 8: tuning boosting + SHAP
def minggu8():
    import shap
    from catboost import CatBoostClassifier
    df = pd.read_csv(D / "oil_gas_client_dataset.csv")
    df = df.dropna(subset=["rig_loc", "pump_type"]).reset_index(drop=True)
    df.loc[df["vib_hz"] < 0, "vib_hz"] = np.nan
    df["vib_hz"] = df["vib_hz"].fillna(df["vib_hz"].median())
    num, cat = ["rpm", "temp_c", "press_psi", "vib_hz"], ["rig_loc", "pump_type"]
    X, y = df.drop(columns=["is_fail"]), df["is_fail"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=ACAK, stratify=y)
    pre = ColumnTransformer([("num", StandardScaler(), num),
                             ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat)])
    from lightgbm import LGBMClassifier
    from xgboost import XGBClassifier
    bench = {}
    for nm, m in {"XGBoost": XGBClassifier(eval_metric="logloss", random_state=ACAK),
                  "LightGBM": LGBMClassifier(random_state=ACAK, verbose=-1),
                  "CatBoost": CatBoostClassifier(verbose=0, random_state=ACAK)}.items():
        pb = Pipeline([("pre", pre), ("model", m)]).fit(Xtr, ytr).predict(Xte)
        bench[nm] = {"akurasi": r(accuracy_score(yte, pb), 3), "recall": r(recall_score(yte, pb), 3),
                     "f1": r(f1_score(yte, pb), 3)}
    ruang ={"model__depth": [3, 4, 5, 6, 8], "model__learning_rate": [0.01, 0.03, 0.05, 0.1],
             "model__iterations": [300, 500, 800], "model__l2_leaf_reg": [1, 3, 5, 9],
             "model__auto_class_weights": [None, "Balanced", "SqrtBalanced"]}
    rs = RandomizedSearchCV(Pipeline([("pre", pre), ("model", CatBoostClassifier(verbose=0, random_state=ACAK,
                                                                                 thread_count=-1))]),
                            ruang, n_iter=25, cv=StratifiedKFold(5, shuffle=True, random_state=ACAK),
                            scoring="f1", random_state=ACAK, n_jobs=1).fit(Xtr, ytr)
    best = rs.best_estimator_
    pu = best.predict(Xte)
    Xte_t = best.named_steps["pre"].transform(Xte)
    nama = [n.split("__", 1)[1] for n in best.named_steps["pre"].get_feature_names_out()]
    sv = shap.TreeExplainer(best.named_steps["model"]).shap_values(Xte_t)
    rata = pd.Series(np.abs(sv).mean(0), index=nama).sort_values(ascending=False)
    shap.summary_plot(sv, pd.DataFrame(Xte_t, columns=nama), show=False, max_display=8, plot_size=(6.2, 3.6))
    simpan("m8_shap.png")
    arah = {}
    for f in num:
        i = nama.index(f)
        arah[f] = r(np.corrcoef(Xte_t[:, i], sv[:, i])[0, 1], 3)
    R["m8"] = {"baris": len(df), "uji": len(yte), "gagal_uji": int(yte.sum()), "benchmark": bench,
               "param": {k.replace("model__", ""): v for k, v in rs.best_params_.items()},
               "cv_f1": r(rs.best_score_), "akurasi": r(accuracy_score(yte, pu)), "recall": r(recall_score(yte, pu)),
               "precision": r(precision_score(yte, pu)), "f1": r(f1_score(yte, pu)),
               "cm": confusion_matrix(yte, pu).tolist(), "shap": {k: r(v) for k, v in rata.items()}, "arah": arah}


# ------------------------------------------------------------------ Minggu 9: clustering + Apriori
def apriori(keranjang, min_support):
    n = len(keranjang)
    item = sorted({i for k in keranjang for i in k})
    sering, ukuran = {}, 1
    calon = [frozenset([i]) for i in item]
    while calon:
        hit = {c: sum(1 for k in keranjang if c <= k) / n for c in calon}
        lolos = {c: s for c, s in hit.items() if s >= min_support}
        sering.update(lolos)
        ukuran += 1
        dasar = sorted({i for c in lolos for i in c})
        calon = [frozenset(c) for c in combinations(dasar, ukuran)
                 if all(frozenset(s) in lolos for s in combinations(c, ukuran - 1))]
    return sering


def minggu9():
    df = pd.read_csv(D / "client_customer_data.csv")
    df.loc[df["age"] > 100, "age"] = np.nan
    df.loc[df["monthly_spend_idr"] < 0, "monthly_spend_idr"] = np.nan
    df.loc[df["app_usage_time_hrs"] > 200, "app_usage_time_hrs"] = np.nan
    df = df.drop_duplicates(subset="customer_id", keep="first").reset_index(drop=True)
    kol = ["age", "monthly_income_idr", "monthly_spend_idr", "app_usage_time_hrs", "support_tickets_opened",
           "website_visits_per_month", "customer_tenure_months"]
    for c in kol:
        df[c] = df[c].fillna(df[c].median())
    Xp = PCA(n_components=3, random_state=ACAK).fit_transform(StandardScaler().fit_transform(df[kol]))
    ks = list(range(2, 11))
    inersia, sil = [], []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=10, random_state=ACAK).fit(Xp)
        inersia.append(km.inertia_)
        sil.append(silhouette_score(Xp, km.labels_))
    k_sil = ks[int(np.argmax(sil))]
    # Siku kurva inertia ada di K=3 dan dendrogram juga terbelah tiga; silhouette tertinggi di K=2 karena dua
    # kelompok yang terpisah jelas di plot PCA digabung. Dipilih K=3 (silhouette masih 0,48).
    k_opt = 3
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.6))
    a1.plot(ks, inersia, "o-", color=BIRU)
    a1.set_xlabel("Jumlah cluster (K)")
    a1.set_ylabel("Inertia")
    a2.plot(ks, sil, "o-", color=BIRU)
    a1.plot(k_opt, inersia[ks.index(k_opt)], "o", color=MERAH, ms=9)
    a2.plot(k_opt, sil[ks.index(k_opt)], "o", color=MERAH, ms=9)
    a2.set_xlabel("Jumlah cluster (K)")
    a2.set_ylabel("Silhouette score")
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    simpan("m9_elbow.png")
    km = KMeans(n_clusters=k_opt, n_init=10, random_state=ACAK).fit(Xp)
    df["cluster"] = km.labels_
    profil = df.groupby("cluster")[kol].mean()
    urut = profil["monthly_income_idr"].sort_values().index.tolist()
    peta = {lama: baru for baru, lama in enumerate(urut)}
    df["cluster"] = df["cluster"].map(peta)
    profil = df.groupby("cluster")[kol].mean().round(1)
    warna = ["#1f4e8c", "#d68910", "#2e8b57", "#b03a2e", "#7d3c98", "#5d6d7e"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
    for c in range(k_opt):
        m = (df["cluster"] == c).values
        a1.scatter(Xp[m, 0], Xp[m, 1], s=9, color=warna[c], label=f"Cluster {c + 1}")
    a1.set_xlabel("PC1")
    a1.set_ylabel("PC2")
    a1.legend(fontsize=8, frameon=False)
    a1.spines[["top", "right"]].set_visible(False)
    dendrogram(linkage(Xp, method="ward"), truncate_mode="lastp", p=25, ax=a2, color_threshold=None,
               above_threshold_color=ABU, no_labels=True)
    a2.set_ylabel("Jarak (Ward)")
    a2.set_xlabel("Gabungan pelanggan")
    a2.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    simpan("m9_cluster.png")
    # Apriori
    tr = pd.read_csv(D / "transaction_logs_client.csv")
    keranjang = [frozenset(g) for _, g in tr.groupby("order_id")["product_name"]]
    sering = apriori(keranjang, 0.05)
    aturan = []
    for its, sup in sering.items():
        if len(its) < 2:
            continue
        for i in range(1, len(its)):
            for a in combinations(sorted(its), i):
                a = frozenset(a)
                b = its - a
                conf = sup / sering[a]
                aturan.append({"jika": sorted(a), "maka": sorted(b), "support": r(sup), "confidence": r(conf),
                               "lift": r(conf / sering[b])})
    kuat = sorted([x for x in aturan if x["confidence"] >= 0.5], key=lambda x: (-x["lift"], -x["confidence"]))
    beda, dipakai = [], set()  # satu aturan per kombinasi produk, supaya tidak berulang
    for x in kuat:
        kunci = frozenset(x["jika"] + x["maka"])
        if kunci not in dipakai:
            dipakai.add(kunci)
            beda.append(x)
    R["m9"] = {"baris": len(df), "k": ks, "inersia": [r(v, 1) for v in inersia], "silhouette": [r(v) for v in sil],
               "k_opt": k_opt, "k_silhouette": k_sil, "ukuran": df["cluster"].value_counts().sort_index().tolist(),
               "profil": {int(k): v for k, v in profil.T.to_dict().items()},
               "order": len(keranjang), "produk": int(tr["product_name"].nunique()),
               "itemset": len(sering), "aturan": len(aturan), "teratas": beda[:5],
               "dukungan_produk": {next(iter(k)): r(v, 3) for k, v in sering.items() if len(k) == 1}}


# ------------------------------------------------------------------ Minggu 10: MLOps
def minggu10():
    df = pd.read_csv(D / "streaming_platform_dataset.csv")
    y = (df["subscription_action"] == "Downgrade").astype(int)
    num = ["tenure_months", "monthly_watch_hours", "customer_support_calls"]
    cat = ["device_type", "payment_method"]
    Xtr, Xte, ytr, yte = train_test_split(df[num + cat], y, test_size=0.2, random_state=ACAK, stratify=y)
    pipe = Pipeline([
        ("pre", ColumnTransformer([
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
            ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                              ("enc", OneHotEncoder(handle_unknown="ignore"))]), cat)])),
        ("model", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=ACAK))]).fit(Xtr, ytr)
    pu = pipe.predict(Xte)
    nama = HASIL / f"downgrade_pipeline_v1_{date.today():%Y%m%d}.pkl"
    joblib.dump(pipe, nama)
    lagi = joblib.load(nama)
    R["m10"] = {"baris": len(df), "aksi": df["subscription_action"].value_counts().to_dict(),
                "persen_downgrade": r(y.mean() * 100, 2), "uji": len(yte), "downgrade_uji": int(yte.sum()),
                "laporan": laporan(yte, pu, [0, 1]), "cm": confusion_matrix(yte, pu).tolist(),
                "akurasi_tebak_semua_tidak": r(1 - yte.mean()), "file": nama.name,
                "ukuran_kb": r(nama.stat().st_size / 1024, 1),
                "hasil_sama_setelah_dimuat": bool((lagi.predict(Xte) == pu).all())}


if __name__ == "__main__":
    semua = (minggu1, minggu2, minggu3, minggu5, minggu6, minggu7, minggu8, minggu9, minggu10)
    pilih = sys.argv[1:]  # contoh: python semua_tugas.py 9 10  -> hanya menjalankan minggu 9 dan 10
    if pilih and (HASIL / "minggu.json").exists():
        R.update(json.loads((HASIL / "minggu.json").read_text(encoding="utf-8")))
    for f in semua:
        if pilih and f.__name__.removeprefix("minggu") not in pilih:
            continue
        t0 = time.perf_counter()
        f()
        print(f.__name__, f"{time.perf_counter() - t0:.1f} s", flush=True)
    (HASIL / "minggu.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("tersimpan:", HASIL / "minggu.json")
