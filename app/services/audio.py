"""BC 2 — Audio.

Genera el MP3 por grado:
  1) intenta primero con audio nativo de Gemini,
  2) si falla, reintenta silenciosamente con Google Cloud Text-to-Speech.
"""
from __future__ import annotations

import logging
from typing import Literal

from google.cloud import texttospeech

from app.config import settings
from app.gemini import client as gemini
from app.gemini.client import AudioNativoError

logger = logging.getLogger(__name__)

GeneradoCon = Literal["gemini_nativo", "cloud_tts"]


def generar_audio(guion: str, grado: int) -> tuple[bytes, GeneradoCon]:
    """Devuelve (bytes_mp3, cómo se generó). Nunca lanza: si todo falla,
    propaga la última excepción como última red de seguridad.
    """
    try:
        data = gemini.generar_audio_nativo(guion, grado)
        return data, "gemini_nativo"
    except AudioNativoError as e:
        logger.info("audio_nativo cayó para grado=%s (%s); reintento con Cloud TTS", grado, e)
        return _cloud_tts(guion), "cloud_tts"


def _cloud_tts(guion: str) -> bytes:
    """Respaldo silencioso: convierte el guion a MP3 con Google Cloud TTS."""
    client = texttospeech.TextToSpeechClient()
    input_ = texttospeech.SynthesisInput(text=_limpiar_marcas_pausa(guion))
    voice = texttospeech.VoiceSelectionParams(
        language_code=settings.tts_language_code,
        name=settings.tts_voice_name,
    )
    audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
    response = client.synthesize_speech(input=input_, voice=voice, audio_config=audio_config)
    return response.audio_content


def _limpiar_marcas_pausa(guion: str) -> str:
    """Cloud TTS no respeta [PAUSA Ns]; lo reemplazamos por un punto largo."""
    import re
    return re.sub(r"\[PAUSA \d+s?\]", "... ", guion)
