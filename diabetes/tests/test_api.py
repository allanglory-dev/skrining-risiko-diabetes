"""Uji API FastAPI dengan database PostgreSQL terpisah (skrining_diabetes_uji).

Jalankan dari folder diabetes/:  python -m pytest tests -v
"""
import os
import sys
import uuid
from pathlib import Path

os.environ["DATABASE_URL"] = "postgresql+psycopg://postgres@localhost:5433/skrining_diabetes_uji"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from api.db import Dasar, mesin  # noqa: E402
from api.main import app  # noqa: E402

TINGGI = dict(Sex=1, umur=58, tinggi=165, berat=88, HighBP=1, HighChol=1, CholCheck=1, Stroke=0,
              HeartDiseaseorAttack=0, DiffWalk=0, GenHlth=3, PhysHlth=0, MentHlth=0, PhysActivity=0,
              Fruits=0, Veggies=0, Smoker=0, HvyAlcoholConsump=0)
RENDAH = dict(TINGGI, Sex=0, umur=35, berat=65, HighBP=0, HighChol=0, CholCheck=0)


@pytest.fixture(scope="module")
def klien():
    Dasar.metadata.drop_all(mesin)
    with TestClient(app) as c:
        yield c


def kepala():
    return {"X-Perangkat": str(uuid.uuid4())}


def test_risiko_tinggi_sama_dengan_model(klien):
    r = klien.post("/api/skrining", json=TINGGI, headers=kepala())
    assert r.status_code == 201
    h = r.json()
    assert round(h["risiko"] * 100, 1) == 33.9 and h["waspada"] and h["bmi"] == 32.3
    assert len(h["faktor"]) == 6


def test_risiko_rendah_dan_catatan_bmi_asia(klien):
    h = klien.post("/api/skrining", json=RENDAH, headers=kepala()).json()
    assert round(h["risiko"] * 100, 1) == 0.4 and not h["waspada"] and h["catatan_bmi_asia"]


def test_alkohol_tidak_pernah_menurunkan(klien):
    h = klien.post("/api/skrining", json=dict(RENDAH, HighBP=1, CholCheck=1, HvyAlcoholConsump=1), headers=kepala()).json()
    assert not any(f["fitur"] in ("HvyAlcoholConsump", "CholCheck") and f["arah"] == "turun" for f in h["faktor"])


@pytest.mark.parametrize("ubah", [{"umur": 15}, {"tinggi": 300}, {"GenHlth": 6}, {"HighBP": 2}, {"PhysHlth": 31}])
def test_isian_di_luar_batas_ditolak(klien, ubah):
    assert klien.post("/api/skrining", json=dict(TINGGI, **ubah), headers=kepala()).status_code == 422


def test_isian_kurang_ditolak(klien):
    data = dict(TINGGI)
    del data["Smoker"]
    assert klien.post("/api/skrining", json=data, headers=kepala()).status_code == 422


def test_tanpa_id_perangkat_ditolak(klien):
    assert klien.post("/api/skrining", json=TINGGI).status_code == 422


def test_riwayat_hanya_milik_perangkat_sendiri(klien):
    a, b = kepala(), kepala()
    id_a = klien.post("/api/skrining", json=TINGGI, headers=a).json()["id"]
    klien.post("/api/skrining", json=RENDAH, headers=a)
    assert len(klien.get("/api/skrining", headers=a).json()) == 2
    assert klien.get("/api/skrining", headers=b).json() == []
    assert klien.get(f"/api/skrining/{id_a}", headers=b).status_code == 404
    assert klien.delete(f"/api/skrining/{id_a}", headers=b).status_code == 404


def test_hapus_riwayat(klien):
    a = kepala()
    id_ = klien.post("/api/skrining", json=TINGGI, headers=a).json()["id"]
    assert klien.delete(f"/api/skrining/{id_}", headers=a).status_code == 204
    assert klien.get(f"/api/skrining/{id_}", headers=a).status_code == 404


def test_info_model(klien):
    m = klien.get("/api/model").json()
    assert m["baris_data"] == 253680 and m["jumlah_uji"] == 50740 and round(m["uji"]["roc_auc"], 3) == 0.829


def test_isian_tambahan_ditolak(klien):
    assert klien.post("/api/skrining", json=dict(TINGGI, nama="Budi"), headers=kepala()).status_code == 422


def test_id_di_luar_batas_tidak_ditemukan(klien):
    # angka lebih besar dari kolom integer PostgreSQL tidak boleh membuat server error (500)
    assert klien.get("/api/skrining/99999999999", headers=kepala()).status_code == 404


@pytest.mark.parametrize("jalur", ["/../../api/main.py", "/..%2f..%2fapi%2fmain.py", "/..%5c..%5capi%5cmain.py"])
def test_file_di_luar_web_dist_tidak_bisa_dibuka(klien, jalur):
    r = klien.get(jalur)
    assert "FastAPI" not in r.text
