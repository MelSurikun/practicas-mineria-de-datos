-- Práctica 05, Equipo 3. Paso 7: matriz de confusión del modelo mostrado (M2).
--
-- Es una pregunta SQL del dashboard «P5 ML COVID» (scripts/metabase_dashboard.py). Las {{...}}
-- son variables de texto que Metabase reemplaza por el valor del filtro del dashboard. Lo que va
-- entre [[...]] solo se agrega si el filtro tiene un valor. Por eso este archivo no se corre en psql
-- tal cual.
WITH elegido AS (
    -- El modelo que muestra la tarjeta: el de mejor AUC ROC del objetivo entre los que dejan pasar
    -- los filtros. Sin modelo ni dataset elegidos, es el mejor de todos.
    SELECT objetivo, dataset, modelo
    FROM ml.metricas_modelo
    WHERE tipo = 'modelo' AND objetivo = {{objetivo}}
      [[AND modelo = {{modelo}}]]
      [[AND dataset = {{dataset}}]]
    ORDER BY auc_roc DESC
    LIMIT 1
)
SELECT x.real AS "Real",
       x.predicho_positivo AS "Predijo positivo",
       x.predicho_negativo AS "Predijo negativo"
FROM ml.metricas_modelo m
JOIN elegido e USING (objetivo, dataset, modelo)
CROSS JOIN LATERAL (VALUES (1, CASE m.objetivo WHEN 'defuncion' THEN 'Falleció' ELSE 'Hospitalizado' END, m.vp, m.fn),
                          (2, CASE m.objetivo WHEN 'defuncion' THEN 'No falleció' ELSE 'No hospitalizado' END, m.fp, m.vn))
     AS x(orden, real, predicho_positivo, predicho_negativo)
ORDER BY x.orden
