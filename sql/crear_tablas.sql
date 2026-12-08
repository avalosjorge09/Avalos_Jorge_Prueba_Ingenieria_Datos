CREATE TABLE IF NOT EXISTS sujetos (
    id SERIAL PRIMARY KEY,
    fuente VARCHAR(10) NOT NULL,
    id_origen TEXT NOT NULL,
    tipo_sujeto TEXT NOT NULL,
    primer_nombre TEXT,
    segundo_nombre TEXT,
    tercer_nombre TEXT,
    cuarto_nombre TEXT,
    apellido TEXT,
    nombre_completo TEXT NOT NULL,
    nombre_original TEXT,
    tipo_original TEXT,
    referencia TEXT,
    fecha_inclusion DATE,
    comentarios TEXT,

    UNIQUE (fuente, id_origen),

    CHECK (fuente IN ('ONU', 'OFAC'))
);


CREATE TABLE IF NOT EXISTS alias (
    id SERIAL PRIMARY KEY,
    sujeto_id INTEGER NOT NULL
        REFERENCES sujetos(id) ON DELETE CASCADE,

    id_origen TEXT,
    nombre_alias TEXT NOT NULL,
    tipo_alias TEXT,
    calidad TEXT,
    notas TEXT
);

CREATE TABLE IF NOT EXISTS direcciones (
    id SERIAL PRIMARY KEY,
    sujeto_id INTEGER NOT NULL
        REFERENCES sujetos(id) ON DELETE CASCADE,

    pais TEXT,
    ciudad TEXT,
    estado_provincia TEXT,
    direccion TEXT,
    codigo_postal TEXT,
    notas TEXT
);

CREATE TABLE IF NOT EXISTS nacionalidades (
    id SERIAL PRIMARY KEY,
    sujeto_id INTEGER NOT NULL
        REFERENCES sujetos(id) ON DELETE CASCADE,

    pais TEXT NOT NULL,
    tipo_relacion TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fechas_nacimiento (
    id SERIAL PRIMARY KEY,
    sujeto_id INTEGER NOT NULL
        REFERENCES sujetos(id) ON DELETE CASCADE,

    fecha_original TEXT,
    fecha_exacta DATE,
    anio INTEGER,
    desde_anio INTEGER,
    hasta_anio INTEGER,
    tipo_fecha TEXT,
    notas TEXT,

    CHECK (desde_anio <= hasta_anio)
);

CREATE TABLE IF NOT EXISTS programas (
    id SERIAL PRIMARY KEY,
    sujeto_id INTEGER NOT NULL
        REFERENCES sujetos(id) ON DELETE CASCADE,

    programa TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bitacora_ejecucion (
    id SERIAL PRIMARY KEY,
    fuente VARCHAR(10) NOT NULL,

    fecha_inicio TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    fecha_fin TIMESTAMPTZ,

    archivo TEXT,
    estado VARCHAR(20) NOT NULL,

    registros_entrada INTEGER DEFAULT 0,
    registros_cargados INTEGER DEFAULT 0,
    registros_rechazados INTEGER DEFAULT 0,
    registros_duplicados INTEGER DEFAULT 0,

    mensaje TEXT,

    CHECK (
        estado IN ('EN_PROCESO', 'EXITOSO', 'ERROR')
    )
);