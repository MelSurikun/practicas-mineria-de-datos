# Práctica 04, Minería de Datos, Equipo 3
## Lattice de cubos de datos y exploración OLAP

Esta carpeta guarda el trabajo de la Práctica 4. La repartición entre las dos personas está en [reparticion.md](reparticion.md). La guía para instalar y conectar Metabase está en [guias/guia_metabase.md](guias/guia_metabase.md). El reporte no se sube al repositorio. Solo se pone en Drive, igual que en la P2 y la P3.

Versión del 28 de noviembre de 2026.

## 1. De qué se trata

En la P3 construimos un modelo estrella con los casos de COVID. En la P4 usamos ese modelo como base de un cubo de datos. Un cubo permite ver una misma medida (por ejemplo, el número de casos) desde varias dimensiones a la vez: el tiempo, el lugar y el tipo de paciente.

Si tenemos n dimensiones, podemos agruparlas de 2ⁿ formas distintas. Cada forma es un cubo. El conjunto de todos esos cubos, ordenado del más general al más detallado, se llama **lattice de cubos**. En la parte de arriba está el cubo de nivel 0, que es el total sin agrupar. En la parte de abajo está el cubo que usa todas las dimensiones.

La práctica pide cinco cosas:

1. Un script con una función **recursiva** que genere todos los cubos de la lattice. Los cubos no se guardan como tablas. Se generan como consultas SQL o vistas que se calculan cuando se piden.
2. Un **diagrama** de la lattice con algunos cubos por nivel y el conteo de cubos de cada nivel.
3. La **exploración OLAP** de al menos un cubo por nivel, con drill-down, roll-up, slice y dice.
4. Un **dashboard en Metabase** con cuatro gráficas y filtros interactivos.
5. La **interpretación** de lo que se encontró. Esto incluye hipótesis propias y una comparación con lo que propone un LLM.

## 2. De dónde venimos

### Práctica 2: ingesta, limpieza y exploración

Cargamos los dos archivos de la Secretaría de Salud en PostgreSQL, en la base `covid20a23sedi`. El de 2022 traía 3,999,996 filas y el de 2023 traía 99,999. El archivo de 2022 tenía un defecto de formato. Lo reparamos con un script y documentamos el error en la bitácora. Después convertimos los tipos, quitamos 1,999,998 registros duplicados y dejamos la tabla `covid_historica` con **2,099,997 casos**, uno por `ID_REGISTRO`. También marcamos los registros dudosos con banderas de calidad, sin borrarlos. Todo está en [../Practica02_Equipo3_MD/](../Practica02_Equipo3_MD/README.md).

### Práctica 3: modelo multidimensional, ETL y exploración

Diseñamos un **esquema estrella** en el esquema `dw`. La tabla de hechos `dw.fact_casos_covid` tiene una fila por caso y se une con 12 dimensiones (tiempo, ubicación, paciente, edad, comorbilidad, atención, diagnóstico, calidad, entre otras). El ETL cargó los 2,099,997 casos sin rechazos, sin duplicados y sin llaves huérfanas. Al reconstruir las 44 columnas originales desde el modelo no hubo diferencias. Después exploramos el modelo con 28 consultas de una, dos y tres dimensiones y comparamos nuestro diseño con tres LLM locales. Todo está en [../Practica03_Equipo3_MD/](../Practica03_Equipo3_MD/README.md).

Al cerrar la P3 dejamos una hoja con lo necesario para pasar del modelo al cubo: [pendientes_p4_olap.md](../Practica03_Equipo3_MD/guias/pendientes_p4_olap.md).

## 3. Qué nos da la Práctica 4

En la P3 cada consulta era una pregunta aislada. En la P4 las ordenamos en una lattice. Así sabemos cuántas vistas del dato existen, cuáles ya revisamos y cómo se conecta una con otra. Pasar de un cubo a su vecino es justo lo que hacen las operaciones OLAP.

La P4 también deja tres cosas útiles para lo que sigue:

- Un **dashboard** que cualquiera puede filtrar sin escribir SQL. Sirve como tablero de monitoreo.
- Un cálculo del **costo** de guardar todos los cubos. Con él decidimos cuáles conviene materializar y cuáles no.
- Una base para **IA y predicción**. Un cubo de municipio por semana, por ejemplo, ya es una serie de tiempo lista para entrenar un modelo.

## 4. Qué esperamos encontrar

Lo que sigue son ideas para guiar la exploración. Son hipótesis y no conclusiones. Cada una se confirma o se descarta con los cubos.

