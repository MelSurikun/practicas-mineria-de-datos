# Guía para la revisión de la Práctica 4 en clase

Esta guía sirve para preparar la máquina virtual (VM) del profesor y para explicar la práctica durante la revisión. Tiene tres partes:

1. Qué llevar y cómo montarlo en la VM.
2. Qué mostrar, en orden, con los comandos y las cifras que deben salir.
3. Respuestas cortas a las preguntas que probablemente haga el profesor.

El enunciado pide cuatro cosas en la revisión:

- Ejecutar el script recursivo o mostrar su salida guardada.
- Abrir las consultas SQL de los cubos seleccionados.
- Mostrar el dashboard de Metabase funcionando o, si falla, las capturas con fecha.
- Explicar de viva voz un drill-down, un roll-up, un slice y un dice.

---

## 1. Qué llevar a la VM

| Qué | Para qué | Obligatorio |
|---|---|---|
| Carpeta `Practica04_Equipo3_MD/` completa (o `entregables_profesor/`) | Scripts, SQL, evidencias, capturas | Sí |
| Respaldo de la base: esquemas `dw` y `olap` (`p4_dw_olap.backup`, sección 1.1) | Tener los 2,099,997 casos sin repetir la P2 y la P3 | Sí |
| PostgreSQL 15 o posterior, con `psql`, `pg_restore` y `createdb` | La base | Sí |
| Python 3.10 o posterior | `lattice.py` y los demás scripts (`lattice.py` solo usa la biblioteca estándar) | Sí |
| pandas y matplotlib | Solo para `graficar_p4.py` y `diagrama_lattice.py`. Las figuras ya están hechas | No |
| Java 21 y `metabase.jar` (versión 0.65.6) | El dashboard en vivo | Recomendado |
| Las capturas de `evidencias/metabase/` | Respaldo si Metabase no levanta | Sí (ya vienen en la carpeta) |
| El reporte en PDF | Tener a la mano las figuras y tablas | Sí |
| DBeaver o pgAdmin | Abrir los SQL y mostrar el esquema `olap` | Opcional (con `psql` basta) |

Todo cabe en una USB o en una carpeta de Drive. Las contraseñas no van en ningún archivo: se escriben en la terminal en el momento.

### 1.1 Antes de la clase: sacar el respaldo de la base (en nuestra computadora)

Solo hacen falta los esquemas `dw` (modelo de la P3) y `olap` (vistas de la P4). Ninguna consulta de la P4 lee `public`. En PowerShell:

```powershell
$bin = "C:\Program Files\PostgreSQL\17\bin"
& "$bin\pg_dump.exe" -h localhost -U postgres -d covid20a23sedi -n dw -n olap -F c -f p4_dw_olap.backup
```

`-F c` es el formato comprimido de PostgreSQL. El respaldo incluye la tabla de hechos, las 12 dimensiones, la vista `olap.v_hechos` y las 12 vistas de cubos. Conviene probar que se restaura bien en otra base antes de la clase (sección 1.2, con otro nombre de base).

### 1.2 En la VM: montar la base

Windows (PowerShell):

```powershell
$env:PGCLIENTENCODING = "UTF8"
$bin = "C:\Program Files\PostgreSQL\17\bin"      # cambiar si la VM tiene otra versión
& "$bin\createdb.exe" -h localhost -U postgres covid20a23sedi
& "$bin\pg_restore.exe" -h localhost -U postgres -d covid20a23sedi --no-owner p4_dw_olap.backup
```

Linux (terminal):

```bash
createdb -h localhost -U postgres covid20a23sedi
pg_restore -h localhost -U postgres -d covid20a23sedi --no-owner p4_dw_olap.backup
```

Si la VM no tiene la base, el respaldo es el camino más corto. La otra opción es repetir la P2 (ingesta), `cargar_modelo.sql` de la P3 y `correr_p4.sql`, pero tarda bastante más y depende de los CSV originales.

### 1.3 En la VM: comprobar que todo quedó bien

Parados en `Practica04_Equipo3_MD`:

```powershell
& "$bin\psql.exe" -h localhost -U postgres -d covid20a23sedi -f correr_p4.sql
```

Debe imprimir 18 comprobaciones del modelo y 7 de la vista, todas en **OK**. La salida de referencia está en `evidencias/verificacion/correr_p4.txt`. El script no borra nada: usa `CREATE SCHEMA IF NOT EXISTS` y `CREATE OR REPLACE VIEW`.

Para que los scripts de Python encuentren la base:

```powershell
$env:PGPASSWORD = "<contraseña de postgres>"     # solo vive en esta terminal
$env:PSQL_PATH = "$bin\psql.exe"                  # solo si psql no está en C:\Program Files\PostgreSQL\17\bin
```

