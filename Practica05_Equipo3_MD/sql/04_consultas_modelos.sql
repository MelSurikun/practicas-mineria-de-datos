-- Práctica 05, Equipo 3. Paso 6: comprobación de los resultados de los modelos con PostgreSQL.
--
-- No cambia nada. La primera parte compara lo que Spark escribió en ml.metricas_modelo y
-- ml.riesgo_por_celda con lo que da PostgreSQL directamente sobre ml.v_prueba (los mismos 175,840
-- casos de prueba). La segunda calcula las cifras de evidencias/modelos/hallazgos.md que no salen
-- directo de un CSV de evaluar.py. Cada bloque se exporta a evidencias/modelos/<nombre>.csv con:
--   python scripts/exportar_consultas.py sql/04_consultas_modelos.sql modelos
-- Requiere haber corrido scripts/evaluar.py.

-- @consulta validacion_metricas
-- La matriz de confusión de cada modelo suma los casos de prueba, sus positivos reales (VP + FN) son
-- los de ml.v_prueba, y Accuracy, Precision, Recall y F1 se pueden recalcular desde la matriz.
WITH prueba AS (
    SELECT count(*) AS casos, sum(defuncion) AS defunciones, sum(hospitalizado) AS hospitalizados
    FROM ml.v_prueba
), m AS (
    SELECT m.*, p.casos AS casos_sql,
           CASE m.objetivo WHEN 'defuncion' THEN p.defunciones ELSE p.hospitalizados END AS positivos_sql,
           (m.vp + m.vn)::numeric / nullif(m.vp + m.fp + m.vn + m.fn, 0) AS accuracy_sql,
           m.vp::numeric / nullif(m.vp + m.fp, 0) AS precision_sql,
           m.vp::numeric / nullif(m.vp + m.fn, 0) AS recall_sql
    FROM ml.metricas_modelo m CROSS JOIN prueba p
)
SELECT objetivo, dataset, modelo,
       vp + fp + vn + fn AS casos_matriz, casos_sql,
       vp + fn AS positivos_matriz, positivos_sql,
       accuracy, round(accuracy_sql, 5) AS accuracy_sql,
       precision, round(precision_sql, 5) AS precision_sql,
       recall, round(recall_sql, 5) AS recall_sql,
       f1, round(coalesce(2 * precision_sql * recall_sql / nullif(precision_sql + recall_sql, 0), 0), 5) AS f1_sql,
       CASE WHEN vp + fp + vn + fn = casos_sql AND vp + fn = positivos_sql
                 AND abs(accuracy - accuracy_sql) < 0.00001
                 AND abs(coalesce(precision, -1) - coalesce(precision_sql, -1)) < 0.00001
                 AND abs(recall - recall_sql) < 0.00001
                 AND abs(f1 - coalesce(2 * precision_sql * recall_sql / nullif(precision_sql + recall_sql, 0), 0)) < 0.00001
            THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM m
ORDER BY objetivo, tipo DESC, dataset, modelo;

-- @consulta validacion_riesgo_por_celda
-- Cada modelo de ml.riesgo_por_celda reparte exactamente los casos y los positivos de la prueba.
WITH prueba AS (
    SELECT count(*) AS casos, sum(defuncion) AS defunciones, sum(hospitalizado) AS hospitalizados
    FROM ml.v_prueba
)
SELECT r.objetivo, r.dataset, r.modelo, count(*) AS celdas, sum(r.casos) AS casos, p.casos AS casos_sql,
       sum(r.positivos) AS positivos,
       CASE r.objetivo WHEN 'defuncion' THEN p.defunciones ELSE p.hospitalizados END AS positivos_sql,
       CASE WHEN sum(r.casos) = p.casos
                 AND sum(r.positivos) = CASE r.objetivo WHEN 'defuncion' THEN p.defunciones ELSE p.hospitalizados END
            THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM ml.riesgo_por_celda r CROSS JOIN prueba p
GROUP BY r.objetivo, r.dataset, r.modelo, p.casos, p.defunciones, p.hospitalizados
ORDER BY 1, 2, 3;

-- @consulta validacion_tasa_observada
-- La tasa observada por grupo de edad y sexo que guarda Spark para el mejor modelo de cada objetivo,
-- contra la que da SQL directo sobre ml.v_prueba.
WITH sql AS (
    SELECT o.objetivo, v.grupo_decenal, CASE v.hombre WHEN 1 THEN 'HOMBRE' ELSE 'MUJER' END AS sexo,
           count(*) AS casos,
           sum(CASE o.objetivo WHEN 'defuncion' THEN v.defuncion ELSE v.hospitalizado END) AS positivos
    FROM ml.v_prueba v CROSS JOIN (VALUES ('defuncion'), ('hospitalizacion')) AS o(objetivo)
    GROUP BY 1, 2, 3
), spark AS (
    SELECT r.objetivo, r.grupo_decenal, r.sexo, sum(r.casos) AS casos, sum(r.positivos) AS positivos
    FROM ml.riesgo_por_celda r
    JOIN ml.metricas_modelo m USING (objetivo, dataset, modelo)
    WHERE m.mejor_auc
    GROUP BY 1, 2, 3
)
SELECT s.objetivo, s.grupo_decenal, s.sexo, s.casos AS casos_sql, k.casos AS casos_spark,
       round(100.0 * s.positivos / s.casos, 3) AS tasa_sql_pct,
       round(100.0 * k.positivos / k.casos, 3) AS tasa_spark_pct,
       CASE WHEN s.casos = k.casos AND s.positivos = k.positivos THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM sql s
