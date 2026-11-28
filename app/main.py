"""Punto de entrada de la aplicación FastAPI."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import aulas, docentes, packs
from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

app = FastAPI(
    title="Wayra Yachay API",
    version="0.1.0",
    description=(
        "Backend del proyecto Wayra Yachay (Build with Gemini UPC 2026). "
        "Convierte el audio y la foto de la pizarra del docente en una radio-clase "
        "diferenciada por cada grado de primaria presente en el aula."
    ),
)

# La PWA del docente se sirve desde otro origen; CORS abierto para la demo.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(docentes.router)
app.include_router(aulas.router)
app.include_router(packs.router)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "demo_mode": str(settings.demo_mode).lower(),
        "gemini_configured": bool(settings.gemini_api_key) and "true" or "false",
    }
