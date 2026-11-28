-- Práctica 03, Equipo 3. Punto 7: calidad de los datos después de la migración. Solo lectura.
--
-- Cada bloque "-- @consulta <nombre>" se guarda como CSV en evidencias/calidad/ con
--   python scripts/exportar_consultas.py sql/09_calidad.sql calidad
-- El valor esperado de cada consulta (el que se reporta en la sección de calidad) está en
-- su comentario. Las banderas son las de dw.dim_calidad (reglas de sql/06_dimensiones.sql,
-- vista etl.v_banderas_calidad); aquí no se define ninguna regla nueva.

SET client_encoding = 'UTF8';

-- @consulta c01_nulos_por_columna
-- Tabla 21. Nulos y porcentaje de cada columna del esquema dw que tiene al menos uno.
-- Esperado: ninguna llave foránea de fact_casos_covid; dias_ingreso_a_defuncion 2,082,443;
-- dias_ingreso_a_resultado 2,082,285; edad_anios 34; clues de dim_unidad_medica 212;
-- cvegeo de dim_ubicacion 37; columnas de calendario de dim_tiempo 2.
-- query_to_xml permite contar los nulos de todas las columnas con una sola consulta.
WITH columnas AS (
    SELECT c.table_name AS tabla, c.column_name AS columna, c.ordinal_position
    FROM information_schema.columns c
    WHERE c.table_schema = 'dw'
),
conteos AS (
    SELECT tabla, columna, ordinal_position,
           (xpath('/row/filas/text()', query_to_xml(format('SELECT count(*) AS filas FROM dw.%I', tabla), false, true, '')))[1]::text::bigint AS filas,
           (xpath('/row/nulos/text()', query_to_xml(format('SELECT count(*) - count(%I) AS nulos FROM dw.%I', columna, tabla), false, true, '')))[1]::text::bigint AS nulos
    FROM columnas
)
SELECT tabla, columna, filas, nulos, round(100.0 * nulos / nullif(filas, 0), 3) AS pct_nulos
FROM conteos
WHERE nulos > 0
ORDER BY tabla = 'fact_casos_covid' DESC, tabla, ordinal_position;

-- @consulta c02_llaves_nulas
-- Esperado: 0 en las 16 llaves foráneas de los hechos (los huecos apuntan a miembros especiales).
SELECT count(*) FILTER (WHERE id_fecha_sintomas IS NULL)       AS id_fecha_sintomas,
       count(*) FILTER (WHERE id_fecha_ingreso IS NULL)        AS id_fecha_ingreso,
       count(*) FILTER (WHERE id_fecha_resultado IS NULL)      AS id_fecha_resultado,
       count(*) FILTER (WHERE id_fecha_defuncion IS NULL)      AS id_fecha_defuncion,
       count(*) FILTER (WHERE id_ubicacion_residencia IS NULL) AS id_ubicacion_residencia,
       count(*) FILTER (WHERE id_entidad_nacimiento IS NULL)   AS id_entidad_nacimiento,
       count(*) FILTER (WHERE id_unidad_medica IS NULL)        AS id_unidad_medica,
       count(*) FILTER (WHERE id_paciente IS NULL)             AS id_paciente,
       count(*) FILTER (WHERE id_pais_nacionalidad IS NULL)    AS id_pais_nacionalidad,
       count(*) FILTER (WHERE id_pais_origen IS NULL)          AS id_pais_origen,
       count(*) FILTER (WHERE id_edad IS NULL)                 AS id_edad,
       count(*) FILTER (WHERE id_comorbilidad IS NULL)         AS id_comorbilidad,
       count(*) FILTER (WHERE id_atencion IS NULL)             AS id_atencion,
       count(*) FILTER (WHERE id_diagnostico IS NULL)          AS id_diagnostico,
       count(*) FILTER (WHERE id_extracto IS NULL)             AS id_extracto,
       count(*) FILTER (WHERE id_calidad IS NULL)              AS id_calidad
FROM dw.fact_casos_covid;

