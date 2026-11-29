# Costo de generar todos los cubos (paso 9)

Generado por `scripts/costo_lattice.py`. Cada cubo se creó como tabla temporal para medirlo y se borró en el acto. No queda ninguno guardado en la base.

Tabla de hechos de referencia: 252.40 MB sin índices y 397.95 MB con índices (2,099,997 filas).

Cardinalidades usadas para el máximo teórico: tipo_paciente = 2, municipio = 2,368, entidad = 32, pais = 1, dia = 351, mes = 18, trimestre = 6, anio = 2.

## A. Los 8 cubos de n = 3 (tiempo a nivel día y espacio a nivel municipio)

| Nivel | Cubo | Filas | Máximo teórico | Densidad | Tamaño | Tiempo |
|---|---|---|---|---|---|---|
| 0D | `cubo_0d_total` | 1 | 1 | 100.0 % | 0.02 MB | 2.5 s |
| 1D | `cubo_1d_tipo_paciente` | 2 | 2 | 100.0 % | 0.02 MB | 2.7 s |
| 1D | `cubo_1d_municipio` | 2,368 | 2,368 | 100.0 % | 0.51 MB | 3.0 s |
| 1D | `cubo_1d_dia` | 351 | 351 | 100.0 % | 0.07 MB | 4.0 s |
| 2D | `cubo_2d_tipo_paciente_municipio` | 4,380 | 4,736 | 92.483 % | 1.01 MB | 5.4 s |
| 2D | `cubo_2d_tipo_paciente_dia` | 538 | 702 | 76.638 % | 0.07 MB | 3.8 s |
| 2D | `cubo_2d_municipio_dia` | 119,267 | 831,168 | 14.349 % | 15.51 MB | 14.1 s |
| 3D | `cubo_3d_tipo_paciente_municipio_dia` | 148,163 | 1,662,336 | 8.913 % | 20.51 MB | 16.8 s |

## B. Los 40 cuboides con niveles de jerarquía

Total: 353,563 filas y 50.09 MB, 19.8 % del tamaño de la tabla de hechos sin índices. Calcularlos uno por uno tomó 162.5 s.

Los cinco más grandes:

| Cuboide | Filas | Tamaño | % del total de los 40 |
|---|---|---|---|
| `cubo_3d_tipo_paciente_municipio_dia` | 148,163 | 20.51 MB | 40.9 % |
| `cubo_2d_municipio_dia` | 119,267 | 15.51 MB | 31.0 % |
| `cubo_3d_tipo_paciente_municipio_mes` | 19,727 | 3.01 MB | 6.0 % |
| `cubo_2d_municipio_mes` | 12,556 | 2.01 MB | 4.0 % |
| `cubo_3d_tipo_paciente_municipio_trimestre` | 9,966 | 1.51 MB | 3.0 % |

Cuboides con 20,000 filas o menos: 38 de 40. Juntos ocupan 14.08 MB.

## C y D. Todo en una sola consulta

| Método | Cubos | Filas | Tamaño | Tiempo |
|---|---|---|---|---|
| 8 cubos de n = 3, uno por uno | 8 | 275,070 | 37.70 MB | 52.3 s |
| 8 cubos de n = 3, GROUP BY CUBE | 8 | 275,070 | 37.01 MB | 35.3 s |
| 40 cuboides con jerarquías, uno por uno | 40 | 353,563 | 50.09 MB | 162.5 s |
| 40 cuboides con jerarquías, GROUPING SETS | 40 | 353,563 | 54.51 MB | 181.0 s |

Las dos consultas están en `consultas_cube.sql`.