JOIN spark k USING (objetivo, grupo_decenal, sexo)
ORDER BY s.objetivo, (s.grupo_decenal = '100+'), s.grupo_decenal, s.sexo;

-- @consulta comparacion_cubos
-- AUC ROC de cada modelo según el cubo con que se entrenó. Responde «¿qué cubo produjo el mejor modelo?».
SELECT objetivo, modelo,
       max(auc_roc) FILTER (WHERE dataset = 'd1_edad_sexo')                    AS d1_edad_sexo,
       max(auc_roc) FILTER (WHERE dataset = 'd2_edad_sexo_comorb')             AS d2_mas_comorbilidades,
       max(auc_roc) FILTER (WHERE dataset = 'd3_edad_sexo_comorb_entidad_mes') AS d3_mas_entidad_y_mes,
       max(auc_roc) FILTER (WHERE dataset = 'd4_caso')                         AS d4_caso
FROM ml.metricas_modelo
WHERE tipo = 'modelo' OR modelo = 'tasa_del_cubo'
GROUP BY objetivo, modelo
ORDER BY objetivo, CASE modelo WHEN 'tasa_del_cubo' THEN 0 WHEN 'regresion_logistica' THEN 1
                               WHEN 'arbol_decision' THEN 2 ELSE 3 END;

-- ---------------------------------------------------------------------------------------------------
-- Cifras de hallazgos.md

-- @consulta error_estandar_auc
-- Error estándar del AUC ROC de cada modelo con la fórmula de Hanley y McNeil (1982), a partir del AUC
-- y de los positivos y negativos de la prueba. Con un solo conjunto de prueba, dos AUC que difieren en
-- menos de unos dos errores estándar no se distinguen del azar (hallazgos.md, secciones 1 y 9).
WITH m AS (
    SELECT objetivo, dataset, modelo, auc_roc AS a, (vp + fn)::float8 AS p, (fp + vn)::float8 AS n
    FROM ml.metricas_modelo
    WHERE tipo = 'modelo'
)
SELECT objetivo, dataset, modelo, round(a::numeric, 4) AS auc_roc, p::int AS positivos, n::int AS negativos,
       round(sqrt((a * (1 - a) + (p - 1) * (a / (2 - a) - a * a) + (n - 1) * (2 * a * a / (1 + a) - a * a))
                  / (p * n))::numeric, 4) AS error_estandar
FROM m
ORDER BY objetivo, a DESC;

-- @consulta celdas_d3_en_prueba
-- Cómo caen los casos de prueba en las celdas de D3, según cuántos casos de entrenamiento tiene su
-- celda. Las celdas con menos de 5 casos tienen pocos casos de prueba, pero casi la mitad de las
-- defunciones (hallazgos.md, sección 2).
WITH prueba AS (
    SELECT p.defuncion, coalesce(d.n_casos, 0) AS casos_celda
    FROM ml.v_prueba p
    LEFT JOIN ml.ds_d3_edad_sexo_comorb_entidad_mes d
      USING (grupo_decenal, hombre, diabetes, epoc, asma, inmusupr, hipertension, otra_com, cardiovascular,
             obesidad, renal_cronica, tabaquismo, cve_entidad, anio_mes)
)
SELECT CASE WHEN casos_celda >= 5 THEN '5 casos o más'
            WHEN casos_celda > 0 THEN 'de 1 a 4 casos'
            ELSE 'sin celda en el entrenamiento' END AS celda_de_entrenamiento,
       count(*) AS casos_prueba,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct_casos,
       sum(defuncion) AS defunciones,
       round(100.0 * sum(defuncion) / sum(sum(defuncion)) OVER (), 1) AS pct_defunciones
FROM prueba
GROUP BY 1
ORDER BY min(casos_celda) DESC;

-- @consulta edad_por_antecedente
-- Edad promedio de los confirmados completos que tienen cada antecedente. Explica por qué el efecto de
-- algunas comorbilidades se encoge al ajustar por la edad (hallazgos.md, sección 4, tabla 3).
SELECT a.antecedente, count(*) AS casos, round(avg(c.edad_anios), 1) AS edad_promedio
FROM ml.v_casos c
CROSS JOIN LATERAL (VALUES ('todos', 1), ('diabetes', c.diabetes), ('epoc', c.epoc), ('asma', c.asma),
                           ('inmusupr', c.inmusupr), ('hipertension', c.hipertension), ('otra_com', c.otra_com),
                           ('cardiovascular', c.cardiovascular), ('obesidad', c.obesidad),
                           ('renal_cronica', c.renal_cronica), ('tabaquismo', c.tabaquismo)) AS a(antecedente, tiene)
