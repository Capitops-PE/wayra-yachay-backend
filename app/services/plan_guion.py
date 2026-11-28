"""BC 1 — Plan y Guion.

Entrada: audio del docente + foto de la pizarra + grados marcados.
Salida: un plan estructurado con un bloque por grado, más los guiones ya
desarrollados por grado. Todo fundamentado en RAG sobre el DCN Minedu.
"""
from __future__ import annotations

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.gemini import client as gemini
from app.rag import buscar_fragmentos_dcn

logger = logging.getLogger(__name__)


def generar_plan_y_guiones(
    db: Session,
    audio_path: str,
    foto_path: str,
    tema: str,
    grados: list[int],
    indicacion_extra: str | None,
) -> tuple[dict[str, Any], dict[int, str]]:
    """Devuelve (plan, {grado: guion_texto})."""
    fragmentos = buscar_fragmentos_dcn(db, tema, grados)
    logger.info("rag: %s fragmentos recuperados para tema=%r grados=%s", len(fragmentos), tema, grados)

    plan = gemini.entender_audio_y_foto(
        audio_path=audio_path,
        foto_path=foto_path,
        tema=tema,
        grados=grados,
        indicacion_extra=indicacion_extra,
        fragmentos_dcn=fragmentos,
    )

    guiones: dict[int, str] = {}
    for bloque in plan["bloques"]:
        guion = gemini.generar_guion(bloque)
        guiones[bloque["grado"]] = guion

    return plan, guiones
