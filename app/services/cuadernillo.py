"""BC 3 — Cuadernillo.

Genera UN PDF por grado:
  1) pide a Gemini (vía function calling) el contenido estructurado,
  2) renderiza el PDF con reportlab + íconos prediseñados (sin IA de imagen).
"""
from __future__ import annotations

import io
import logging
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.gemini import client as gemini

logger = logging.getLogger(__name__)

# Íconos prediseñados (en versión texto para simplicidad; en producción serían
# SVG/PNG de un set propio). El mapeo decide cómo se marca cada ejercicio.
ICONOS = {
    "manzana": "●",
    "estrella": "★",
    "numero": "#",
    "animal": "◉",
    "lapiz": "✎",
    "circulo": "○",
    "cuadrado": "■",
    "flecha": "➤",
}


def generar_cuadernillo(plan: dict[str, Any], grado: int) -> bytes:
    """Devuelve el PDF del grado como bytes."""
    contenido = gemini.generar_contenido_cuadernillo(plan, grado)
    return _render_pdf(contenido, grado)


def _render_pdf(contenido: dict[str, Any], grado: int) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm,
                            leftMargin=2*cm, rightMargin=2*cm,
                            title=f"Wayra Yachay — Grado {grado}°")

    styles = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "titulo", parent=styles["Title"], fontSize=24, spaceAfter=16,
        textColor=colors.HexColor("#2b6cb0"), alignment=1,
    )
    estilo_grado = ParagraphStyle(
        "grado", parent=styles["Normal"], fontSize=14, spaceAfter=20,
        textColor=colors.HexColor("#6B8E9E"), alignment=1,
    )
    estilo_intro = ParagraphStyle(
        "intro", parent=styles["Normal"], fontSize=12, leading=18, spaceAfter=24,
    )
    estilo_ejercicio = ParagraphStyle(
        "ejercicio", parent=styles["Normal"], fontSize=13, leading=20, leftIndent=18,
    )
    estilo_cierre = ParagraphStyle(
        "cierre", parent=styles["Italic"], fontSize=11, spaceBefore=24,
        textColor=colors.HexColor("#4a5568"),
    )

    flowables = []
    flowables.append(Paragraph(contenido.get("titulo", "Mi clase de hoy"), estilo_titulo))
    flowables.append(Paragraph(f"Grado: {grado}°", estilo_grado))
    flowables.append(Paragraph(contenido.get("introduccion", ""), estilo_intro))

    ejercicios = contenido.get("ejercicios", [])
    rows = []
    for i, ej in enumerate(ejercicios, start=1):
        icono = ICONOS.get(ej.get("icono_sugerido", "circulo"), "○")
        rows.append([
            Paragraph(f"<b>{icono}</b>", estilo_ejercicio),
            Paragraph(f"<b>{i}.</b> {ej['enunciado']}", estilo_ejercicio),
        ])

    if rows:
        tabla = Table(rows, colWidths=[1.2*cm, None])
        tabla.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ]))
        flowables.append(tabla)

    flowables.append(Spacer(1, 24))
    flowables.append(Paragraph(contenido.get("cierre", "¡Hasta la próxima clase!"), estilo_cierre))

    doc.build(flowables)
    return buf.getvalue()
