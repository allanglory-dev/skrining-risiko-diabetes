"""Mengunduh dataset CDC Diabetes Health Indicators (UCI id 891) ke data/cdc_diabetes_uci891.csv.

File CSV tidak disimpan di repositori, jadi jalankan skrip ini sekali sebelum cek_data.py dan latih.py.
Sumber: https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators (DOI 10.24432/C53919)
"""
import urllib.request
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/891/data.csv"
TUJUAN = Path(__file__).resolve().parent / "data" / "cdc_diabetes_uci891.csv"

if TUJUAN.exists():
    print("sudah ada:", TUJUAN)
else:
    TUJUAN.parent.mkdir(exist_ok=True)
    print("mengunduh", URL)
    urllib.request.urlretrieve(URL, TUJUAN)
    with TUJUAN.open(encoding="utf-8") as f:
        baris = sum(1 for _ in f) - 1
    print(f"tersimpan: {TUJUAN} ({baris:,} baris)")
