INSERT INTO dw.dim_pais (
    nombre_pais,
    capital,
    continente,
    region,
    updated_at
)
SELECT
    s.pais,
    s.capital,
    s.continente,
    s.region,
    CURRENT_TIMESTAMP
FROM dw.stg_pais_integrado AS s
ON CONFLICT (nombre_pais) DO UPDATE
SET capital = EXCLUDED.capital,
    continente = EXCLUDED.continente,
    region = EXCLUDED.region,
    updated_at = CURRENT_TIMESTAMP;

DELETE FROM dw.dim_pais AS d
WHERE NOT EXISTS (
    SELECT 1
    FROM dw.stg_pais_integrado AS s
    WHERE s.pais = d.nombre_pais
);

TRUNCATE TABLE dw.fact_indicadores_pais RESTART IDENTITY;

INSERT INTO dw.fact_indicadores_pais (
    pais_sk,
    fecha_carga,
    poblacion,
    tasa_de_envejecimiento,
    precio_big_mac_usd,
    hospedaje_bajo_usd,
    hospedaje_promedio_usd,
    hospedaje_alto_usd,
    comida_bajo_usd,
    comida_promedio_usd,
    comida_alto_usd,
    transporte_bajo_usd,
    transporte_promedio_usd,
    transporte_alto_usd,
    entretenimiento_bajo_usd,
    entretenimiento_promedio_usd,
    entretenimiento_alto_usd,
    costo_total_bajo_usd,
    costo_total_promedio_usd,
    costo_total_alto_usd
)
SELECT
    d.pais_sk,
    s.fecha_carga,
    s.poblacion,
    s.tasa_de_envejecimiento,
    s.precio_big_mac_usd,
    s.hospedaje_bajo_usd,
    s.hospedaje_promedio_usd,
    s.hospedaje_alto_usd,
    s.comida_bajo_usd,
    s.comida_promedio_usd,
    s.comida_alto_usd,
    s.transporte_bajo_usd,
    s.transporte_promedio_usd,
    s.transporte_alto_usd,
    s.entretenimiento_bajo_usd,
    s.entretenimiento_promedio_usd,
    s.entretenimiento_alto_usd,
    s.costo_total_bajo_usd,
    s.costo_total_promedio_usd,
    s.costo_total_alto_usd
FROM dw.stg_pais_integrado AS s
JOIN dw.dim_pais AS d
  ON d.nombre_pais = s.pais;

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
