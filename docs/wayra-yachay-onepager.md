# Wayra Yachay — Radio-Clase Generada por IA — One-pager

## Problema

En escuelas rurales multigrado de primaria (1° a 6°) de la sierra peruana, un solo docente enseña simultáneamente a los seis grados en una misma aula, sin material diferenciado por edad y sin tiempo para prepararlo. La mayoría de los alumnos no tiene smartphone (celulares básicos tipo Nokia o ninguno), por lo que cualquier solución educativa que dependa de pantallas para el niño queda fuera de alcance. Hoy el docente enseña "a todos igual", aunque un niño de 1° y uno de 6° no procesan el mismo contenido de la misma forma. El proyecto pasa de "dar una clase genérica" a generar, a partir de lo que el docente ya dicta en vivo, una clase distinta por cada grado presente — en audio e imagen — lista para reproducirse sin depender de un celular inteligente.

## Usuarios

- **Docente**: dicta el tema por voz como si enseñara en vivo, marca los grados presentes ese día (cualquier combinación de 1° a 6°), toma una foto de lo que escribió en la pizarra como apoyo, y descarga el pack generado (audio por grado + un cuadernillo PDF por grado + guion). No necesita preparar nada de antemano.
- **Alumno** (indirecto): escucha su bloque de audio — adaptado a su grado — por una radio o parlante del aula; no interactúa directamente con el sistema ni necesita un dispositivo propio.
- **UGEL / supervisor** (opcional, a futuro): panel de solo lectura para ver qué temas se están generando y qué docentes son más activos. No es parte del MVP del hackathon.

## Solución propuesta (MVP)

- **App del docente** en PWA (HTML/CSS/JS instalable), pensada para un Android básico y conectividad intermitente: elegir tema + grados → grabar voz → adjuntar foto de la pizarra → botón "generar".
- **Backend en Python + FastAPI**, orquestando el pipeline de Gemini:
  1. **Plan de clase** (multimodal + RAG, una sola llamada): Gemini entiende el audio del docente y la foto de la pizarra de forma nativa (sin transcripción externa aparte), cruza con fragmentos del Currículo Nacional (DCN Minedu) por cada grado marcado, y devuelve un plan estructurado con un bloque por grado.
  2. **Guion de radio-clase**: convierte el plan en un guion de audio diferenciado por grado (más simple y repetitivo para 1°-2°, intermedio para 3°-4°, más denso para 5°-6°), con ejemplos del contexto rural.
  3. **Audio de salida**: en español, generado directamente por Gemini en modo de audio nativo (un audio por grado), con Google Cloud TTS como respaldo silencioso si esa llamada falla el día de la demo.
  4. **Function calling del cuadernillo**: Gemini devuelve el contenido estructurado (texto + ícono sugerido) por grado, fundamentado en el mismo plan con grounding RAG; el backend renderiza un PDF independiente por cada grado, con íconos/clipart prediseñados (no imágenes generadas por IA, para mantenerlo realista en 2 días).
- **RAG sobre el DCN Minedu** (PostgreSQL + pgvector) como base de conocimiento curricular por grado y área.
- **Canal de distribución construido para el hackathon**: USB → radio o parlante del aula (el docente descarga el pack a una memoria USB y la conecta directamente). Es el canal más simple de demostrar en vivo durante el pitch.
- **Impresión del cuadernillo** como respaldo para aulas sin ningún dispositivo de audio: se imprime un cuadernillo PDF distinto por cada grado presente, no un único PDF con secciones.

## Fuera de alcance (por ahora)

- Parlante Bluetooth directo (se menciona como roadmap, no se construye).
- Integración real con una radio comunitaria (se explica en el pitch, no se implementa).
- Audio en quechua u otro idioma (el MVP es 100% en español; queda como posible extensión futura).
- Panel UGEL con analítica detallada (se menciona para mostrar escalabilidad, no se construye).
- Sincronización offline avanzada (cola persistente, reintento automático en segundo plano).
- Autenticación real de docentes (se mockea).

## Métricas de éxito

- Tiempo desde que el docente termina de dictar hasta tener el pack de audio listo para reproducir (objetivo: demo en menos de 60 segundos para el pitch).
- Cobertura del RAG sobre el DCN Minedu para los grados y áreas priorizadas (matemática y comunicación, que cubren la mayor parte del currículo de primaria).
- Costo de procesamiento por pack generado (llamadas a Gemini, incluyendo audio nativo) dentro de un rango despreciable para una demo.
- Contenido generado (audio e imagen) percibido como realmente distinto y adecuado por grado, no una copia del mismo texto con otra voz.

## Restricciones

- Hackathon de 2 días (Build with Gemini, UPC, 27-28 nov 2026), equipo pequeño construyendo todo el sistema.
- Presupuesto mínimo: capas gratuitas de hosting (localhost + ngrok para la demo).
- El alumno nunca interactúa con un smartphone ni con internet: toda la salida debe llegar por un canal sin pantalla (audio o impreso).
- El MVP se construye y se demuestra 100% en español.
- El contenido generado debe ser trazable al currículo oficial del Minedu (vía RAG), no solo una improvisación de la IA sobre el audio del docente.

## Riesgos / dudas abiertas

- Calidad pedagógica real del guion generado por IA para niños de distintas edades dentro de la misma aula multigrado — falta validarlo con un docente real.
- Confiabilidad del audio nativo de Gemini (capacidad más nueva y menos probada): puede fallar o comportarse distinto el día de la demo; necesita el respaldo con Cloud TTS bien probado antes del pitch.
- Latencia del pipeline completo (entendimiento multimodal + guion + audio nativo por grado): puede acercarse a 30-60 segundos, lo que obliga a tener packs pre-generados como respaldo en la demo en vivo.
- Cobertura real del DCN Minedu en el vector DB: si faltan fragmentos para un área o grado, el plan generado puede volverse genérico.
- Aún no se ha probado el flujo completo (voz + foto → Gemini → audio por USB → radio/parlante) con un docente y un aula real.
