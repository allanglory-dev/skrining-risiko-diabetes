"""Nama fitur dalam bahasa Indonesia dan cara mengubah isian form menjadi kode data BRFSS."""

NAMA = {
    "HighBP": "Tekanan darah tinggi",
    "HighChol": "Kolesterol tinggi",
    "CholCheck": "Cek kolesterol 5 tahun terakhir",
    "BMI": "BMI",
    "Smoker": "Pernah merokok (≥100 batang)",
    "Stroke": "Pernah stroke",
    "HeartDiseaseorAttack": "Penyakit jantung koroner/serangan jantung",
    "PhysActivity": "Aktivitas fisik 30 hari terakhir",
    "Fruits": "Makan buah setiap hari",
    "Veggies": "Makan sayur setiap hari",
    "HvyAlcoholConsump": "Peminum alkohol berat",
    "GenHlth": "Penilaian kesehatan umum",
    "MentHlth": "Hari kesehatan mental terganggu",
    "PhysHlth": "Hari kesehatan fisik terganggu",
    "DiffWalk": "Sulit berjalan/naik tangga",
    "Sex": "Jenis kelamin",
    "Age": "Kelompok umur",
    "Education": "Pendidikan",
    "Income": "Pendapatan",
    "AnyHealthcare": "Punya jaminan kesehatan",
    "NoDocbcCost": "Batal ke dokter karena biaya",
}

# skala GenHlth di data: 1 = excellent, 2 = very good, 3 = good, 4 = fair, 5 = poor
KESEHATAN_UMUM = {1: "Istimewa", 2: "Sangat baik", 3: "Baik", 4: "Sedang", 5: "Buruk"}

# kode umur BRFSS (_AGEG5YR): 1 = 18-24, 2 = 25-29, ..., 12 = 75-79, 13 = 80 ke atas
BATAS_UMUR = [(1, 18, 24)] + [(k, 25 + 5 * (k - 2), 29 + 5 * (k - 2)) for k in range(2, 13)] + [(13, 80, 120)]


def kode_umur(umur: int) -> int:
    for kode, bawah, atas in BATAS_UMUR:
        if bawah <= umur <= atas:
            return kode
    raise ValueError("umur harus 18 tahun ke atas")


def teks_umur(kode: int) -> str:
    _, bawah, atas = BATAS_UMUR[kode - 1]
    return "80 tahun ke atas" if kode == 13 else f"{bawah}–{atas} tahun"


def kategori_bmi(bmi: float) -> str:
    """Kategori BMI internasional WHO untuk orang dewasa (18,5 / 25 / 30)."""
    if bmi < 18.5:
        return "kurus"
    if bmi < 25:
        return "normal"
    if bmi < 30:
        return "berat badan berlebih"
    return "obesitas"


def keterangan(fitur: str, nilai) -> str:
    """Kalimat singkat untuk satu faktor beserta nilainya, dipakai di daftar faktor penyumbang risiko."""
    ya = bool(nilai)
    teks = {
        "HighBP": "Tekanan darah tinggi" if ya else "Tekanan darah tidak tinggi",
        "HighChol": "Kolesterol tinggi" if ya else "Kolesterol tidak tinggi",
        "CholCheck": "Sudah cek kolesterol dalam 5 tahun" if ya else "Belum cek kolesterol dalam 5 tahun",
        "Smoker": "Pernah merokok" if ya else "Tidak pernah merokok",
        "Stroke": "Pernah stroke" if ya else "Tidak pernah stroke",
        "HeartDiseaseorAttack": "Ada penyakit jantung" if ya else "Tidak ada penyakit jantung",
        "PhysActivity": "Aktif bergerak/olahraga" if ya else "Tidak aktif bergerak 30 hari terakhir",
        "Fruits": "Makan buah setiap hari" if ya else "Tidak makan buah setiap hari",
        "Veggies": "Makan sayur setiap hari" if ya else "Tidak makan sayur setiap hari",
        "HvyAlcoholConsump": "Peminum alkohol berat" if ya else "Bukan peminum alkohol berat",
        "DiffWalk": "Sangat sulit berjalan atau naik tangga" if ya else "Tidak sulit berjalan",
        "Sex": "Laki-laki" if ya else "Perempuan",
    }
    if fitur in teks:
        return teks[fitur]
    if fitur == "BMI":
        return f"BMI {int(nilai)} ({kategori_bmi(nilai)})"
    if fitur == "Age":
        return f"Umur {teks_umur(int(nilai))}"
    if fitur == "GenHlth":
        return f"Kesehatan umum dinilai “{KESEHATAN_UMUM[int(nilai)].lower()}”"
    if fitur == "MentHlth":
        return f"Kesehatan mental terganggu {int(nilai)} hari dari 30"
    if fitur == "PhysHlth":
        return f"Kesehatan fisik terganggu {int(nilai)} hari dari 30"
    return f"{NAMA.get(fitur, fitur)}: {nilai}"
