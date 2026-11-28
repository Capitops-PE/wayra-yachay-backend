"""Búsqueda semántica sobre el currículo del Minedu con pgvector."""
from __future__ import annotations

import google.generativeai as genai
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import CurriculoChunk


def _embed(texto: str) -> list[float]:
    """Embedding con text-embedding-004 de Google (768 dims)."""
    if not settings.gemini_api_key:
        # Fallback para desarrollo sin API key: embedding dummy.
        return [0.0] * 768
    resp = genai.embed_content(model="models/text-embedding-004", content=texto)
    return resp["embedding"]


def buscar_fragmentos_dcn(db: Session, tema: str, grados: list[int], top_k: int = 5) -> list[str]:
    """Devuelve los fragmentos del currículo más relevantes para el tema + grados."""
    query_text = f"{tema} grados {','.join(map(str, grados))}"
    query_vec = _embed(query_text)

    stmt = (
        select(CurriculoChunk.chunk_text, CurriculoChunk.grado, CurriculoChunk.area)
        .where(CurriculoChunk.grado.in_(grados))
        .order_by(CurriculoChunk.embedding.cosine_distance(query_vec))
        .limit(top_k)
    )
    rows = db.execute(stmt).all()
    return [f"[grado {g} / {a}] {t}" for (t, g, a) in rows]