-- @consulta c03_duplicados_en_dimensiones
-- Esperado: 0 en las 12 dimensiones. Resumen de v03 (evidencias/etl/) por dimensión:
-- cuántas llaves naturales se repiten.
SELECT 'dim_tiempo' AS dimension, (SELECT count(*) - count(DISTINCT fecha) FROM dw.dim_tiempo WHERE fecha IS NOT NULL) AS duplicados
UNION ALL SELECT 'dim_ubicacion', (SELECT count(*) - count(DISTINCT (cve_entidad, cve_municipio)) FROM dw.dim_ubicacion)
UNION ALL SELECT 'dim_entidad', (SELECT count(*) - count(DISTINCT cve_entidad) FROM dw.dim_entidad)
UNION ALL SELECT 'dim_unidad_medica', (SELECT count(*) - count(DISTINCT (clues, cve_sector, cve_entidad_um)) FROM dw.dim_unidad_medica)
UNION ALL SELECT 'dim_paciente', (SELECT count(*) - count(DISTINCT (sexo, embarazo, habla_lengua_indig, indigena, nacionalidad, migrante)) FROM dw.dim_paciente)
UNION ALL SELECT 'dim_pais', (SELECT count(*) - count(DISTINCT pais_original) FROM dw.dim_pais)
UNION ALL SELECT 'dim_edad', (SELECT count(*) - count(DISTINCT edad) FROM dw.dim_edad)
UNION ALL SELECT 'dim_comorbilidad', (SELECT count(*) - count(DISTINCT (diabetes, epoc, asma, inmusupr, hipertension, otra_com, cardiovascular, obesidad, renal_cronica, tabaquismo)) FROM dw.dim_comorbilidad)
UNION ALL SELECT 'dim_atencion', (SELECT count(*) - count(DISTINCT (origen, tipo_paciente, neumonia, intubado, uci)) FROM dw.dim_atencion)
UNION ALL SELECT 'dim_diagnostico', (SELECT count(*) - count(DISTINCT (otro_caso, toma_muestra_lab, resultado_lab, toma_muestra_antigeno, resultado_antigeno, clasificacion_final)) FROM dw.dim_diagnostico)
UNION ALL SELECT 'dim_extracto', (SELECT count(*) - count(DISTINCT archivo_origen) FROM dw.dim_extracto)
UNION ALL SELECT 'dim_calidad', (SELECT count(*) - count(DISTINCT (edad_no_valida, fechas_en_desorden, sintomas_mas_de_10_dias, demora_extrema, embarazo_edad_atipica, tabaquismo_menor_10, municipio_fuera_catalogo, entidad_nac_inconsistente, clues_ficticia, defuncion_ambulatoria, intubado_sin_uci)) FROM dw.dim_calidad);

-- @consulta c04_llaves_sin_correspondencia
-- Esperado: 0. Total de llaves de hechos que no encuentran su dimensión, sumando las 16
-- (el detalle por llave está en v04, evidencias/etl/).
SELECT count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_tiempo d WHERE d.id_tiempo = f.id_fecha_sintomas))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_tiempo d WHERE d.id_tiempo = f.id_fecha_ingreso))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_tiempo d WHERE d.id_tiempo = f.id_fecha_resultado))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_tiempo d WHERE d.id_tiempo = f.id_fecha_defuncion))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_ubicacion d WHERE d.id_ubicacion = f.id_ubicacion_residencia))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_entidad d WHERE d.id_entidad = f.id_entidad_nacimiento))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_unidad_medica d WHERE d.id_unidad_medica = f.id_unidad_medica))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_paciente d WHERE d.id_paciente = f.id_paciente))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_pais d WHERE d.id_pais = f.id_pais_nacionalidad))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_pais d WHERE d.id_pais = f.id_pais_origen))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_edad d WHERE d.id_edad = f.id_edad))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_comorbilidad d WHERE d.id_comorbilidad = f.id_comorbilidad))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_atencion d WHERE d.id_atencion = f.id_atencion))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_diagnostico d WHERE d.id_diagnostico = f.id_diagnostico))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_extracto d WHERE d.id_extracto = f.id_extracto))
     + count(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM dw.dim_calidad d WHERE d.id_calidad = f.id_calidad)) AS llaves_sin_correspondencia
FROM dw.fact_casos_covid f;

