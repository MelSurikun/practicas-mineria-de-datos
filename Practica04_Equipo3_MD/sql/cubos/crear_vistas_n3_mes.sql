-- Práctica 04, Equipo 3. Generado por scripts/lattice.py --vistas: no editar a mano.
-- Registra cada cubo como VISTA en el esquema olap. Ninguna es tabla.

SET client_encoding = 'UTF8';

\set ON_ERROR_STOP on

BEGIN;

CREATE OR REPLACE VIEW olap.cubo_0d_total AS
SELECT count(*) AS casos,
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
FROM olap.v_hechos;

COMMENT ON VIEW olap.cubo_0d_total IS 'Práctica 4: cubo lógico de nivel 0 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_1d_tipo_paciente AS
SELECT tipo_paciente_desc,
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
GROUP BY tipo_paciente_desc;

COMMENT ON VIEW olap.cubo_1d_tipo_paciente IS 'Práctica 4: cubo lógico de nivel 1 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_1d_municipio AS
SELECT nombre_entidad, nombre_municipio,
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
GROUP BY nombre_entidad, nombre_municipio;

COMMENT ON VIEW olap.cubo_1d_municipio IS 'Práctica 4: cubo lógico de nivel 1 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_1d_mes AS
SELECT anio_mes,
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
GROUP BY anio_mes;

COMMENT ON VIEW olap.cubo_1d_mes IS 'Práctica 4: cubo lógico de nivel 1 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_2d_tipo_paciente_municipio AS
SELECT tipo_paciente_desc, nombre_entidad, nombre_municipio,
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
GROUP BY tipo_paciente_desc, nombre_entidad, nombre_municipio;

COMMENT ON VIEW olap.cubo_2d_tipo_paciente_municipio IS 'Práctica 4: cubo lógico de nivel 2 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_2d_tipo_paciente_mes AS
SELECT tipo_paciente_desc, anio_mes,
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
GROUP BY tipo_paciente_desc, anio_mes;

COMMENT ON VIEW olap.cubo_2d_tipo_paciente_mes IS 'Práctica 4: cubo lógico de nivel 2 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_2d_municipio_mes AS
SELECT nombre_entidad, nombre_municipio, anio_mes,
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
GROUP BY nombre_entidad, nombre_municipio, anio_mes;

COMMENT ON VIEW olap.cubo_2d_municipio_mes IS 'Práctica 4: cubo lógico de nivel 2 generado por scripts/lattice.py. Vista, no tabla.';

CREATE OR REPLACE VIEW olap.cubo_3d_tipo_paciente_municipio_mes AS
SELECT tipo_paciente_desc, nombre_entidad, nombre_municipio, anio_mes,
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
GROUP BY tipo_paciente_desc, nombre_entidad, nombre_municipio, anio_mes;

COMMENT ON VIEW olap.cubo_3d_tipo_paciente_municipio_mes IS 'Práctica 4: cubo lógico de nivel 3 generado por scripts/lattice.py. Vista, no tabla.';

COMMIT;
