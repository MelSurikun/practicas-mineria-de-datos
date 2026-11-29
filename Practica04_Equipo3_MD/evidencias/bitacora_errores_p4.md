# Bitácora de errores, Práctica 04

Mismo formato que en la P2 y la P3: evidencia, causa probable, solución y verificación. Cada entrada corresponde a un error real que apareció al construir la lattice.

## Error 1. La función de medición se ejecutaba tres veces por cubo

**Parte:** Persona 1, `scripts/costo_lattice.py` (paso 9) y `scripts/lattice.py --ejecutar` (paso 4).

**Evidencia.** El cálculo de costo llevaba más de 8 minutos sin terminar. En `pg_stat_activity` aparecían dos sentencias `CREATE TEMP TABLE cubo_prueba AS SELECT tipo_paciente_desc, pais, anio_mes, ...` en ejecución al mismo tiempo, más la consulta principal `SELECT nombre, (pg_temp.costo(q)).* FROM (VALUES ...)`.

**Causa probable.** Cuando una función que regresa varias columnas se escribe como `(funcion(x)).*` en la lista del SELECT, PostgreSQL la expande a `(funcion(x)).filas, (funcion(x)).bytes, (funcion(x)).milisegundos` y la evalúa una vez por cada columna. La función de costo crea una tabla temporal con el cubo, así que cada cubo se calculaba tres veces y el tiempo total se triplicaba. En `lattice.py --ejecutar` pasaba lo mismo. Ahí los resultados eran correctos (cada llamada mide su propio tiempo), pero la corrida tardaba el triple.

**Solución.** La función se llama con `LATERAL`, que la evalúa una sola vez por fila:

```sql
SELECT v.nombre, c.*
FROM (VALUES ...) AS v(orden, nombre, q),
     LATERAL pg_temp.costo(v.q) AS c;
```

El mismo cambio se hizo en `lattice.py`. La corrida interrumpida no dejó nada en la base: las tablas temporales se borran al cerrar la sesión.

**Verificación.** Se volvieron a correr `lattice.py --ejecutar` y `costo_lattice.py` con la base sin otras consultas activas. Los resultados están en `evidencias/lattice/` y `evidencias/costo/`.

## Error 2. La carga de la P3 fallaba en una base con catálogos de una versión anterior

**Parte:** Persona 2, al preparar su base local para la exploración (paso 1, antes de `correr_p4.sql`).

**Evidencia.** La base `covid20a23sedi` de Persona 2 no tenía el esquema `dw`. Al cargarlo con `correr_etl.sql` de la P3 salieron dos errores, uno en cada intento:

```
psql:sql/06_dimensiones.sql:174: ERROR:  operator does not exist: character >= integer
LINE 12:        m.clave_entidad BETWEEN 1 AND 32
psql:sql/06_dimensiones.sql:275: ERROR:  column sx.clave_sexo does not exist
```

**Causa probable.** Los catálogos de esa base venían de una versión anterior de los scripts de la P2. `cat_entidades` y `cat_municipios` guardaban las claves como texto (`char(2)` y `char(3)`), y los otros nueve catálogos usaban la columna `clave` en lugar de `clave_<catálogo>`. Los scripts actuales del repositorio usan `smallint` y `clave_<catálogo>`. Como `00_catalogos.sql` solo crea los catálogos que faltan, no los corrige.

**Solución.** Se respaldaron los catálogos anteriores con `pg_dump` y se regeneraron con los scripts del repositorio: `exportar_catalogos.py` y `sql/06_catalogos.sql` de la P2 para entidades, municipios y sector. Los otros nueve se borraron (no tenían dependencias) para que `correr_etl.sql` los creara con el formato del equipo. Le pasará lo mismo a cualquier base armada con catálogos de la P2 anteriores a los del repositorio. Los actuales son del 1 de octubre (`06_catalogos.sql`) y del 31 de octubre de 2026 (`08_catalogos_complementarios.sql`).

**Verificación.** `correr_etl.sql` terminó en 31 s con las 19 comprobaciones en OK. Después, `correr_p4.sql` dio exactamente las 18 y 7 comprobaciones de `evidencias/verificacion/correr_p4.txt`, y `lattice.py` reprodujo las filas de cada cubo de `evidencias/lattice/`.

## Error 3. El exportador de la P3 escribía en las evidencias de la P3

**Parte:** Persona 2, `scripts/exportar_consultas.py` (pasos 5 y 6).

