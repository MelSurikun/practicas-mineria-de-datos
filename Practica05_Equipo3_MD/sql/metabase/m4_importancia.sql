-- Práctica 05, Equipo 3. Paso 7: importancia de cada dimensión en el modelo mostrado (M4).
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
-- Árboles: featureImportances de Spark sumadas por dimensión. Regresión logística: |coeficiente|
-- sobre el vector escalado, sumado por dimensión (evaluar.py).
-- Se redondea a los mismos 2 decimales que muestra la tarjeta. Redondear a 3 aquí y a 2 en Metabase
-- cambiaba algunos valores: 0.0445 quedaba en 0.045 y Metabase mostraba 0.05.
SELECT x.dimension AS "Dimensión", round(x.valor::numeric, 2) AS "Importancia"
FROM ml.metricas_modelo m
JOIN elegido e USING (objetivo, dataset, modelo)
CROSS JOIN LATERAL (VALUES (1, 'Edad', m.imp_edad), (2, 'Sexo', m.imp_sexo),
                           (3, 'Comorbilidades', m.imp_comorbilidad), (4, 'Entidad', m.imp_espacio),
                           (5, 'Mes', m.imp_tiempo)) AS x(orden, dimension, valor)
WHERE x.valor IS NOT NULL
ORDER BY x.orden
