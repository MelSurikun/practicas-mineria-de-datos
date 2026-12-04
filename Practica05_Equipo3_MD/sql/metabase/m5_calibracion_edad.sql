-- Práctica 05, Equipo 3. Paso 7: riesgo estimado contra tasa observada por grupo de edad (M5).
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
-- Lee ml.riesgo_por_celda (evaluar.py): casos de prueba con su riesgo estimado (corregido por los
-- pesos de clase) y lo que pasó en realidad. Se pondera por los casos de cada celda.
-- Se redondea a los mismos 2 decimales que muestra la tarjeta. Redondear a 3 aquí y a 2 en Metabase
-- cambiaba algunos valores: 0.0445 quedaba en 0.045 y Metabase mostraba 0.05.
SELECT r.grupo_decenal AS "Grupo de edad",
       round(sum(r.riesgo_estimado_pct * r.casos)::numeric / sum(r.casos), 2) AS "Riesgo estimado (%)",
       round(100.0 * sum(r.positivos) / sum(r.casos), 2) AS "Tasa observada (%)"
FROM ml.riesgo_por_celda r
JOIN elegido e USING (objetivo, dataset, modelo)
WHERE true
  [[AND r.nombre_entidad = {{entidad}}]]
GROUP BY r.grupo_decenal
HAVING sum(r.casos) >= 30
ORDER BY (r.grupo_decenal = '100+'), r.grupo_decenal
