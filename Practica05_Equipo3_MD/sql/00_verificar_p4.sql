-- Práctica 05, Equipo 3. Paso 1: verificar que el modelo de la P3 y la vista de la P4 están cargados.
--
-- No cambia nada en la base. Primero corre la verificación de la P4 (18 comprobaciones del modelo
-- dw de la P3) y después revisa la vista olap.v_hechos con las cifras que reportó la P4.
--
-- Deja la variable :p4_ok para que correr_p5.sql decida si sigue.
-- Se puede correr solo, parados en Practica05_Equipo3_MD:
--   psql -h localhost -U postgres -d covid20a23sedi -f sql/00_verificar_p4.sql
--
-- Los \echo van sin acentos a propósito: la consola de Windows los muestra mal.

SET client_encoding = 'UTF8';
\set ON_ERROR_STOP on
\pset pager off

-- 1. El modelo de la P3 (mismo archivo que usa la P4, no una copia).
\ir ../../Practica04_Equipo3_MD/sql/00_verificar_modelo.sql
\if :modelo_ok
\else
    \set p4_ok false
    \quit
\endif

-- 2. La vista de la P4.
SELECT to_regclass('olap.v_hechos') IS NOT NULL AS hay_vista \gset
\if :hay_vista
\else
    \echo 'No existe olap.v_hechos: corran correr_p4.sql de la P4 antes que este.'
    \set p4_ok false
    \quit
\endif

CREATE TEMP VIEW verif_p4 AS
WITH v AS (
    SELECT count(*) AS casos, sum(confirmados) AS confirmados,
           sum(defunciones_confirmados) AS def_conf
    FROM olap.v_hechos
)
SELECT n AS "#", comprobacion, esperado, obtenido,
       CASE WHEN obtenido = esperado THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM (
    SELECT 1, 'Filas en olap.v_hechos', 2099997::numeric, (SELECT casos FROM v)::numeric
    UNION ALL SELECT 2, 'Confirmados en olap.v_hechos', 882022, (SELECT confirmados FROM v)
    UNION ALL SELECT 3, 'Letalidad nacional entre confirmados (%)', 1.126,
                     (SELECT round(100.0 * def_conf / confirmados, 3) FROM v)
    UNION ALL SELECT 4, 'Tablas fisicas en el esquema olap', 0,
                     (SELECT count(*) FROM pg_tables WHERE schemaname = 'olap')
) AS c(n, comprobacion, esperado, obtenido);

\echo ''
\echo 'Verificacion de la vista de la P4 (todas deben decir OK):'
SELECT * FROM verif_p4 ORDER BY 1;

SELECT count(*) FILTER (WHERE resultado <> 'OK') = 0 AS p4_ok FROM verif_p4 \gset
\if :p4_ok
    \echo 'La P3 y la P4 estan completas.'
\else
    \echo 'Hay comprobaciones en REVISAR: la vista no da lo mismo que en la P4. Revisar antes de seguir.'
\endif
