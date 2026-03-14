-- 1. Top 10 paises mas baratos por costo_total_promedio_usd
SELECT
    pais,
    continente,
    costo_total_promedio_usd
FROM dw.vw_resumen_pais
ORDER BY costo_total_promedio_usd ASC NULLS LAST
LIMIT 10;

-- 2. Top 10 paises mas caros por costo_total_alto_usd
SELECT
    pais,
    continente,
    costo_total_alto_usd
FROM dw.vw_resumen_pais
ORDER BY costo_total_alto_usd DESC NULLS LAST
LIMIT 10;

-- 3. Promedio de tasa_de_envejecimiento por continente
SELECT
    continente,
    ROUND(AVG(tasa_de_envejecimiento), 2) AS promedio_tasa_envejecimiento
FROM dw.vw_resumen_pais
GROUP BY continente
ORDER BY promedio_tasa_envejecimiento DESC NULLS LAST;

-- 4. Promedio de costo_total_promedio_usd por continente
SELECT
    continente,
    ROUND(AVG(costo_total_promedio_usd), 2) AS promedio_costo_total_promedio_usd
FROM dw.vw_resumen_pais
GROUP BY continente
ORDER BY promedio_costo_total_promedio_usd DESC NULLS LAST;

-- 5. Relacion entre precio_big_mac_usd y comida_promedio_usd
SELECT
    pais,
    precio_big_mac_usd,
    comida_promedio_usd,
    ROUND(precio_big_mac_usd / NULLIF(comida_promedio_usd, 0), 4) AS ratio_big_mac_vs_comida
FROM dw.vw_resumen_pais
WHERE precio_big_mac_usd IS NOT NULL
  AND comida_promedio_usd IS NOT NULL
ORDER BY ratio_big_mac_vs_comida DESC NULLS LAST;

-- 6. Paises con alta tasa de envejecimiento y bajo costo promedio relativo
WITH stats AS (
    SELECT
        AVG(tasa_de_envejecimiento) AS avg_envejecimiento,
        AVG(costo_total_promedio_usd) AS avg_costo
    FROM dw.vw_resumen_pais
)
SELECT
    v.pais,
    v.continente,
    v.tasa_de_envejecimiento,
    v.costo_total_promedio_usd
FROM dw.vw_resumen_pais AS v
CROSS JOIN stats AS s
WHERE v.tasa_de_envejecimiento > s.avg_envejecimiento
  AND v.costo_total_promedio_usd < s.avg_costo
ORDER BY v.tasa_de_envejecimiento DESC, v.costo_total_promedio_usd ASC;

-- 7. Conteos por continente
SELECT
    continente,
    COUNT(*) AS total_paises
FROM dw.vw_resumen_pais
GROUP BY continente
ORDER BY total_paises DESC, continente;

-- 8. Ranking de paises por costo turistico total
SELECT
    pais,
    continente,
    costo_total_promedio_usd,
    DENSE_RANK() OVER (ORDER BY costo_total_promedio_usd ASC NULLS LAST) AS ranking_barato,
    DENSE_RANK() OVER (ORDER BY costo_total_promedio_usd DESC NULLS LAST) AS ranking_caro
FROM dw.vw_resumen_pais
ORDER BY costo_total_promedio_usd ASC NULLS LAST;

-- 9. Query usando la vista dw.vw_resumen_pais
SELECT
    pais,
    capital,
    continente,
    precio_big_mac_usd,
    costo_total_bajo_usd,
    costo_total_promedio_usd,
    costo_total_alto_usd
FROM dw.vw_resumen_pais
WHERE continente = 'Europa'
ORDER BY costo_total_promedio_usd ASC NULLS LAST
LIMIT 15;

-- 10. Deteccion simple de outliers por z-score del costo_total_promedio_usd
WITH stats AS (
    SELECT
        AVG(costo_total_promedio_usd) AS promedio,
        STDDEV_POP(costo_total_promedio_usd) AS desviacion
    FROM dw.vw_resumen_pais
)
SELECT
    v.pais,
    v.continente,
    v.costo_total_promedio_usd,
    ROUND((v.costo_total_promedio_usd - s.promedio) / NULLIF(s.desviacion, 0), 2) AS z_score
FROM dw.vw_resumen_pais AS v
CROSS JOIN stats AS s
WHERE ABS((v.costo_total_promedio_usd - s.promedio) / NULLIF(s.desviacion, 0)) >= 2
ORDER BY ABS((v.costo_total_promedio_usd - s.promedio) / NULLIF(s.desviacion, 0)) DESC;
