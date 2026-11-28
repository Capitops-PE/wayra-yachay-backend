"""Endpoints de docentes."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Docente, Pack
from app.schemas import DocenteIn, DocenteOut, PackResumen, PacksList

router = APIRouter(prefix="/api/docentes", tags=["docentes"])


@router.post("", response_model=DocenteOut, status_code=201)
def crear_docente(data: DocenteIn, db: Session = Depends(get_db)):
    docente = Docente(**data.model_dump())
    db.add(docente)
    db.commit()
    db.refresh(docente)
    return docente


@router.get("/{docente_id}/packs", response_model=PacksList)
def listar_packs_docente(docente_id: UUID, db: Session = Depends(get_db)):
    if not db.get(Docente, docente_id):
        raise HTTPException(404, "Docente no encontrado")

    stmt = (
        select(Pack)
        .join(Pack.aula)
        .where(Pack.aula.has(docente_id=docente_id))
        .order_by(Pack.creado_en.desc())
    )
    packs = db.execute(stmt).scalars().all()
    return PacksList(packs=[PackResumen.model_validate(p) for p in packs])
