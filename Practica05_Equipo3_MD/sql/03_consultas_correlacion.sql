-- Práctica 05, Equipo 3. Paso 2: comprobación de las correlaciones de Spark con PostgreSQL.
--
-- No cambia nada. Calcula con corr() de PostgreSQL tres coeficientes de Pearson de la población
-- nacional y los pone junto a los que guardó Spark en ml.resultados_correlacion. Deben coincidir.
--   python scripts/exportar_consultas.py sql/03_consultas_correlacion.sql correlaciones
-- Requiere haber corrido scripts/correlaciones.py.

-- @consulta validacion_sql
WITH sql AS (
    SELECT 'edad_anios' AS var_x, 'defuncion' AS var_y, corr(edad_anios, defuncion) AS r FROM ml.v_casos WHERE completo
    UNION ALL
    SELECT 'diabetes', 'defuncion', corr(diabetes, defuncion) FROM ml.v_casos WHERE completo
    UNION ALL
    SELECT 'edad_anios', 'hospitalizado', corr(edad_anios, hospitalizado) FROM ml.v_casos WHERE completo
)
SELECT s.var_x, s.var_y, round(s.r::numeric, 4) AS r_postgresql, c.coeficiente AS r_spark,
       CASE WHEN abs(round(s.r::numeric, 4) - c.coeficiente::numeric) < 0.0001 THEN 'OK' ELSE 'REVISAR' END AS resultado
FROM sql s
JOIN ml.resultados_correlacion c
  ON c.poblacion = 'nacional' AND c.metodo = 'pearson' AND c.var_x = s.var_x AND c.var_y = s.var_y
ORDER BY 1, 2;
