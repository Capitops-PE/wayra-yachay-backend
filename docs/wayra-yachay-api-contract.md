# Wayra Yachay — Contrato de API

**Base URL (demo):** `http://localhost:8000` (o la URL de ngrok el día del pitch)
**Formato:** JSON salvo donde se indique binario. Todas las fechas en ISO 8601.

---

## 1. `POST /api/aulas`

Registra o actualiza el aula de un docente (grados presentes).

**Request**
```json
{
  "docente_id": "uuid",
  "grados": [1, 3, 5]
}
```

**Response `201 Created`**
```json
{
  "id": "uuid",
  "docente_id": "uuid",
  "grados": [1, 3, 5]
}
```

---

## 2. `POST /api/packs`

Endpoint central: recibe la entrada cruda del docente y dispara el pipeline de Gemini.

**Request** — `multipart/form-data`

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `aula_id` | UUID | sí | Aula sobre la que se genera el pack |
| `tema` | string | sí | Tema de la clase (ej. "multiplicación por una cifra") |
| `audio` | file (mp3/wav) | sí | Audio del docente dictando la clase |
| `foto_pizarra` | file (jpg/png) | sí | Foto de lo que escribió el docente |
| `indicacion_extra` | string | no | Indicación adicional en texto, si no quiere grabarla |

**Response `202 Accepted`** — el procesamiento es asíncrono
```json
{
  "pack_id": "uuid",
  "estado": "generando"
}
```

**Errores**
- `400` — falta `aula_id`, `tema`, `audio` o `foto_pizarra` (los 4 son obligatorios)
- `422` — el audio o la foto no se pudieron interpretar (audio con demasiado ruido, foto ilegible, etc.)

---

## 3. `GET /api/packs/:id`

Consulta el estado del pack mientras se genera o una vez listo.

**Response `200 OK`** (en progreso)
```json
{
  "id": "uuid",
  "estado": "generando",
  "paso_actual": "generando_audio_grado_3"
}
```

**Response `200 OK`** (listo)
```json
{
  "id": "uuid",
  "estado": "listo",
  "tema": "multiplicación por una cifra",
  "grados": [1, 3, 5],
  "audios": [
    {"grado": 1, "duracion_segundos": 180, "generado_con": "gemini_nativo", "cuadernillo_disponible": true},
    {"grado": 3, "duracion_segundos": 240, "generado_con": "gemini_nativo", "cuadernillo_disponible": true},
    {"grado": 5, "duracion_segundos": 300, "generado_con": "cloud_tts", "cuadernillo_disponible": true}
  ],
  "generado_en": "2026-11-28T10:15:00-05:00"
}
```

**Response `200 OK`** (error)
```json
{
  "id": "uuid",
  "estado": "error",
  "detalle": "No se pudo generar el audio nativo ni el respaldo Cloud TTS"
}
```

---

## 4. `GET /api/packs/:id/audio/:grado`

Descarga el audio MP3 de un grado específico del pack. Este es el archivo que el docente pasa a la USB.

**Path params:** `grado` (ej. `1`, `3`, `5`)

**Response `200 OK`**
`Content-Type: audio/mpeg` — el binario del MP3

**Response `404 Not Found`** si ese grado no está en el pack o el pack no está listo.

---

## 5. `GET /api/packs/:id/cuadernillo/:grado`

Descarga el cuadernillo PDF de un grado específico del pack (un PDF independiente por grado, no secciones dentro de un mismo archivo).

**Path params:** `grado` (ej. `1`, `3`, `5`)

**Response `200 OK`**
`Content-Type: application/pdf` — el binario del PDF

**Response `404 Not Found`** si ese grado no está en el pack o el pack no está listo.

---

## 6. `GET /api/packs/:id/guion`

Devuelve el guion completo en texto plano (todos los grados), útil para revisión manual del docente o depuración.

**Response `200 OK`**
`Content-Type: text/plain`
```
[GRADO 1]
Hola chicos de primero...
[PAUSA 5s]
...

[GRADO 3]
Ahora, chicos de tercero...
```

---

## 7. `GET /api/docentes/:id/packs`

Lista los packs generados por un docente, más recientes primero.

**Response `200 OK`**
```json
{
  "packs": [
    {"id": "uuid", "tema": "multiplicación por una cifra", "estado": "listo", "creado_en": "..."},
    {"id": "uuid", "tema": "la familia", "estado": "listo", "creado_en": "..."}
  ]
}
```

---

## Fuera del contrato (no se construye en el hackathon)

- `POST /api/auth/login` — autenticación real; se mockea con un docente fijo en la demo.
- `POST /api/packs/:id/radio` — envío a radio comunitaria; mencionado en el pitch como roadmap, no implementado.
- Cualquier endpoint del panel UGEL — fuera de alcance del MVP.
