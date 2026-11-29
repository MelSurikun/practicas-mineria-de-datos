-- Práctica 04, Equipo 3 (Persona 2). Pasos 5 y 6: cubo de nivel 3 tipo de paciente x municipio
-- x mes (tema x espacio x tiempo, olap.cubo_3d_tipo_paciente_municipio_mes). Es la base de la
-- lattice con el tiempo a nivel mes.
--
--   Dice           Iztapalapa y Gustavo A. Madero, enero a marzo de 2022, los dos tipos
--   Roll-up        municipio -> entidad, conservando tema y tiempo
--   Drill-down     mes -> semana epidemiológica dentro del dice
--   Matriz         los 15 municipios con más casos x mes, para el heatmap
--
-- Solo lectura. Exportar con: python scripts/exportar_consultas.py sql/olap olap
-- Convenciones en sql/olap/0D_total.sql.

SET client_encoding = 'UTF8';

-- @consulta o23_3d_dice
-- DICE: municipio en {Iztapalapa, Gustavo A. Madero} y mes en enero a marzo de 2022, con los
-- dos tipos de paciente. Es un subcubo de 2 x 2 x 3 = 12 celdas leído del cubo 3D.
SELECT nombre_municipio,
       anio_mes,
       tipo_paciente_desc,
       casos,
       confirmados,
       defunciones,
       letalidad_pct,
       edad_prom,
       dias_ingreso_prom
FROM olap.cubo_3d_tipo_paciente_municipio_mes
WHERE nombre_entidad = 'CIUDAD DE MÉXICO'
  AND nombre_municipio IN ('IZTAPALAPA', 'GUSTAVO A. MADERO')
  AND anio_mes IN ('2022-01', '2022-02', '2022-03')
ORDER BY nombre_municipio, anio_mes, tipo_paciente_desc;

-- @consulta o24_3d_dice_hospitalizacion
-- El mismo dice, con el tema pivoteado: ambulatorios, hospitalizados y porcentaje de
-- hospitalización por municipio y mes. Se suma una fila con las otras 14 alcaldías de la
-- Ciudad de México como contraste.
SELECT CASE WHEN nombre_municipio IN ('IZTAPALAPA', 'GUSTAVO A. MADERO') THEN nombre_municipio
            ELSE 'OTRAS 14 ALCALDÍAS' END AS ambito,
       anio_mes,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / sum(casos), 2) AS hospitalizacion_pct
FROM olap.cubo_3d_tipo_paciente_municipio_mes
WHERE nombre_entidad = 'CIUDAD DE MÉXICO'
  AND anio_mes IN ('2022-01', '2022-02', '2022-03')
GROUP BY 1, 2
ORDER BY 1, 2;

-- @consulta o25_3d_drilldown_semana
-- DRILL-DOWN mes -> semana epidemiológica dentro del dice (Iztapalapa y Gustavo A. Madero,
-- semanas que empiezan del 26 de diciembre de 2021 al 27 de marzo de 2022). Se lee de los
-- hechos porque el cubo 3D por mes no tiene semanas.
SELECT nombre_municipio,
       anio_epi, semana_epi, min(inicio_semana_epi) AS inicio_semana,
       count(*) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       count(*) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * count(*) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / count(*), 2) AS hospitalizacion_pct
FROM olap.v_hechos
WHERE nombre_entidad = 'CIUDAD DE MÉXICO'
  AND nombre_municipio IN ('IZTAPALAPA', 'GUSTAVO A. MADERO')
  AND inicio_semana_epi BETWEEN DATE '2021-12-26' AND DATE '2022-03-27'
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;

-- @consulta o26_3d_rollup_entidad_mes
-- ROLL-UP municipio -> entidad, conservando tema y tiempo: tipo de paciente x entidad x mes,
-- calculado sumando las filas del cubo 3D. Solo los meses que cubren los extractos.
SELECT nombre_entidad,
       anio_mes,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / sum(casos), 2) AS hospitalizacion_pct
FROM olap.cubo_3d_tipo_paciente_municipio_mes
WHERE anio_mes IN ('2022-01', '2022-02', '2022-03', '2022-04', '2022-05', '2022-06', '2023-01')
GROUP BY 1, 2
ORDER BY 1, 2;

-- @consulta o27_3d_matriz_top15
-- Matriz para el heatmap: los 15 municipios con más casos, un renglón por municipio y tipo de
-- paciente, una columna por mes que cubren los extractos. Es el cubo 3D completo para esos
-- municipios (15 x 2 x 7 celdas).
WITH top AS (
    SELECT nombre_entidad, nombre_municipio, sum(casos) AS total
    FROM olap.cubo_2d_tipo_paciente_municipio
    GROUP BY 1, 2
    ORDER BY total DESC
    LIMIT 15
)
SELECT t.nombre_entidad, t.nombre_municipio, c.tipo_paciente_desc, t.total AS casos_municipio,
       sum(c.casos) FILTER (WHERE c.anio_mes = '2022-01') AS "2022-01",
       sum(c.casos) FILTER (WHERE c.anio_mes = '2022-02') AS "2022-02",
       sum(c.casos) FILTER (WHERE c.anio_mes = '2022-03') AS "2022-03",
       sum(c.casos) FILTER (WHERE c.anio_mes = '2022-04') AS "2022-04",
       sum(c.casos) FILTER (WHERE c.anio_mes = '2022-05') AS "2022-05",
       sum(c.casos) FILTER (WHERE c.anio_mes = '2022-06') AS "2022-06",
       sum(c.casos) FILTER (WHERE c.anio_mes = '2023-01') AS "2023-01"
FROM top t
JOIN olap.cubo_3d_tipo_paciente_municipio_mes c USING (nombre_entidad, nombre_municipio)
GROUP BY 1, 2, 3, 4
ORDER BY t.total DESC, c.tipo_paciente_desc;

-- @consulta o28_3d_mes_pico_por_municipio
-- Del cubo 3D: el mes con más casos de cada tipo de paciente en los 30 municipios con más
-- casos. Indica si el pico de hospitalizados llega en el mismo mes que el de ambulatorios.
WITH top AS (
    SELECT nombre_entidad, nombre_municipio, sum(casos) AS total
    FROM olap.cubo_2d_tipo_paciente_municipio
    GROUP BY 1, 2
    ORDER BY total DESC
    LIMIT 30
), ranking AS (
    SELECT c.nombre_entidad, c.nombre_municipio, c.tipo_paciente_desc, c.anio_mes, c.casos,
           row_number() OVER (PARTITION BY c.nombre_entidad, c.nombre_municipio, c.tipo_paciente_desc
                              ORDER BY c.casos DESC, c.anio_mes) AS r
    FROM olap.cubo_3d_tipo_paciente_municipio_mes c
    JOIN top t USING (nombre_entidad, nombre_municipio)
)
SELECT a.nombre_entidad, a.nombre_municipio,
       a.anio_mes AS mes_pico_ambulatorios, a.casos AS ambulatorios_en_pico,
       h.anio_mes AS mes_pico_hospitalizados, h.casos AS hospitalizados_en_pico,
       a.anio_mes = h.anio_mes AS mismo_mes
FROM ranking a
JOIN ranking h USING (nombre_entidad, nombre_municipio)
WHERE a.tipo_paciente_desc = 'AMBULATORIO' AND a.r = 1
  AND h.tipo_paciente_desc = 'HOSPITALIZADO' AND h.r = 1
ORDER BY a.casos DESC;
