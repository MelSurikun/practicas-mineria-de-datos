-- Práctica 05, Equipo 3. Paso 7: matriz de correlación de Pearson (C2).
--
-- Es una pregunta SQL del dashboard «P5 ML COVID» (scripts/metabase_dashboard.py). Las {{...}}
-- son variables de texto que Metabase reemplaza por el valor del filtro del dashboard. Lo que va
-- entre [[...]] solo se agrega si el filtro tiene un valor. Por eso este archivo no se corre en psql
-- tal cual.
--
-- Las 18 variables de correlaciones.py en renglones y columnas, para la población elegida. La tabla
-- guarda cada par una sola vez (var_x, var_y), así que se agrega el par al revés y la diagonal. Las
-- columnas llevan el número del renglón (1 es Edad, 18 es Defunción) para que las 18 quepan a lo ancho.
WITH pares AS (
    SELECT var_x AS var, var_y AS otra, coeficiente AS r FROM ml.resultados_correlacion
    WHERE metodo = 'pearson' AND poblacion = {{poblacion}}
    UNION ALL
    SELECT var_y, var_x, coeficiente FROM ml.resultados_correlacion
    WHERE metodo = 'pearson' AND poblacion = {{poblacion}}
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
), p AS (
    SELECT var, otra, round(r::numeric, 2) AS r FROM pares
    UNION ALL
    SELECT variable, variable, 1.00 FROM etiqueta
)
SELECT (e.orden + 1) || '. ' || e.nombre AS "Variable",
       max(CASE WHEN p.otra = 'edad_anios' THEN p.r END) AS "1",
       max(CASE WHEN p.otra = 'hombre' THEN p.r END) AS "2",
       max(CASE WHEN p.otra = 'diabetes' THEN p.r END) AS "3",
       max(CASE WHEN p.otra = 'epoc' THEN p.r END) AS "4",
       max(CASE WHEN p.otra = 'asma' THEN p.r END) AS "5",
       max(CASE WHEN p.otra = 'inmusupr' THEN p.r END) AS "6",
       max(CASE WHEN p.otra = 'hipertension' THEN p.r END) AS "7",
       max(CASE WHEN p.otra = 'otra_com' THEN p.r END) AS "8",
       max(CASE WHEN p.otra = 'cardiovascular' THEN p.r END) AS "9",
       max(CASE WHEN p.otra = 'obesidad' THEN p.r END) AS "10",
       max(CASE WHEN p.otra = 'renal_cronica' THEN p.r END) AS "11",
       max(CASE WHEN p.otra = 'tabaquismo' THEN p.r END) AS "12",
       max(CASE WHEN p.otra = 'num_comorbilidades' THEN p.r END) AS "13",
       max(CASE WHEN p.otra = 'neumonia' THEN p.r END) AS "14",
       max(CASE WHEN p.otra = 'hospitalizado' THEN p.r END) AS "15",
       max(CASE WHEN p.otra = 'uci' THEN p.r END) AS "16",
       max(CASE WHEN p.otra = 'intubado' THEN p.r END) AS "17",
       max(CASE WHEN p.otra = 'defuncion' THEN p.r END) AS "18"
FROM p
JOIN etiqueta e ON e.variable = p.var
GROUP BY e.nombre, e.orden
ORDER BY e.orden
