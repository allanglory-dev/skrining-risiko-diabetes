"""Aplikasi web cek risiko diabetes/pradiabetes. Jalankan: streamlit run app.py

Alurnya mengikuti pola formulir layanan kesehatan (satu pertanyaan per halaman, periksa jawaban, lalu hasil),
seperti tes risiko CDC/ADA dan pedoman question pages NHS.
"""
import json
from pathlib import Path

import joblib
import pandas as pd
import shap
import streamlit as st

from fitur import KESEHATAN_UMUM, kategori_bmi, keterangan, kode_umur

FOLDER = Path(__file__).parent
EVAL = json.loads((FOLDER / "hasil" / "evaluasi_app.json").read_text(encoding="utf-8"))
CEK = json.loads((FOLDER / "hasil" / "cek_data.json").read_text(encoding="utf-8"))
# arah pengaruh dua fitur ini di data survei bukan sebab-akibat (lihat bagian "Tentang model"),
# jadi tidak ditampilkan sebagai faktor yang "menurunkan risiko"
JANGAN_DISARANKAN = {"HvyAlcoholConsump", "CholCheck"}

st.set_page_config(page_title="Cek risiko diabetes", layout="centered")
st.markdown("""
<style>
:root {--tinta:#1E2B30; --abu:#4F5F66; --garis:#C9D2D0; --hijau:#1F6F50; --hijau-tua:#0F3D2B; --merah:#B3261E;}
.block-container, [data-testid="stMainBlockContainer"] {max-width: 640px; padding-top: 1.6rem;}
header[data-testid="stHeader"] {display: none;}
.situs {font-weight: 700; font-size: 1rem; padding-bottom: 12px; margin-bottom: 18px;
        border-bottom: 1px solid var(--garis);}
.bagian {color: var(--abu); font-size: 1.05rem; margin: 6px 0 2px;}
h1 {font-size: 2rem !important; line-height: 1.2 !important; font-weight: 700 !important; letter-spacing: -0.01em;
    padding: 0 0 .6rem !important;}
h2 {font-size: 1.35rem !important; font-weight: 700 !important; padding: 1.2rem 0 .3rem !important;}
.petunjuk {color: var(--abu); font-size: 1.02rem; line-height: 1.5; margin: -4px 0 10px;}
p, li {font-size: 1.05rem; line-height: 1.55;}
[data-testid="stRadio"] label p, [data-testid="stCheckbox"] label p {font-size: 1.1rem;}
[data-testid="stRadioGroup"] {gap: 12px;}
[data-testid="stRadioOption"] > div {align-items: center; gap: 4px;}
[data-testid="stRadioOption"] > div > div:first-child {width: 28px !important; height: 28px !important;
    border: 2px solid var(--tinta) !important; background: #fff !important; margin-right: 6px;}
[data-testid="stRadioOption"] > div > div:first-child > div {width: 14px !important; height: 14px !important;
    border-radius: 50%; background: transparent !important;}
[data-testid="stRadioOption"]:has(input:checked) > div > div:first-child > div {background: var(--tinta) !important;}
[data-testid="stRadioOption"]:has(input:focus-visible) > div > div:first-child {box-shadow: 0 0 0 3px #FFD23F;}
[data-testid="stCheckbox"] {padding: 4px 0;}
[data-testid="stCheckbox"] label {align-items: center;}
[data-testid="stCheckbox"] label > div:first-of-type {width: 28px !important; height: 28px !important;
    border: 2px solid var(--tinta) !important; border-radius: 2px !important; margin-right: 10px;}
[data-testid="stRadio"] > [data-testid="stWidgetLabel"] p,
[data-testid="stNumberInput"] [data-testid="stWidgetLabel"] p {font-size: 1.1rem !important; font-weight: 600;}
[data-testid="stRadio"] {margin-bottom: 10px;}
.galat {border: 3px solid var(--merah); padding: 12px 16px; margin: 4px 0 18px;}
.galat b {color: var(--merah);}

/* tombol utama: kiri, padat, bayangan bawah seperti tombol layanan pemerintah */
[data-testid="stBaseButton-primary"] {background: var(--hijau) !important; border: none !important;
    border-radius: 3px !important; box-shadow: 0 3px 0 var(--hijau-tua); padding: 10px 22px !important;}
[data-testid="stBaseButton-primary"] p {font-size: 1.1rem !important; font-weight: 600;}
[data-testid="stBaseButton-primary"]:active {transform: translateY(2px); box-shadow: 0 1px 0 var(--hijau-tua);}
[data-testid="stBaseButton-tertiary"] p {text-decoration: underline; color: var(--tinta);}

/* ringkasan jawaban */
.ringkas-baris {display: grid; grid-template-columns: 1fr 1fr; gap: 12px; padding: 4px 0;}
.ringkas-baris .t {font-weight: 600;}
[class*="st-key-ringkas_"] {border-bottom: 1px solid var(--garis); padding-bottom: 4px;}
[class*="st-key-ringkas_"] [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"] {align-items: flex-end;}

/* hasil */
.titik {display: grid; grid-template-columns: repeat(10, 12px); gap: 4px; margin: 6px 0 4px;}
.titik span {width: 12px; height: 12px; border-radius: 50%; border: 1.5px solid #8A9A97;}
.titik span.isi {background: var(--tinta); border-color: var(--tinta);}
.keterangan-titik {font-size: .9rem; color: var(--abu);}
.kecil {color: var(--abu); font-size: .95rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def muat_model():
    paket = joblib.load(FOLDER / "model" / EVAL["file_model"])
    return paket, shap.TreeExplainer(paket["model"])


paket, penjelas = muat_model()
pct = lambda x: f"{x * 100:.1f}".replace(".", ",") + "%"  # noqa: E731
rb = lambda n: f"{n:,}".replace(",", ".")  # noqa: E731
des = lambda x: f"{x:.3f}".replace(".", ",")  # noqa: E731

ss = st.session_state
ss.setdefault("langkah", 0)
ss.setdefault("jawab", {})
ss.setdefault("galat", None)
ss.setdefault("dari_ringkasan", False)
J = ss.jawab


# ---------- komponen pertanyaan ----------
def judul(teks, petunjuk=None):
    st.markdown(f"# {teks}")
    if petunjuk:
        st.markdown(f'<p class="petunjuk">{petunjuk}</p>', unsafe_allow_html=True)


def pilih_ya_tidak(label, kunci, sembunyi=True):
    awal = {1: 0, 0: 1}.get(J.get(kunci))
    v = st.radio(label, ["Ya", "Tidak"], index=awal, key=f"w_{kunci}",
                 label_visibility="collapsed" if sembunyi else "visible")
    return None if v is None else int(v == "Ya")


def angka(label, kunci, bawah, atas, contoh):
    return st.number_input(label, min_value=bawah, max_value=atas, value=J.get(kunci), step=1,
                           placeholder=contoh, key=f"w_{kunci}")


def h_sex():
    judul("Apa jenis kelaminmu?")
    v = st.radio("Jenis kelamin", ["Perempuan", "Laki-laki"],
                 index={0: 0, 1: 1}.get(J.get("Sex")), key="w_Sex", label_visibility="collapsed")
    return "Pilih jenis kelaminmu." if v is None else {"Sex": int(v == "Laki-laki")}


def h_umur():
    judul("Berapa umurmu?", "Tes ini untuk orang dewasa, 18 tahun ke atas.")
    k, _ = st.columns([1, 2])
    with k:
        v = angka("Umur (tahun)", "umur", 18, 100, "contoh: 45")
    return "Isi umurmu dalam tahun, antara 18 dan 100." if v is None else {"umur": int(v)}


def h_badan():
    judul("Berapa tinggi dan berat badanmu?", "Kalau tidak tahu pasti, isi perkiraan terdekat.")
    k1, k2, _ = st.columns([1, 1, 1])
    with k1:
        t = angka("Tinggi badan (cm)", "tinggi", 120, 220, "contoh: 160")
    with k2:
        b = angka("Berat badan (kg)", "berat", 30, 250, "contoh: 60")
    if t is None or b is None:
        return "Isi tinggi badan (cm) dan berat badan (kg)."
    return {"tinggi": int(t), "berat": int(b)}


def ya_tidak_halaman(kunci, tanya, petunjuk=None):
    def h():
        judul(tanya, petunjuk)
        v = pilih_ya_tidak(tanya, kunci)
        return "Pilih Ya atau Tidak." if v is None else {kunci: v}
    return h


def h_pernah():
    judul("Apakah kamu pernah mengalami salah satu dari ini?", "Centang semua yang sesuai.")
    pilihan = {"Stroke": "Stroke",
               "HeartDiseaseorAttack": "Penyakit jantung koroner atau serangan jantung",
               "DiffWalk": "Sangat sulit berjalan atau naik tangga"}
    dicentang = {k: st.checkbox(t, value=bool(J.get(k)), key=f"w_{k}") for k, t in pilihan.items()}
    sudah = all(k in J for k in pilihan)
    st.markdown('<p class="kecil" style="margin:2px 0 4px">atau</p>', unsafe_allow_html=True)
    tidak = st.checkbox("Tidak satu pun", value=sudah and not any(J[k] for k in pilihan), key="w_tidak_satu")
    if tidak and any(dicentang.values()):
        return "Pilih “Tidak satu pun” atau centang kondisi yang sesuai, jangan keduanya."
    if not tidak and not any(dicentang.values()):
        return "Centang kondisi yang sesuai, atau pilih “Tidak satu pun”."
    return {k: int(v) for k, v in dicentang.items()}


def h_umum():
    judul("Secara umum, bagaimana kesehatanmu?")
    v = st.radio("Kesehatan umum", list(KESEHATAN_UMUM), index=None if "GenHlth" not in J else J["GenHlth"] - 1,
                 format_func=KESEHATAN_UMUM.get, key="w_GenHlth", label_visibility="collapsed")
    return "Pilih salah satu." if v is None else {"GenHlth": v}


def h_hari():
    judul("Dalam 30 hari terakhir, berapa hari kamu merasa kurang sehat?", "Isi 0 kalau tidak ada.")
    k1, k2 = st.columns(2, vertical_alignment="bottom")
    with k1:
        f = angka("Fisik: sakit atau cedera", "PhysHlth", 0, 30, "0 sampai 30")
    with k2:
        m = angka("Mental: stres, depresi, atau masalah emosi", "MentHlth", 0, 30, "0 sampai 30")
    if f is None or m is None:
        return "Isi jumlah hari untuk fisik dan mental, 0 sampai 30."
    return {"PhysHlth": int(f), "MentHlth": int(m)}


def h_buah_sayur():
    judul("Apakah kamu makan buah dan sayur setiap hari?", "Minimal sekali sehari.")
    b = pilih_ya_tidak("Buah", "Fruits", sembunyi=False)
    s = pilih_ya_tidak("Sayur", "Veggies", sembunyi=False)
    if b is None or s is None:
        return "Jawab untuk buah dan untuk sayur."
    return {"Fruits": b, "Veggies": s}


DINYATAKAN = "Jawab Ya kalau pernah dinyatakan oleh dokter atau tenaga kesehatan."
HALAMAN = [
    ("Tentang kamu", h_sex),
    ("Tentang kamu", h_umur),
    ("Tentang kamu", h_badan),
    ("Riwayat kesehatan", ya_tidak_halaman("HighBP", "Apakah kamu punya tekanan darah tinggi?", DINYATAKAN)),
    ("Riwayat kesehatan", ya_tidak_halaman("HighChol", "Apakah kamu punya kolesterol tinggi?", DINYATAKAN)),
    ("Riwayat kesehatan", ya_tidak_halaman("CholCheck", "Apakah kamu cek kolesterol dalam 5 tahun terakhir?")),
    ("Riwayat kesehatan", h_pernah),
    ("Riwayat kesehatan", h_umum),
    ("Riwayat kesehatan", h_hari),
    ("Kebiasaan", ya_tidak_halaman("PhysActivity", "Apakah kamu berolahraga atau aktif bergerak dalam 30 hari "
                                   "terakhir?", "Di luar pekerjaan.")),
    ("Kebiasaan", h_buah_sayur),
    ("Kebiasaan", ya_tidak_halaman("Smoker", "Apakah kamu pernah merokok minimal 100 batang seumur hidup?",
                                   "100 batang kira-kira 5 bungkus.")),
    ("Kebiasaan", ya_tidak_halaman("HvyAlcoholConsump", "Apakah kamu peminum alkohol berat?",
                                   "Laki-laki lebih dari 14 minuman per minggu, perempuan lebih dari 7 minuman "
                                   "per minggu.")),
]
N = len(HALAMAN)
RINGKASAN, HASIL = N + 1, N + 2


def ke(langkah):
    ss.langkah, ss.galat = langkah, None
    st.rerun()


def kepala():
    st.markdown('<div class="situs">Cek risiko diabetes</div>', unsafe_allow_html=True)


def tombol_kembali(tujuan):
    if st.button("Kembali", type="tertiary", icon=":material/chevron_left:"):
        ke(tujuan)


# ---------- halaman ----------
def halaman_awal():
    kepala()
    judul("Cek risikomu terkena diabetes atau pradiabetes")
    st.markdown(f"""
Jawab {N} pertanyaan tentang dirimu, riwayat kesehatan, dan kebiasaanmu. Di akhir kamu akan melihat perkiraan
risiko dan apakah kamu disarankan cek gula darah.

Perkiraan ini dihitung dari pola {rb(CEK['baris'])} jawaban survei kesehatan CDC di Amerika Serikat.

**Ini bukan diagnosis.** Diabetes hanya bisa dipastikan lewat tes gula darah.

Tes ini untuk orang dewasa (18 tahun ke atas). Jawabanmu tidak disimpan.
""")
    if st.button("Mulai", type="primary"):
        ke(1)


def halaman_soal(i):
    bagian, fungsi = HALAMAN[i - 1]
    tombol_kembali(RINGKASAN if ss.dari_ringkasan else i - 1)
    if ss.galat:
        st.markdown(f'<div class="galat" role="alert"><b>Ada yang perlu diperbaiki</b><br>{ss.galat}</div>',
                    unsafe_allow_html=True)
    st.markdown(f'<div class="bagian">{bagian}, pertanyaan {i} dari {N}</div>', unsafe_allow_html=True)
    hasil = fungsi()
    st.write("")
    if st.button("Lanjut", type="primary"):
        if isinstance(hasil, str):
            ss.galat = hasil
            st.rerun()
        J.update(hasil)
        selesai = all(k in J for k in KUNCI_WAJIB)
        ke(RINGKASAN if (ss.dari_ringkasan and selesai) or i == N else i + 1)


KUNCI_WAJIB = ["Sex", "umur", "tinggi", "berat", "HighBP", "HighChol", "CholCheck", "Stroke",
               "HeartDiseaseorAttack", "DiffWalk", "GenHlth", "PhysHlth", "MentHlth", "PhysActivity",
               "Fruits", "Veggies", "Smoker", "HvyAlcoholConsump"]


def halaman_ringkasan():
    ss.dari_ringkasan = True
    tombol_kembali(N)
    judul("Periksa jawabanmu", "Kalau ada yang salah, pilih Ubah.")
    yt = lambda k: "Ya" if J[k] else "Tidak"  # noqa: E731
    pernah = [t for k, t in [("Stroke", "stroke"), ("HeartDiseaseorAttack", "penyakit jantung"),
                             ("DiffWalk", "sulit berjalan")] if J[k]]
    baris = [
        ("Jenis kelamin", "Laki-laki" if J["Sex"] else "Perempuan", 1),
        ("Umur", f"{J['umur']} tahun", 2),
        ("Tinggi dan berat badan", f"{J['tinggi']} cm, {J['berat']} kg", 3),
        ("Tekanan darah tinggi", yt("HighBP"), 4),
        ("Kolesterol tinggi", yt("HighChol"), 5),
        ("Cek kolesterol 5 tahun terakhir", yt("CholCheck"), 6),
        ("Pernah mengalami", ", ".join(pernah).capitalize() if pernah else "Tidak satu pun", 7),
        ("Kesehatan umum", KESEHATAN_UMUM[J["GenHlth"]], 8),
        ("Hari kurang sehat (30 hari)", f"fisik {J['PhysHlth']}, mental {J['MentHlth']}", 9),
        ("Olahraga atau aktif bergerak", yt("PhysActivity"), 10),
        ("Buah dan sayur setiap hari", f"buah {yt('Fruits').lower()}, sayur {yt('Veggies').lower()}", 11),
        ("Pernah merokok 100 batang", yt("Smoker"), 12),
        ("Peminum alkohol berat", yt("HvyAlcoholConsump"), 13),
    ]
    for label, nilai, ke_hal in baris:
        with st.container(key=f"ringkas_{ke_hal}"):
            k1, k2, k3 = st.columns([1.3, 1.3, 0.5], vertical_alignment="center")
            k1.markdown(f"**{label}**")
            k2.markdown(nilai)
            if k3.button("Ubah", type="tertiary", key=f"ubah_{ke_hal}", help=f"Ubah jawaban: {label.lower()}"):
                ke(ke_hal)
    st.write("")
    if st.button("Lihat hasil", type="primary"):
        ke(HASIL)


def halaman_hasil():
    bmi = J["berat"] / (J["tinggi"] / 100) ** 2
    isian = {k: J[k] for k in KUNCI_WAJIB if k not in ("umur", "tinggi", "berat")}
    isian.update({"BMI": round(bmi), "Age": kode_umur(J["umur"])})
    x = pd.DataFrame([isian])[paket["fitur"]]
    skor = paket["model"].predict_proba(x)[0, 1]
    risiko = float(paket["kalibrasi"].predict([skor])[0])
    waspada = skor >= paket["ambang_skor"]
    nilai = penjelas.shap_values(x)
    nilai = (nilai[1] if isinstance(nilai, list) else nilai)[0]

    kepala()
    batas = pct(paket["ambang_risiko"])
    orang = round(risiko * 100)
    jumlah = f"sekitar {orang} orang" if orang >= 1 else "kurang dari 1 orang"
    if waspada:
        judul("Kamu disarankan cek gula darah")
        st.markdown(f"Perkiraan risikomu **{pct(risiko)}**, di atas batas skrining aplikasi ini ({batas}).")
    else:
        judul("Risikomu di bawah batas skrining")
        st.markdown(f"Perkiraan risikomu **{pct(risiko)}**, di bawah batas skrining aplikasi ini ({batas}).")

    titik = "".join(f'<span class="{"isi" if i < orang else ""}"></span>' for i in range(100))
    st.markdown(f"Artinya, dari 100 orang di data dengan jawaban mirip kamu, {jumlah} punya diabetes atau "
                f"pradiabetes. Rata-rata di seluruh data: {pct(CEK['persen_positif'] / 100)}.")
    st.markdown(f'<div class="titik" role="img" aria-label="{jumlah} dari 100">{titik}</div>'
                f'<div class="keterangan-titik">Satu lingkaran = satu orang. Lingkaran gelap: punya diabetes '
                f'atau pradiabetes.</div>', unsafe_allow_html=True)

    st.markdown("## Yang perlu kamu lakukan")
    if waspada:
        st.markdown("- Periksa gula darah di puskesmas, klinik, atau laboratorium. Hanya tes ini yang bisa "
                    "memastikan.\n- Bawa atau sebutkan hasil ini saat periksa, termasuk jawaban yang kamu isi.")
    else:
        st.markdown("- Tetap cek gula darah berkala.\n- Kalau ada keluarga kandung dengan diabetes, periksa lebih "
                    "awal: riwayat keluarga tidak ditanyakan di sini, padahal ikut menaikkan risiko.")

    urut = sorted(zip(paket["fitur"], nilai), key=lambda t: -abs(t[1]))
    tampil = [(f, v) for f, v in urut if not (f in JANGAN_DISARANKAN and v < 0)][:6]
    naik = [keterangan(f, isian[f]) for f, v in tampil if v > 0]
    turun = [keterangan(f, isian[f]) for f, v in tampil if v < 0]
    st.markdown("## Kenapa hasilnya begini")
    st.markdown("Enam jawaban yang paling memengaruhi hasilmu, diurutkan dari yang paling besar pengaruhnya:")
    if naik:
        st.markdown("**Membuat risikomu lebih tinggi dari rata-rata**\n" + "\n".join(f"- {t}" for t in naik))
    if turun:
        st.markdown("**Membuat risikomu lebih rendah dari rata-rata**\n" + "\n".join(f"- {t}" for t in turun))
    catatan_asia = (" Untuk orang Asia, WHO menyarankan waspada mulai BMI 23, karena risiko diabetes sudah "
                    "meningkat sebelum BMI 25." if 23 <= bmi < 25 else "")
    st.markdown(f'<p class="kecil">BMI kamu {bmi:.1f} ({kategori_bmi(bmi)} menurut batas WHO).{catatan_asia} '
                .replace(".", ",", 1) + 'Pengaruh tiap jawaban dihitung dengan SHAP. Ini pola di data survei, '
                'bukan bukti sebab-akibat.</p>', unsafe_allow_html=True)

    st.write("")
    k1, k2, _ = st.columns([1, 1, 1.4])
    if k1.button("Ubah jawaban", type="secondary"):
        ke(RINGKASAN)
    if k2.button("Mulai lagi", type="tertiary"):
        ss.jawab, ss.dari_ringkasan = {}, False
        ke(0)
    tentang_model()


def tentang_model():
    st.write("")
    with st.expander("Tentang model"):
        u = EVAL["uji"]
        m = u["matriks"]
        st.markdown(f"""
**Data.** CDC Diabetes Health Indicators (UCI Machine Learning Repository, id 891): {rb(CEK['baris'])} jawaban
survei kesehatan BRFSS (CDC) dari orang dewasa di Amerika Serikat. Label 1 berarti responden termasuk
pradiabetes atau diabetes menurut jawaban survei ({pct(CEK['persen_positif'] / 100)} dari data). Ada {rb(CEK['baris_duplikat_persis'])} baris yang jawabannya persis
sama, jadi data dibagi 80/20 per kombinasi jawaban supaya jawaban yang sama tidak muncul di data latih dan data uji
sekaligus.

**Model.** LightGBM, dipilih dari perbandingan dengan regresi logistik, random forest, dan XGBoost lewat
validasi silang 5 lipatan. Empat pertanyaan yang khas Amerika (pendapatan dalam dolar, jenjang sekolah AS, asuransi,
dan batal ke dokter karena biaya) tidak dipakai; ROC-AUC validasi silang turun dari
{des(EVAL['roc_auc_cv_21_fitur'])} menjadi {des(EVAL['roc_auc_cv_app'])}. Angka risiko dikalibrasi dengan regresi
isotonik (Brier score {des(u['brier_mentah'])} → {des(u['brier_kalibrasi'])}).

**Hasil di {rb(EVAL['jumlah_uji'])} data uji** (tidak dipakai saat melatih atau memilih ambang):
ROC-AUC {des(u['roc_auc'])}. Dengan batas skrining {pct(EVAL['ambang_risiko'])}, model menandai
{rb(m['tp'])} dari {rb(m['tp'] + m['fn'])} penderita (recall {pct(u['recall'])}); dari semua yang ditandai,
{pct(u['precision'])} memang penderita. Batas dipilih supaya sedikit penderita yang terlewat, dengan konsekuensi
banyak orang sehat ikut disarankan cek.

**Batasan.** Data berasal dari Amerika Serikat dan berupa jawaban survei, bukan hasil lab; pola di Indonesia bisa
berbeda. Contohnya, WHO (2004) menyebut banyak orang Asia sudah berisiko tinggi diabetes pada BMI di bawah 25.
Riwayat keluarga, gula darah, dan lingkar pinggang tidak ada di data. Data survei diambil sekali waktu, jadi beberapa
pola tampak terbalik: peminum alkohol berat dan orang yang belum cek kolesterol tampak berisiko lebih rendah.
Kemungkinan penyebabnya, orang yang sudah tahu dirinya diabetes cenderung berhenti minum dan lebih sering diperiksa.
Karena itu dua faktor ini tidak pernah ditampilkan sebagai hal yang "menurunkan risiko".
""")
        k1, k2 = st.columns(2)
        k1.image(str(FOLDER / "hasil" / "grafik" / "roc.png"), caption="Kurva ROC di data uji")
        k2.image(str(FOLDER / "hasil" / "grafik" / "kalibrasi.png"), caption="Kalibrasi risiko di data uji")
        st.image(str(FOLDER / "hasil" / "grafik" / "shap.png"),
                 caption="Pengaruh tiap faktor (SHAP, 3.000 data uji)")
        st.caption(f"Model: {EVAL['file_model']}")


if ss.langkah == 0:
    halaman_awal()
    tentang_model()
elif ss.langkah <= N:
    halaman_soal(ss.langkah)
elif ss.langkah == RINGKASAN and all(k in J for k in KUNCI_WAJIB):
    halaman_ringkasan()
elif ss.langkah == HASIL and all(k in J for k in KUNCI_WAJIB):
    halaman_hasil()
else:
    ke(1)
