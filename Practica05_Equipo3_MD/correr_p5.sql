-- Práctica 05, Equipo 3. Paso 1: prepara la base para Machine Learning en un paso.
--   1. sql/00_verificar_p4.sql   revisa el modelo de la P3 y la vista de la P4 (no cambia nada)
--   2. sql/01_vistas_ml.sql      crea el esquema ml con los casos, la partición y los datasets
-- Al final comprueba que las vistas de ml cuadren entre sí y con la P4.
--
-- Se corre con psql en covid20a23sedi, parado en Practica05_Equipo3_MD. En PowerShell, para guardar
-- los \echo y las tablas juntos y en UTF-8:
--   & $psql -q -h localhost -U postgres -d covid20a23sedi -f correr_p5.sql 2>&1 |
--       Out-File -Encoding utf8 evidencias/verificacion/correr_p5.txt
-- Se puede volver a correr sin duplicar nada. Tarda unos dos minutos.
--
-- Los \echo van sin acentos a propósito: la consola de Windows los muestra mal.

SET client_encoding = 'UTF8';
\set ON_ERROR_STOP on
\pset pager off

\echo 'Paso 1 de 2: verificar la P3 y la P4 en la base' :DBNAME
\ir sql/00_verificar_p4.sql
\if :p4_ok
\else
    \echo 'No se creo el esquema ml porque la P3 o la P4 no pasaron la verificacion.'
    \quit
\endif

\echo ''
\echo 'Paso 2 de 2: esquema ml, casos, particion y datasets'
\ir sql/01_vistas_ml.sql

-- Se materializa una sola vez en una tabla temporal para no recalcular la vista en cada comprobación.
CREATE TEMP TABLE resumen_casos AS
SELECT completo, conjunto, count(*) AS casos, sum(defuncion) AS defunciones,
       sum(hospitalizado) AS hospitalizados
FROM ml.v_casos
GROUP BY completo, conjunto;

CREATE TEMP TABLE resumen_ds AS
SELECT 'D1' AS ds, sum(n_casos) AS casos, sum(n_defunciones) AS def, sum(n_hospitalizados) AS hosp
FROM ml.ds_d1_edad_sexo
UNION ALL
SELECT 'D2', sum(n_casos), sum(n_defunciones), sum(n_hospitalizados) FROM ml.ds_d2_edad_sexo_comorb
UNION ALL
SELECT 'D3', sum(n_casos), sum(n_defunciones), sum(n_hospitalizados) FROM ml.ds_d3_edad_sexo_comorb_entidad_mes;

CREATE TEMP VIEW verif_ml AS
WITH t AS (
    SELECT sum(casos) AS casos, sum(defunciones) AS def,
           sum(casos) FILTER (WHERE completo) AS completos,
           sum(casos) FILTER (WHERE completo AND conjunto = 'entrenamiento') AS entr,
           sum(defunciones) FILTER (WHERE completo AND conjunto = 'entrenamiento') AS entr_def,
           sum(hospitalizados) FILTER (WHERE completo AND conjunto = 'entrenamiento') AS entr_hosp,
           sum(casos) FILTER (WHERE completo AND conjunto = 'prueba') AS prueba
    FROM resumen_casos
)
SELECT n AS "#", comprobacion, esperado, obtenido,
       CASE WHEN obtenido = esperado THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM (
    SELECT 1, 'Casos confirmados en ml.v_casos', 882022::numeric, (SELECT casos FROM t)
    UNION ALL SELECT 2, 'Letalidad de ml.v_casos (%)', 1.126,
                     (SELECT round(100.0 * def / casos, 3) FROM t)
    UNION ALL SELECT 3, 'Entrenamiento + prueba = completos', (SELECT completos FROM t),
                     (SELECT entr + prueba FROM t)
    UNION ALL SELECT 4, 'Entrenamiento entre 79 % y 81 % (1 = si)', 1,
                     (SELECT (100.0 * entr / completos BETWEEN 79 AND 81)::int FROM t)
    UNION ALL SELECT 5, 'Casos de ml.v_entrenamiento = entrenamiento', (SELECT entr FROM t),
                     (SELECT count(*) FROM ml.v_entrenamiento)
    UNION ALL SELECT 6, 'Casos de ml.v_prueba = prueba', (SELECT prueba FROM t),
                     (SELECT count(*) FROM ml.v_prueba)
    UNION ALL SELECT 7, 'D1: suma de n_casos = entrenamiento', (SELECT entr FROM t),
                     (SELECT casos FROM resumen_ds WHERE ds = 'D1')
    UNION ALL SELECT 8, 'D2: suma de n_casos = entrenamiento', (SELECT entr FROM t),
                     (SELECT casos FROM resumen_ds WHERE ds = 'D2')
    UNION ALL SELECT 9, 'D3: suma de n_casos = entrenamiento', (SELECT entr FROM t),
                     (SELECT casos FROM resumen_ds WHERE ds = 'D3')
    UNION ALL SELECT 10, 'D1 a D3: defunciones = entrenamiento (1 = si)', 1,
                     (SELECT (count(DISTINCT def) = 1 AND min(def) = (SELECT entr_def FROM t))::int FROM resumen_ds)
    UNION ALL SELECT 11, 'D1 a D3: hospitalizados = entrenamiento (1 = si)', 1,
                     (SELECT (count(DISTINCT hosp) = 1 AND min(hosp) = (SELECT entr_hosp FROM t))::int FROM resumen_ds)
    UNION ALL SELECT 12, 'Tablas en ml que no son de resultados', 0,
                     (SELECT count(*) FROM pg_tables WHERE schemaname = 'ml'
                        AND tablename NOT IN ('resultados_correlacion', 'metricas_modelo', 'riesgo_por_celda'))
) AS c(n, comprobacion, esperado, obtenido);

\echo ''
\echo 'Casos por conjunto (completo = f son los que no entran a los datasets):'
SELECT completo, conjunto, casos, defunciones, round(100.0 * defunciones / casos, 3) AS letalidad_pct,
       hospitalizados, round(100.0 * hospitalizados / casos, 3) AS hosp_pct
FROM resumen_casos ORDER BY completo DESC, conjunto;

\echo ''
\echo 'Celdas de cada dataset:'
SELECT 'D1 edad x sexo' AS dataset, count(*) AS celdas FROM ml.ds_d1_edad_sexo
UNION ALL SELECT 'D2 + comorbilidades', count(*) FROM ml.ds_d2_edad_sexo_comorb
UNION ALL SELECT 'D3 + entidad y mes', count(*) FROM ml.ds_d3_edad_sexo_comorb_entidad_mes;

\echo ''
\echo 'Comprobaciones del esquema ml (todas deben decir OK):'
SELECT * FROM verif_ml ORDER BY 1;

SELECT count(*) FILTER (WHERE resultado <> 'OK') = 0 AS todo_ok FROM verif_ml \gset
\if :todo_ok
    \echo 'Listo: el esquema ml cuadra. Siguiente paso: docker exec spark-master spark-submit /opt/p5/scripts/datasets.py'
\else
    \echo 'Hay comprobaciones en REVISAR. Anotar en evidencias/bitacora_errores_p5.md antes de seguir.'
\endif