- **Un pico en enero de 2022.** Esperamos que los casos por mes muestren una ola fuerte al inicio de 2022 y una baja después.
- **Diferencias entre ambulatorios y hospitalizados.** Esperamos que la mayoría de los casos sean ambulatorios y que los hospitalizados tengan mayor edad promedio y mayor letalidad.
- **Concentración en municipios grandes.** Esperamos que pocos municipios urbanos, como las alcaldías de la Ciudad de México, concentren una parte grande de los casos.
- **Un efecto de los extractos en los «años».** El archivo «2022» solo cubre de enero a junio de 2022 y el «2023» es casi solo enero de 2023. Por eso, al hacer un roll-up a año, la comparación entre años no es justa. Esperamos que el drill-down a mes lo deje claro.

## 5. Modelo base y decisiones

### Dimensiones de la lattice

Usamos tres dimensiones, igual que el ejemplo del profesor. Con n = 3 la lattice tiene 2³ = 8 cubos.

| Dimensión | De dónde sale | Jerarquía |
|---|---|---|
| Tema | `dw.dim_atencion.tipo_paciente_desc` | tipo de paciente (AMBULATORIO, HOSPITALIZADO) |
| Espacio | `dw.dim_ubicacion` (residencia) | municipio → entidad → país |
| Tiempo | `dw.dim_tiempo` en su rol de fecha de síntomas, como en la P3 | día → mes → trimestre → año, y aparte día → semana epidemiológica → año epidemiológico |

| Nivel | Cubos | Cuáles |
|---|---|---|
| 0D | 1 | total |
| 1D | 3 | tema, espacio, tiempo |
| 2D | 3 | tema × espacio, tema × tiempo, espacio × tiempo |
| 3D | 1 | tema × espacio × tiempo |

El script también se corre con n = 5 (agregando grupo etario y grupo de clasificación). Ahí salen 2⁵ = 32 cubos. Así mostramos que la función sirve con cualquier número de dimensiones. Si además se cuentan los niveles de cada jerarquía, el número de cuboides es el producto de (niveles + 1). Con tiempo (4 niveles), espacio (3) y tema (1) salen 5 × 4 × 2 = 40.

### Medidas

- Conteo de casos: `COUNT(*)`.
- Sumas de las medidas aditivas: `confirmados`, `hospitalizados` y `defunciones`.
- `AVG`, `MIN`, `MAX` y `STDDEV` de `edad_anios` y de `dias_sintomas_a_ingreso`.
- Letalidad entre confirmados: `sum(defunciones * confirmados) / sum(confirmados)`. Es la fórmula correcta de la P3 y da 1.126 % a nivel nacional.

Las medidas no aditivas (promedios, desviaciones y letalidad) nunca se suman al subir de nivel. Se vuelven a calcular desde los hechos.

### No tocamos el modelo de la P3

El esquema `dw` se usa tal como quedó. Lo que la P4 necesita se agrega en un esquema nuevo, `olap`:

- `olap.v_hechos` es una **vista** que une la tabla de hechos con las dimensiones que usa la lattice. También expone medidas derivadas como `negativos` y `defunciones_confirmados`, que la hoja de pendientes proponía.
- Cada cubo que genera el script es un archivo `.sql` en `sql/cubos/` y, si se pide, una vista `olap.cubo_<dimensiones>`. Ningún cubo se guarda como tabla física. Metabase lee esas vistas.

## 6. Qué se espera que respondamos

Esta sección explica qué tenemos que poder contestar, tanto en el reporte como en la revisión en el servidor. En el reporte va la misma explicación, ya con nuestros resultados.

**Drill-down.** Es bajar de un nivel general a uno más detallado dentro de una jerarquía. En nuestro caso, pasar de casos por año a casos por mes y luego a casos por día de inicio de síntomas. También se puede bajar de entidad a municipio. Tenemos que decir qué aparece al bajar que no se veía arriba. Un ejemplo es el pico de una ola, que se pierde dentro del total de un año.

**Roll-up.** Es lo contrario. Subimos de un nivel detallado a uno general, por ejemplo de municipio a entidad o de mes a año. Tenemos que decir qué se gana en claridad y qué se pierde en detalle. También hay que explicar por qué el promedio de edad y la letalidad no se suman al subir, sino que se recalculan.

**Slice.** Es fijar una dimensión en un solo valor. Por ejemplo, quedarnos solo con los pacientes hospitalizados. El resultado es una rebanada del cubo con una dimensión menos. Tenemos que decir cómo cambia el patrón dentro de esa rebanada.

**Dice.** Es filtrar varias dimensiones a la vez. Por ejemplo, pacientes hospitalizados, en Iztapalapa y Gustavo A. Madero, de enero a marzo de 2022. El resultado es un subcubo más pequeño. Tenemos que decir qué historia cuenta ese subcubo.

