"""Prompts para las llamadas al modelo.

Centralizados aquí para poder iterar sin tocar la lógica de orquestación.
"""
from typing import Any


def prompt_plan_de_clase(tema: str, grados: list[int], indicacion_extra: str | None,
                         fragmentos_dcn: list[str]) -> str:
    fragmentos = "\n---\n".join(fragmentos_dcn) if fragmentos_dcn else "(no se encontraron fragmentos)"
    extra = f"\nIndicación adicional del docente: {indicacion_extra}" if indicacion_extra else ""

    return f"""Eres un asistente pedagógico para docentes rurales peruanos en aulas multigrado de primaria.

El docente acaba de dictar una clase (audio adjunto) y escribió en su pizarra (foto adjunta).
Tema que el docente está enseñando: {tema}
Grados presentes en el aula el día de hoy: {grados}
{extra}

Fragmentos oficiales del Currículo Nacional (DCN Minedu) relevantes:
{fragmentos}

Tarea: diseña un plan de radio-clase para esta aula multigrado, con UN BLOQUE DIFERENCIADO POR CADA GRADO.
Reglas estrictas:
- 1°-2°: lenguaje muy simple, oraciones cortas, repetición, duración corta (3-5 min).
- 3°-4°: lenguaje intermedio, ejemplos concretos, duración 5-8 min.
- 5°-6°: lenguaje más denso, puede incluir razonamiento, duración 8-12 min.
- Cada bloque debe respetar las competencias oficiales del DCN para ese grado.
- Usa ejemplos del contexto rural andino (chacra, animales, mercado, familia).

Devuelve SOLO un JSON válido con esta estructura (sin texto adicional):
{{
  "tema": "{tema}",
  "grados": {grados},
  "bloques": [
    {{
      "grado": <int>,
      "objetivo_aprendizaje": "<string, 1 frase>",
      "duracion_segundos": <int>,
      "contenido_narrativo": "<string, 2-4 oraciones de la explicación>",
      "ejercicios": [
        {{"enunciado": "<string>", "respuesta_esperada": "<string>"}}
      ]
    }}
  ]
}}
"""


def prompt_guion_por_grado(bloque: dict[str, Any]) -> str:
    return f"""Convierte este bloque pedagógico en el guion exacto de un audio tipo radio-clase para niños de {bloque['grado']}° de primaria.

Bloque:
{bloque}

Reglas del guion:
- Habla directo al niño ("Hola chicos de {bloque['grado']}°...").
- Usa pausas explícitas marcadas con [PAUSA 3s] cuando el niño deba pensar o escribir.
- Tono cálido, cercano, nunca condescendiente.
- Duración objetivo: {bloque['duracion_segundos']} segundos leídos en voz natural.
- Termina con una frase de cierre breve y una invitación a la siguiente sesión.

Devuelve SOLO el texto del guion, sin encabezados ni comentarios.
"""


def instruccion_audio_nativo(guion: str, grado: int) -> str:
    return f"""Narra el siguiente guion de radio-clase con voz cálida, clara y pausada, apropiada para niños de {grado}° de primaria en una escuela rural.
Respeta las marcas [PAUSA Ns] como silencios reales en el audio.
Habla en español neutro peruano.

Guion:
{guion}
"""
