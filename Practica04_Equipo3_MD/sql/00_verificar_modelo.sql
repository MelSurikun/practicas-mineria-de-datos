-- Práctica 04, Equipo 3 (Persona 1). Paso 1: verificar que el modelo de la P3 está cargado.
--
-- No cambia nada en la base. Revisa que el esquema dw tenga la tabla de hechos completa, las
-- dimensiones que usa la lattice, las llaves foráneas y cero llaves huérfanas. Los valores
-- esperados son los de la P3 (correr_etl.sql y evidencias/validacion/).
--
-- Deja la variable :modelo_ok para que correr_p4.sql decida si sigue.
-- Se puede correr solo:
--   psql -h localhost -U postgres -d covid20a23sedi -f sql/00_verificar_modelo.sql
--
-- Los \echo van sin acentos a propósito: la consola de Windows los muestra mal.

SET client_encoding = 'UTF8';
\set ON_ERROR_STOP on
\pset pager off

-- Antes de consultar nada: versión de PostgreSQL y tabla de hechos.
SELECT current_setting('server_version_num')::int >= 150000 AS version_ok,
       to_regclass('dw.fact_casos_covid') IS NOT NULL AS hay_hechos \gset
\if :version_ok
\else
    \echo 'Hace falta PostgreSQL 15 o posterior. No se cambio nada.'
    \set modelo_ok false
    \quit
\endif
\if :hay_hechos
\else
    \echo 'Esta base no tiene dw.fact_casos_covid: carguen el modelo con cargar_modelo.sql de la P3.'
    \set modelo_ok false
    \quit
\endif

CREATE TEMP VIEW verif_modelo AS
SELECT n AS "#", comprobacion, esperado, obtenido,
       CASE WHEN obtenido = esperado THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM (VALUES
    ( 1, 'Casos en dw.fact_casos_covid',              2099997::bigint, (SELECT count(*) FROM dw.fact_casos_covid)),
    ( 2, 'ID_REGISTRO distintos en los hechos',       2099997, (SELECT count(DISTINCT id_registro) FROM dw.fact_casos_covid)),
    ( 3, 'Llaves FK declaradas y validadas',               16, (SELECT count(*) FROM pg_constraint
                                                                WHERE conrelid = 'dw.fact_casos_covid'::regclass
                                                                  AND contype = 'f' AND convalidated)),
    ( 4, 'Filas en dim_tiempo',                           732, (SELECT count(*) FROM dw.dim_tiempo)),
    ( 5, 'Filas en dim_ubicacion',                       2502, (SELECT count(*) FROM dw.dim_ubicacion)),
    ( 6, 'Filas en dim_atencion',                          25, (SELECT count(*) FROM dw.dim_atencion)),
    ( 7, 'Filas en dim_edad',                             123, (SELECT count(*) FROM dw.dim_edad)),
    ( 8, 'Filas en dim_diagnostico',                       66, (SELECT count(*) FROM dw.dim_diagnostico)),
    ( 9, 'Filas en dim_calidad',                           23, (SELECT count(*) FROM dw.dim_calidad)),
    (10, 'Hechos sin su fecha de sintomas',                 0, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                LEFT JOIN dw.dim_tiempo t ON t.id_tiempo = f.id_fecha_sintomas
                                                                WHERE t.id_tiempo IS NULL)),
    (11, 'Hechos sin su municipio de residencia',           0, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                LEFT JOIN dw.dim_ubicacion u ON u.id_ubicacion = f.id_ubicacion_residencia
                                                                WHERE u.id_ubicacion IS NULL)),
    (12, 'Hechos sin su atencion',                          0, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                LEFT JOIN dw.dim_atencion a ON a.id_atencion = f.id_atencion
                                                                WHERE a.id_atencion IS NULL)),
    (13, 'Hechos sin su edad',                              0, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                LEFT JOIN dw.dim_edad e ON e.id_edad = f.id_edad
                                                                WHERE e.id_edad IS NULL)),
    (14, 'Hechos sin su diagnostico',                       0, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                LEFT JOIN dw.dim_diagnostico d ON d.id_diagnostico = f.id_diagnostico
                                                                WHERE d.id_diagnostico IS NULL)),
    (15, 'Hechos sin su registro de calidad',               0, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                LEFT JOIN dw.dim_calidad q ON q.id_calidad = f.id_calidad
                                                                WHERE q.id_calidad IS NULL)),
    (16, 'Fechas de sintomas en miembro especial (-1, -2)', 0, (SELECT count(*) FROM dw.fact_casos_covid
                                                                WHERE id_fecha_sintomas < 0)),
    (17, 'Hospitalizados = tipo de paciente 2',        101630, (SELECT sum(f.hospitalizados) FROM dw.fact_casos_covid f
                                                                JOIN dw.dim_atencion a ON a.id_atencion = f.id_atencion
                                                                WHERE a.tipo_paciente = 2)),
    (18, 'Casos con tipo de paciente 2',               101630, (SELECT count(*) FROM dw.fact_casos_covid f
                                                                JOIN dw.dim_atencion a ON a.id_atencion = f.id_atencion
                                                                WHERE a.tipo_paciente = 2))
) AS c(n, comprobacion, esperado, obtenido);

\echo ''
\echo 'Verificacion del modelo de la P3 (todas deben decir OK):'
SELECT * FROM verif_modelo ORDER BY 1;

SELECT count(*) FILTER (WHERE resultado <> 'OK') = 0 AS modelo_ok FROM verif_modelo \gset
\if :modelo_ok
    \echo 'El modelo de la P3 esta completo.'
\else
    \echo 'Hay comprobaciones en REVISAR: el modelo no es igual al de la P3. Revisar antes de seguir.'
\endif
