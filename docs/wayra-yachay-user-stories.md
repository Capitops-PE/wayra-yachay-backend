# Wayra Yachay — User Stories (MVP del hackathon)

## 1. Generar la radio-clase dictando en vivo

**Como** docente de un aula multigrado rural,
**quiero** dictar mi clase por voz y adjuntar una foto de lo que escribí en la pizarra,
**para** no tener que preparar material por separado para cada grado.

**Criterios de aceptación:**
- Puedo elegir cualquier combinación de grados (1° a 6°) antes de grabar.
- Puedo grabar el audio directo desde la app, sin pasos intermedios.
- Adjuntar la foto de la pizarra es obligatorio antes de poder enviar.
- Al enviar, veo el estado "generando" sin que la app se quede colgada.

---

## 2. Recibir contenido diferenciado por grado

**Como** docente,
**quiero** que el sistema me entregue un audio y un cuadernillo PDF distintos para cada grado que marqué,
**para** que cada niño reciba contenido a su nivel sin que yo tenga que adaptarlo manualmente.

**Criterios de aceptación:**
- Si marqué 3 grados, obtengo 3 audios y 3 cuadernillos PDF separados, uno por grado, no un único archivo con secciones.
- El lenguaje del audio de 1° es claramente más simple que el de 6° (más corto, más repetitivo).
- Cada cuadernillo trae ejercicios propios de su grado, no solo texto copiado del guion.

---

## 3. Llevar la clase al aula sin internet ni smartphone del alumno

**Como** docente,
**quiero** descargar el pack a una memoria USB y conectarla directo a la radio o parlante del aula,
**para** que los niños escuchen su clase sin que nadie necesite un celular inteligente ni señal.

**Criterios de aceptación:**
- El audio descargado es un MP3 estándar, reproducible por cualquier radio con entrada USB.
- Puedo descargar los audios de todos los grados en una sola acción, no uno por uno.
- Cada cuadernillo (uno por grado) se puede imprimir directamente sin pasos de conversión adicionales.

---

## 4. Que la clase no se caiga si el audio nativo de Gemini falla

**Como** docente a punto de dar la clase,
**quiero** que el sistema me entregue el audio aunque la generación de voz nativa de Gemini falle,
**para** no quedarme sin material en el momento de usarlo.

**Criterios de aceptación:**
- Si la llamada de audio nativo falla o tarda demasiado, el sistema reintenta automáticamente con Cloud TTS sin que yo tenga que hacer nada.
- El estado del pack nunca queda en "error" si existe un camino de respaldo disponible.
- (Para la demo) existen packs pre-generados como última red de seguridad si ambos caminos fallan en vivo.

---

## 5. Que el contenido sea fiel al currículo oficial, no improvisado

**Como** docente,
**quiero** que los ejercicios y el cuadernillo generados respeten el currículo nacional del grado correspondiente,
**para** poder confiar en el material sin tener que revisarlo a detalle cada vez.

**Criterios de aceptación:**
- El plan de clase se genera consultando el Currículo Nacional (DCN Minedu) real, no solo lo que dije en el audio.
- Si el tema no tiene cobertura en el currículo cargado, el sistema no inventa contenido — avisa que el tema no está cubierto en vez de generar algo genérico.

---

## 6. Revisar mis clases generadas anteriormente

**Como** docente,
**quiero** ver un listado de los packs que ya generé,
**para** reutilizar o volver a descargar una clase sin tener que grabarla de nuevo.

**Criterios de aceptación:**
- Puedo ver el tema, la fecha y el estado de cada pack generado.
- Puedo volver a descargar el audio o el cuadernillo de cualquier grado de un pack anterior en cualquier momento.

---

## Priorización para las 48 horas

| # | Historia | Prioridad |
|---|----------|-----------|
| 1 | Generar dictando en vivo | **Must have** — es el punto de entrada de todo |
| 2 | Contenido diferenciado por grado | **Must have** — es el diferenciador del proyecto |
| 3 | USB → radio/parlante | **Must have** — es el momento central del pitch |
| 4 | Respaldo si falla el audio nativo | **Must have** — sin esto, la demo en vivo es un riesgo real |
| 5 | Fidelidad al currículo (RAG) | **Should have** — fuerte para el pitch, pero tolera una versión más simple si falta tiempo |
| 6 | Listado de packs anteriores | **Nice to have** — útil pero no crítico para la demo |
