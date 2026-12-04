-- Práctica 05, Equipo 3. Paso 7: riesgo estimado por grupo de edad y comorbilidades (R1).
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
-- Riesgo estimado promedio de los casos de prueba por grupo de edad y número de comorbilidades.
-- Solo se muestran los grupos con 30 casos o más: con menos, el riesgo es una extrapolación.
-- Se redondea a los mismos 2 decimales que muestra la tarjeta. Redondear a 3 aquí y a 2 en Metabase
-- cambiaba algunos valores: 0.0445 quedaba en 0.045 y Metabase mostraba 0.05.
SELECT r.grupo_decenal AS "Grupo de edad",
       r.comorbilidades AS "Comorbilidades",
       round(sum(r.riesgo_estimado_pct * r.casos)::numeric / sum(r.casos), 2) AS "Riesgo estimado (%)"
FROM ml.riesgo_por_celda r
JOIN elegido e USING (objetivo, dataset, modelo)
WHERE true
  [[AND r.nombre_entidad = {{entidad}}]]
GROUP BY r.grupo_decenal, r.comorbilidades
HAVING sum(r.casos) >= 30
ORDER BY (r.grupo_decenal = '100+'), r.grupo_decenal, r.comorbilidades