**Evidencia.** El README de la P4 indicaba reutilizar `../Practica03_Equipo3_MD/scripts/exportar_consultas.py`. Al revisarlo antes de correrlo, ese script calcula su carpeta raíz a partir de su propia ubicación (`RAIZ = dirname(dirname(__file__))`). Con `python ../Practica03_Equipo3_MD/scripts/exportar_consultas.py sql/olap/0D_total.sql olap` los CSV habrían quedado en `Practica03_Equipo3_MD/evidencias/olap/`.

**Causa probable.** El script se escribió para la carpeta de la P3 y no recibe la carpeta de destino.

**Solución.** Se copió a `Practica04_Equipo3_MD/scripts/exportar_consultas.py` con el mismo funcionamiento. Además acepta una carpeta en lugar de un archivo y corre todos sus `.sql` en orden, porque PowerShell no expande `*.sql` para Python. También avisa si dos bloques tienen el mismo nombre.

**Verificación.** `python scripts/exportar_consultas.py sql/olap olap` exportó las 36 consultas a `evidencias/olap/`. La carpeta de evidencias de la P3 no cambió (`git status` limpio en `Practica03_Equipo3_MD/`).

## Error 4. Las capturas «sin filtros» salían con filtros

**Parte:** Persona 2, capturas del dashboard (paso 8).

**Evidencia.** La primera captura del dashboard completo mostraba los filtros de fecha, entidad y tipo de paciente puestos, con 7,793 casos en lugar de 2,099,997.

**Causa probable.** Metabase recuerda los últimos valores de filtro que usó cada persona en cada dashboard y los vuelve a poner al abrirlo. Los valores venían de una prueba anterior de las tarjetas con filtros.

**Solución.** Antes de cada captura se quitan los filtros que no se usan. En la guía de Metabase quedó en la tabla de problemas comunes.

**Verificación.** La captura `evidencias/metabase/2026-11-29_dashboard_completo.png` muestra los cuatro filtros vacíos y los totales del cubo 0D.

## Error 5. «MÉXICO» era a la vez una entidad y el país

**Parte:** Persona 2, `sql/olap/2D_municipio_tipo_paciente.sql`, consulta `o13` (paso 6) y el prompt del cubo de entidad (paso 11).

**Evidencia.** En el roll-up de municipio a entidad y a país, la fila del total nacional se llamaba `MÉXICO`, igual que la fila del Estado de México. Solo la columna `nivel` las distinguía. Al preparar el prompt para el LLM con ese CSV, el modelo podía confundir el total del país con la entidad.

**Causa probable.** La consulta usaba `coalesce(nombre_entidad, 'MÉXICO')` para nombrar el nivel país, con el mismo valor de la columna `pais` de `olap.v_hechos`.

**Solución.** La fila del país se llama ahora `TOTAL NACIONAL`. La columna `pais` de la vista no se tocó.

**Verificación.** Se volvió a exportar `o13` y a generar los prompts. La última fila de `evidencias/olap/o13_2d_rollup_municipio_entidad.csv` dice `país,TOTAL NACIONAL`.

## Error 6. Granite respondió vacío

**Parte:** Persona 2, `scripts/llm_cubos.py` (paso 11).

**Evidencia.** La respuesta de granite4.2:8b al primer prompt quedó vacía. Ollama devolvió `eval_count = 3000` y `done_reason = length`, con 9,099 caracteres de texto en el campo `thinking` y ninguno en `content`.

**Causa probable.** Granite 4.2 razona antes de responder si no se le apaga esa opción. El script solo apagaba el razonamiento de Qwen3, porque buscaba «qwen3» en el nombre del modelo. Con un límite de 3,000 tokens, el razonamiento se los acabó.

**Solución.** El script apaga el razonamiento (`think: false`) en cualquier modelo que Ollama reporte con la capacidad `thinking`. Así queda igual para los tres modelos. Se detuvo la corrida y se repitió solo la de Granite. El intento se guardó en `llm/intento_granite_con_razonamiento/`.

**Verificación.** En la segunda corrida, Granite respondió los tres prompts. El segundo y el tercero terminaron solos (`done_reason = stop`). El primero todavía dejó pasar su razonamiento dentro de la respuesta: escribió un borrador completo, cerró con `</think>` (línea 34 de `llm/respuestas/granite4.2_8b/01_tipo_paciente_por_semana.md`), empezó otra vez y se cortó en los 3,000 tokens. Es lo mismo que hizo Granite en la P3 (su turno 3 tenía `</think>` en la línea 166). Se evaluó tal como salió. Las peticiones de Qwen3 y Mistral Nemo no cambian con el arreglo (Qwen3 ya iba sin razonamiento y Mistral Nemo no razona), así que sus respuestas siguen siendo válidas.
