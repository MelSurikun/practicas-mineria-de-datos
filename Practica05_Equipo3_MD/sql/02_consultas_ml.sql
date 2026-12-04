-- Práctica 05, Equipo 3. Paso 1: consultas que respaldan las decisiones del caso de estudio.
--
-- No cambian nada. Cada bloque se exporta a evidencias/datasets/<nombre>.csv con:
--   python scripts/exportar_consultas.py sql/02_consultas_ml.sql datasets
-- Requiere haber corrido correr_p5.sql.

-- @consulta calidad_confirmados
-- Cuántos confirmados tienen algún dato faltante, por motivo. Un caso puede tener más de un motivo.
-- Es la cifra que decidió excluir los incompletos (menos del 2 %) en vez de crear una categoría.
SELECT count(*) AS confirmados,
       count(*) FILTER (WHERE num_sin_dato > 0)    AS comorbilidad_97_98_99,
       count(*) FILTER (WHERE hombre IS NULL)      AS sexo_no_especificado,
       count(*) FILTER (WHERE edad_anios IS NULL)  AS edad_no_valida,
       count(*) FILTER (WHERE fuera_de_periodo)    AS mes_fuera_de_periodo,
       count(*) FILTER (WHERE NOT completo)        AS incompletos,
       round(100.0 * count(*) FILTER (WHERE NOT completo) / count(*), 3) AS incompletos_pct
FROM ml.v_casos;

-- @consulta comorbilidad_sin_dato
-- Qué banderas traen 97, 98 o 99, para saber si el faltante se concentra en alguna.
SELECT bandera, count(*) AS confirmados_sin_dato
FROM ml.v_casos,
     LATERAL (VALUES ('diabetes', diabetes), ('epoc', epoc), ('asma', asma), ('inmusupr', inmusupr),
                     ('hipertension', hipertension), ('otra_com', otra_com),
                     ('cardiovascular', cardiovascular), ('obesidad', obesidad),
                     ('renal_cronica', renal_cronica), ('tabaquismo', tabaquismo)) AS b(bandera, valor)
WHERE valor IS NULL
GROUP BY bandera
ORDER BY confirmados_sin_dato DESC;

-- @consulta incompletos_vs_completos
-- Los excluidos no son iguales a los demás: se compara su letalidad y su hospitalización.
SELECT completo, count(*) AS casos,
       round(100.0 * sum(defuncion) / count(*), 3)     AS letalidad_pct,
       round(100.0 * sum(hospitalizado) / count(*), 3) AS hospitalizacion_pct,
       round(avg(edad_anios), 1)                       AS edad_promedio
FROM ml.v_casos
GROUP BY completo
ORDER BY completo DESC;

-- @consulta particion
-- Tamaño y proporción de positivos de cada parte. Deben parecerse para que la prueba sea justa.
SELECT conjunto, count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct_casos,
       sum(defuncion) AS defunciones,
       round(100.0 * sum(defuncion) / count(*), 3) AS letalidad_pct,
       sum(hospitalizado) AS hospitalizados,
       round(100.0 * sum(hospitalizado) / count(*), 3) AS hospitalizacion_pct
FROM ml.v_casos
WHERE completo
GROUP BY conjunto
ORDER BY conjunto;

-- @consulta celdas_por_dataset
-- Tamaño de cada dataset agregado y cuántas celdas tienen pocos casos (menos de 5).
SELECT 'D1 edad x sexo' AS dataset, count(*) AS celdas,
       count(*) FILTER (WHERE n_casos < 5) AS celdas_menos_de_5, sum(n_casos) AS casos
FROM ml.ds_d1_edad_sexo
UNION ALL
SELECT 'D2 + comorbilidades', count(*), count(*) FILTER (WHERE n_casos < 5), sum(n_casos)
FROM ml.ds_d2_edad_sexo_comorb
UNION ALL
SELECT 'D3 + entidad y mes', count(*), count(*) FILTER (WHERE n_casos < 5), sum(n_casos)
FROM ml.ds_d3_edad_sexo_comorb_entidad_mes;
