"""Koneksi PostgreSQL dan tabel riwayat skrining (SQLAlchemy 2)."""
import os
import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Uuid, create_engine, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

# database lokal dibuat dengan initdb (lihat README); bisa diganti lewat variabel lingkungan DATABASE_URL
URL = os.environ.get("DATABASE_URL", "postgresql+psycopg://postgres@localhost:5433/skrining_diabetes")
mesin = create_engine(URL, pool_pre_ping=True)


class Dasar(DeclarativeBase):
    pass


class Skrining(Dasar):
    """Satu kali skrining. Tidak ada nama atau kontak; riwayat hanya dikaitkan ke id acak perangkat."""
    __tablename__ = "skrining"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    perangkat: Mapped[uuid.UUID] = mapped_column(Uuid, index=True)
    dibuat: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    jawaban: Mapped[dict] = mapped_column(JSONB)
    bmi: Mapped[float] = mapped_column(Float)
    skor: Mapped[float] = mapped_column(Float)
    risiko: Mapped[float] = mapped_column(Float)
    waspada: Mapped[bool] = mapped_column(Boolean)
    faktor: Mapped[list] = mapped_column(JSONB)
    file_model: Mapped[str] = mapped_column(String(80))


def buat_tabel():
    Dasar.metadata.create_all(mesin)


def sesi():
    with Session(mesin) as s:
        yield s
