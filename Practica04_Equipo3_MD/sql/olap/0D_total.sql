-- Práctica 04, Equipo 3 (Persona 2). Pasos 5 y 6: exploración OLAP del cubo de nivel 0.
--
-- El cubo 0D es la cima de la lattice: ninguna dimensión, todos los casos en una sola fila.
-- Operación OLAP: agregación total. Sirve de referencia para leer los demás cubos: cualquier
-- cubo de nivel 1, 2 o 3 debe sumar los mismos casos, confirmados y defunciones.
--
-- Solo lectura. Cada bloque se exporta a evidencias/olap/<nombre>.csv con
--   python scripts/exportar_consultas.py sql/olap olap
--
-- Convenciones (las mismas de la P3 y de olap.v_hechos):
--   * Tiempo: fecha de inicio de síntomas.
--   * Letalidad entre confirmados = sum(defunciones_confirmados) / sum(confirmados).
--   * Positividad = confirmados / (confirmados + negativos). Sospechosos y no concluyentes
--     no tienen resultado y quedan fuera.
--   * Hospitalización = hospitalizados / casos.
--   * Las medidas no aditivas (promedios, desviación, letalidad) se calculan desde los hechos.
--   * Son conteos de una muestra sin población de referencia: no son tasas de incidencia.

SET client_encoding = 'UTF8';

-- @consulta o01_total
-- El cubo 0D tal como lo genera lattice.py (vista olap.cubo_0d_total): las medidas de la
-- lattice sobre los 2,099,997 casos.
SELECT *
FROM olap.cubo_0d_total;

-- @consulta o02_total_indicadores
-- Agregación total con los indicadores derivados que se usan en el resto de la exploración.
-- También deja a la vista por qué la letalidad se calcula con defunciones_confirmados:
-- sum(defunciones) / sum(confirmados) cuenta muertes de casos que no se confirmaron.
SELECT count(*) AS casos,
       sum(confirmados) AS confirmados,
       sum(negativos) AS negativos,
       count(*) - sum(confirmados) - sum(negativos) AS sin_resultado,
       sum(hospitalizados) AS hospitalizados,
       sum(ingresos_uci) AS ingresos_uci,
       sum(intubados) AS intubados,
       sum(defunciones) AS defunciones,
       sum(defunciones_confirmados) AS defunciones_confirmados,
       round(100.0 * sum(confirmados) / nullif(sum(confirmados) + sum(negativos), 0), 2) AS positividad_pct,
       round(100.0 * sum(hospitalizados) / count(*), 2) AS hospitalizacion_pct,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(100.0 * sum(defunciones) / nullif(sum(confirmados), 0), 3) AS letalidad_mal_calculada_pct,
       round(avg(edad_anios), 2) AS edad_prom,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY edad_anios) AS edad_mediana,
       round(stddev_samp(edad_anios), 2) AS edad_desv,
       count(*) - count(edad_anios) AS edades_no_validas
FROM olap.v_hechos;

-- @consulta o03_total_por_periodo
-- El mismo total partido en lo que cubren los extractos y lo que queda fuera de ellos. Los
-- 255 casos con síntomas fuera de enero a junio de 2022 y de enero de 2023 no cambian ningún
-- total, pero explican los meses casi vacíos del cubo de tiempo.
SELECT CASE WHEN fuera_de_periodo THEN 'Fuera de los extractos' ELSE 'Dentro de los extractos' END AS periodo,
       count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (), 3) AS pct_casos,
       sum(confirmados) AS confirmados,
       sum(hospitalizados) AS hospitalizados,
       sum(defunciones_confirmados) AS defunciones_confirmados
FROM olap.v_hechos
GROUP BY 1
ORDER BY 1;

-- @consulta o04_total_por_calidad
-- Agregación total separada por el nivel de calidad de la P2 (dim_calidad). Indica cuánto
-- cambiaría el total si se excluyeran los registros marcados como ERROR.
SELECT nivel_calidad,
       count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (), 3) AS pct_casos,
       sum(confirmados) AS confirmados,
       sum(hospitalizados) AS hospitalizados,
       sum(defunciones_confirmados) AS defunciones_confirmados
FROM olap.v_hechos
GROUP BY 1
ORDER BY casos DESC;
