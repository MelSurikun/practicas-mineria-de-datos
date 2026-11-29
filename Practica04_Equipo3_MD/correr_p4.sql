-- Práctica 04, Equipo 3 (Persona 1). Prepara la base para la lattice en un paso.
--   1. sql/00_verificar_modelo.sql   revisa que el modelo de la P3 esté completo (no cambia nada)
--   2. sql/01_vista_olap.sql         crea el esquema olap y la vista olap.v_hechos
-- Al final comprueba que la vista dé lo mismo que la tabla de hechos.
--
-- Se corre con psql en covid20a23sedi, parado en esta carpeta:
--   psql -h localhost -U postgres -d covid20a23sedi -f correr_p4.sql
-- Se puede volver a correr sin duplicar nada.
--
-- Los \echo van sin acentos a propósito: la consola de Windows los muestra mal.

SET client_encoding = 'UTF8';
\set ON_ERROR_STOP on
\pset pager off

\echo 'Paso 1 de 2: verificar el modelo de la P3 en la base' :DBNAME
\ir sql/00_verificar_modelo.sql
\if :modelo_ok
\else
    \echo 'No se creo el esquema olap porque el modelo no paso la verificacion.'
    \quit
\endif

\echo ''
\echo 'Paso 2 de 2: esquema olap y vista olap.v_hechos'
\ir sql/01_vista_olap.sql

CREATE TEMP VIEW verif_vista AS
WITH v AS (
    SELECT count(*) AS casos, sum(confirmados) AS confirmados, sum(defunciones) AS defunciones,
           sum(hospitalizados) AS hospitalizados, sum(defunciones_confirmados) AS def_conf
    FROM olap.v_hechos
), h AS (
    SELECT count(*) AS casos, sum(confirmados) AS confirmados, sum(defunciones) AS defunciones,
           sum(hospitalizados) AS hospitalizados, sum(defunciones * confirmados) AS def_conf
    FROM dw.fact_casos_covid
)
SELECT n AS "#", comprobacion, esperado, obtenido,
       CASE WHEN obtenido = esperado THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM (
    SELECT 1, 'Filas en olap.v_hechos', 2099997::numeric, (SELECT casos FROM v)::numeric
    UNION ALL SELECT 2, 'Confirmados: vista = hechos', (SELECT confirmados FROM h), (SELECT confirmados FROM v)
    UNION ALL SELECT 3, 'Defunciones: vista = hechos', (SELECT defunciones FROM h), (SELECT defunciones FROM v)
    UNION ALL SELECT 4, 'Hospitalizados: vista = hechos', (SELECT hospitalizados FROM h), (SELECT hospitalizados FROM v)
    UNION ALL SELECT 5, 'Defunciones de confirmados: vista = hechos', (SELECT def_conf FROM h), (SELECT def_conf FROM v)
    UNION ALL SELECT 6, 'Letalidad nacional entre confirmados (%)', 1.126,
                     (SELECT round(100.0 * def_conf / confirmados, 3) FROM v)
    UNION ALL SELECT 7, 'Tablas fisicas en el esquema olap', 0,
                     (SELECT count(*) FROM pg_tables WHERE schemaname = 'olap')
) AS c(n, comprobacion, esperado, obtenido);

\echo ''
\echo 'Comprobaciones de la vista (todas deben decir OK):'
SELECT * FROM verif_vista ORDER BY 1;

SELECT count(*) FILTER (WHERE resultado <> 'OK') = 0 AS todo_ok FROM verif_vista \gset
\if :todo_ok
    \echo 'Listo: olap.v_hechos existe y coincide con la tabla de hechos. Siguiente paso: python scripts/lattice.py'
\else
    \echo 'Hay comprobaciones en REVISAR. Anotar en evidencias/bitacora_errores_p4.md antes de seguir.'
\endif
