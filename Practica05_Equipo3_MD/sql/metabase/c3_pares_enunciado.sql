-- Práctica 05, Equipo 3. Paso 7: pares de variables que pide el enunciado (C3).
--
-- Es una pregunta SQL del dashboard «P5 ML COVID» (scripts/metabase_dashboard.py). Las {{...}}
-- son variables de texto que Metabase reemplaza por el valor del filtro del dashboard. Lo que va
-- entre [[...]] solo se agrega si el filtro tiene un valor. Por eso este archivo no se corre en psql
-- tal cual.
--
-- Lee ml.resultados_correlacion (correlaciones.py), solo los pares marcados con par_enunciado, con
-- Pearson, Spearman y la magnitud que les asignó correlaciones.py, en la población elegida.
WITH etiqueta(variable, nombre, orden) AS (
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
SELECT ex.nombre || ' y ' || ey.nombre AS "Par",
       round(max(c.coeficiente) FILTER (WHERE c.metodo = 'pearson')::numeric, 3) AS "Pearson",
       round(max(c.coeficiente) FILTER (WHERE c.metodo = 'spearman')::numeric, 3) AS "Spearman",
       max(c.magnitud) FILTER (WHERE c.metodo = 'pearson') AS "Magnitud (Pearson)"
FROM ml.resultados_correlacion c
JOIN etiqueta ex ON ex.variable = c.var_x
JOIN etiqueta ey ON ey.variable = c.var_y
WHERE c.par_enunciado AND c.poblacion = {{poblacion}}
GROUP BY ex.nombre, ey.nombre, ex.orden, ey.orden
ORDER BY ex.orden, ey.orden
