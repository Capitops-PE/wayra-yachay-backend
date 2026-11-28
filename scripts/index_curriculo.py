"""Indexa documentos del currículo del Minedu en pgvector.

Uso:
    python scripts/index_curriculo.py data/curriculo_minedu/

Espera una estructura de carpetas tipo:
    data/curriculo_minedu/
        grado_1/
            matematica.txt
            comunicacion.txt
        grado_2/
            ...

Cada archivo .txt (o .pdf, si no hay .txt para esa area) se parte en chunks
de ~500 caracteres y se embebe con gemini-embedding-001 de Google (768 dims).
"""
from __future__ import annotations

import sys
from pathlib import Path
from uuid import uuid4

import google.generativeai as genai
from pypdf import PdfReader
from sqlalchemy import delete

from app.config import settings
from app.database import SessionLocal
from app.models import CurriculoChunk

CHUNK_SIZE = 500


def chunkify(texto: str, size: int = CHUNK_SIZE) -> list[str]:
    palabras = texto.split()
    chunks, buf = [], []
    tam = 0
    for w in palabras:
        buf.append(w)
        tam += len(w) + 1
        if tam >= size:
            chunks.append(" ".join(buf))
            buf, tam = [], 0
    if buf:
        chunks.append(" ".join(buf))
    return chunks


def embed(texto: str) -> list[float]:
    resp = genai.embed_content(
        model="models/gemini-embedding-001",
        content=texto,
        output_dimensionality=768,
    )
    return resp["embedding"]


def leer_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join(pagina.extract_text() or "" for pagina in reader.pages)


def archivos_por_area(grado_dir: Path) -> list[Path]:
    """Un archivo por area dentro de grado_dir: prioriza .txt sobre .pdf."""
    vistos: dict[str, Path] = {}
    for area_file in sorted(grado_dir.glob("*.pdf")):
        vistos[area_file.stem] = area_file
    for area_file in sorted(grado_dir.glob("*.txt")):
        vistos[area_file.stem] = area_file
    return [vistos[area] for area in sorted(vistos)]


def main(root: Path) -> None:
    if not settings.gemini_api_key:
        print("Falta GEMINI_API_KEY en .env")
        sys.exit(1)
    genai.configure(api_key=settings.gemini_api_key)

    db = SessionLocal()
    db.execute(delete(CurriculoChunk))
    db.commit()
    print("Tabla curriculo_chunks vaciada")

    total = 0
    for grado_dir in sorted(root.glob("grado_*")):
        grado = int(grado_dir.name.split("_")[1])
        for area_file in archivos_por_area(grado_dir):
            area = area_file.stem
            if area_file.suffix == ".pdf":
                texto = leer_pdf(area_file)
            else:
                texto = area_file.read_text(encoding="utf-8")
            chunks = chunkify(texto)
            for ch in chunks:
                vec = embed(ch)
                db.add(CurriculoChunk(
                    id=uuid4(), source="dcn", grado=grado, area=area,
                    chunk_text=ch, embedding=vec,
                ))
                total += 1
            print(f"  grado {grado} / {area}: {len(chunks)} chunks")
    db.commit()
    db.close()
    print(f"\nListo. {total} chunks indexados.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python scripts/index_curriculo.py <ruta/al/curriculo>")
        sys.exit(1)
    main(Path(sys.argv[1]))
