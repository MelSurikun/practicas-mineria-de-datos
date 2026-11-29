# Capturas del dashboard de Metabase (paso 8)

Capturas del dashboard «P4 Lattice COVID» tomadas el 29 de noviembre de 2026 con Metabase 0.65.6 (versión Open Source, JAR con Java 21), conectado a `covid20a23sedi` con el usuario de solo lectura `metabase_lector`. Si el dashboard falla en la revisión en el servidor, estas capturas son el respaldo.

El dashboard se arma con `scripts/metabase_dashboard.py` (guía de Metabase, sección 7). Todas sus tarjetas leen vistas de la lattice, no tablas. Las de los indicadores K1 a K3 y las gráficas G1, G2 y G4 leen el cubo base `olap.cubo_3d_tipo_paciente_municipio_dia`. G3 también lo lee, con SQL. Solo la letalidad (K4) lee `olap.v_hechos`, porque es una medida no aditiva y no se puede obtener desde las celdas de un cubo. Los cuatro filtros (fecha de síntomas, entidad, municipio y tipo de paciente) están conectados a las ocho tarjetas.

## Componentes

| Tarjeta | Qué muestra | Propósito | Operación OLAP |
|---|---|---|---|
| K1 a K4 | Casos, hospitalizados, hospitalizados entre casos y letalidad entre confirmados | El cubo 0D: el total de lo que dejan pasar los filtros | Agregación total |
| G1 | Casos por semana de inicio de síntomas (línea) | Tendencia temporal: ubicar la ola de enero de 2022, la bajada de marzo y abril y el repunte de junio | Roll-up de día a semana |
| G2 | Los 15 municipios con más casos (barras horizontales) | Tendencia espacial: dónde se concentran los casos | Roll-up a municipio. Con el filtro de entidad, drill-down de la entidad a sus municipios |
| G3 | Ambulatorios y hospitalizados por semana, cada serie escalada a su máximo (líneas) | Comparación por tiempo: la forma de las dos curvas sin usar dos ejes | Roll-up de día a semana sobre el cubo tema × tiempo |
| G4 | Tipo de paciente × municipio × mes (tabla dinámica) | El cubo 3D completo, con totales por renglón y por columna | Roll-up a entidad al contraer una entidad, drill-down al abrirla |

## Capturas

| Archivo | Filtros | Qué demuestra |
|---|---|---|
| `2026-11-29_dashboard_completo.png` | Ninguno | El dashboard completo. Los indicadores dan los totales del cubo 0D: 2,099,997 casos, 101,630 hospitalizados, 4.84 % y 1.126 %. La tabla dinámica empieza contraída a nivel entidad |
| `2026-11-29_g1_tendencia_temporal.png` | Ninguno | G1 sola |
| `2026-11-29_g2_tendencia_espacial.png` | Ninguno | G2 sola |
| `2026-11-29_g3_tipo_paciente_por_semana.png` | Ninguno | G3 sola: los hospitalizados suben después que los ambulatorios y bajan más lento |
| `2026-11-29_g4_cubo_3d_pivot.png` | Ninguno | G4 sola, a nivel entidad |
| `2026-11-29_dashboard_slice_hospitalizado.png` | Tipo de paciente = HOSPITALIZADO | **Slice**: se fija el tema en un valor. K4 da 34.104 %, la letalidad de los hospitalizados confirmados. G2 cambia de orden: encabezan Cuautitlán Izcalli, Monterrey y Puebla |
| `2026-11-29_dashboard_dice_iztapalapa_gam_ene_mar_2022.png` | Entidad = Ciudad de México, municipio = Iztapalapa y Gustavo A. Madero, fecha = 1 de enero a 31 de marzo de 2022 | **Dice** en espacio y tiempo: 118,807 casos, 2,629 hospitalizados (2.21 %) y letalidad de 0.603 % |
| `2026-11-29_dashboard_dice_hospitalizados_iztapalapa_gam_ene_mar_2022.png` | Lo mismo y tipo de paciente = HOSPITALIZADO | **Dice** en las tres dimensiones de la lattice, como el ejemplo del enunciado: 2,629 hospitalizados (485 en enero, 1,292 en febrero y 852 en marzo) y letalidad de 31.625 % |
| `2026-11-29_dashboard_drilldown_cdmx.png` | Entidad = Ciudad de México | **Drill-down** de entidad a municipio en G2: las alcaldías. Los indicadores dan 669,728 casos y 1.78 % de hospitalización |
| `2026-11-29_g4_cubo_3d_drilldown_cdmx.png` | Entidad = Ciudad de México | **Drill-down** dentro de la tabla dinámica: la entidad abierta en sus alcaldías, por mes y tipo de paciente |

Las cifras de las capturas con filtros se comprobaron contra SQL directo en `olap.v_hechos`. Por ejemplo, los hospitalizados de la Ciudad de México de enero a marzo de 2022 son 7,793 con una letalidad de 31.024 % en los dos lados.
