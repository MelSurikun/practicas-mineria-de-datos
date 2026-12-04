-- Práctica 05, Equipo 3. Paso 1: esquema ml con los casos y los datasets para Machine Learning.
--
-- Todo son VISTAS. No se copia ningún dato y no se tocan los esquemas dw (P3) ni olap (P4).
-- Las únicas tablas de ml serán las de resultados que Spark escribe para Metabase
-- (resultados_correlacion, metricas_modelo y riesgo_por_celda). Este archivo no las crea.
--
--   ml.v_casos          un caso confirmado por fila, con las variables del modelo, la bandera
--                       `completo` y el conjunto (entrenamiento o prueba)
--   ml.v_entrenamiento  casos completos de entrenamiento (dataset D4, nivel caso)
--   ml.v_prueba         casos completos de prueba: el mismo conjunto para todos los modelos
--   ml.ds_d1_*          cubo grupo de edad × sexo, solo entrenamiento
--   ml.ds_d2_*          D1 × las 10 comorbilidades, solo entrenamiento
--   ml.ds_d3_*          D2 × entidad × mes, solo entrenamiento
--
-- Decisiones (README, sección 5, y reparticion.md, sección 2):
--   * Población: casos confirmados (882,022).
--   * Casos incompletos: alguna comorbilidad en 97/98/99, edad no válida o mes de síntomas fuera
--     de los periodos del extracto. Son 5,645 (0.64 %). Se marcan con completo = false y no entran
--     ni a los datasets ni a las correlaciones. Siguen en ml.v_casos para poder contarlos.
--   * Partición: 80 % entrenamiento y 20 % prueba, a nivel caso, con un hash de id_registro y
--     semilla 42. Es determinista: da lo mismo en cada corrida y en cada equipo, y se decide
--     antes de agregar cualquier cubo.
--
-- Se puede volver a correr sin duplicar nada.

SET client_encoding = 'UTF8';
\set ON_ERROR_STOP on

CREATE SCHEMA IF NOT EXISTS ml;
COMMENT ON SCHEMA ml IS
    'Práctica 5: vistas para Machine Learning sobre los cubos de la P4 y tablas de resultados de Spark para Metabase.';

-- Se borran en orden inverso de dependencia. Sin CASCADE, para no borrar por accidente una vista
-- que alguien haya creado encima de estas.
DROP VIEW IF EXISTS ml.ds_d3_edad_sexo_comorb_entidad_mes;
DROP VIEW IF EXISTS ml.ds_d2_edad_sexo_comorb;
DROP VIEW IF EXISTS ml.ds_d1_edad_sexo;
DROP VIEW IF EXISTS ml.v_entrenamiento;
DROP VIEW IF EXISTS ml.v_prueba;
DROP VIEW IF EXISTS ml.v_casos;

-- ---------------------------------------------------------------- casos

CREATE VIEW ml.v_casos AS
WITH base AS (
    SELECT
        f.id_fact_covid AS id_caso,
        h.id_registro,
        -- Edad
        h.edad_anios,
        h.grupo_decenal,
        h.grupo_etario,
        h.orden_grupo_etario,
        -- Sexo (99 no especificado queda en nulo; en los confirmados no hay ninguno)
        p.sexo_desc,
        CASE p.sexo WHEN 2 THEN 1 WHEN 1 THEN 0 END::smallint AS hombre,
        -- Comorbilidades: 1 SÍ, 2 NO; 97, 98 y 99 quedan en nulo
        CASE c.diabetes       WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS diabetes,
        CASE c.epoc           WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS epoc,
        CASE c.asma           WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS asma,
        CASE c.inmusupr       WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS inmusupr,
        CASE c.hipertension   WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS hipertension,
        CASE c.otra_com       WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS otra_com,
        CASE c.cardiovascular WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS cardiovascular,
        CASE c.obesidad       WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS obesidad,
        CASE c.renal_cronica  WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS renal_cronica,
        CASE c.tabaquismo     WHEN 1 THEN 1 WHEN 2 THEN 0 END::smallint AS tabaquismo,
        c.num_comorbilidades,
        c.num_sin_dato,
        -- Espacio y tiempo
        h.cve_entidad,
        h.nombre_entidad,
        h.abrev_entidad,
        h.anio_mes,
        h.fuera_de_periodo,
        -- Atención (solo para correlaciones; ver el comentario de cada columna)
        h.con_neumonia AS neumonia,
        h.hospitalizados AS hospitalizado,
        h.ingresos_uci AS uci,
        h.intubados AS intubado,
        -- Objetivo principal. En confirmados, defunciones_confirmados = defunciones.
        h.defunciones_confirmados AS defuncion
    FROM olap.v_hechos h
    JOIN dw.fact_casos_covid f  ON f.id_registro     = h.id_registro
    JOIN dw.dim_comorbilidad c  ON c.id_comorbilidad = f.id_comorbilidad
    JOIN dw.dim_paciente p      ON p.id_paciente     = f.id_paciente
    WHERE h.confirmados = 1
)
SELECT
    base.*,
    (num_sin_dato = 0 AND hombre IS NOT NULL AND edad_anios IS NOT NULL
        AND NOT fuera_de_periodo) AS completo,
    -- mod() de PostgreSQL conserva el signo, por eso se suma 100 antes del segundo mod().
    CASE WHEN mod(mod(hashtextextended(id_registro, 42), 100) + 100, 100) < 80
         THEN 'entrenamiento' ELSE 'prueba' END::varchar(13) AS conjunto
FROM base;

COMMENT ON VIEW ml.v_casos IS
    'Práctica 5: un caso confirmado por fila (882,022), con edad, sexo, comorbilidades, entidad, mes, atención y defunción. Vista sobre olap.v_hechos y dw; no guarda datos.';
