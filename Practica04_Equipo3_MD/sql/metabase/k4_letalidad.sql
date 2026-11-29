-- Práctica 04, Equipo 3 (Persona 2). Tarjeta K4 del dashboard: letalidad entre confirmados.
--
-- Es una pregunta SQL de Metabase. Las {{...}} son filtros de campo (Field Filter) que
-- Metabase reemplaza por la condición del filtro del dashboard, o por una condición siempre
-- verdadera si el filtro está vacío. Por eso este archivo no se corre en psql tal cual.
--
-- Se lee de olap.v_hechos y no de un cubo porque la letalidad es una medida no aditiva: no se
-- puede obtener sumando o promediando la letalidad de las celdas de un cubo. Se recalcula
-- desde los hechos con el filtro que esté puesto.
SELECT round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS "Letalidad entre confirmados (%)"
FROM olap.v_hechos
WHERE {{fecha}}
  AND {{entidad}}
  AND {{municipio}}
  AND {{tipo_paciente}}