-- @consulta c05_rangos_medidas
-- Tabla 22. Esperado: edad 0 a 121 (mediana 36, p99 83); síntomas a ingreso 0 a 273
-- (mediana 1, p99 10); ingreso a resultado 0 a 169; ingreso a defunción 0 a 366.
SELECT medida, con_valor, minimo, mediana, p99, maximo, mas_de_30, mas_de_90, mas_de_180 FROM (
    SELECT 1 AS orden, 'edad_anios' AS medida, count(edad_anios) AS con_valor, min(edad_anios) AS minimo,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY edad_anios) AS mediana,
           percentile_cont(0.99) WITHIN GROUP (ORDER BY edad_anios) AS p99, max(edad_anios) AS maximo,
           NULL::bigint AS mas_de_30, NULL::bigint AS mas_de_90, NULL::bigint AS mas_de_180
    FROM dw.fact_casos_covid
    UNION ALL
    SELECT 2, 'dias_sintomas_a_ingreso', count(dias_sintomas_a_ingreso), min(dias_sintomas_a_ingreso),
           percentile_cont(0.5) WITHIN GROUP (ORDER BY dias_sintomas_a_ingreso),
           percentile_cont(0.99) WITHIN GROUP (ORDER BY dias_sintomas_a_ingreso), max(dias_sintomas_a_ingreso),
           count(*) FILTER (WHERE dias_sintomas_a_ingreso > 30), count(*) FILTER (WHERE dias_sintomas_a_ingreso > 90),
           count(*) FILTER (WHERE dias_sintomas_a_ingreso > 180)
    FROM dw.fact_casos_covid
    UNION ALL
    SELECT 3, 'dias_ingreso_a_resultado', count(dias_ingreso_a_resultado), min(dias_ingreso_a_resultado),
           percentile_cont(0.5) WITHIN GROUP (ORDER BY dias_ingreso_a_resultado),
           percentile_cont(0.99) WITHIN GROUP (ORDER BY dias_ingreso_a_resultado), max(dias_ingreso_a_resultado),
           count(*) FILTER (WHERE dias_ingreso_a_resultado > 30), count(*) FILTER (WHERE dias_ingreso_a_resultado > 90),
           count(*) FILTER (WHERE dias_ingreso_a_resultado > 180)
    FROM dw.fact_casos_covid
    UNION ALL
    SELECT 4, 'dias_ingreso_a_defuncion', count(dias_ingreso_a_defuncion), min(dias_ingreso_a_defuncion),
           percentile_cont(0.5) WITHIN GROUP (ORDER BY dias_ingreso_a_defuncion),
           percentile_cont(0.99) WITHIN GROUP (ORDER BY dias_ingreso_a_defuncion), max(dias_ingreso_a_defuncion),
           count(*) FILTER (WHERE dias_ingreso_a_defuncion > 30), count(*) FILTER (WHERE dias_ingreso_a_defuncion > 90),
           count(*) FILTER (WHERE dias_ingreso_a_defuncion > 180)
    FROM dw.fact_casos_covid
) t ORDER BY orden;

-- @consulta c06_rangos_fechas
-- Tabla 23. Fecha mínima y máxima de cada rol de dim_tiempo, y cuántos casos apuntan a
-- los miembros especiales. Esperado: resultado desde 2023-01-01, con 1,999,998 en -1 y
-- 82,283 en -2; defunción con 2,082,438 en -2.
SELECT rol, minima, maxima, no_disponible, no_aplica FROM (
    SELECT 1 AS orden, 'Síntomas' AS rol, min(t.fecha) AS minima, max(t.fecha) AS maxima,
           count(*) FILTER (WHERE f.id_fecha_sintomas = -1) AS no_disponible, count(*) FILTER (WHERE f.id_fecha_sintomas = -2) AS no_aplica
    FROM dw.fact_casos_covid f JOIN dw.dim_tiempo t ON t.id_tiempo = f.id_fecha_sintomas
    UNION ALL
    SELECT 2, 'Ingreso', min(t.fecha), max(t.fecha),
           count(*) FILTER (WHERE f.id_fecha_ingreso = -1), count(*) FILTER (WHERE f.id_fecha_ingreso = -2)
    FROM dw.fact_casos_covid f JOIN dw.dim_tiempo t ON t.id_tiempo = f.id_fecha_ingreso
    UNION ALL
    SELECT 3, 'Resultado', min(t.fecha), max(t.fecha),
           count(*) FILTER (WHERE f.id_fecha_resultado = -1), count(*) FILTER (WHERE f.id_fecha_resultado = -2)
    FROM dw.fact_casos_covid f JOIN dw.dim_tiempo t ON t.id_tiempo = f.id_fecha_resultado
    UNION ALL
    SELECT 4, 'Defunción', min(t.fecha), max(t.fecha),
           count(*) FILTER (WHERE f.id_fecha_defuncion = -1), count(*) FILTER (WHERE f.id_fecha_defuncion = -2)
    FROM dw.fact_casos_covid f JOIN dw.dim_tiempo t ON t.id_tiempo = f.id_fecha_defuncion
) t ORDER BY orden;

