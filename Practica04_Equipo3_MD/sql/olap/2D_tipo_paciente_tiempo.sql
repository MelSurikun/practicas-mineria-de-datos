-- Práctica 04, Equipo 3 (Persona 2). Pasos 5 y 6: cubo de nivel 2 tipo de paciente x tiempo
-- (tema x tiempo: olap.cubo_2d_tipo_paciente_mes y olap.cubo_2d_tipo_paciente_dia).
--
--   Drill-down     año -> mes -> semana epidemiológica -> día
--   Slice          tipo de paciente = HOSPITALIZADO, por semana
--
-- Solo lectura. Exportar con: python scripts/exportar_consultas.py sql/olap olap
-- Convenciones en sql/olap/0D_total.sql.

SET client_encoding = 'UTF8';

-- @consulta o17_2d_tipo_por_anio
-- Nivel año (el más general de la jerarquía de calendario). Aquí parece que 2022 tuvo veinte
-- veces más casos que 2023, pero el extracto de 2022 cubre seis meses y el de 2023 casi solo
-- enero. El drill-down de las consultas siguientes lo corrige.
SELECT anio,
       tipo_paciente_desc,
       count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY anio), 2) AS pct_del_anio,
       count(DISTINCT anio_mes) FILTER (WHERE NOT fuera_de_periodo) AS meses_con_extracto
FROM olap.v_hechos
GROUP BY 1, 2
ORDER BY 1, 2;

-- @consulta o18_2d_tipo_por_mes
-- DRILL-DOWN año -> mes, leyendo el cubo olap.cubo_2d_tipo_paciente_mes. Se pivotea el tema:
-- una columna por tipo de paciente y su porcentaje de hospitalización.
SELECT anio_mes,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / sum(casos), 2) AS hospitalizacion_pct,
       max(letalidad_pct) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS letalidad_hospitalizados_pct,
       max(edad_prom) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS edad_prom_hospitalizados
FROM olap.cubo_2d_tipo_paciente_mes
GROUP BY 1
ORDER BY 1;

-- @consulta o19_2d_tipo_por_semana
-- DRILL-DOWN mes -> semana epidemiológica (la otra jerarquía del tiempo), solo en las semanas
-- que cubren los extractos. indice_* escala cada serie a su propio máximo (100 = la semana
-- con más casos de ese tipo) para comparar la forma de las dos curvas.
WITH semanal AS (
    SELECT anio_epi, semana_epi, min(inicio_semana_epi) AS inicio_semana,
           count(*) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
           count(*) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
           sum(defunciones_confirmados) AS defunciones_confirmados
    FROM olap.v_hechos
    WHERE NOT fuera_de_periodo
    GROUP BY 1, 2
)
SELECT anio_epi, semana_epi, inicio_semana,
       ambulatorios, hospitalizados,
       round(100.0 * hospitalizados / (ambulatorios + hospitalizados), 2) AS hospitalizacion_pct,
       defunciones_confirmados,
       round(100.0 * ambulatorios / max(ambulatorios) OVER (), 1) AS indice_ambulatorios,
       round(100.0 * hospitalizados / max(hospitalizados) OVER (), 1) AS indice_hospitalizados
FROM semanal
ORDER BY 1, 2;

-- @consulta o20_2d_tipo_por_dia
-- DRILL-DOWN semana -> día, leyendo el cubo olap.cubo_2d_tipo_paciente_dia. Es el nivel más
-- fino del tiempo. Se agrega el día de la semana (1 = lunes ... 7 = domingo) para ver el
-- ciclo semanal que no aparece a nivel semana ni mes.
SELECT fecha,
       extract(isodow FROM fecha)::int AS dia_semana,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados
FROM olap.cubo_2d_tipo_paciente_dia
WHERE to_char(fecha, 'YYYY-MM') IN ('2022-01', '2022-02', '2022-03', '2022-04', '2022-05', '2022-06', '2023-01')
GROUP BY 1
ORDER BY 1;

-- @consulta o21_2d_tipo_por_dia_de_semana
-- Lo que aparece al bajar a día: los casos por día de la semana de inicio de síntomas, en
-- cada tipo de paciente. Si los síntomas empezaran al azar, cada día tendría cerca del 14.3 %.
SELECT extract(isodow FROM fecha)::int AS dia_semana,
       (ARRAY['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'])[extract(isodow FROM fecha)::int] AS dia,
       tipo_paciente_desc,
       sum(casos) AS casos,
       round(100.0 * sum(casos) / sum(sum(casos)) OVER (PARTITION BY tipo_paciente_desc), 2) AS pct_del_tipo
FROM olap.cubo_2d_tipo_paciente_dia
WHERE to_char(fecha, 'YYYY-MM') IN ('2022-01', '2022-02', '2022-03', '2022-04', '2022-05', '2022-06', '2023-01')
GROUP BY 1, 2, 3
ORDER BY 3, 1;

-- @consulta o22_2d_slice_hospitalizados_por_semana
-- SLICE: tipo de paciente = HOSPITALIZADO sobre el cubo tema x tiempo, a nivel semana. Queda
-- una serie de tiempo con las medidas que solo tienen sentido en los hospitalizados.
SELECT anio_epi, semana_epi, min(inicio_semana_epi) AS inicio_semana,
       count(*) AS hospitalizados,
       sum(confirmados) AS confirmados,
       round(100.0 * sum(confirmados) / count(*), 2) AS confirmados_pct,
       sum(defunciones_confirmados) AS defunciones_confirmados,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 2) AS letalidad_pct,
       round(100.0 * sum(ingresos_uci) / count(*), 2) AS uci_pct,
       round(avg(edad_anios), 2) AS edad_prom,
       round(avg(dias_sintomas_a_ingreso), 2) AS dias_ingreso_prom
FROM olap.v_hechos
WHERE tipo_paciente_desc = 'HOSPITALIZADO'
  AND NOT fuera_de_periodo
GROUP BY 1, 2
ORDER BY 1, 2;
