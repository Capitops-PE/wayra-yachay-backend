"""BC 4 — Pack.

Orquesta todo el pipeline para una petición de generación:
  1) persiste el pack en estado 'generando' + guarda la entrada cruda
  2) BC Plan y Guion: plan + guiones por grado
  3) para cada grado en paralelo:
     - BC Audio: genera MP3 (nativo o TTS respaldo)
     - BC Cuadernillo: genera PDF
  4) marca el pack como 'listo' (o 'error' si todo falla)

Se ejecuta en background (FastAPI BackgroundTasks) para no bloquear el request.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app import storage
from app.database import SessionLocal
from app.models import AudioGrado, Aula, Pack
from app.services import audio as audio_svc
from app.services import cuadernillo as cuadernillo_svc
from app.services import plan_guion

logger = logging.getLogger(__name__)


def crear_pack_inicial(
    db: Session,
    aula_id: UUID,
    tema: str,
    indicacion_extra: str | None,
    audio_bytes: bytes,
    foto_bytes: bytes,
    audio_ext: str = "mp3",
    foto_ext: str = "jpg",
) -> Pack:
    """Persiste el pack en 'generando' y guarda la entrada cruda en disco."""
    pack = Pack(
        aula_id=aula_id,
        tema=tema,
        indicacion_extra=indicacion_extra,
        estado="generando",
        paso_actual="recibido",
    )
    db.add(pack)
    db.flush()  # para que pack.id exista

    pack.audio_entrada_url = storage.guardar_entrada_audio(pack.id, audio_bytes, audio_ext)
    pack.foto_pizarra_url = storage.guardar_entrada_foto(pack.id, foto_bytes, foto_ext)
    db.commit()
    db.refresh(pack)
    return pack


def ejecutar_pipeline(pack_id: UUID) -> None:
    """Corre en background. Abre su propia sesión de DB para ser thread-safe."""
    db: Session = SessionLocal()
    try:
        pack = db.get(Pack, pack_id)
        if pack is None:
            logger.error("pack %s no existe al arrancar pipeline", pack_id)
            return

        aula = db.get(Aula, pack.aula_id)
        grados = list(aula.grados)

        # ── Paso 1: plan + guiones ──
        _set_paso(db, pack, "generando_plan_y_guiones")
        plan, guiones = plan_guion.generar_plan_y_guiones(
            db=db,
            audio_path=pack.audio_entrada_url,
            foto_path=pack.foto_pizarra_url,
            tema=pack.tema,
            grados=grados,
            indicacion_extra=pack.indicacion_extra,
        )
        pack.plan = plan
        pack.guion_completo = _unir_guiones(guiones)
        db.commit()

        # ── Paso 2: audio + cuadernillo por grado ──
        for grado in grados:
            guion = guiones.get(grado)
            if not guion:
                logger.warning("pack %s sin guion para grado %s; se omite", pack.id, grado)
                continue

            _set_paso(db, pack, f"generando_audio_grado_{grado}")
            audio_bytes, generado_con = audio_svc.generar_audio(guion, grado)
            audio_url = storage.guardar_audio_grado(pack.id, grado, audio_bytes)

            _set_paso(db, pack, f"generando_cuadernillo_grado_{grado}")
            cuadernillo_bytes = cuadernillo_svc.generar_cuadernillo(plan, grado)
            cuadernillo_url = storage.guardar_cuadernillo_grado(pack.id, grado, cuadernillo_bytes)

            db.add(AudioGrado(
                pack_id=pack.id,
                grado=grado,
                guion_texto=guion,
                audio_url=audio_url,
                cuadernillo_url=cuadernillo_url,
                generado_con=generado_con,
                duracion_segundos=_estimar_duracion(guion),
            ))
            db.commit()

        pack.estado = "listo"
        pack.paso_actual = None
        pack.generado_en = datetime.now(timezone.utc)
        db.commit()
        logger.info("pack %s listo", pack.id)

    except Exception as e:
        logger.exception("pack %s falló: %s", pack_id, e)
        pack = db.get(Pack, pack_id)
        if pack is not None:
            pack.estado = "error"
            pack.detalle_error = str(e)[:500]
            db.commit()
    finally:
        db.close()


def _set_paso(db: Session, pack: Pack, paso: str) -> None:
    pack.paso_actual = paso
    db.commit()


def _unir_guiones(guiones: dict[int, str]) -> str:
    partes = []
    for grado in sorted(guiones):
        partes.append(f"[GRADO {grado}]\n{guiones[grado]}\n")
    return "\n".join(partes)


def _estimar_duracion(guion: str) -> int:
    """Aproximación: ~155 palabras/minuto en narración infantil."""
    palabras = len(guion.split())
    return max(1, int(palabras / 155 * 60))
