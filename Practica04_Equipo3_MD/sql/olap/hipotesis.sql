-- Práctica 04, Equipo 3 (Persona 2). Paso 10: contraste de hipótesis con los mismos datos.
--
-- Los cubos de la lattice muestran patrones (sql/olap/0D a 3D). Para cada patrón se propuso al
-- menos una hipótesis. Algunas se pueden revisar sin datos externos, con atributos del modelo
-- de la P3 que no están en la lattice (sector de la unidad, origen USMER, tipo de prueba, fecha
-- de ingreso). Estas consultas no prueban causas: solo dicen si los datos son compatibles con
-- la hipótesis o la contradicen. Lo que requiere datos externos se indica en cada bloque.
--
-- Solo lectura. Leen dw directamente porque usan atributos que olap.v_hechos no expone.
-- Exportar con: python scripts/exportar_consultas.py sql/olap olap

SET client_encoding = 'UTF8';

-- @consulta h01_mezcla_de_atencion_por_entidad
-- Hipótesis del cubo espacio (o13): la hospitalización es baja donde se hicieron más pruebas a
-- casos leves. Si fuera así, las entidades con hospitalización baja tendrían más casos
-- atendidos en unidades privadas (pruebas comerciales) o más pruebas de antígeno.
SELECT u.nombre_entidad,
       count(*) AS casos,
       round(100.0 * sum(f.hospitalizados) / count(*), 2) AS hospitalizacion_pct,
       round(100.0 * count(*) FILTER (WHERE um.nombre_sector = 'PRIVADA') / count(*), 2) AS sector_privado_pct,
       round(100.0 * count(*) FILTER (WHERE a.origen = 1) / count(*), 2) AS usmer_pct,
       round(100.0 * count(*) FILTER (WHERE d.toma_muestra_antigeno = 1) / count(*), 2) AS antigeno_pct
FROM dw.fact_casos_covid f
JOIN dw.dim_ubicacion u      ON u.id_ubicacion = f.id_ubicacion_residencia
JOIN dw.dim_unidad_medica um ON um.id_unidad_medica = f.id_unidad_medica
JOIN dw.dim_atencion a       ON a.id_atencion = f.id_atencion
JOIN dw.dim_diagnostico d    ON d.id_diagnostico = f.id_diagnostico
GROUP BY 1
ORDER BY casos DESC;

-- @consulta h02_correlacion_entre_entidades
-- La misma hipótesis resumida: correlación de Pearson entre las 32 entidades. Un valor cercano
-- a 0 indica que el factor no acompaña a la hospitalización. Con 32 puntos es una señal
-- descriptiva, no una prueba.
WITH e AS (
    SELECT u.nombre_entidad,
           100.0 * sum(f.hospitalizados) / count(*) AS hosp,
           100.0 * count(*) FILTER (WHERE um.nombre_sector = 'PRIVADA') / count(*) AS privado,
           100.0 * count(*) FILTER (WHERE a.origen = 1) / count(*) AS usmer,
           100.0 * count(*) FILTER (WHERE d.toma_muestra_antigeno = 1) / count(*) AS antigeno
    FROM dw.fact_casos_covid f
    JOIN dw.dim_ubicacion u      ON u.id_ubicacion = f.id_ubicacion_residencia
    JOIN dw.dim_unidad_medica um ON um.id_unidad_medica = f.id_unidad_medica
    JOIN dw.dim_atencion a       ON a.id_atencion = f.id_atencion
    JOIN dw.dim_diagnostico d    ON d.id_diagnostico = f.id_diagnostico
    GROUP BY 1
)
SELECT 'sector privado' AS factor, round(corr(privado, hosp)::numeric, 3) AS r_con_hospitalizacion, count(*) AS entidades FROM e
UNION ALL
SELECT 'origen USMER', round(corr(usmer, hosp)::numeric, 3), count(*) FROM e
UNION ALL
SELECT 'prueba de antígeno', round(corr(antigeno, hosp)::numeric, 3), count(*) FROM e;

-- @consulta h03_hospitalizacion_por_sector
-- Hospitalización por sector de la unidad que atendió el caso, a nivel nacional y en la Ciudad
-- de México (la entidad con más casos y menor hospitalización entre las grandes).
SELECT CASE WHEN GROUPING(u.nombre_entidad) = 1 THEN 'NACIONAL' ELSE u.nombre_entidad END AS ambito,
       um.nombre_sector,
       count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY GROUPING(u.nombre_entidad), u.nombre_entidad), 2) AS pct_del_ambito,
       round(100.0 * sum(f.hospitalizados) / count(*), 2) AS hospitalizacion_pct
FROM dw.fact_casos_covid f
JOIN dw.dim_ubicacion u      ON u.id_ubicacion = f.id_ubicacion_residencia
JOIN dw.dim_unidad_medica um ON um.id_unidad_medica = f.id_unidad_medica
GROUP BY GROUPING SETS ((um.nombre_sector), (u.nombre_entidad, um.nombre_sector))
HAVING GROUPING(u.nombre_entidad) = 1 OR u.nombre_entidad = 'CIUDAD DE MÉXICO'
ORDER BY GROUPING(u.nombre_entidad) DESC, casos DESC;

-- @consulta h04_dia_de_semana_sintomas_e_ingreso
-- Hipótesis del drill-down a día (o21): el lunes concentra más inicios de síntomas porque la
-- fecha de síntomas se registra en la consulta, y las consultas se cargan hacia el inicio de la
-- semana. Si fuera así, el día de ingreso mostraría el mismo ciclo, más marcado.
SELECT ti.dia_semana,
       ti.nombre_dia,
       count(*) AS ingresos,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct_ingresos,
       s.inicios_sintomas,
       round(100.0 * s.inicios_sintomas / sum(s.inicios_sintomas) OVER (), 2) AS pct_inicios_sintomas
