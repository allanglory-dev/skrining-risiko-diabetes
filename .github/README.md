# Skrining Risiko Diabetes dengan LightGBM dan SHAP

Kode Kerja Praktik saya di PT Vinix Seven Aurum (MSIB Batch 5, divisi Python Machine Learning/AI), Periode
18 Agustus – 30 Desember 2026.

Allan Glory Krisrodemar, D3 PJJ Teknik Informatika, Politeknik Elektronika Negeri Surabaya.

## Isi

| Folder | Isi |
|---|---|
| [`diabetes/`](../diabetes) | Final project: aplikasi web (FastAPI + React + PostgreSQL) untuk skrining risiko diabetes atau pradiabetes dari 17 pertanyaan. Model LightGBM dengan kalibrasi isotonik, penjelasan per pengguna dengan SHAP. Data: CDC Diabetes Health Indicators (UCI id 891). |
| [`tugas_mingguan/`](../tugas_mingguan) | Skrip `semua_tugas.py` yang menjalankan ulang tugas mingguan Minggu 1–10 (pembersihan data, encoding, regresi, klasifikasi, tuning, boosting dan SHAP, PCA, K-Means, Apriori, ekspor pipeline). |

Aplikasi ini **bukan alat diagnosis**. Diagnosis diabetes hanya bisa lewat pemeriksaan gula darah.

## Menjalankan aplikasi

```powershell
pip install -r requirements.txt
cd diabetes/web; npm install; npm run build; cd ..
uvicorn api.main:app --port 8000
```

Database PostgreSQL perlu disiapkan dulu; langkahnya ada di [`diabetes/README.md`](../diabetes/README.md#menjalankan).

Penjelasan data, cara kerja, hasil, dan keterbatasan model ada di [`diabetes/README.md`](../diabetes/README.md).

## Menjalankan tugas mingguan

```powershell
python tugas_mingguan/semua_tugas.py        # semua minggu
python tugas_mingguan/semua_tugas.py 9 10   # minggu tertentu saja
```

Angka hasilnya disimpan di `tugas_mingguan/hasil/minggu.json`.
