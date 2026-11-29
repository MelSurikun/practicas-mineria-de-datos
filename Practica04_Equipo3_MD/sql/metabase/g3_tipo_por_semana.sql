-- Práctica 04, Equipo 3 (Persona 2). Gráfica G3 del dashboard: tipo de paciente x tiempo.
--
-- Es una pregunta SQL de Metabase sobre el cubo base de la lattice
-- (olap.cubo_3d_tipo_paciente_municipio_dia). Las {{...}} son filtros de campo que Metabase
-- reemplaza por la condición del filtro del dashboard. Por eso este archivo no se corre en
-- psql tal cual, y por eso la tabla no lleva alias: Metabase escribe la columna con el nombre
-- completo de la tabla.
--
-- Roll-up de día a semana epidemiológica: fecha - día de la semana (0 = domingo) da el domingo
-- con que empieza la semana, igual que inicio_semana_epi de dim_tiempo. Solo los meses que
-- cubren los extractos.
--
-- Cada serie se escala a su propio máximo semanal (100 = la semana con más casos de ese tipo).
-- Así se compara la forma de las dos curvas aunque haya veinte veces más ambulatorios que
-- hospitalizados, sin usar dos ejes.
WITH semanal AS (
    SELECT fecha - extract(dow FROM fecha)::int AS semana,
           sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
           sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados
    FROM olap.cubo_3d_tipo_paciente_municipio_dia
    WHERE to_char(fecha, 'YYYY-MM') IN ('2022-01', '2022-02', '2022-03', '2022-04', '2022-05', '2022-06', '2023-01')
      AND {{fecha}}
      AND {{entidad}}
      AND {{municipio}}
      AND {{tipo_paciente}}
    GROUP BY 1
)
SELECT semana AS "Semana epidemiológica",
       round(100.0 * ambulatorios / nullif(max(ambulatorios) OVER (), 0), 1) AS "Ambulatorios",
       round(100.0 * hospitalizados / nullif(max(hospitalizados) OVER (), 0), 1) AS "Hospitalizados"
FROM semanal
ORDER BY semana
