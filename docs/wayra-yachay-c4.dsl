workspace "Wayra Yachay" "Radio-clases generadas por IA para escuelas rurales multigrado de primaria — un docente dicta por voz + foto de la pizarra, y el sistema genera audio y cuadernillo diferenciados por cada grado presente en el aula" {

    model {

        group "Actores del Sistema" {
            docente = person "Docente"  "Dicta la clase por voz, marca los grados presentes, adjunta foto de la pizarra y descarga el pack generado." "Docente"
            alumno  = person "Alumno"   "Escucha el audio de su grado y usa el cuadernillo impreso. No interactúa directamente con el software." "Alumno"
        }

        wayraYachay = softwareSystem "Wayra Yachay" "Convierte la clase dictada por el docente en una radio-clase y un cuadernillo diferenciados por cada grado del aula multigrado" "WayraYachay" {

            appDocente = container "App del Docente (PWA)" "App web instalable para un Android básico: elegir grados, grabar voz, adjuntar foto de la pizarra, generar y descargar el pack" "HTML / CSS / JS (vanilla)" "AppDocente"

            backend = container "Backend" "Orquesta el pipeline de Gemini (entendimiento multimodal, RAG, generación de audio y cuadernillo) y arma el pack final" "Python / FastAPI" "Backend" {

                // ── BC 1: Plan y Guion (IA) ──────────────────────────────
                planGuionBC = component "Plan y Guion (IA)" "Recibe audio + foto de la pizarra + grados marcados; en una sola llamada multimodal a Gemini consulta el currículo (RAG) y genera el plan de clase y el guion diferenciado por grado" "Módulo FastAPI" "BoundedContext"

                // ── BC 2: Audio ───────────────────────────────────────────
                audioBC = component "Audio" "Genera el audio final por grado en español: llamada de audio nativo de Gemini, con Cloud TTS como respaldo silencioso si falla" "Módulo FastAPI" "BoundedContext"

                // ── BC 3: Cuadernillo ─────────────────────────────────────
                cuadernilloBC = component "Cuadernillo" "Function calling: Gemini devuelve el contenido estructurado (texto + ícono sugerido) por grado, fundamentado en el plan con RAG; este componente renderiza un PDF por grado (archivo independiente, no secciones de un mismo PDF) con íconos/clipart prediseñados" "Módulo FastAPI (reportlab/weasyprint)" "BoundedContext"

                // ── BC 4: Pack ─────────────────────────────────────────────
                packBC = component "Pack" "Empaqueta los audios por grado + los cuadernillos por grado + el guion en un solo pack descargable; gestiona el estado (generando/listo/error)" "Módulo FastAPI" "BoundedContext"
            }

            database = container "PostgreSQL + pgvector" "Docentes, aulas, packs, audios por grado y los chunks del currículo nacional (RAG)" "PostgreSQL 16" "Database"

            storage = container "Storage de archivos" "Audios MP3 por grado y cuadernillos PDF por grado (un PDF independiente por cada grado, no uno por pack) generados, listos para descargar a una memoria USB" "Filesystem / Cloud Storage" "Storage"
        }

        // ── Infraestructura física del aula (no es software) ─────────────────
        radioParlante = softwareSystem "Radio o parlante del aula" "Dispositivo físico con entrada USB presente en el aula rural; reproduce el pack descargado, sin requerir internet ni smartphone" "Infraestructura"

        // ── Sistemas externos ────────────────────────────────────────────────
        geminiAPI = softwareSystem "Gemini API" "Modelo multimodal de Google: entiende audio+foto de entrada, genera el plan/guion con RAG, produce audio nativo de salida y ejecuta function calling para el cuadernillo" "ExternalSystem"
        cloudTTS  = softwareSystem "Google Cloud Text-to-Speech" "Respaldo silencioso: genera el audio en español a partir del guion de texto si la llamada de audio nativo de Gemini falla" "ExternalSystem"

        // ── Actor → Aplicación ────────────────────────────────────────────────
        docente -> appDocente "Dicta la clase, marca grados, adjunta foto de la pizarra, descarga el pack"

        // ── Aplicación → Backend ─────────────────────────────────────────────
        appDocente -> backend "Envía audio + foto + grados; consulta estado y descarga el pack generado" "HTTPS / JSON + multipart"

        // ── Backend → Infraestructura y externos ────────────────────────────
        backend -> database  "Lee y escribe el modelo relacional" "JDBC/SQL"
        backend -> storage   "Guarda y sirve audios y cuadernillos" "Filesystem API"
        planGuionBC -> geminiAPI "Envía audio+foto+contexto RAG, recibe plan y guion por grado" "HTTPS / JSON (multimodal)"
        audioBC     -> geminiAPI "Solicita audio nativo por grado" "HTTPS / audio nativo"
        audioBC     -> cloudTTS  "Reintenta con TTS si el audio nativo falla" "HTTPS / JSON"
        cuadernilloBC -> geminiAPI "Function calling: contenido estructurado del cuadernillo por grado" "HTTPS / JSON (tools)"

        // ── Relaciones entre bounded contexts del backend ───────────────────
        planGuionBC -> audioBC      "Pasa el guion por grado"
        planGuionBC -> cuadernilloBC "Pasa el plan con grounding RAG"
        audioBC       -> packBC     "Entrega los audios generados"
        cuadernilloBC -> packBC     "Entrega los cuadernillos generados por grado"
        packBC        -> database   "Persiste el pack y sus audios por grado"
        packBC        -> storage    "Guarda los archivos finales del pack"

        // ── Salida física al aula (sin internet, sin smartphone) ────────────
        docente       -> radioParlante "Conecta la USB con el pack descargado"
        radioParlante -> alumno        "Reproduce el audio de su grado"

    }

    views {

        systemContext wayraYachay "Contexto" {
            include *
            autolayout lr
            description "Diagrama de Contexto (C1): Wayra Yachay, sus actores y cómo el pack llega al aula sin smartphones"
        }

        container wayraYachay "Contenedores" {
            include *
            autolayout lr
            description "Diagrama de Contenedores (C2): la PWA del docente, el backend, la base de datos y el storage"
        }

        component backend "Componentes_Backend" {
            include *
            autolayout lr
            description "Diagrama de Componentes (C3) del backend: los 4 bounded contexts del pipeline (Plan y Guion, Audio, Cuadernillo, Pack)"
        }

        styles {
            element "Person" {
                shape person
                background #08427B
                color #ffffff
            }
            element "Docente" {
                background #1168BD
            }
            element "Alumno" {
                background #6B8E9E
            }
            element "WayraYachay" {
                background #438DD5
                color #ffffff
            }
            element "AppDocente" {
                background #7CB342
                color #ffffff
                shape WebBrowser
            }
            element "Backend" {
                background #3E8ACC
                color #ffffff
            }
            element "Database" {
                shape cylinder
                background #1E7C3A
                color #ffffff
            }
            element "Storage" {
                shape folder
                background #F4B400
                color #000000
            }
            element "BoundedContext" {
                background #85BBF0
                color #000000
            }
            element "ExternalSystem" {
                background #999999
                color #ffffff
            }
            element "Infraestructura" {
                background #B08968
                color #ffffff
                shape component
            }
        }
    }
}
