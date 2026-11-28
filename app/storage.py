"""Almacenamiento de archivos en filesystem local.

Para la demo usamos disco local; en producción se cambiaría por
S3/Cloud Storage sin tocar el resto del código.
"""
from pathlib import Path
from uuid import UUID, uuid4

from app.config import settings


BASE = Path(settings.storage_dir)
(BASE / "entradas").mkdir(parents=True, exist_ok=True)
(BASE / "audios").mkdir(parents=True, exist_ok=True)
(BASE / "cuadernillos").mkdir(parents=True, exist_ok=True)


def guardar_entrada_audio(pack_id: UUID, data: bytes, extension: str = "mp3") -> str:
    ruta = BASE / "entradas" / f"{pack_id}_audio.{extension}"
    ruta.write_bytes(data)
    return str(ruta)


def guardar_entrada_foto(pack_id: UUID, data: bytes, extension: str = "jpg") -> str:
    ruta = BASE / "entradas" / f"{pack_id}_foto.{extension}"
    ruta.write_bytes(data)
    return str(ruta)


def guardar_audio_grado(pack_id: UUID, grado: int, data: bytes) -> str:
    ruta = BASE / "audios" / f"{pack_id}_grado{grado}.mp3"
    ruta.write_bytes(data)
    return str(ruta)


def guardar_cuadernillo_grado(pack_id: UUID, grado: int, data: bytes) -> str:
    ruta = BASE / "cuadernillos" / f"{pack_id}_grado{grado}.pdf"
    ruta.write_bytes(data)
    return str(ruta)


def leer(ruta_str: str) -> bytes:
    return Path(ruta_str).read_bytes()
