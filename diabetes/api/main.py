"""Backend FastAPI aplikasi skrining risiko diabetes.

Jalankan dari folder diabetes/:  uvicorn api.main:app --port 8000
Kalau web/dist sudah dibangun (npm run build), halaman React ikut disajikan dari alamat yang sama.
"""
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import prediksi
from .db import Skrining, buat_tabel, sesi

FOLDER = Path(__file__).resolve().parent.parent
DIST = FOLDER / "web" / "dist"
YaTidak = Literal[0, 1]
ID_MAKS = 2**31 - 1  # batas kolom integer PostgreSQL


class Jawaban(BaseModel):
    model_config = ConfigDict(extra="forbid")  # isian di luar 18 isian ini ditolak

    Sex: YaTidak = Field(description="1 = laki-laki, 0 = perempuan")
    umur: int = Field(ge=18, le=100)
    tinggi: int = Field(ge=120, le=220, description="cm")
    berat: int = Field(ge=30, le=250, description="kg")
    HighBP: YaTidak
    HighChol: YaTidak
    CholCheck: YaTidak
    Stroke: YaTidak
    HeartDiseaseorAttack: YaTidak
    DiffWalk: YaTidak
    GenHlth: int = Field(ge=1, le=5, description="1 = istimewa ... 5 = buruk")
    PhysHlth: int = Field(ge=0, le=30)
    MentHlth: int = Field(ge=0, le=30)
    PhysActivity: YaTidak
    Fruits: YaTidak
    Veggies: YaTidak
    Smoker: YaTidak
    HvyAlcoholConsump: YaTidak


class Faktor(BaseModel):
    fitur: str
    teks: str
    shap: float
    arah: Literal["naik", "turun"]


class Hasil(BaseModel):
    id: int
    dibuat: datetime
    jawaban: Jawaban
    bmi: float
    kategori_bmi: str
    catatan_bmi_asia: bool
    risiko: float
    ambang_risiko: float
    waspada: bool
    orang_per_100: int
    rata_data: float
    faktor: list[Faktor]


class Ringkas(BaseModel):
    id: int
    dibuat: datetime
    risiko: float
    waspada: bool


@asynccontextmanager
async def siapkan(_app):
    buat_tabel()
    prediksi.paket()  # muat model sekali di awal
    yield


app = FastAPI(title="API Skrining Risiko Diabetes", version="1.0", lifespan=siapkan)
DB = Annotated[Session, Depends(sesi)]
Perangkat = Annotated[uuid.UUID, Header(alias="X-Perangkat", description="id acak dari browser, bukan identitas")]


def ke_hasil(s: Skrining) -> Hasil:
    return Hasil(id=s.id, dibuat=s.dibuat, jawaban=s.jawaban, bmi=s.bmi, risiko=s.risiko, waspada=s.waspada,
                 faktor=s.faktor, **prediksi.lengkapi(s.bmi, s.risiko))


@app.post("/api/skrining", response_model=Hasil, status_code=201)
def skrining_baru(jawaban: Jawaban, perangkat: Perangkat, db: DB):
    h = prediksi.hitung(jawaban.model_dump())
    s = Skrining(perangkat=perangkat, jawaban=jawaban.model_dump(), file_model=prediksi.EVAL["file_model"], **h)
    db.add(s)
    db.commit()
    db.refresh(s)
    return ke_hasil(s)


@app.get("/api/skrining", response_model=list[Ringkas])
def riwayat(perangkat: Perangkat, db: DB):
    q = select(Skrining).where(Skrining.perangkat == perangkat).order_by(Skrining.dibuat.desc())
    return [Ringkas(id=s.id, dibuat=s.dibuat, risiko=s.risiko, waspada=s.waspada) for s in db.scalars(q)]


def ambil(id_: int, perangkat: uuid.UUID, db: Session) -> Skrining:
    s = db.get(Skrining, id_) if 1 <= id_ <= ID_MAKS else None
    if s is None or s.perangkat != perangkat:
        raise HTTPException(404, "Hasil skrining tidak ditemukan")
    return s


@app.get("/api/skrining/{id_}", response_model=Hasil)
def detail(id_: int, perangkat: Perangkat, db: DB):
    return ke_hasil(ambil(id_, perangkat, db))


@app.delete("/api/skrining/{id_}", status_code=204)
def hapus(id_: int, perangkat: Perangkat, db: DB):
    db.delete(ambil(id_, perangkat, db))
    db.commit()


@app.get("/api/model")
def tentang_model():
    return prediksi.info_model()


app.mount("/grafik", StaticFiles(directory=FOLDER / "hasil" / "grafik"), name="grafik")

if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.api_route("/{jalur:path}", methods=["GET", "HEAD"], include_in_schema=False)
    def halaman(jalur: str):
        if jalur.startswith("api/"):
            raise HTTPException(404)
        f = (DIST / jalur).resolve()
        # hanya file di dalam web/dist yang boleh dikirim; alamat seperti ../../api/main.py ditolak
        if jalur and f.is_file() and f.is_relative_to(DIST.resolve()):
            return FileResponse(f)
        return FileResponse(DIST / "index.html")
