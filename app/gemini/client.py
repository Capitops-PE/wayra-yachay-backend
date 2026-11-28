"""Wrapper fino sobre la API de Gemini.

Expone 4 operaciones alineadas con los 4 pasos del pipeline:
  - entender_audio_y_foto()  → plan de clase JSON (multimodal + RAG grounding en el prompt)
  - generar_guion()          → texto del guion para un grado
  - generar_audio_nativo()   → bytes MP3 (puede fallar: el caller debe tener respaldo)
  - generar_cuadernillo()    → JSON con contenido estructurado (function calling)

Las llamadas reales a google-generativeai están aisladas aquí para poder
mockearlas en tests o en demo_mode.
"""
from __future__ import annotations

import json
import logging
import mimetypes
from pathlib import Path
from typing import Any

import google.generativeai as genai

from app.config import settings
from app.gemini import prompts

logger = logging.getLogger(__name__)

if settings.gemini_api_key:
    genai.configure(api_key=settings.gemini_api_key)


def _como_blob(path: str) -> dict[str, Any]:
    """Lee un archivo local y lo arma como blob inline para Gemini.

    Evita genai.upload_file() (API de Files vía discovery service, que no
    todas las API keys tienen habilitada) — para audio/foto de entrada, que
    son chicos, el blob inline en la misma llamada alcanza.
    """
    mime_type, _ = mimetypes.guess_type(path)
    return {"mime_type": mime_type or "application/octet-stream", "data": Path(path).read_bytes()}


# ── Llamada 1: plan de clase (multimodal + RAG) ─────────────────────

def entender_audio_y_foto(
    audio_path: str,
    foto_path: str,
    tema: str,
    grados: list[int],
    indicacion_extra: str | None,
    fragmentos_dcn: list[str],
) -> dict[str, Any]:
    """Una sola llamada multimodal: Gemini lee el audio + la foto + el RAG y
    devuelve el plan de clase estructurado por grado.
    """
    modelo = genai.GenerativeModel(settings.gemini_model)

    audio_blob = _como_blob(audio_path)
    foto_blob = _como_blob(foto_path)

    prompt = prompts.prompt_plan_de_clase(tema, grados, indicacion_extra, fragmentos_dcn)

    response = modelo.generate_content(
        [audio_blob, foto_blob, prompt],
        generation_config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)


# ── Llamada 2: guion por grado ──────────────────────────────────────

def generar_guion(bloque: dict[str, Any]) -> str:
    modelo = genai.GenerativeModel(settings.gemini_model)
    response = modelo.generate_content(prompts.prompt_guion_por_grado(bloque))
    return response.text.strip()


# ── Llamada 3a: audio nativo (puede fallar) ─────────────────────────

class AudioNativoError(Exception):
    """Levantada cuando el audio nativo no está disponible o falla.
    El caller debe reintentar con Cloud TTS como respaldo silencioso.
    """


def generar_audio_nativo(guion: str, grado: int) -> bytes:
    """Genera un MP3 directamente con Gemini en modo audio nativo.

    Puede fallar por: modelo experimental no disponible en la cuenta,
    cuotas agotadas, timeout, etc. — el caller debe capturar AudioNativoError.
    """
    try:
        modelo = genai.GenerativeModel(settings.gemini_audio_model)
        response = modelo.generate_content(
            prompts.instruccion_audio_nativo(guion, grado),
            generation_config={"response_modalities": ["AUDIO"]},
        )
        # La estructura exacta de la respuesta de audio nativo depende del SDK;
        # extraemos los bytes del primer part inline_data que venga.
        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data:
                return part.inline_data.data
        raise AudioNativoError("Respuesta sin audio inline_data")
    except Exception as e:
        logger.warning("audio_nativo fallo para grado=%s: %s", grado, e)
        raise AudioNativoError(str(e)) from e


# ── Llamada 3b: function calling del cuadernillo ────────────────────

def generar_contenido_cuadernillo(plan: dict[str, Any], grado: int) -> dict[str, Any]:
    """Pide a Gemini (vía function calling) el contenido estructurado del
    cuadernillo para UN grado. Devuelve el dict de parámetros con que
    Gemini invocó la función.
    """
    modelo = genai.GenerativeModel(
        settings.gemini_model,
        tools=[{
            "function_declarations": [{
                "name": "armar_cuadernillo_grado",
                "description": "Define el contenido imprimible del cuadernillo de un grado específico",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "titulo": {"type": "string"},
                        "introduccion": {"type": "string",
                                         "description": "2-3 oraciones que el niño leerá al inicio"},
                        "ejercicios": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "enunciado": {"type": "string"},
                                    "icono_sugerido": {
                                        "type": "string",
                                        "description": "Nombre del ícono del set prediseñado "
                                                       "(manzana, estrella, numero, animal, lapiz, etc.)"
                                    },
                                },
                                "required": ["enunciado", "icono_sugerido"],
                            },
                        },
                        "cierre": {"type": "string"},
                    },
                    "required": ["titulo", "introduccion", "ejercicios", "cierre"],
                },
            }]
        }],
    )
    bloque = next((b for b in plan["bloques"] if b["grado"] == grado), None)
    if not bloque:
        raise ValueError(f"No hay bloque para grado {grado} en el plan")

    response = modelo.generate_content(
        f"Arma el cuadernillo imprimible para {grado}° de primaria basado en este bloque: {bloque}\n"
        "Fundamenta el contenido en el plan (no inventes temas fuera de él).",
        tool_config={"function_calling_config": {"mode": "ANY"}},
    )
    call = response.candidates[0].content.parts[0].function_call
    return dict(call.args)
