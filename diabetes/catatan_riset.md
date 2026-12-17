# Catatan riset proyek skrining risiko diabetes

Dicek 16 Desember 2026. Tiap poin ditandai:
- **[dicek]** = sudah kubaca langsung di sumber aslinya.
- **[belum dicek]** = baru dari hasil pencarian atau ingatan; cek dulu sebelum dikutip di buku.

---

## 1. Asal data

- **[dicek]** UCI Machine Learning Repository, dataset id 891, "CDC Diabetes Health Indicators", DOI 10.24432/C53919. Halaman UCI menulis sitasinya: *CDC Diabetes Health Indicators [Dataset]. (2017). UCI Machine Learning Repository.*
- **[dicek]** Data berisi 253.680 baris dan 21 fitur. Label `Diabetes_binary`: 0 = tidak diabetes, 1 = pradiabetes atau diabetes. Preprocessing yang disebut UCI hanya "bucketing of age". Tidak ada nilai kosong.
- **[dicek]** Di bagian lisensi, UCI hanya menulis "See linked dataset for licensing information". UCI sendiri tidak mencantumkan lisensi.
- **Tahun survei tidak konsisten. Jangan tulis satu tahun tanpa catatan.**
  - **[dicek]** Tautan data di halaman UCI mengarah ke halaman BRFSS **2014**.
  - **[dicek]** Majcherek dkk. (2025) menyebut data 253.680 baris ini berasal dari BRFSS **2015** versi Kaggle.
  - **[belum dicek]** Kaggle (Alex Teboul, "Diabetes Health Indicators Dataset") menyebutnya "cleaned BRFSS 2015". Halaman Kaggle tidak bisa dibaca otomatis; buka sendiri di browser.
  - Saran penulisan di buku: "data BRFSS (CDC) yang telah dibersihkan dan dipublikasikan ulang di UCI Machine Learning Repository (id 891)". Tahun 2015 boleh ditulis dengan rujukan ke Kaggle atau Majcherek dkk.
- **[dicek]** Deskripsi UCI menulis "The 35 features", padahal datanya punya 21 fitur. Angka 35 jangan dikutip.
- **[dicek]** BRFSS adalah survei telepon. Jawabannya *self-report* (dilaporkan sendiri oleh responden), bukan hasil lab. Ini juga disebut sebagai keterbatasan oleh Majcherek dkk.

## 2. Penelitian terdahulu (bahan Bab II)

| Penelitian | Data | Hasil | Catatan untuk kita |
|---|---|---|---|
| **Erlin dkk. (2022)**, JNTETI 11(2):88–96 **[dicek, PDF dari user]** | Pima Indians, 768 pasien perempuan, ada glukosa lab | Regresi logistik + SMOTE + grid search, akurasi 82% | Ada data lab, jadi angkanya tidak bisa dibandingkan langsung. Definisi FP/FN di artikel ini tertukar. |
| **Xie dkk. (2019)**, *Preventing Chronic Disease* 16:190109, doi 10.5888/pcd16.190109 **[dicek, abstrak di cdc.gov]** | BRFSS 2014, 138.146 responden (20.467 diabetes tipe 2) | 8 model; AUC 0,7182–0,7949; terbaik neural network (0,7949); sensitivitas tertinggi decision tree (51,6%) | Pembanding paling adil karena sama-sama data survei BRFSS. AUC kita 0,829, tapi labelnya beda (kita gabung pradiabetes), jadi sebut "sejalan", bukan "lebih baik". Mereka juga menemukan orang yang check-up kurang dari 1 tahun sekali justru lebih berisiko (aOR 2,31), mirip pola "cek kolesterol" di data kita. |
| **Majcherek, Ciesielski, Sobczak (2025)**, *PLOS ONE* 20(9):e0328655, doi 10.1371/journal.pone.0328655 **[dicek]** | Dataset yang **sama persis** (253.680 baris) | 18 model; Extra Trees akurasi 0,96, "AUC 0,99". LightGBM 0,74/0,75 dan regresi logistik 0,72/0,73 setelah oversampling (ROS/SMOTE/ADASYN) | Lihat catatan kebocoran di bawah tabel. |
| **Nusinovici dkk. (2020)**, *J. Clin. Epidemiol.* 122:56–69, doi 10.1016/j.jclinepi.2020.03.002 **[dicek, abstrak PubMed]** | Kohort 6.762 orang dewasa Asia, prediksi 6 tahun | Untuk diabetes, AUC tertinggi justru regresi logistik (0,768); selisih dengan model ML < 1% dan tidak signifikan | Mendukung temuan kita: regresi logistik 0,823 vs LightGBM 0,830. |
| **Rokhman dkk. (2022)**, *PLOS ONE* 17(7):e0269853 **[dicek]** | 1.403 orang dewasa Indonesia; kuesioner FINDRISC versi Bahasa Indonesia | AUC 0,73 untuk DM tipe 2 yang belum terdiagnosis (cut-off ≥9: sensitivitas 63,0%, spesifisitas 67,3%); AUC 0,72 untuk dysglycaemia | Bukti bahwa skrining lewat kuesioner diakui di Indonesia. Penulis juga menyarankan orang di atas cut-off lanjut tes gula darah, sama dengan desain aplikasi kita. |