**Pivot.** Es opcional. Consiste en rotar los ejes de una tabla, por ejemplo mes por municipio contra municipio por mes. Ya lo hicimos en la P3.

**La lattice.** Tenemos que explicar cuántos cubos hay en total (2ⁿ) y cuántos en cada nivel. También qué representa el cubo de nivel 0 y por qué no se materializan todos.

**El costo.** Tenemos que medir cuántas filas y cuánto espacio ocuparía guardar todos los cubos. Con eso decimos cuáles conviene materializar y cuáles no.

**Cada cubo explorado.** Para cada uno hay que decir por qué lo elegimos y qué patrón esperábamos. Después, cuál fue el hallazgo principal (una tendencia, un pico, una concentración, variabilidad o una anomalía). Hay que plantear al menos una hipótesis y decir si necesita datos externos para validarse, como un calendario, datos de movilidad o la población del INEGI. Siempre se separa lo que se observó de lo que se supone.

**El LLM.** Le damos los resultados de dos o tres cubos y le pedimos que cuente qué historia ve y qué hipótesis propone. Tenemos que decir qué inventó y qué hipótesis sí tienen valor.

**Las conclusiones.** Respondemos las preguntas guía del enunciado. ¿Qué ventaja dio la lattice frente a consultas aisladas? ¿Qué nivel dio los hallazgos más útiles? ¿Qué jerarquía fue la más informativa? ¿Qué patrones hubo por mes y por municipio? ¿Qué gráficas servirían para monitoreo? ¿Qué cubos no conviene materializar? ¿Cómo usaríamos el cubo para construir IA y si sirve para predicción? El enunciado habla de PM10 porque su ejemplo es de calidad del aire. Nosotros lo leemos como casos de COVID.

## 7. Estructura de la carpeta

Esta es la estructura que se irá llenando. Hoy solo existen los archivos `.md` y `temp/`.

```
Practica04_Equipo3_MD/
├── README.md                este archivo
├── reparticion.md           quién hace qué, fases y checklist contra la rúbrica
├── correr_p4.sql            verifica el modelo de la P3 y crea el esquema olap
├── guias/
│   └── guia_metabase.md     instalar Metabase y conectarlo a covid20a23sedi
├── sql/
│   ├── 00_verificar_modelo.sql
│   ├── 01_vista_olap.sql    olap.v_hechos
│   ├── cubos/               SQL generado por el script, un archivo por cubo
│   └── olap/                exploración por nivel (0D a 3D), en bloques -- @consulta
├── scripts/
│   ├── lattice.py           función recursiva que genera la lattice
│   ├── diagrama_lattice.py
│   └── costo_lattice.py
├── diagramas/               lattice.png
├── evidencias/              lattice/, costo/, olap/, metabase/, llm/ y bitacora_errores_p4.md
├── llm/                     prompts/, respuestas/ y evaluacion.md
├── graficas/                (no se sube)
├── entregables_profesor/    (no se sube)
└── temp/                    (no se sube) enunciado y borradores del reporte
```

Para exportar los resultados de cada consulta a CSV se reutiliza [exportar_consultas.py](../Practica03_Equipo3_MD/scripts/exportar_consultas.py) de la P3.

## 8. Cómo correrlo

Se necesita lo mismo que en la P3: PostgreSQL 15 o posterior, la base `covid20a23sedi` con el modelo `dw` cargado y psql. Si el modelo no está cargado, primero se corre `cargar_modelo.sql` de la P3 (sección 1 de su [README](../Practica03_Equipo3_MD/README.md)).

En Windows, con PowerShell, parados en `Practica04_Equipo3_MD`:

```powershell
$env:PGCLIENTENCODING = "UTF8"
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
& $psql -h localhost -U postgres -d covid20a23sedi -f correr_p4.sql    # verifica el modelo y crea olap
$env:PGPASSWORD = "<su contraseña>"                                   # solo en esa terminal
python scripts/lattice.py                                             # imprime la lattice y escribe sql/cubos/
python scripts/lattice.py --n5                                        # la misma lattice con 5 dimensiones
python scripts/lattice.py --vistas --ejecutar                         # crea las vistas olap.cubo_* y cuenta filas
```

Las contraseñas no van en el código. Se toman de `PGPASSWORD` o de `pgpass`, como en la P3.

## 9. Qué no se sube

- El reporte y cualquier `.docx`. Van en Drive.
- `temp/`, que trae el enunciado y los borradores del reporte.
- `graficas/` y `entregables_profesor/`.

Todo esto ya está en el `.gitignore` de la raíz.