-- @consulta c07_resumen_por_nivel
-- Esperado: SIN BANDERAS 2,051,188 (97.676%), POR REVISAR 21,543 (1.026%), ERROR 27,266 (1.298%).
SELECT q.nivel_maximo, sum(f.casos) AS casos,
       round(100.0 * sum(f.casos) / sum(sum(f.casos)) OVER (), 3) AS pct
FROM dw.fact_casos_covid f
JOIN dw.dim_calidad q USING (id_calidad)
GROUP BY q.nivel_maximo
ORDER BY CASE q.nivel_maximo WHEN 'SIN BANDERAS' THEN 1 WHEN 'POR REVISAR' THEN 2 ELSE 3 END;

-- @consulta c08_casos_por_bandera
-- Tabla 24 y Figura 32. Un caso puede tener varias banderas. Esperado:
-- entidad_nac_inconsistente 27,186; sintomas_mas_de_10_dias 18,725; intubado_sin_uci 2,871;
-- demora_extrema 355; embarazo_edad_atipica 117; tabaquismo_menor_10 116; clues_ficticia 36;
-- edad_no_valida 34; defuncion_ambulatoria 22; fechas_en_desorden 9; municipio_fuera_catalogo 1.
WITH b AS (
    SELECT f.casos, q.*
    FROM dw.fact_casos_covid f JOIN dw.dim_calidad q USING (id_calidad)
)
SELECT bandera, nivel, casos, round(100.0 * casos / (SELECT count(*) FROM dw.fact_casos_covid), 3) AS pct
FROM (
    SELECT 'edad_no_valida' AS bandera, 'ERROR' AS nivel, sum(casos) FILTER (WHERE edad_no_valida) AS casos FROM b
    UNION ALL SELECT 'fechas_en_desorden', 'ERROR', sum(casos) FILTER (WHERE fechas_en_desorden) FROM b
    UNION ALL SELECT 'municipio_fuera_catalogo', 'ERROR', sum(casos) FILTER (WHERE municipio_fuera_catalogo) FROM b
    UNION ALL SELECT 'entidad_nac_inconsistente', 'ERROR', sum(casos) FILTER (WHERE entidad_nac_inconsistente) FROM b
    UNION ALL SELECT 'clues_ficticia', 'ERROR', sum(casos) FILTER (WHERE clues_ficticia) FROM b
    UNION ALL SELECT 'sintomas_mas_de_10_dias', 'POR REVISAR', sum(casos) FILTER (WHERE sintomas_mas_de_10_dias) FROM b
    UNION ALL SELECT 'demora_extrema', 'POR REVISAR', sum(casos) FILTER (WHERE demora_extrema) FROM b
    UNION ALL SELECT 'embarazo_edad_atipica', 'POR REVISAR', sum(casos) FILTER (WHERE embarazo_edad_atipica) FROM b
    UNION ALL SELECT 'tabaquismo_menor_10', 'POR REVISAR', sum(casos) FILTER (WHERE tabaquismo_menor_10) FROM b
    UNION ALL SELECT 'defuncion_ambulatoria', 'POR REVISAR', sum(casos) FILTER (WHERE defuncion_ambulatoria) FROM b
    UNION ALL SELECT 'intubado_sin_uci', 'POR REVISAR', sum(casos) FILTER (WHERE intubado_sin_uci) FROM b
) t
ORDER BY casos DESC;

