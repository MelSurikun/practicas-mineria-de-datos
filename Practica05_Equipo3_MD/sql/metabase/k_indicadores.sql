-- Práctica 05, Equipo 3. Paso 7: indicadores generales del proyecto (K1 a K3).
--
-- Es una pregunta SQL del dashboard «P5 ML COVID» (scripts/metabase_dashboard.py). Las {{...}}
-- son variables de texto que Metabase reemplaza por el valor del filtro del dashboard. Lo que va
-- entre [[...]] solo se agrega si el filtro tiene un valor. Por eso este archivo no se corre en psql
-- tal cual.
--
-- Casos, confirmados y letalidad entre confirmados de olap.v_hechos (P4), con el filtro de entidad.
-- La letalidad se recalcula desde los hechos: sum(defunciones_confirmados) / sum(confirmados).
SELECT count(*) AS "Casos",
       sum(confirmados) AS "Confirmados",
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS "Letalidad entre confirmados (%)"
FROM olap.v_hechos
WHERE true
  [[AND nombre_entidad = {{entidad}}]]
