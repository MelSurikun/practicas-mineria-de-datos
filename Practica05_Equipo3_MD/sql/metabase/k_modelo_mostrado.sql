-- Práctica 05, Equipo 3. Paso 7: tarjeta K4, el modelo que muestran las tarjetas de modelos.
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
SELECT CASE m.modelo WHEN 'regresion_logistica' THEN 'Regresión logística'
                    WHEN 'arbol_decision' THEN 'Árbol de decisión'
                    WHEN 'random_forest' THEN 'Random forest'
                    WHEN 'tasa_del_cubo' THEN 'Línea base: tasa del cubo'
                    WHEN 'siempre_negativo' THEN 'Línea base: siempre negativo' END || ' · ' || upper(left(m.dataset, 2)) || ' · AUC ' || to_char(m.auc_roc, 'FM0.000')
       AS "Modelo mostrado"
FROM ml.metricas_modelo m
JOIN elegido e USING (objetivo, dataset, modelo)
