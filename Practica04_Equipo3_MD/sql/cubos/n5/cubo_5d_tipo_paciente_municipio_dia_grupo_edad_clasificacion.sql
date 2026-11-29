-- Práctica 04, Equipo 3. Generado por scripts/lattice.py: no editar a mano.
-- cubo_5d_tipo_paciente_municipio_dia_grupo_edad_clasificacion: cubo de nivel 5 en una lattice de n = 5 (2^5 = 32 cubos).
-- Dimensiones (nivel de jerarquía): tema (tipo_paciente), espacio (municipio), tiempo (dia), edad (grupo_edad), diagnostico (clasificacion).
-- Cubo lógico: se calcula al consultarlo, no se guarda como tabla.

SELECT tipo_paciente_desc, nombre_entidad, nombre_municipio, fecha, orden_grupo_etario, grupo_etario, grupo_clasificacion,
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
GROUP BY tipo_paciente_desc, nombre_entidad, nombre_municipio, fecha, orden_grupo_etario, grupo_etario, grupo_clasificacion
ORDER BY tipo_paciente_desc, nombre_entidad, nombre_municipio, fecha, orden_grupo_etario, grupo_etario, grupo_clasificacion;