COMMENT ON COLUMN ml.v_casos.id_caso IS
    'id_fact_covid de la P3. Es numérico y tiene índice, por eso Spark lo usa para repartir la lectura por rangos.';
COMMENT ON COLUMN ml.v_casos.hombre IS '1 hombre, 0 mujer, nulo si no se especificó.';
COMMENT ON COLUMN ml.v_casos.num_comorbilidades IS
    'Número de las 9 enfermedades de dim_comorbilidad con SÍ. No cuenta tabaquismo (definición de la P3).';
COMMENT ON COLUMN ml.v_casos.num_sin_dato IS 'Cuántas de las 10 banderas están en 97, 98 o 99.';
COMMENT ON COLUMN ml.v_casos.neumonia IS
    'Se diagnostica durante la atención. Entra a las correlaciones. En el modelo solo como variante declarada.';
COMMENT ON COLUMN ml.v_casos.hospitalizado IS
    'Objetivo secundario. Es consecuencia de la gravedad: no se usa como variable del modelo de defunción.';
COMMENT ON COLUMN ml.v_casos.uci IS 'Consecuencia del desenlace. Solo para correlaciones, nunca como variable de un modelo.';
COMMENT ON COLUMN ml.v_casos.intubado IS 'Consecuencia del desenlace. Solo para correlaciones, nunca como variable de un modelo.';
COMMENT ON COLUMN ml.v_casos.defuncion IS 'Objetivo principal: 1 si el caso confirmado falleció.';
COMMENT ON COLUMN ml.v_casos.completo IS
    'Falso si falta algún dato: comorbilidad en 97/98/99, sexo no especificado, edad no válida o mes fuera de periodo. Solo los completos entran a los datasets.';
COMMENT ON COLUMN ml.v_casos.conjunto IS
    'entrenamiento (80 %) o prueba (20 %), por hash de id_registro con semilla 42. Se decide a nivel caso, antes de agregar.';

-- ---------------------------------------------------------------- nivel caso (D4) y prueba

CREATE VIEW ml.v_entrenamiento AS
SELECT * FROM ml.v_casos WHERE completo AND conjunto = 'entrenamiento';
COMMENT ON VIEW ml.v_entrenamiento IS
    'Práctica 5: dataset D4. Casos completos de entrenamiento, sin agregar.';

CREATE VIEW ml.v_prueba AS
SELECT * FROM ml.v_casos WHERE completo AND conjunto = 'prueba';
COMMENT ON VIEW ml.v_prueba IS
    'Práctica 5: casos completos de prueba. Todos los modelos, de todos los datasets, se evalúan contra estos mismos casos.';

-- ---------------------------------------------------------------- datasets a partir de cubos
-- Una fila por celda del cubo. Las medidas son conteos, así que el modelo entrena con el conteo
-- de la celda como peso. Solo se usan casos de entrenamiento.

CREATE VIEW ml.ds_d1_edad_sexo AS
SELECT grupo_decenal, hombre,
       count(*)::int           AS n_casos,
       sum(defuncion)::int     AS n_defunciones,
       sum(hospitalizado)::int AS n_hospitalizados
FROM ml.v_entrenamiento
GROUP BY grupo_decenal, hombre;
COMMENT ON VIEW ml.ds_d1_edad_sexo IS
    'Práctica 5: dataset D1. Cubo grupo de edad decenal × sexo con casos de entrenamiento.';

CREATE VIEW ml.ds_d2_edad_sexo_comorb AS
SELECT grupo_decenal, hombre,
       diabetes, epoc, asma, inmusupr, hipertension, otra_com, cardiovascular, obesidad,
       renal_cronica, tabaquismo,
       count(*)::int           AS n_casos,
       sum(defuncion)::int     AS n_defunciones,
       sum(hospitalizado)::int AS n_hospitalizados
FROM ml.v_entrenamiento
GROUP BY grupo_decenal, hombre,
         diabetes, epoc, asma, inmusupr, hipertension, otra_com, cardiovascular, obesidad,
         renal_cronica, tabaquismo;
COMMENT ON VIEW ml.ds_d2_edad_sexo_comorb IS
    'Práctica 5: dataset D2. D1 × las 10 comorbilidades, con casos de entrenamiento.';

CREATE VIEW ml.ds_d3_edad_sexo_comorb_entidad_mes AS
SELECT grupo_decenal, hombre,
       diabetes, epoc, asma, inmusupr, hipertension, otra_com, cardiovascular, obesidad,
       renal_cronica, tabaquismo,
       cve_entidad, anio_mes,
       count(*)::int           AS n_casos,
       sum(defuncion)::int     AS n_defunciones,
       sum(hospitalizado)::int AS n_hospitalizados
FROM ml.v_entrenamiento
GROUP BY grupo_decenal, hombre,
         diabetes, epoc, asma, inmusupr, hipertension, otra_com, cardiovascular, obesidad,
         renal_cronica, tabaquismo,
         cve_entidad, anio_mes;
COMMENT ON VIEW ml.ds_d3_edad_sexo_comorb_entidad_mes IS
    'Práctica 5: dataset D3. D2 × entidad de residencia × mes de inicio de síntomas, con casos de entrenamiento.';

-- Si existe el usuario de solo lectura de Metabase (P4), puede leer el esquema ml.
SELECT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'metabase_lector') AS hay_lector \gset
\if :hay_lector
    GRANT USAGE ON SCHEMA ml TO metabase_lector;
    GRANT SELECT ON ALL TABLES IN SCHEMA ml TO metabase_lector;
    ALTER DEFAULT PRIVILEGES IN SCHEMA ml GRANT SELECT ON TABLES TO metabase_lector;
\endif
