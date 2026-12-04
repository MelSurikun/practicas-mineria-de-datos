-- Práctica 05, Equipo 3. Paso 7: métricas del modelo mostrado (M3).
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
SELECT round(m.recall::numeric, 3) AS "Recall",
       round(m.precision::numeric, 3) AS "Precision",
       round(m.f1::numeric, 3) AS "F1",
       round(m.accuracy::numeric, 3) AS "Accuracy",
       round(m.auc_roc::numeric, 3) AS "AUC ROC"
FROM ml.metricas_modelo m
JOIN elegido e USING (objetivo, dataset, modelo)
