-- Esquema inicial de Wayra Yachay
-- Alineado con wayra-yachay-db.puml

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS docentes (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nombre      TEXT NOT NULL,
    dni         TEXT UNIQUE,
    ugel        TEXT,
    escuela     TEXT,
    activo      BOOLEAN NOT NULL DEFAULT true,
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS aulas (
    id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    docente_id   UUID NOT NULL REFERENCES docentes(id) ON DELETE CASCADE,
    grados       INT[] NOT NULL,
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS packs (
    id                 UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    aula_id            UUID NOT NULL REFERENCES aulas(id) ON DELETE CASCADE,
    tema               TEXT NOT NULL,
    indicacion_extra   TEXT,
    audio_entrada_url  TEXT,       -- audio crudo del docente (auditoría)
    foto_pizarra_url   TEXT,       -- foto crudo de la pizarra (auditoría)
    estado             TEXT NOT NULL CHECK (estado IN ('generando','listo','error')),
    paso_actual        TEXT,
    detalle_error      TEXT,
    plan               JSONB,
    guion_completo     TEXT,
    creado_en          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    generado_en        TIMESTAMPTZ
);

-- Un registro por cada grado presente en el pack
-- (audio y cuadernillo del grado viven juntos aquí; son 1 archivo por grado)
CREATE TABLE IF NOT EXISTS audios_grado (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pack_id           UUID NOT NULL REFERENCES packs(id) ON DELETE CASCADE,
    grado             INT NOT NULL,
    guion_texto       TEXT,
    audio_url         TEXT,
    cuadernillo_url   TEXT,
    generado_con      TEXT CHECK (generado_con IN ('gemini_nativo','cloud_tts')),
    duracion_segundos INT,
    UNIQUE(pack_id, grado)
);

CREATE INDEX IF NOT EXISTS idx_audios_pack ON audios_grado(pack_id);
CREATE INDEX IF NOT EXISTS idx_packs_aula ON packs(aula_id);

-- Base de conocimiento para RAG (currículo del Minedu)
CREATE TABLE IF NOT EXISTS curriculo_chunks (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source      TEXT NOT NULL,     -- 'dcn', 'rutas_aprendizaje', 'cuadernos'
    grado       INT NOT NULL,
    area        TEXT NOT NULL,     -- 'matematica', 'comunicacion', 'ciencia', ...
    chunk_text  TEXT NOT NULL,
    embedding   vector(768) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_curriculo_embedding
    ON curriculo_chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

CREATE INDEX IF NOT EXISTS idx_curriculo_grado ON curriculo_chunks(grado);
