# Cek Risiko Diabetes

Aplikasi web untuk **skrining** risiko diabetes atau pradiabetes. Pengguna menjawab 17 pertanyaan seputar data diri, riwayat kesehatan, dan kebiasaan. Aplikasi lalu menampilkan:

1. perkiraan risiko dalam persen;
2. saran: perlu cek gula darah atau belum;
3. faktor yang paling memengaruhi hasil orang itu.

Aplikasi ini **bukan alat diagnosis**. Diagnosis diabetes hanya bisa lewat pemeriksaan gula darah.

Judul KP: *Pengembangan Aplikasi Web Skrining Risiko Diabetes Menggunakan LightGBM dan SHAP pada Program Magang di PT Vinix Seven Aurum*. Judul ini belum disetujui Dospem.

## Menjalankan

Butuh Python 3.13, Node.js, dan PostgreSQL. Database lokal dibuat sekali di folder `.pgdata` (port 5433, hanya bisa diakses dari komputer sendiri):

```powershell
initdb -D ..\.pgdata -U postgres --auth=trust -E UTF8 --no-locale
# tambahkan "port = 5433" ke ..\.pgdata\postgresql.conf
pg_ctl -D ..\.pgdata -l ..\.pgdata.log start
psql -h localhost -p 5433 -U postgres -c "CREATE DATABASE skrining_diabetes;"
psql -h localhost -p 5433 -U postgres -c "CREATE DATABASE skrining_diabetes_uji;"   # untuk pytest
```

Lalu:

```powershell
cd web; npm install; npm run build; cd ..
uvicorn api.main:app --port 8000      # buka http://localhost:8000
python -m pytest tests                # uji API (butuh database skrining_diabetes_uji)
```

Alamat database bisa diganti dengan variabel lingkungan `DATABASE_URL`. Dokumentasi API otomatis ada di http://localhost:8000/docs.

| Endpoint | Fungsi |
|---|---|
| `POST /api/skrining` | hitung risiko dari 18 isian, simpan ke PostgreSQL |
| `GET /api/skrining` | riwayat milik browser ini (header `X-Perangkat`) |
| `GET /api/skrining/{id}` | detail satu hasil |
| `DELETE /api/skrining/{id}` | hapus satu hasil |
| `GET /api/model` | angka evaluasi model untuk halaman Edukasi |

Riwayat tidak memakai akun. Browser membuat id acak sekali dan mengirimnya di header `X-Perangkat`; tabel `skrining` tidak menyimpan nama atau kontak.

## Data

- **Nama:** CDC Diabetes Health Indicators, UCI Machine Learning Repository id 891 (DOI 10.24432/C53919). File: `data/cdc_diabetes_uci891.csv`. File ini tidak disimpan di repositori; unduh dulu dengan `python unduh_data.py`.
- **Asal:** survei kesehatan telepon BRFSS dari CDC, Amerika Serikat. Isinya jawaban responden sendiri, bukan hasil lab.
- **Ukuran:** 253.680 baris, 21 fitur, tidak ada nilai kosong.
- **Label `Diabetes_binary`:** 1 = pradiabetes atau diabetes, 0 = tidak. Sebanyak 13,93% data berlabel 1.
- **Duplikat:** 24.206 baris punya jawaban yang persis sama dengan baris lain.
- **Tahun survei:** tautan di UCI mengarah ke BRFSS 2014, sedangkan Kaggle dan PLOS ONE (2025) menyebut 2015. Detailnya ada di `catatan_riset.md`.

## Cara kerja

| Tahap | File | Isi |
|---|---|---|
| Cek data | `cek_data.py` | Jumlah baris, nilai kosong, duplikat, proporsi label → `hasil/cek_data.json` |
| Bandingkan model | `latih.py` | Regresi logistik, random forest, XGBoost, LightGBM; semua 21 fitur → `hasil/evaluasi.json` |
| Model aplikasi | `model_app.py` | LightGBM dengan 17 fitur, kalibrasi isotonik, ambang skrining, grafik → `hasil/evaluasi_app.json`, `hasil/grafik/` |
| Backend | `api/` (FastAPI), `fitur.py` | API prediksi: validasi isian, risiko terkalibrasi, faktor SHAP, riwayat di PostgreSQL |
| Frontend | `web/` (React, Vite, Tailwind CSS) | Beranda, formulir 3 langkah, hasil, riwayat, edukasi |
| Uji API | `tests/test_api.py` | 18 uji pytest pada database uji terpisah |
| Cek ulang | `cek_ulang.py` | Menghitung ulang angka uji dari model tersimpan dan membandingkannya dengan file hasil |

Keputusan penting:

- **Data dibagi per kombinasi jawaban.** Pembagiannya 80/20 dengan GroupShuffleSplit. Jawaban yang persis sama tidak boleh muncul di data latih dan data uji sekaligus, dan `cek_ulang.py` sudah memastikan tumpangannya 0.
- **Model dipilih lewat validasi silang 5 lipatan di data latih saja.** Data uji (50.740 baris) dipakai sekali, di akhir.
- **Empat fitur khas Amerika tidak dipakai:** pendapatan, pendidikan, asuransi, dan batal ke dokter karena biaya.
- **Skor dikalibrasi dengan regresi isotonik.** Tujuannya supaya "risiko 30%" benar-benar mendekati 30 dari 100 orang.
- **Ambang skrining dipilih supaya sekitar 80% penderita tertangkap.** Ambangnya dipilih dari validasi silang, bukan dari data uji.

## Hasil di data uji

Semua angka di bawah berasal dari `hasil/evaluasi_app.json` dan sudah dicek ulang dengan `cek_ulang.py`.

| Ukuran | Nilai |
|---|---|
| ROC-AUC | 0,829 |
| Recall (penderita yang tertangkap) | 80,4% (5.677 dari 7.062) |
| Presisi (yang ditandai dan memang penderita) | 30,2% |
| Spesifisitas (orang sehat yang tidak ditandai) | 70,0% |
| Batas skrining | risiko 13,4% |
| Brier score sebelum → sesudah kalibrasi | 0,174 → 0,097 |

Hasil validasi silang 4 model (ROC-AUC, 21 fitur): regresi logistik 0,823, random forest 0,828, XGBoost 0,829, LightGBM 0,830. Selisih antarmodel kecil. Ini sejalan dengan temuan Nusinovici dkk. (2020) bahwa regresi logistik sering setara model ML.

## Keterbatasan

- Datanya dari Amerika Serikat dan berupa jawaban survei. Model ini belum diuji pada orang Indonesia.
- Riwayat keluarga, kadar gula darah, dan lingkar pinggang tidak ada di data.
- Beberapa pola di data terbalik dari sebab-akibat. Contohnya, peminum alkohol berat dan orang yang belum cek kolesterol tampak berisiko lebih rendah. Aplikasi tidak pernah menampilkan dua faktor ini sebagai "menurunkan risiko".
- Label BMI di aplikasi memakai batas internasional WHO. Untuk BMI 23–25, aplikasi menambahkan catatan dari WHO Expert Consultation (2004) tentang orang Asia.

## Melatih ulang

Model yang sudah dilatih ada di folder `model/`, jadi aplikasi bisa langsung dijalankan. Untuk mengulang dari awal, jalankan berurutan: `python unduh_data.py`, `python cek_data.py`, `python latih.py`, `python tuning.py`, `python model_app.py`, `python cek_ulang.py`.

Rujukan dan status pengecekan tiap sumber ada di `catatan_riset.md`.
