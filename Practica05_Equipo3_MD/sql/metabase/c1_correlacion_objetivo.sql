-- Práctica 05, Equipo 3. Paso 7: correlación de cada variable con el objetivo (C1).
--
-- Es una pregunta SQL del dashboard «P5 ML COVID» (scripts/metabase_dashboard.py). Las {{...}}
-- son variables de texto que Metabase reemplaza por el valor del filtro del dashboard. Lo que va
-- entre [[...]] solo se agrega si el filtro tiene un valor. Por eso este archivo no se corre en psql
-- tal cual.
--
-- Lee ml.resultados_correlacion (correlaciones.py): Pearson y Spearman de cada variable con la
-- defunción o con la hospitalización (tipo de paciente), en la población elegida.
WITH objetivo AS (
    SELECT CASE {{objetivo}} WHEN 'hospitalizacion' THEN 'hospitalizado' ELSE 'defuncion' END AS variable
), etiqueta(variable, nombre, orden) AS (
    VALUES
        ('edad_anios', 'Edad', 0),
        ('hombre', 'Hombre', 1),
        ('diabetes', 'Diabetes', 2),
        ('epoc', 'EPOC', 3),
        ('asma', 'Asma', 4),
        ('inmusupr', 'Inmunosupresión', 5),
        ('hipertension', 'Hipertensión', 6),
        ('otra_com', 'Otra comorbilidad', 7),
        ('cardiovascular', 'Cardiovascular', 8),
        ('obesidad', 'Obesidad', 9),
        ('renal_cronica', 'Renal crónica', 10),
        ('tabaquismo', 'Tabaquismo', 11),
        ('num_comorbilidades', 'N.º de comorbilidades', 12),
        ('neumonia', 'Neumonía (atención)', 13),
        ('hospitalizado', 'Hospitalizado (atención)', 14),
        ('uci', 'UCI (atención)', 15),
        ('intubado', 'Intubado (atención)', 16),
        ('defuncion', 'Defunción', 17)
)
-- Se redondea a los mismos 2 decimales que muestra la tarjeta. Redondear a 3 aquí y a 2 en Metabase
-- cambiaba algunos valores: 0.0445 quedaba en 0.045 y Metabase mostraba 0.05.
SELECT e.nombre AS "Variable",
       round(max(c.coeficiente) FILTER (WHERE c.metodo = 'pearson')::numeric, 2) AS "Pearson",
       round(max(c.coeficiente) FILTER (WHERE c.metodo = 'spearman')::numeric, 2) AS "Spearman"
FROM ml.resultados_correlacion c
CROSS JOIN objetivo o
JOIN etiqueta e ON e.variable = CASE WHEN c.var_x = o.variable THEN c.var_y ELSE c.var_x END
WHERE c.poblacion = {{poblacion}}
  AND o.variable IN (c.var_x, c.var_y)
GROUP BY e.nombre
ORDER BY 2 DESC