**Catatan kebocoran pada Majcherek dkk. (2025)** (bahan untuk menjawab pertanyaan sidang):
- Di bagian desain penelitian, resampling (ROS/SMOTE/ADASYN) disebut **sebelum** pembagian data 80:20.
- Kalau urutannya memang begitu, baris salinan (hasil oversampling, ditambah 24.206 baris yang memang sudah duplikat di data ini) bisa masuk ke data latih dan data uji sekaligus. Akibatnya skor terlihat jauh lebih tinggi dari kemampuan model yang sebenarnya.
- Tabel 2 di artikel itu juga janggal: kolom "AUC/R²/MSE" nilainya hampir sama dengan akurasi.
- Cara bilangnya di sidang: "kemungkinan", bukan "pasti salah".
- Proyek kita sengaja membagi data **per kombinasi jawaban**, jadi jawaban yang persis sama tidak muncul di data latih dan data uji sekaligus.

**[dicek]** Majcherek dkk. juga menemukan pola terbalik: makin banyak hari fisik kurang sehat, risiko diabetes justru tampak lebih rendah. Mereka menyebutnya kemungkinan *reverse causality*. Ini sejalan dengan temuan kita soal alkohol berat dan cek kolesterol.

## 3. Angka diabetes di Indonesia (bahan Bab I)

- **[dicek]** Kemenkes (factsheet "Prevalensi, Dampak, serta Upaya Pengendalian Hipertensi & Diabetes di Indonesia", hasil SKI 2023): prevalensi DM pada penduduk umur ≥15 tahun berdasarkan pengukuran kadar gula darah adalah **11,7%** (SKI 2023), naik dari **10,9%** (Riskesdas 2018).
  - Sumber: https://repository.badankebijakan.kemkes.go.id/5536/1/07%20factsheet%20PTM_bahasa.pdf
  - Untuk buku lebih baik merujuk Laporan Nasional SKI 2023 langsung. **[belum dicek]**
- **[dicek]** IDF Diabetes Atlas (halaman negara Indonesia): **20,4 juta** orang dewasa umur 20–79 tahun menyandang diabetes pada 2024, dengan proyeksi **28,6 juta** pada 2050.
  - Sumber: https://diabetesatlas.org/data-by-location/country/indonesia/
- **[dicek]** Rokhman dkk. (2022), mengutip IDF 2021: Indonesia peringkat ke-5 dunia, 19,5 juta penderita pada 2021, dan hampir 50% orang dewasa dengan diabetes di dunia belum terdiagnosis. Kalimat terakhir ini bagus untuk menjelaskan kenapa skrining penting.
- Angka di artikel Erlin ("peringkat ke-7, 10,7 juta, 2019") sudah lama. Pakai angka IDF di atas.

## 4. Batas BMI untuk orang Indonesia

- **[dicek, abstrak PubMed]** WHO Expert Consultation (2004), *Lancet* 363(9403):157–163, doi 10.1016/S0140-6736(03)15268-3. Proporsi orang Asia yang berisiko tinggi diabetes tipe 2 sudah besar pada BMI di bawah 25. Batas internasional WHO tetap dipakai, tetapi ditambah titik tindakan kesehatan masyarakat **23 / 27,5 / 32,5 / 37,5**.
- **[belum dicek, sumber sekunder dan saling bertentangan]** Kemenkes (P2PTM): normal 18,5–25,0, gemuk 25,1–27,0, obesitas >27,0. Ada juga sumber yang menyebut Kemenkes memakai standar Asia-Pasifik (normal 18,5–22,9). Cek dokumen resmi Kemenkes sebelum dikutip.
- **Di aplikasi:** label BMI tetap memakai batas WHO internasional (`fitur.py`, `kategori_bmi`), dan sekarang ditulis "menurut batas WHO". Untuk BMI 23–25 muncul catatan dari WHO 2004 tentang orang Asia. Model sendiri memakai angka BMI mentah, jadi label ini tidak mengubah hasil risiko.

## 5. Rujukan metode (belum dicek detail halamannya)

- Ke, G. dkk. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. *NeurIPS 30*.
- Lundberg, S. M. & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. *NeurIPS 30*. (SHAP)
- Zadrozny, B. & Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. *KDD*. (Kalibrasi isotonik)
- Pedregosa, F. dkk. (2011). Scikit-learn: Machine Learning in Python. *JMLR* 12:2825–2830. Rujukan ini juga dikutip Erlin dkk.

## 6. Hal yang aman diklaim di buku/sidang

- Model kita **skrining**, bukan diagnosis. Hasil akhirnya menyarankan tes gula darah, sama seperti FINDRISC-BI.
- ROC-AUC uji 0,829 sejalan dengan penelitian lain yang memakai data survei: Xie dkk. 0,72–0,79, FINDRISC-BI 0,72–0,73. Hasil yang mendekati 0,99 pada data ini patut dicurigai bocor.
- Jangan klaim "lebih akurat dari penelitian X", karena label, data, dan cara uji berbeda.
- Jangan klaim model "berlaku untuk orang Indonesia". Datanya dari AS. Validasi di Indonesia adalah saran penelitian lanjutan.