En Linux: `export PGPASSWORD=...` y `export PSQL_PATH=psql`. En Linux este paso sí es necesario, porque `lattice.py` busca psql por omisión en la ruta de Windows.

### 1.4 En la VM: Metabase

1. Instalar Java 21 y arrancar Metabase (guía de Metabase, sección 1): `java -jar metabase.jar` y abrir `http://localhost:3000`.
2. Crear la cuenta de administrador (sección 2).
3. Crear el usuario de solo lectura `metabase_lector` (sección 3).
4. Armar el dashboard con el script. Tarda unos segundos:

```powershell
$env:MB_USUARIO = "<correo de la cuenta de Metabase>"
$env:MB_CONTRASENA = "<contraseña de esa cuenta>"
$env:PG_CONTRASENA = "<contraseña de metabase_lector>"   # así el script también conecta la base
python scripts/metabase_dashboard.py
```

Al final imprime la dirección del dashboard «P4 Lattice COVID».

Atajo: si la VM es Windows, se puede copiar la carpeta completa donde vive nuestro Metabase (por ejemplo `C:\metabase`, con `metabase.db.mv.db`). Así el dashboard ya viene armado. Solo hay que revisar en **Admin → Databases** que la conexión apunte a la base de la VM.

**Plan B.** Si Metabase no arranca, se muestran las capturas de `evidencias/metabase/`. Todas tienen fecha y su explicación está en `evidencias/metabase/README.md`. El enunciado lo permite.

### 1.5 Checklist del día

- [ ] `correr_p4.sql` da 18 + 7 OK.
- [ ] `\dv olap.*` muestra 13 vistas y `\dt olap.*` no muestra ninguna tabla.
- [ ] `python scripts/lattice.py --traza` imprime la recursión.
- [ ] El dashboard abre y los indicadores dan 2,099,997 casos, 101,630 hospitalizados, 4.84 % y 1.126 %.
- [ ] El reporte en PDF está abierto en otra ventana.
- [ ] Los filtros del dashboard están vacíos antes de empezar. Metabase recuerda los últimos filtros usados (bitácora, error 4).

---

## 2. Qué mostrar y en qué orden

Lo más cómodo es tener dos ventanas abiertas: una terminal con `psql` conectada a la base (`psql -h localhost -U postgres -d covid20a23sedi`) y el navegador con Metabase. Los comandos de esta sección se corren desde la carpeta `Practica04_Equipo3_MD`.

### 2.1 El modelo de la P3 se reutiliza sin cambios (10 %)

**Qué decir.** No tocamos el esquema `dw`. Todo lo nuevo está en el esquema `olap` y son solo vistas. `olap.v_hechos` une la tabla de hechos con las dimensiones que usa la lattice. Así cada cubo se escribe sobre una sola fuente.

En psql:

```sql
\dn                         -- esquemas: dw y olap
\dv olap.*                  -- 13 vistas: v_hechos y 12 cubos
\dt olap.*                  -- ninguna tabla: "Did not find any relation"
SELECT count(*) FROM olap.v_hechos;                    -- 2,099,997
SELECT count(*) FROM pg_tables WHERE schemaname = 'olap';  -- 0
```

### 2.2 El script recursivo (20 %)

**Qué decir.** La función `subconjuntos(dims, i, actual)` recorre las dimensiones en orden. En cada una abre dos caminos: la dimensión entra al cubo o no entra. Cuando ya decidió sobre todas (caso base), regresa el subconjunto. Con 3 dimensiones son 2 × 2 × 2 = 8 caminos, uno por cubo. Cada subconjunto se convierte en un `SELECT ... GROUP BY` sobre `olap.v_hechos`. El cubo de nivel 0 no lleva `GROUP BY`.

Mostrar la función (está casi al inicio, sección «La recursión»):

```powershell
Select-String -Path scripts/lattice.py -Pattern "def subconjuntos" -Context 0,8
```

Correrla. Estos tres comandos no necesitan la base:

```powershell
python scripts/lattice.py --traza          # árbol de decisiones y los 8 cubos por nivel (1, 3, 3, 1)
python scripts/lattice.py --n5             # 32 cubos (1, 5, 10, 10, 5, 1) con la MISMA función
python scripts/lattice.py --jerarquias     # 40 cuboides contando los niveles de cada jerarquía
```

Con la base, para demostrar que los cubos se crean como **vistas** y que todos suman los mismos casos:

```powershell
python scripts/lattice.py --traza --jerarquias --vistas --ejecutar
```

