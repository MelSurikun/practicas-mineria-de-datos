-- Práctica 04, Equipo 3. Generado por scripts/costo_lattice.py: las dos consultas que
-- calculan todos los cubos de una vez (solo se midieron, no se guardaron).

-- C. Los 8 cubos de n = 3 (2^3 conjuntos de agrupación)
SELECT tipo_paciente_desc, nombre_entidad, nombre_municipio, fecha,
       count(*) AS casos,
       sum(confirmados) AS confirmados,
       sum(hospitalizados) AS hospitalizados,
       sum(defunciones) AS defunciones,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(avg(edad_anios), 2) AS edad_prom,
       min(edad_anios) AS edad_min,
       max(edad_anios) AS edad_max,
       round(stddev_samp(edad_anios), 2) AS edad_desv,
       round(avg(dias_sintomas_a_ingreso), 2) AS dias_ingreso_prom,
       min(dias_sintomas_a_ingreso) AS dias_ingreso_min,
       max(dias_sintomas_a_ingreso) AS dias_ingreso_max,
       round(stddev_samp(dias_sintomas_a_ingreso), 2) AS dias_ingreso_desv
FROM olap.v_hechos
GROUP BY CUBE (tipo_paciente_desc, (nombre_entidad, nombre_municipio), fecha);

-- D. Los 40 cuboides con jerarquías: 2 x 4 x 5 conjuntos de agrupación
SELECT tipo_paciente_desc, pais, nombre_entidad, nombre_municipio, anio, trimestre, anio_mes, fecha,
       count(*) AS casos,
       sum(confirmados) AS confirmados,
       sum(hospitalizados) AS hospitalizados,
       sum(defunciones) AS defunciones,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(avg(edad_anios), 2) AS edad_prom,
       min(edad_anios) AS edad_min,
       max(edad_anios) AS edad_max,
       round(stddev_samp(edad_anios), 2) AS edad_desv,
       round(avg(dias_sintomas_a_ingreso), 2) AS dias_ingreso_prom,
       min(dias_sintomas_a_ingreso) AS dias_ingreso_min,
       max(dias_sintomas_a_ingreso) AS dias_ingreso_max,
       round(stddev_samp(dias_sintomas_a_ingreso), 2) AS dias_ingreso_desv
FROM olap.v_hechos
GROUP BY CUBE (tipo_paciente_desc),
         ROLLUP (pais, nombre_entidad, nombre_municipio),
         ROLLUP (anio, trimestre, anio_mes, fecha);
