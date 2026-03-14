CREATE TABLE IF NOT EXISTS public.pais_envejecimiento (
    id_pais INTEGER PRIMARY KEY,
    nombre_pais TEXT NOT NULL,
    capital TEXT,
    continente TEXT,
    region TEXT,
    poblacion BIGINT,
    tasa_de_envejecimiento NUMERIC(10, 2) NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS public.pais_poblacion (
    _id TEXT PRIMARY KEY,
    continente TEXT NOT NULL,
    pais TEXT NOT NULL,
    poblacion BIGINT,
    costo_bajo_hospedaje NUMERIC(12, 2),
    costo_promedio_comida NUMERIC(12, 2),
    costo_bajo_transporte NUMERIC(12, 2),
    costo_promedio_entretenimiento NUMERIC(12, 2),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pais_envejecimiento_nombre_pais
    ON public.pais_envejecimiento (nombre_pais);

CREATE INDEX IF NOT EXISTS idx_pais_poblacion_pais
    ON public.pais_poblacion (pais);

CREATE INDEX IF NOT EXISTS idx_pais_poblacion_continente
    ON public.pais_poblacion (continente);
