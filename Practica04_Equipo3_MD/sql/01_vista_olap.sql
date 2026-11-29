-- Práctica 04, Equipo 3 (Persona 1). La fuente única de la lattice: olap.v_hechos.
--
-- Es una VISTA, no una tabla: PostgreSQL la resuelve cada vez que se consulta y no guarda
-- datos. Une la tabla de hechos de la P3 con las dimensiones que usa la lattice, para que cada
-- cubo se escriba sobre una sola fuente sin repetir las uniones. El esquema dw no se toca.
--
-- También resuelve, sin recargar el modelo, cuatro ajustes de
-- Practica03_Equipo3_MD/guias/pendientes_p4_olap.md:
--   1. medida negativos (clasificación final 7), para la positividad;
--   2. medida defunciones_confirmados, para que la letalidad sea un cociente de dos sumas;
--   4. columna pais, para que el nivel superior del espacio exista como atributo;
--   5. orden_grupo_etario, para que las herramientas no ordenen los grupos alfabéticamente.
--
-- El tiempo usa el rol de fecha de inicio de síntomas, igual que la exploración de la P3.
-- Se puede volver a correr sin duplicar nada.

SET client_encoding = 'UTF8';
\set ON_ERROR_STOP on

CREATE SCHEMA IF NOT EXISTS olap;
COMMENT ON SCHEMA olap IS
    'Práctica 4: vistas para la lattice de cubos. Solo vistas, ningún cubo se guarda como tabla.';

CREATE OR REPLACE VIEW olap.v_hechos AS
SELECT
    f.id_registro,
    -- Tiempo (fecha de inicio de síntomas)
    t.fecha,
    t.anio,
    t.semestre,
    t.trimestre,
    t.mes,
    t.nombre_mes,
    t.anio_mes,
    t.anio_epi,
    t.semana_epi,
    t.inicio_semana_epi,
    t.anio_mes NOT IN ('2022-01', '2022-02', '2022-03', '2022-04', '2022-05', '2022-06', '2023-01')
        AS fuera_de_periodo,
    -- Espacio (municipio de residencia)
    u.cve_entidad,
    u.nombre_entidad,
    u.abrev_entidad,
    u.cve_municipio,
    u.nombre_municipio,
    u.cvegeo,
    'MÉXICO'::varchar(10) AS pais,
    -- Tema y atributos de apoyo
    a.tipo_paciente_desc,
    a.gravedad_desc,
    e.grupo_etario,
    CASE e.grupo_etario
        WHEN '0-17 (MENORES DE EDAD)' THEN 1
        WHEN '18-39' THEN 2
        WHEN '40-59' THEN 3
        ELSE 4
    END::smallint AS orden_grupo_etario,
    e.grupo_decenal,
    d.grupo_clasificacion,
    d.clasificacion_final_desc,
    q.nivel_maximo AS nivel_calidad,
    -- Medidas aditivas (0 o 1 por caso)
    f.casos,
    f.confirmados,
    f.hospitalizados,
    f.ingresos_uci,
    f.intubados,
    f.con_neumonia,
    f.defunciones,
    -- Medidas no aditivas (promedio, mínimo, máximo o desviación; nunca suma)
    f.edad_anios,
    f.dias_sintomas_a_ingreso,
    -- Medidas derivadas
    (d.clasificacion_final = 7)::int::smallint AS negativos,
    (f.defunciones * f.confirmados)::smallint AS defunciones_confirmados
FROM dw.fact_casos_covid f
JOIN dw.dim_tiempo      t ON t.id_tiempo      = f.id_fecha_sintomas
JOIN dw.dim_ubicacion   u ON u.id_ubicacion   = f.id_ubicacion_residencia
JOIN dw.dim_atencion    a ON a.id_atencion    = f.id_atencion
JOIN dw.dim_edad        e ON e.id_edad        = f.id_edad
JOIN dw.dim_diagnostico d ON d.id_diagnostico = f.id_diagnostico
JOIN dw.dim_calidad     q ON q.id_calidad     = f.id_calidad;

COMMENT ON VIEW olap.v_hechos IS
    'Práctica 4: un caso por fila (2,099,997), con los atributos de las jerarquías de la lattice y las medidas. Vista lógica sobre dw.fact_casos_covid; no guarda datos.';
COMMENT ON COLUMN olap.v_hechos.fuera_de_periodo IS
    'Verdadero si el mes de síntomas cae fuera de los periodos que cubren los extractos (2022-01 a 2022-06 y 2023-01). Misma regla que x02 de la P3.';
COMMENT ON COLUMN olap.v_hechos.pais IS
    'Nivel superior de la jerarquía de espacio: municipio, entidad, país. Todos los casos residen en México.';
COMMENT ON COLUMN olap.v_hechos.orden_grupo_etario IS
    'Orden natural de grupo_etario (1 = 0-17 ... 4 = 60 y más), para ordenar sin depender del texto.';
COMMENT ON COLUMN olap.v_hechos.negativos IS
    '1 si la clasificación final es 7 (negativo). Positividad = sum(confirmados) / (sum(confirmados) + sum(negativos)).';
COMMENT ON COLUMN olap.v_hechos.defunciones_confirmados IS
    '1 si el caso es confirmado y falleció. Letalidad = sum(defunciones_confirmados) / sum(confirmados). No usar sum(defunciones) / sum(confirmados).';
