-- Práctica 04, Equipo 3 (Persona 2). Pasos 5 y 6: cubo de nivel 2 municipio x tipo de paciente
-- (tema x espacio, olap.cubo_2d_tipo_paciente_municipio).
--
--   Vista del cubo       los municipios con más casos, con su mezcla de ambulatorios y hospitalizados
--   Dice                 HOSPITALIZADO en Iztapalapa y Gustavo A. Madero
--   Roll-up              municipio -> entidad -> país
--   Drill-down           de la entidad con más casos a sus municipios
--
-- Solo lectura. Exportar con: python scripts/exportar_consultas.py sql/olap olap
-- Convenciones en sql/olap/0D_total.sql.

SET client_encoding = 'UTF8';

-- @consulta o11_2d_municipios_por_tipo
-- Los 20 municipios con más casos. Pivot del cubo: una columna por tipo de paciente.
-- La hospitalización es un cociente de dos sumas, así que sí se puede calcular desde el cubo.
SELECT nombre_entidad,
       nombre_municipio,
       sum(casos) AS casos,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / sum(casos), 2) AS hospitalizacion_pct,
       round(100.0 * sum(casos) / (SELECT casos FROM olap.cubo_0d_total), 2) AS pct_casos_nacional
FROM olap.cubo_2d_tipo_paciente_municipio
GROUP BY 1, 2
ORDER BY casos DESC
LIMIT 20;

-- @consulta o12_2d_dice_hospitalizados_iztapalapa_gam
-- DICE: tipo de paciente = HOSPITALIZADO y municipio en {Iztapalapa, Gustavo A. Madero}
-- (las dos alcaldías del ejemplo del enunciado). Se agregan, como contexto, los mismos
-- indicadores de los hospitalizados de toda la Ciudad de México y de todo el país.
WITH dice AS (
    SELECT nombre_municipio AS ambito,
           count(*) AS hospitalizados,
           sum(confirmados) AS confirmados,
           sum(defunciones_confirmados) AS defunciones_confirmados,
           round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 2) AS letalidad_pct,
           round(100.0 * sum(ingresos_uci) / count(*), 2) AS uci_pct,
           round(avg(edad_anios), 2) AS edad_prom,
           round(avg(dias_sintomas_a_ingreso), 2) AS dias_ingreso_prom,
           1 AS orden
    FROM olap.v_hechos
    WHERE tipo_paciente_desc = 'HOSPITALIZADO'
      AND nombre_entidad = 'CIUDAD DE MÉXICO'
      AND nombre_municipio IN ('IZTAPALAPA', 'GUSTAVO A. MADERO')
    GROUP BY 1
), contexto AS (
    SELECT CASE WHEN GROUPING(nombre_entidad) = 1 THEN 'NACIONAL' ELSE 'CIUDAD DE MÉXICO' END,
           count(*), sum(confirmados), sum(defunciones_confirmados),
           round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 2),
           round(100.0 * sum(ingresos_uci) / count(*), 2),
           round(avg(edad_anios), 2),
           round(avg(dias_sintomas_a_ingreso), 2),
           2 + GROUPING(nombre_entidad)
    FROM olap.v_hechos
    WHERE tipo_paciente_desc = 'HOSPITALIZADO'
    GROUP BY ROLLUP (nombre_entidad)
    HAVING GROUPING(nombre_entidad) = 1 OR nombre_entidad = 'CIUDAD DE MÉXICO'
)
SELECT ambito, hospitalizados, confirmados, defunciones_confirmados, letalidad_pct, uci_pct,
       edad_prom, dias_ingreso_prom
FROM (SELECT * FROM dice UNION ALL SELECT * FROM contexto) t
ORDER BY orden, hospitalizados DESC;

-- @consulta o13_2d_rollup_municipio_entidad
-- ROLL-UP municipio -> entidad -> país, con el tipo de paciente en columnas. Se calcula
-- sumando las filas del cubo 2D: las medidas aditivas suben sin volver a leer los hechos.
-- nivel = entidad o país (el nivel municipio es o11).
SELECT CASE WHEN GROUPING(nombre_entidad) = 1 THEN 'país' ELSE 'entidad' END AS nivel,
       coalesce(nombre_entidad, 'TOTAL NACIONAL') AS ambito,
       count(DISTINCT nombre_municipio) AS municipios_con_casos,
       sum(casos) AS casos,
       round(100.0 * sum(casos) / (SELECT casos FROM olap.cubo_0d_total), 2) AS pct_casos_nacional,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO') AS ambulatorios,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / sum(casos), 2) AS hospitalizacion_pct
FROM olap.cubo_2d_tipo_paciente_municipio
GROUP BY ROLLUP (nombre_entidad)
ORDER BY GROUPING(nombre_entidad), casos DESC;

-- @consulta o14_2d_rollup_positividad_entidad
-- Al subir a entidad se puede agregar una medida que el cubo no trae: la positividad
-- (confirmados entre confirmados y negativos). Sirve para revisar la hipótesis de que la
-- hospitalización baja donde se hicieron más pruebas a casos leves. Se recalcula desde los hechos.
SELECT nombre_entidad,
       count(*) AS casos,
       round(100.0 * sum(hospitalizados) / count(*), 2) AS hospitalizacion_pct,
       round(100.0 * sum(confirmados) / nullif(sum(confirmados) + sum(negativos), 0), 2) AS positividad_pct,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct,
       round(avg(edad_anios), 2) AS edad_prom
FROM olap.v_hechos
GROUP BY 1
ORDER BY casos DESC;

-- @consulta o15_2d_drilldown_cdmx
-- DRILL-DOWN entidad -> municipio en la entidad con más casos (Ciudad de México): sus 16
-- alcaldías. Lo que en el roll-up era una sola fila se abre en sus partes.
SELECT nombre_municipio,
       sum(casos) AS casos,
       round(100.0 * sum(casos) / sum(sum(casos)) OVER (), 2) AS pct_de_la_entidad,
       sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados,
       round(100.0 * sum(casos) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') / sum(casos), 2) AS hospitalizacion_pct
FROM olap.cubo_2d_tipo_paciente_municipio
WHERE nombre_entidad = 'CIUDAD DE MÉXICO'
GROUP BY 1
ORDER BY casos DESC;

-- @consulta o16_2d_concentracion_por_tipo
-- Pareto por tipo de paciente: cuántos municipios concentran el 50 %, el 80 % y el 95 % de
-- los casos de cada tipo. Mide si los hospitalizados están más repartidos que los ambulatorios.
WITH acumulado AS (
    SELECT tipo_paciente_desc,
           row_number() OVER (PARTITION BY tipo_paciente_desc ORDER BY casos DESC) AS rango,
           count(*) OVER (PARTITION BY tipo_paciente_desc) AS municipios_con_casos,
           sum(casos) OVER (PARTITION BY tipo_paciente_desc ORDER BY casos DESC ROWS UNBOUNDED PRECEDING)::numeric
               / sum(casos) OVER (PARTITION BY tipo_paciente_desc) AS pct_acumulado
    FROM olap.cubo_2d_tipo_paciente_municipio
)
SELECT a.tipo_paciente_desc,
       m.meta AS pct_de_casos,
       min(a.rango) AS municipios_necesarios,
       max(a.municipios_con_casos) AS municipios_con_casos,
       round(100.0 * min(a.rango) / max(a.municipios_con_casos), 2) AS pct_de_municipios
FROM (VALUES (0.50), (0.80), (0.95)) AS m (meta)
JOIN acumulado a ON a.pct_acumulado >= m.meta
GROUP BY 1, 2
ORDER BY 1, 2;
