"""Crea un docente y un aula de ejemplo para la demo del pitch."""
from uuid import uuid4

from app.database import SessionLocal
from app.models import Aula, Docente


def main() -> None:
    db = SessionLocal()

    docente = Docente(
        nombre="María Quispe",
        dni="12345678",
        ugel="UGEL Paruro",
        escuela="IE 50123 — Comunidad Qollpa",
    )
    db.add(docente)
    db.flush()

    aula = Aula(docente_id=docente.id, grados=[1, 3, 5])
    db.add(aula)
    db.commit()

    print(f"Docente creado: {docente.id}  nombre='{docente.nombre}'")
    print(f"Aula creada:    {aula.id}  grados={aula.grados}")
    db.close()


if __name__ == "__main__":
    main()
