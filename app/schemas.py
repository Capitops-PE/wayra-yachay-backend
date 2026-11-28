"""Modelos Pydantic — espejan el contrato de API."""
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


# ── Docentes ────────────────────────────────────────────────────────

class DocenteIn(BaseModel):
    nombre: str
    dni: str | None = None
    ugel: str | None = None
    escuela: str | None = None


class DocenteOut(BaseModel):
    id: UUID
    nombre: str
    dni: str | None
    ugel: str | None
    escuela: str | None
    activo: bool

    model_config = {"from_attributes": True}


# ── Aulas ───────────────────────────────────────────────────────────

class AulaIn(BaseModel):
    docente_id: UUID
    grados: list[int] = Field(..., min_length=1, description="Grados de primaria presentes (1-6)")


class AulaOut(BaseModel):
    id: UUID
    docente_id: UUID
    grados: list[int]

    model_config = {"from_attributes": True}


# ── Packs ───────────────────────────────────────────────────────────

class PackCreateResponse(BaseModel):
    pack_id: UUID
    estado: Literal["generando"]


class AudioGradoResumen(BaseModel):
    grado: int
    duracion_segundos: int | None
    generado_con: Literal["gemini_nativo", "cloud_tts"] | None
    cuadernillo_disponible: bool


class PackEstado(BaseModel):
    id: UUID
    estado: Literal["generando", "listo", "error"]
    tema: str | None = None
    grados: list[int] | None = None
    paso_actual: str | None = None
    detalle: str | None = None
    audios: list[AudioGradoResumen] | None = None
    generado_en: datetime | None = None


class PackResumen(BaseModel):
    id: UUID
    tema: str
    estado: str
    creado_en: datetime

    model_config = {"from_attributes": True}


class PacksList(BaseModel):
    packs: list[PackResumen]