Al final dice «Comprobación: todos los cubos suman 2,099,997 casos. OK».

> **Ojo.** `lattice.py` reescribe `sql/cubos/n3/` y `evidencias/lattice/lattice_n3.txt`. Los SQL salen iguales. El `.txt`, si se corre sin `--ejecutar`, queda sin la tabla de filas por cubo. En la VM no importa. Si se corre en la computadora del repo, se usa el comando completo de arriba o se muestra la salida guardada: `Get-Content evidencias/lattice/lattice_n3.txt`.

### 2.3 Abrir los SQL generados (paso 7)

```powershell
Get-ChildItem sql/cubos/n3
Get-Content sql/cubos/n3/cubo_2d_tipo_paciente_mes.sql      # la Figura 3 del reporte
Get-Content sql/cubos/n3/cubo_0d_total.sql                  # nivel 0: sin GROUP BY
```

En psql también se puede correr uno directo: `\i sql/cubos/n3/cubo_1d_tipo_paciente.sql` da 2 filas (AMBULATORIO 1,998,367 y HOSPITALIZADO 101,630).

### 2.4 El diagrama y el conteo (15 %)

Abrir `diagramas/lattice.png` (n = 3) y `diagramas/lattice_n5.png` (n = 5).

**Qué decir.**

- Total de cubos = 2ⁿ. Cada nivel k tiene C(n, k) cubos.
- Con n = 3 son 1, 3, 3 y 1 (8 en total). Con n = 5 son 1, 5, 10, 10, 5 y 1 (32).
- Si se cuenta cada nivel de jerarquía, el total es el producto de (niveles + 1): (1 + 1) × (3 + 1) × (4 + 1) = 40 cuboides. El «+1» es no usar la dimensión.
- Subir por una línea del diagrama es un roll-up (se quita una dimensión). Bajar es un drill-down.

### 2.5 Las cuatro operaciones OLAP, de viva voz y con SQL

Las cuatro se pueden mostrar en psql y también en el dashboard (sección 2.6). Las cifras son las del reporte. La Figura 6 del reporte las resume en un solo dibujo.

**Slice: fijar una dimensión en un solo valor.** El cubo pierde esa dimensión.

```sql
SELECT count(*) AS casos,
       round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3) AS letalidad_pct
FROM olap.v_hechos
WHERE tipo_paciente_desc = 'HOSPITALIZADO';
-- 101,630 casos (4.84 %) y letalidad de 34.104 %. Tienen 17,537 de las 17,559 defunciones (99.87 %)
```

**Dice: filtrar varias dimensiones a la vez.** Queda un subcubo más chico, como el ejemplo del enunciado.

```sql
SELECT nombre_municipio, anio_mes, tipo_paciente_desc, casos, letalidad_pct
FROM olap.cubo_3d_tipo_paciente_municipio_mes
WHERE nombre_entidad = 'CIUDAD DE MÉXICO'
  AND nombre_municipio IN ('IZTAPALAPA', 'GUSTAVO A. MADERO')
  AND anio_mes IN ('2022-01', '2022-02', '2022-03')
ORDER BY nombre_municipio, anio_mes, tipo_paciente_desc;
-- 2 municipios x 3 meses x 2 tipos = 12 celdas, leídas de una VISTA de la lattice
-- Solo hospitalizados: 2,629 casos (Iztapalapa 1,298 y GAM 1,331)
```

**Roll-up: subir un nivel en la jerarquía.** Se pierde detalle y se gana claridad.

```sql
SELECT nombre_entidad,
       sum(casos) AS casos,
       round(100.0 * sum(hospitalizados) / sum(casos), 2) AS hosp_pct
FROM olap.cubo_2d_tipo_paciente_municipio
GROUP BY nombre_entidad
ORDER BY hosp_pct;
-- 2,368 municipios quedan en 32 entidades. La CDMX tiene el 31.9 % de los casos pero solo hospitaliza el 1.78 %
```

Para el tiempo, la consulta `o09` hace mes → trimestre → año con `GROUP BY ROLLUP`. Está en `sql/olap/1D_tipo_paciente_y_mes.sql` y su resultado en `evidencias/olap/o09_1d_rollup_tiempo.csv`.

**Drill-down: bajar un nivel.** Aparece el detalle que el total escondía.

