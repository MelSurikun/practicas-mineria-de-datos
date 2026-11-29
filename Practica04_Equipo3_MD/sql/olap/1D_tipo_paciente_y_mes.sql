-- Práctica 04, Equipo 3 (Persona 2). Pasos 5 y 6: exploración OLAP de dos cubos de nivel 1.
--
--   cubo_1d_tipo_paciente (tema)   slice en HOSPITALIZADO
--   cubo_1d_mes (tiempo)           roll-up mes -> trimestre -> año
--
-- Solo lectura. Exportar con: python scripts/exportar_consultas.py sql/olap olap
-- Convenciones en sql/olap/0D_total.sql.

SET client_encoding = 'UTF8';

-- =======================================================================================
-- Cubo 1D de tema: tipo de paciente
-- =======================================================================================

-- @consulta o05_1d_tipo_paciente
-- El cubo tal como lo genera lattice.py, con los indicadores que no trae (positividad,
-- hospitalización, UCI e intubación), recalculados desde los hechos.
SELECT c.tipo_paciente_desc,
       c.casos,
       round(100.0 * c.casos / sum(c.casos) OVER (), 2) AS pct_casos,
       c.confirmados,
       round(100.0 * h.confirmados / nullif(h.confirmados + h.negativos, 0), 2) AS positividad_pct,
       c.defunciones,
       h.defunciones_confirmados,
       c.letalidad_pct,
       h.ingresos_uci,
       h.intubados,
       h.con_neumonia,
       c.edad_prom, c.edad_min, c.edad_max, c.edad_desv,
       c.dias_ingreso_prom, c.dias_ingreso_desv
FROM olap.cubo_1d_tipo_paciente c
JOIN (SELECT tipo_paciente_desc,
             sum(confirmados) AS confirmados, sum(negativos) AS negativos,
             sum(defunciones_confirmados) AS defunciones_confirmados,
             sum(ingresos_uci) AS ingresos_uci, sum(intubados) AS intubados,
             sum(con_neumonia) AS con_neumonia
      FROM olap.v_hechos
      GROUP BY 1) h USING (tipo_paciente_desc)
ORDER BY c.tipo_paciente_desc;

-- @consulta o06_1d_slice_hospitalizado
-- SLICE: tipo de paciente = HOSPITALIZADO sobre el cubo tipo de paciente x grupo de edad
-- (nivel 2 de la lattice con n = 5). Al fijar el tema queda una rebanada de una dimensión:
-- el grupo de edad. AMBULATORIO se deja como contraste para ver cómo cambia el patrón.
SELECT tipo_paciente_desc,
       orden_grupo_etario,
       grupo_etario,
       count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY tipo_paciente_desc), 2) AS pct_del_tipo,
       sum(confirmados) AS confirmados,
       sum(defunciones_confirmados) AS defunciones_confirmados,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(100.0 * sum(ingresos_uci) / count(*), 2) AS uci_pct,
       round(100.0 * sum(intubados) / count(*), 2) AS intubados_pct
FROM olap.v_hechos
WHERE edad_anios IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY 1, 2;

-- @consulta o07_1d_slice_hospitalizado_resumen
-- La rebanada HOSPITALIZADO en una línea: lo mismo que el cubo 0D, pero solo con ese valor
-- del tema. Se compara contra el 0D para ver qué parte de cada medida aporta.
SELECT 'HOSPITALIZADO' AS slice,
       count(*) AS casos,
       round(100.0 * count(*) / (SELECT casos FROM olap.cubo_0d_total), 2) AS pct_de_casos,
       sum(defunciones) AS defunciones,
       round(100.0 * sum(defunciones) / (SELECT defunciones FROM olap.cubo_0d_total), 2) AS pct_de_defunciones,
       sum(defunciones_confirmados) AS defunciones_confirmados,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(avg(edad_anios), 2) AS edad_prom,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY edad_anios) AS edad_mediana,
       round(avg(dias_sintomas_a_ingreso), 2) AS dias_ingreso_prom,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY dias_sintomas_a_ingreso) AS dias_ingreso_mediana
FROM olap.v_hechos
WHERE tipo_paciente_desc = 'HOSPITALIZADO';