WHERE c.completo AND a.tiene = 1
GROUP BY a.antecedente
ORDER BY (a.antecedente = 'todos') DESC, edad_promedio DESC;

-- @consulta riesgo_por_edad_y_modelo
-- Riesgo estimado promedio y tasa observada por grupo de edad con cada uno de los 24 modelos
-- (riesgo_por_celda.csv solo trae los dos mejores). Muestra en qué edades atina cada modelo al nivel
-- del riesgo (hallazgos.md, secciones 1, 6 y 7).
SELECT objetivo, dataset, modelo, grupo_decenal, sum(casos) AS casos, sum(positivos) AS positivos,
       round(100.0 * sum(positivos) / sum(casos), 2) AS tasa_observada_pct,
       round(sum(riesgo_estimado_pct * casos)::numeric / sum(casos), 2) AS riesgo_estimado_pct
FROM ml.riesgo_por_celda
GROUP BY objetivo, dataset, modelo, grupo_decenal
ORDER BY objetivo, dataset, modelo, (grupo_decenal = '100+'), grupo_decenal;

-- @consulta riesgo_70_y_mas
-- Lo mismo para todos los casos de prueba de 70 años o más juntos (hallazgos.md, sección 6).
SELECT objetivo, dataset, modelo, sum(casos) AS casos, sum(positivos) AS positivos,
       round(100.0 * sum(positivos) / sum(casos), 1) AS tasa_observada_pct,
       round(sum(riesgo_estimado_pct * casos)::numeric / sum(casos), 1) AS riesgo_estimado_pct
FROM ml.riesgo_por_celda
WHERE grupo_decenal IN ('70-79', '80-89', '90-99', '100+')
GROUP BY objetivo, dataset, modelo
ORDER BY objetivo, dataset, modelo;

-- @consulta observado_esperado_entidad
-- Defunciones observadas en la prueba contra las esperadas por un modelo que no ve la entidad (la
-- regresión logística con D2): las que tocarían por la edad, el sexo y las comorbilidades de los casos
-- de cada entidad. Una razón muy arriba de la nacional es una alerta (hallazgos.md, sección 8).
SELECT coalesce(nombre_entidad, 'NACIONAL') AS entidad, sum(casos) AS casos_prueba,
       sum(positivos) AS defunciones_observadas,
       round(sum(riesgo_estimado_pct * casos)::numeric / 100, 1) AS defunciones_esperadas,
       round(sum(positivos) / (sum(riesgo_estimado_pct * casos)::numeric / 100), 2) AS razon_observadas_esperadas
FROM ml.riesgo_por_celda
WHERE objetivo = 'defuncion' AND dataset = 'd2_edad_sexo_comorb' AND modelo = 'regresion_logistica'
GROUP BY ROLLUP (nombre_entidad)
ORDER BY (nombre_entidad IS NULL) DESC, razon_observadas_esperadas DESC;

-- @consulta perfil_p4
-- Confirmados completos con el perfil P4 de perfiles.csv (hombre de 80 a 89 años con diabetes,
-- hipertensión y enfermedad renal crónica, sin otra comorbilidad), en entrenamiento y en prueba. El
-- mejor modelo le da 90.8 % de riesgo de defunción (hallazgos.md, sección 6).
SELECT coalesce(conjunto, 'los dos') AS conjunto, count(*) AS casos, sum(defuncion) AS defunciones,
       round(100.0 * sum(defuncion) / count(*), 1) AS letalidad_pct
FROM ml.v_casos
WHERE completo AND hombre = 1 AND grupo_decenal = '80-89'
  AND diabetes = 1 AND hipertension = 1 AND renal_cronica = 1
  AND epoc = 0 AND asma = 0 AND inmusupr = 0 AND otra_com = 0 AND cardiovascular = 0 AND obesidad = 0
  AND tabaquismo = 0
GROUP BY ROLLUP (conjunto)
ORDER BY (conjunto IS NULL), conjunto;

-- @consulta casos_por_grupo_de_edad
-- Casos de entrenamiento y de prueba de cada grupo de edad. El de 100 años o más tiene 164 casos de
-- entrenamiento y el árbol de D1 no le dedica un corte (hallazgos.md, sección 7).
SELECT grupo_decenal,
       count(*) FILTER (WHERE conjunto = 'entrenamiento') AS casos_entrenamiento,
       count(*) FILTER (WHERE conjunto = 'prueba') AS casos_prueba,
       sum(defuncion) FILTER (WHERE conjunto = 'prueba') AS defunciones_prueba
FROM ml.v_casos
WHERE completo
GROUP BY grupo_decenal
ORDER BY (grupo_decenal = '100+'), grupo_decenal;