-- @consulta c09_edades_110_o_mas
-- Figura 31. Esperado: 63 casos de 110 a 121 años considerados válidos (26 de 115 o más)
-- y 34 de 122, el único valor marcado como no válido.
SELECT e.edad, e.es_edad_valida, sum(f.casos) AS casos
FROM dw.fact_casos_covid f
JOIN dw.dim_edad e USING (id_edad)
WHERE e.edad >= 110
GROUP BY e.edad, e.es_edad_valida
ORDER BY e.edad;

-- @consulta c10_nacionalidad_contra_catalogo
-- NACIONALIDAD contra su catálogo y contra PAIS_NACIONALIDAD. Esperado: solo 1 (2,072,816)
-- y 2 (27,181), ambos en el catálogo; todos los mexicanos con país México y ningún
-- extranjero con él.
SELECT p.nacionalidad, p.nacionalidad_desc,
       EXISTS (SELECT 1 FROM public.cat_nacionalidad c WHERE c.clave_nacionalidad = p.nacionalidad) AS en_catalogo,
       sum(f.casos) AS casos,
       sum(f.casos) FILTER (WHERE pn.es_mexico) AS con_pais_mexico,
       sum(f.casos) FILTER (WHERE NOT pn.es_mexico) AS con_otro_pais
FROM dw.fact_casos_covid f
JOIN dw.dim_paciente p USING (id_paciente)
JOIN dw.dim_pais pn ON pn.id_pais = f.id_pais_nacionalidad
GROUP BY p.nacionalidad, p.nacionalidad_desc
ORDER BY p.nacionalidad;

-- @consulta c11_pais_de_extranjeros_por_tipo
-- Esperado: de 27,181 extranjeros, 26,408 con país o territorio válido y 773 con un valor
-- que no es país (697 genéricos, 49 desconocidos, 11 agrupaciones, 10 no vigentes, 6 no es país).
SELECT pn.tipo_valor, sum(f.casos) AS casos, count(DISTINCT pn.pais_original) AS textos_distintos
FROM dw.fact_casos_covid f
JOIN dw.dim_paciente p USING (id_paciente)
JOIN dw.dim_pais pn ON pn.id_pais = f.id_pais_nacionalidad
WHERE p.nacionalidad = 2
GROUP BY pn.tipo_valor
ORDER BY casos DESC;

-- @consulta c12_no_especificado_residencia
-- Esperado: ENTIDAD_RES = 99 en 0 casos; MUNICIPIO_RES = 999 en 26 casos de 16 entidades;
-- 1 caso fuera de catálogo (Chihuahua, municipio 113).
SELECT 'ENTIDAD_RES = 99' AS revision,
       (SELECT count(*) FROM public.covid_historica WHERE entidad_res = 99) AS casos,
       NULL::bigint AS entidades
UNION ALL
SELECT 'MUNICIPIO_RES = 999 (NO ESPECIFICADO)', sum(f.casos), count(DISTINCT u.cve_entidad)
FROM dw.fact_casos_covid f JOIN dw.dim_ubicacion u ON u.id_ubicacion = f.id_ubicacion_residencia
WHERE u.tipo_miembro = 'NO ESPECIFICADO'
UNION ALL
SELECT 'Municipio FUERA DE CATÁLOGO', sum(f.casos), count(DISTINCT u.cve_entidad)
FROM dw.fact_casos_covid f JOIN dw.dim_ubicacion u ON u.id_ubicacion = f.id_ubicacion_residencia
WHERE u.tipo_miembro = 'FUERA DE CATÁLOGO';

-- @consulta c13_entidad_nacimiento_99
-- Esperado: 27,186 casos con ENTIDAD_NAC = 99: 27,181 extranjeros (a quienes les
-- correspondería 97, NO APLICA) y 5 mexicanos. Ningún extranjero tiene 97.
SELECT p.nacionalidad_desc,
       sum(f.casos) FILTER (WHERE e.cve_entidad = 99) AS con_99,
       sum(f.casos) FILTER (WHERE e.cve_entidad = 97) AS con_97,
       sum(f.casos) AS casos
FROM dw.fact_casos_covid f
JOIN dw.dim_paciente p USING (id_paciente)
JOIN dw.dim_entidad e ON e.id_entidad = f.id_entidad_nacimiento
GROUP BY p.nacionalidad, p.nacionalidad_desc
ORDER BY p.nacionalidad;
