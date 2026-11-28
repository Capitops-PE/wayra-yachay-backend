"""Búsqueda semántica sobre el currículo del Minedu con pgvector."""
from __future__ import annotations

import google.generativeai as genai
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import CurriculoChunk


def _embed(texto: str) -> list[float]:
    """Embedding con gemini-embedding-001 de Google, truncado a 768 dims
    (coincide con la columna vector(768) de curriculo_chunks)."""
    if not settings.gemini_api_key:
        # Fallback para desarrollo sin API key: embedding dummy.
        return [0.0] * 768
    resp = genai.embed_content(
        model="models/gemini-embedding-001",
        content=texto,
        output_dimensionality=768,
    )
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