FROM dw.fact_casos_covid f
JOIN dw.dim_tiempo ti ON ti.id_tiempo = f.id_fecha_ingreso
JOIN (SELECT t.dia_semana, count(*) AS inicios_sintomas
      FROM dw.fact_casos_covid f2
      JOIN dw.dim_tiempo t ON t.id_tiempo = f2.id_fecha_sintomas
      GROUP BY 1) s ON s.dia_semana = ti.dia_semana
WHERE f.id_fecha_ingreso > 0
GROUP BY 1, 2, s.inicios_sintomas
ORDER BY 1;

-- @consulta h05_dias_sintomas_a_ingreso
-- Complemento de h04: cuántos días pasan entre el inicio de síntomas y el ingreso. Si la
-- mayoría consulta el mismo día o el siguiente, el ciclo de las consultas se traslada a la
-- fecha de síntomas.
SELECT CASE WHEN dias_sintomas_a_ingreso >= 7 THEN '7 o más' ELSE dias_sintomas_a_ingreso::text END AS dias,
       count(*) AS casos,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct,
       round(100.0 * sum(count(*)) OVER (ORDER BY min(dias_sintomas_a_ingreso)) / sum(count(*)) OVER (), 2) AS pct_acumulado
FROM dw.fact_casos_covid
WHERE dias_sintomas_a_ingreso IS NOT NULL
GROUP BY 1
ORDER BY min(dias_sintomas_a_ingreso);

-- @consulta h06_hospitalizados_por_resultado_y_mes
-- Hipótesis del cubo tema x tiempo (o18 y o22): después de la ola, la proporción de
-- hospitalizados sube porque se sigue probando a quien ingresa al hospital por cualquier
-- causa, mientras que las pruebas a casos leves bajan. Si fuera así, entre los hospitalizados
-- crecería la parte con resultado negativo.
SELECT t.anio_mes,
       count(*) AS hospitalizados,
       round(100.0 * count(*) FILTER (WHERE d.grupo_clasificacion = 'CONFIRMADO') / count(*), 2) AS confirmados_pct,
       round(100.0 * count(*) FILTER (WHERE d.grupo_clasificacion = 'NEGATIVO') / count(*), 2) AS negativos_pct,
       round(100.0 * count(*) FILTER (WHERE d.grupo_clasificacion NOT IN ('CONFIRMADO', 'NEGATIVO')) / count(*), 2) AS sin_resultado_pct
FROM dw.fact_casos_covid f
JOIN dw.dim_tiempo t      ON t.id_tiempo = f.id_fecha_sintomas
JOIN dw.dim_atencion a    ON a.id_atencion = f.id_atencion
JOIN dw.dim_diagnostico d ON d.id_diagnostico = f.id_diagnostico
WHERE a.tipo_paciente = 2
  AND t.anio_mes IN ('2022-01', '2022-02', '2022-03', '2022-04', '2022-05', '2022-06', '2023-01')
GROUP BY 1
ORDER BY 1;

-- @consulta h07_menores_hospitalizados
-- Hipótesis del slice HOSPITALIZADO (o06): los menores de 5 años pesan mucho entre los
-- hospitalizados porque se les hace la prueba al ingresar por otras causas respiratorias o
-- neonatales. Si fuera así, su porcentaje de confirmados sería bajo.
SELECT CASE WHEN f.edad_anios <= 4 THEN f.edad_anios::text ELSE '5 a 17' END AS edad,
       count(*) AS casos,
       sum(f.hospitalizados) AS hospitalizados,
       round(100.0 * sum(f.hospitalizados) / count(*), 2) AS hospitalizacion_pct,
       round(100.0 * sum(f.confirmados * f.hospitalizados) / nullif(sum(f.hospitalizados), 0), 2) AS confirmados_entre_hospitalizados_pct
FROM dw.fact_casos_covid f
WHERE f.edad_anios < 18
GROUP BY 1
ORDER BY min(f.edad_anios);

-- @consulta h08_gravedad_hospitalizados_por_semana
-- Hipótesis del inicio de enero de 2022 (o22): los hospitalizados de las primeras semanas eran
-- mayores y más graves porque todavía circulaba la variante Delta y Ómicron llegó después.
-- Los datos solo pueden mostrar si el perfil cambió. La variante no está en el registro:
-- validar con la vigilancia genómica (CoViGen-Mex o GISAID).
SELECT t.anio_epi, t.semana_epi, min(t.inicio_semana_epi) AS inicio_semana,
       count(*) AS hospitalizados,
       round(avg(f.edad_anios), 1) AS edad_prom,
       round(100.0 * sum(f.con_neumonia) / count(*), 2) AS neumonia_pct,
       round(100.0 * sum(f.intubados) / count(*), 2) AS intubados_pct,
       round(100.0 * sum(f.defunciones * f.confirmados) / nullif(sum(f.confirmados), 0), 2) AS letalidad_pct
FROM dw.fact_casos_covid f
JOIN dw.dim_tiempo t   ON t.id_tiempo = f.id_fecha_sintomas
JOIN dw.dim_atencion a ON a.id_atencion = f.id_atencion
WHERE a.tipo_paciente = 2
  AND t.inicio_semana_epi BETWEEN DATE '2021-12-26' AND DATE '2022-03-27'
GROUP BY 1, 2
ORDER BY 1, 2;