```sql
SELECT anio_epi, semana_epi, min(fecha) AS inicio,
       count(*) FILTER (WHERE tipo_paciente_desc = 'AMBULATORIO')   AS ambulatorios,
       count(*) FILTER (WHERE tipo_paciente_desc = 'HOSPITALIZADO') AS hospitalizados
FROM olap.v_hechos
WHERE NOT fuera_de_periodo
GROUP BY anio_epi, semana_epi
ORDER BY anio_epi, semana_epi;
-- Por mes, los hospitalizados parecen llegar un mes tarde (máximo en febrero).
-- Por semana, los dos máximos caen en la semana 5 (30 de enero a 5 de febrero de 2022).
-- Por día aparece un ciclo semanal: el lunes tiene el 17.8 % de los inicios de síntomas.
```

> Antes de la clase, correr estas cuatro consultas una vez en la VM y comparar con los comentarios. Si el nombre de alguna columna no coincide, la consulta original de cada operación está en `sql/olap/` (o06, o12, o13 y o19) y su resultado en el CSV del mismo nombre en `evidencias/olap/`.

**Regla que conviene decir.** Las medidas aditivas (casos, confirmados, hospitalizados, defunciones) se pueden sumar al subir de nivel. Las no aditivas (promedios, desviación estándar y letalidad) no se suman: se recalculan desde los hechos. La consulta `o10` lo demuestra. Promediar las letalidades mensuales de 2022 da 0.612 %, pero la correcta es 1.138 %.

### 2.6 El dashboard en Metabase (15 %)

Recorrido sugerido, de unos dos minutos:

1. **Sin filtros.** Cuatro indicadores (el cubo 0D): 2,099,997 casos, 101,630 hospitalizados, 4.84 % y 1.126 %. Debajo están G1 (tendencia temporal por semana), G2 (los 15 municipios con más casos), G3 (ambulatorios contra hospitalizados, cada curva escalada a su máximo) y G4 (tabla dinámica tipo de paciente × municipio × mes).
2. **Slice.** Tipo de paciente = HOSPITALIZADO. La letalidad sube a 34.104 % y G2 cambia de orden: ahora encabezan Cuautitlán Izcalli, Monterrey y Puebla.
3. **Dice.** Además, entidad = Ciudad de México, municipios Iztapalapa y Gustavo A. Madero, y fechas del 1 de enero al 31 de marzo de 2022. Quedan 2,629 casos y una letalidad de 31.625 %.
4. **Roll-up y drill-down.** Quitar los filtros y dejar solo entidad = Ciudad de México. En G4, la tabla empieza contraída por entidad (roll-up). Con el **+** se abre en sus alcaldías (drill-down).

**Qué decir.** Las tarjetas no leen tablas: leen las vistas de la lattice, sobre todo el cubo base `olap.cubo_3d_tipo_paciente_municipio_dia`. Metabase hace el roll-up que pide cada gráfica (a semana, a municipio o a mes). La letalidad es la excepción. Como no es aditiva, se recalcula desde `olap.v_hechos`. Metabase se conecta con un usuario de solo lectura.

### 2.7 Costo de generar todos los cubos (paso 9)

Mostrar `evidencias/costo/resumen.md`. No conviene correr `costo_lattice.py` en clase porque tarda varios minutos.

**Qué decir.**

- Los 8 cubos de n = 3 suman 275,070 filas y 37.70 MB.
- Los 40 cuboides con jerarquías suman 353,563 filas y 50.09 MB, el 19.8 % de la tabla de hechos sin índices. Calcularlos uno por uno toma 162.5 s.
- Los cubos que cruzan municipio con día ocupan el 71.9 % del espacio y tienen menos del 15 % de sus celdas con datos. Esos no conviene materializarlos.
- `GROUP BY CUBE` calculó los 8 cubos un tercio más rápido. Con los 40 cuboides, `GROUPING SETS` no fue más rápido.

### 2.8 Hallazgos, hipótesis y LLM (15 %)

Tener abiertos `evidencias/olap/hallazgos.md` y `llm/evaluacion.md`.

---

## 3. Preguntas probables y respuestas cortas

**¿Qué es una lattice de cubos?**
Es el conjunto de todas las formas de agrupar n dimensiones (2ⁿ cubos), ordenado del total (nivel 0) al cubo que usa todas las dimensiones. Dos cubos vecinos difieren en una sola dimensión.

**¿Por qué no se materializan los cubos?**
Porque el enunciado lo pide y porque no hace falta. Una vista no guarda datos y PostgreSQL la calcula cada vez que se consulta. Hasta el cubo más grande responde en segundos. Materializar todos costaría unos 50 MB y obligaría a recalcularlos cada vez que llegue un extracto nuevo.

**¿Qué sí convendría materializar?**
Los cubos chicos y muy consultados: los cubos por mes y por entidad, y sus cruces con el tipo de paciente. Ocupan menos de 15 MB y alimentan el dashboard.

