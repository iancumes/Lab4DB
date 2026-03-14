CREATE SCHEMA IF NOT EXISTS dw;

CREATE TABLE IF NOT EXISTS dw.stg_pais_integrado (
    pais TEXT PRIMARY KEY,
    capital TEXT,
    continente TEXT,
    region TEXT,
    poblacion BIGINT,
    tasa_de_envejecimiento NUMERIC(10, 2),
    precio_big_mac_usd NUMERIC(10, 2),
    hospedaje_bajo_usd NUMERIC(12, 2),
    hospedaje_promedio_usd NUMERIC(12, 2),
    hospedaje_alto_usd NUMERIC(12, 2),
    comida_bajo_usd NUMERIC(12, 2),
    comida_promedio_usd NUMERIC(12, 2),
    comida_alto_usd NUMERIC(12, 2),
    transporte_bajo_usd NUMERIC(12, 2),
    transporte_promedio_usd NUMERIC(12, 2),
    transporte_alto_usd NUMERIC(12, 2),
    entretenimiento_bajo_usd NUMERIC(12, 2),
    entretenimiento_promedio_usd NUMERIC(12, 2),
    entretenimiento_alto_usd NUMERIC(12, 2),
    costo_total_bajo_usd NUMERIC(12, 2),
    costo_total_promedio_usd NUMERIC(12, 2),
    costo_total_alto_usd NUMERIC(12, 2),
    fecha_carga TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS dw.dim_pais (
    pais_sk BIGSERIAL PRIMARY KEY,
    nombre_pais TEXT NOT NULL UNIQUE,
    capital TEXT,
    continente TEXT,
    region TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dw.fact_indicadores_pais (
    fact_id BIGSERIAL PRIMARY KEY,
    pais_sk BIGINT NOT NULL REFERENCES dw.dim_pais (pais_sk),
    fecha_carga TIMESTAMPTZ NOT NULL,
    poblacion BIGINT,
    tasa_de_envejecimiento NUMERIC(10, 2),
    precio_big_mac_usd NUMERIC(10, 2),
    hospedaje_bajo_usd NUMERIC(12, 2),
    hospedaje_promedio_usd NUMERIC(12, 2),
    hospedaje_alto_usd NUMERIC(12, 2),
    comida_bajo_usd NUMERIC(12, 2),
    comida_promedio_usd NUMERIC(12, 2),
    comida_alto_usd NUMERIC(12, 2),
    transporte_bajo_usd NUMERIC(12, 2),
    transporte_promedio_usd NUMERIC(12, 2),
    transporte_alto_usd NUMERIC(12, 2),
    entretenimiento_bajo_usd NUMERIC(12, 2),
    entretenimiento_promedio_usd NUMERIC(12, 2),
    entretenimiento_alto_usd NUMERIC(12, 2),
    costo_total_bajo_usd NUMERIC(12, 2),
    costo_total_promedio_usd NUMERIC(12, 2),
    costo_total_alto_usd NUMERIC(12, 2),
    UNIQUE (pais_sk)
);

CREATE INDEX IF NOT EXISTS idx_stg_pais_integrado_continente
    ON dw.stg_pais_integrado (continente);

CREATE INDEX IF NOT EXISTS idx_dim_pais_nombre
    ON dw.dim_pais (nombre_pais);

CREATE INDEX IF NOT EXISTS idx_fact_indicadores_pais_sk
    ON dw.fact_indicadores_pais (pais_sk);

CREATE OR REPLACE VIEW dw.vw_resumen_pais AS
SELECT
    d.pais_sk,
    d.nombre_pais AS pais,
    d.capital,
    d.continente,
    d.region,
    f.fecha_carga,
    f.poblacion,
    f.tasa_de_envejecimiento,
    f.precio_big_mac_usd,
    f.hospedaje_bajo_usd,
    f.hospedaje_promedio_usd,
    f.hospedaje_alto_usd,
    f.comida_bajo_usd,
    f.comida_promedio_usd,
    f.comida_alto_usd,
    f.transporte_bajo_usd,
    f.transporte_promedio_usd,
    f.transporte_alto_usd,
    f.entretenimiento_bajo_usd,
    f.entretenimiento_promedio_usd,
    f.entretenimiento_alto_usd,
    f.costo_total_bajo_usd,
    f.costo_total_promedio_usd,
    f.costo_total_alto_usd
FROM dw.fact_indicadores_pais AS f
JOIN dw.dim_pais AS d
  ON d.pais_sk = f.pais_sk;
