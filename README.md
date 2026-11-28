# Wayra Yachay — Backend

Backend del proyecto Wayra Yachay (Build with Gemini UPC 2026): convierte el audio del docente + la foto de la pizarra en una radio-clase diferenciada por cada grado de primaria presente en el aula.

## Stack

- **Python 3.11** + **FastAPI**
- **PostgreSQL 16 + pgvector** (RAG sobre el currículo del Minedu)
- **Google Gemini API** (entendimiento multimodal + audio nativo + function calling)
- **Google Cloud Text-to-Speech** (respaldo silencioso si el audio nativo falla)
- **reportlab** (PDFs del cuadernillo, uno por grado)

## Estructura

```
app/
├── main.py              # entrada FastAPI
├── config.py            # settings via variables de entorno
├── database.py          # conexión SQLAlchemy
├── models.py            # tablas SQLAlchemy
├── schemas.py           # modelos Pydantic (request/response)
├── storage.py           # filesystem para audios/PDFs/entradas
├── rag.py               # búsqueda semántica con pgvector
├── api/                 # endpoints HTTP (aulas, packs, docentes)
├── services/            # los 4 bounded contexts
│   ├── plan_guion.py    #   BC 1 — audio+foto+RAG → plan+guiones por grado
│   ├── audio.py         #   BC 2 — audio nativo de Gemini (+ Cloud TTS respaldo)
│   ├── cuadernillo.py   #   BC 3 — function calling → un PDF por grado
│   └── pack.py          #   BC 4 — orquesta todo, gestiona estado
└── gemini/              # wrapper de la API de Gemini y prompts
```

## Correr localmente

```bash
# 1. Levantar Postgres + pgvector
docker-compose up -d

# 2. Crear el esquema
docker-compose exec postgres psql -U wayra -d wayra -f /docker-entrypoint-initdb.d/init.sql

# 3. Instalar dependencias
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Variables de entorno
cp .env.example .env
# editar .env y poner GEMINI_API_KEY y (opcional) GOOGLE_APPLICATION_CREDENTIALS

# 5. (Opcional) Cargar el currículo del Minedu en el vector DB
python scripts/index_curriculo.py data/curriculo_minedu/

# 6. Correr el servidor
uvicorn app.main:app --reload --port 8000
```

El servidor queda en `http://localhost:8000` con docs auto-generadas en `/docs`.

Para el paso 5: descarga el [Programa Curricular de Educación Primaria](http://www.minedu.gob.pe/curriculo/pdf/programa-curricular-educacion-primaria.pdf)
del Minedu y pega el texto de las secciones de matemática y comunicación de cada
grado en `data/curriculo_minedu/grado_X/matematica.txt` y `comunicacion.txt`
(también puedes pegar el PDF directamente en esa carpeta como `matematica.pdf` /
`comunicacion.pdf` y dejar que el script extraiga el texto). Sin esta indexación
el pipeline igual corre, pero con el RAG vacío Gemini improvisa el plan en vez de
basarse en el currículo oficial.

## Estructura de `data/`

| Carpeta | Contenido | Se versiona |
|---|---|---|
| `data/entradas/` | Audio crudo + foto de la pizarra que sube el docente | No (archivos de operación) |
| `data/audios/` | MP3 generados por el pipeline, uno por grado | No (archivos de operación) |
| `data/cuadernillos/` | PDFs generados por el pipeline, uno por grado | No (archivos de operación) |
| `data/curriculo_minedu/` | Base de conocimiento estática del DCN Minedu, se carga una sola vez y se indexa con `scripts/index_curriculo.py` | Sí (contenido oficial público) |

## Endpoints

Ver `wayra-yachay-api-contract.md` del proyecto. Resumen:

- `POST /api/aulas` — registrar aula de un docente con sus grados
- `POST /api/packs` — generar una radio-clase (multipart: tema + audio + foto)
- `GET /api/packs/:id` — consultar estado del pack
- `GET /api/packs/:id/audio/:grado` — descargar MP3 de un grado
- `GET /api/packs/:id/cuadernillo/:grado` — descargar PDF de un grado
- `GET /api/packs/:id/guion` — guion completo en texto
- `GET /api/docentes/:id/packs` — listado de packs del docente

## Para la demo

- Si Gemini audio nativo falla, se reintenta automáticamente con Cloud TTS sin que el usuario lo note.
- Hay 3 packs pre-generados en `data/packs_demo/` como última red de seguridad para el pitch.