**¿Por qué estas tres dimensiones?**
Son tema (tipo de paciente), espacio (municipio → entidad → país) y tiempo (día → mes → trimestre → año, y aparte semana epidemiológica). Siguen el ejemplo del enunciado. Como tiempo usamos la fecha de inicio de síntomas, que existe en todos los registros y está cerca del contagio.

**¿Por qué el municipio se agrupa también por entidad?**
Porque hay municipios con el mismo nombre en entidades distintas. Sin la entidad se mezclarían.

**¿Qué es el cubo de nivel 0?**
El total sin agrupar: una sola fila con COUNT, SUM, AVG, MIN, MAX y STDDEV. Cualquier otro cubo debe sumar lo mismo (2,099,997 casos).

**¿Por qué la letalidad es `sum(defunciones * confirmados) / sum(confirmados)`?**
Para contar solo las defunciones de casos confirmados. Si se usara `sum(defunciones) / sum(confirmados)`, daría 1.991 % en lugar de 1.126 %, porque contaría 7,627 defunciones de personas que nunca se confirmaron.

**¿Por qué el roll-up a año engaña?**
Porque el extracto «2022» solo cubre de enero a junio y el «2023» casi solo enero. Por año, 2022 parece tener veinte veces más casos, pero compara seis meses contra uno.

**¿Qué nivel dio los hallazgos más útiles?**
El nivel 2. Las dos sorpresas salieron de cruces de dos dimensiones. La primera es la baja hospitalización de la CDMX (espacio × tema). La segunda es que, después de la ola, la mayoría de los hospitalizados salió negativa a COVID (tema × tiempo).

**¿Qué jerarquía fue la más informativa?**
La del tiempo. Por mes, los hospitalizados parecían llegar un mes tarde. Por semana, llegaban al mismo tiempo pero bajaban más lento. Por día, apareció el ciclo de los lunes, que viene del registro y no de la enfermedad.

**¿Las hipótesis están comprobadas?**
No. Algunas se contrastaron con atributos del modelo de la P3 (`sql/olap/hipotesis.sql`) y son compatibles con los datos, pero ninguna se validó con una fuente externa. Por ejemplo, la CDMX atiende el 27.4 % de sus casos en unidades privadas, contra el 15.1 % nacional (r = −0.43 entre entidades). Para validarlo harían falta las pruebas por habitante y la población del INEGI.

**¿Qué hizo el LLM?**
Usamos tres modelos locales con Ollama (qwen3:8b, mistral-nemo:12b y granite4.2:8b), con temperatura 0. En 9 respuestas hubo 32 alucinaciones. De 27 hipótesis, 10 tenían valor y solo 1 de 9 respuestas vio el hallazgo principal. Sirve para proponer hipótesis, no para leer el cubo sin supervisión.

**¿Sirve para IA o predicción?**
La lattice funciona como una fábrica de variables. Por ejemplo, el cubo municipio × semana ya es una serie de tiempo. El desfase sugiere que los ambulatorios de una semana podrían anticipar a los hospitalizados de las siguientes. Pero con estos extractos no se puede entrenar ni probar: son muestras de origen desconocido, con un hueco de seis meses y sin población.

**¿Qué pasa si se agrega una dimensión?**
El número de cubos se duplica (2ⁿ⁺¹). Si la dimensión tiene jerarquía, el número de cuboides se multiplica por sus niveles + 1. La función recursiva no cambia: `--n5` lo demuestra.

---

## 4. Dónde está cada cosa

| Si piden… | Abrir |
|---|---|
| La función recursiva | `scripts/lattice.py` (`def subconjuntos`) |
| La salida del script | `evidencias/lattice/lattice_n3.txt`, `lattice_n3_mes.txt` y `lattice_n5.txt` |
| El SQL de un cubo | `sql/cubos/n3/` y `sql/cubos/n5/` |
| Las vistas que lee Metabase | `sql/cubos/crear_vistas_n3.sql` y `crear_vistas_n3_mes.sql` |
| Las consultas de exploración | `sql/olap/` (bloques `-- @consulta o01` a `o28` y `h01` a `h08`) |
| El resultado de cada consulta | `evidencias/olap/<nombre>.csv` |
| La interpretación de cada cubo | `evidencias/olap/hallazgos.md` |
| El costo | `evidencias/costo/resumen.md` |
| Los errores y cómo se resolvieron | `evidencias/bitacora_errores_p4.md` |
| Las capturas del dashboard | `evidencias/metabase/` y su `README.md` |
| Los prompts y respuestas del LLM | `llm/prompts/`, `llm/respuestas/` y `llm/evaluacion.md` |
| El repositorio | https://github.com/MelSurikun/practicas-mineria-de-datos |