-- =======================================================================================
-- Cubo 1D de tiempo: mes
-- =======================================================================================

-- @consulta o08_1d_mes
-- El cubo de mes (olap.cubo_1d_mes) con la marca de los meses que no cubre ningún extracto
-- y los indicadores recalculados desde los hechos.
SELECT c.anio_mes,
       h.fuera_de_periodo,
       c.casos,
       round(100.0 * c.casos / sum(c.casos) OVER (), 2) AS pct_casos,
       c.confirmados,
       round(100.0 * h.confirmados / nullif(h.confirmados + h.negativos, 0), 2) AS positividad_pct,
       c.hospitalizados,
       round(100.0 * c.hospitalizados / c.casos, 2) AS hospitalizacion_pct,
       c.letalidad_pct,
       c.edad_prom
FROM olap.cubo_1d_mes c
JOIN (SELECT anio_mes, bool_and(fuera_de_periodo) AS fuera_de_periodo,
             sum(confirmados) AS confirmados, sum(negativos) AS negativos
      FROM olap.v_hechos
      GROUP BY 1) h USING (anio_mes)
ORDER BY c.anio_mes;

-- @consulta o09_1d_rollup_tiempo
-- ROLL-UP mes -> trimestre -> año -> total en un solo GROUP BY ROLLUP. Las medidas no
-- aditivas (letalidad y edad promedio) se recalculan en cada nivel desde los hechos.
-- nivel_bits: 0 = mes, 1 = trimestre, 3 = año, 7 = total (GROUPING de las tres columnas).
SELECT CASE GROUPING(anio, trimestre, anio_mes)
           WHEN 0 THEN 'mes' WHEN 1 THEN 'trimestre' WHEN 3 THEN 'año' ELSE 'total' END AS nivel,
       GROUPING(anio, trimestre, anio_mes) AS nivel_bits,
       anio, trimestre, anio_mes,
       count(*) AS casos,
       sum(confirmados) AS confirmados,
       sum(hospitalizados) AS hospitalizados,
       round(100.0 * sum(hospitalizados) / count(*), 2) AS hospitalizacion_pct,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(avg(edad_anios), 2) AS edad_prom,
       count(DISTINCT anio_mes) FILTER (WHERE NOT fuera_de_periodo) AS meses_con_extracto
FROM olap.v_hechos
GROUP BY ROLLUP (anio, trimestre, anio_mes)
ORDER BY anio NULLS LAST, trimestre NULLS LAST, anio_mes NULLS LAST;

-- @consulta o10_1d_rollup_desde_el_cubo
-- El mismo roll-up mes -> año, pero sumando las filas del cubo de mes en lugar de volver a
-- leer los hechos. Los casos y los confirmados (aditivos) dan lo mismo por los dos caminos.
-- La letalidad y la edad no: promediar los promedios mensuales pesa igual un mes de 5 casos
-- que uno de 713,875. Por eso las medidas no aditivas se recalculan desde los hechos.
WITH desde_cubo AS (
    SELECT left(anio_mes, 4)::int AS anio,
           sum(casos) AS casos,
           sum(confirmados) AS confirmados,
           round(avg(letalidad_pct), 3) AS letalidad_promedio_de_meses,
           round(avg(edad_prom), 2) AS edad_promedio_de_meses
    FROM olap.cubo_1d_mes
    GROUP BY 1
), desde_hechos AS (
    SELECT anio,
           count(*) AS casos,
           sum(confirmados) AS confirmados,
           round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
           round(avg(edad_anios), 2) AS edad_prom
    FROM olap.v_hechos
    GROUP BY 1
)
SELECT h.anio,
       c.casos AS casos_desde_cubo,
       h.casos AS casos_desde_hechos,
       c.casos = h.casos AND c.confirmados = h.confirmados AS aditivas_coinciden,
       c.letalidad_promedio_de_meses,
       h.letalidad_pct AS letalidad_correcta,
       c.edad_promedio_de_meses,
       h.edad_prom AS edad_prom_correcta
FROM desde_hechos h
JOIN desde_cubo c USING (anio)
ORDER BY h.anio;
