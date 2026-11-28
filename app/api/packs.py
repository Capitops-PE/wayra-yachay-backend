"""Endpoints de packs — el corazón de la API."""
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AudioGrado, Pack
from app.schemas import AudioGradoResumen, PackCreateResponse, PackEstado
from app.services import pack as pack_svc

router = APIRouter(prefix="/api/packs", tags=["packs"])


@router.post("", response_model=PackCreateResponse, status_code=202)
async def crear_pack(
    background_tasks: BackgroundTasks,
    aula_id: UUID = Form(...),
    tema: str = Form(...),
    audio: UploadFile = File(...),
    foto_pizarra: UploadFile = File(...),
    indicacion_extra: str | None = Form(None),
    db: Session = Depends(get_db),
):
    """Punto de entrada principal: recibe audio + foto + metadatos y dispara el
    pipeline de Gemini en background. Responde 202 inmediatamente con el id."""
    audio_bytes = await audio.read()
    foto_bytes = await foto_pizarra.read()

    if not audio_bytes:
        raise HTTPException(400, "El audio está vacío")
    if not foto_bytes:
        raise HTTPException(400, "La foto de la pizarra está vacía")

    audio_ext = (audio.filename or "entrada.mp3").rsplit(".", 1)[-1].lower()
    foto_ext = (foto_pizarra.filename or "entrada.jpg").rsplit(".", 1)[-1].lower()

    pack = pack_svc.crear_pack_inicial(
        db=db,
        aula_id=aula_id,
        tema=tema,
        indicacion_extra=indicacion_extra,
        audio_bytes=audio_bytes,
        foto_bytes=foto_bytes,
        audio_ext=audio_ext,
        foto_ext=foto_ext,
    )

    background_tasks.add_task(pack_svc.ejecutar_pipeline, pack.id)
    return PackCreateResponse(pack_id=pack.id, estado="generando")


@router.get("/{pack_id}", response_model=PackEstado)
def obtener_pack(pack_id: UUID, db: Session = Depends(get_db)):
    pack = db.get(Pack, pack_id)
    if not pack:
        raise HTTPException(404, "Pack no encontrado")

    base = PackEstado(id=pack.id, estado=pack.estado, tema=pack.tema)

    if pack.estado == "generando":
        base.paso_actual = pack.paso_actual
        return base
    if pack.estado == "error":
        base.detalle = pack.detalle_error
        return base

    audios = db.execute(
        select(AudioGrado).where(AudioGrado.pack_id == pack.id).order_by(AudioGrado.grado)
    ).scalars().all()

    base.grados = [a.grado for a in audios]
    base.audios = [
        AudioGradoResumen(
            grado=a.grado,
            duracion_segundos=a.duracion_segundos,
            generado_con=a.generado_con,
            cuadernillo_disponible=bool(a.cuadernillo_url),
        )
        for a in audios
    ]
    base.generado_en = pack.generado_en
    return base


@router.get("/{pack_id}/audio/{grado}")
def descargar_audio(pack_id: UUID, grado: int, db: Session = Depends(get_db)):
    row = db.execute(
        select(AudioGrado).where(AudioGrado.pack_id == pack_id, AudioGrado.grado == grado)
    ).scalar_one_or_none()
    if row is None or not row.audio_url:
        raise HTTPException(404, f"No hay audio para grado {grado} en este pack")
    return FileResponse(row.audio_url, media_type="audio/mpeg",
                        filename=f"{pack_id}_grado{grado}.mp3")


@router.get("/{pack_id}/cuadernillo/{grado}")
def descargar_cuadernillo(pack_id: UUID, grado: int, db: Session = Depends(get_db)):
    """Un PDF SEPARADO por cada grado (no un PDF con secciones)."""
    row = db.execute(
        select(AudioGrado).where(AudioGrado.pack_id == pack_id, AudioGrado.grado == grado)
    ).scalar_one_or_none()
    if row is None or not row.cuadernillo_url:
        raise HTTPException(404, f"No hay cuadernillo para grado {grado} en este pack")
    return FileResponse(row.cuadernillo_url, media_type="application/pdf",
                        filename=f"{pack_id}_grado{grado}.pdf")


@router.get("/{pack_id}/guion")
def descargar_guion(pack_id: UUID, db: Session = Depends(get_db)):
    pack = db.get(Pack, pack_id)
    if not pack:
        raise HTTPException(404, "Pack no encontrado")
    if not pack.guion_completo:
        raise HTTPException(404, "El guion aún no está disponible")
    return Response(content=pack.guion_completo, media_type="text/plain; charset=utf-8")
