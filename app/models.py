"""Modelos SQLAlchemy — espejo del init.sql."""
from datetime import datetime
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import ARRAY, CheckConstraint, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, Boolean
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Docente(Base):
    __tablename__ = "docentes"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    dni: Mapped[str | None] = mapped_column(Text, unique=True, nullable=True)
    ugel: Mapped[str | None] = mapped_column(Text, nullable=True)
    escuela: Mapped[str | None] = mapped_column(Text, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    aulas: Mapped[list["Aula"]] = relationship(back_populates="docente", cascade="all, delete-orphan")


class Aula(Base):
    __tablename__ = "aulas"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    docente_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("docentes.id", ondelete="CASCADE"), nullable=False)
    grados: Mapped[list[int]] = mapped_column(ARRAY(Integer), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    docente: Mapped[Docente] = relationship(back_populates="aulas")
    packs: Mapped[list["Pack"]] = relationship(back_populates="aula", cascade="all, delete-orphan")


class Pack(Base):
    __tablename__ = "packs"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    aula_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("aulas.id", ondelete="CASCADE"), nullable=False)
    tema: Mapped[str] = mapped_column(Text, nullable=False)
    indicacion_extra: Mapped[str | None] = mapped_column(Text, nullable=True)
    audio_entrada_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    foto_pizarra_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    paso_actual: Mapped[str | None] = mapped_column(Text, nullable=True)
    detalle_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    plan: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    guion_completo: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    generado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("estado IN ('generando','listo','error')", name="packs_estado_check"),
    )

    aula: Mapped[Aula] = relationship(back_populates="packs")
    audios: Mapped[list["AudioGrado"]] = relationship(back_populates="pack", cascade="all, delete-orphan")


class AudioGrado(Base):
    __tablename__ = "audios_grado"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    pack_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("packs.id", ondelete="CASCADE"), nullable=False)
    grado: Mapped[int] = mapped_column(Integer, nullable=False)
    guion_texto: Mapped[str | None] = mapped_column(Text, nullable=True)
    audio_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    cuadernillo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    generado_con: Mapped[str | None] = mapped_column(Text, nullable=True)
    duracion_segundos: Mapped[int | None] = mapped_column(Integer, nullable=True)

    __table_args__ = (
        UniqueConstraint("pack_id", "grado", name="audios_grado_unico"),
        CheckConstraint("generado_con IN ('gemini_nativo','cloud_tts')", name="audios_generado_con_check"),
    )

    pack: Mapped[Pack] = relationship(back_populates="audios")


class CurriculoChunk(Base):
    __tablename__ = "curriculo_chunks"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    source: Mapped[str] = mapped_column(Text, nullable=False)
    grado: Mapped[int] = mapped_column(Integer, nullable=False)
    area: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(768), nullable=False)
