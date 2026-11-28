"""Endpoints de aulas."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Aula, Docente
from app.schemas import AulaIn, AulaOut

router = APIRouter(prefix="/api/aulas", tags=["aulas"])


@router.post("", response_model=AulaOut, status_code=201)
def crear_aula(data: AulaIn, db: Session = Depends(get_db)):
    if not db.get(Docente, data.docente_id):
        raise HTTPException(404, f"Docente {data.docente_id} no encontrado")

    for g in data.grados:
        if g < 1 or g > 6:
            raise HTTPException(400, f"Grado inválido: {g}. Debe estar entre 1 y 6.")

    aula = Aula(docente_id=data.docente_id, grados=data.grados)
    db.add(aula)
    db.commit()
    db.refresh(aula)
    return aula
