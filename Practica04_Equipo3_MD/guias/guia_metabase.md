# Guía de Metabase para la Práctica 4

Metabase es una herramienta web para hacer preguntas, gráficas y dashboards sobre una base de datos sin tener que programar la interfaz. En la P4 lo conectamos a `covid20a23sedi` y lo usamos para el paso 8 del enunciado.

Hay dos formas de instalarlo. La opción A (JAR con Java) es la más directa en Windows. La opción B usa Docker, si ya lo tienen instalado.

El dashboard de la práctica se probó con Metabase 0.65.6 (Open Source) y Java 21, con la opción A. Las capturas de `evidencias/metabase/` salen de esa versión.

## 1. Instalación

### Opción A. JAR con Java (recomendada en Windows)

1. Instalen **Java 21**. La versión gratuita más sencilla es Eclipse Temurin 21 (adoptium.net). En el instalador marquen «Set JAVA_HOME» y «Add to PATH».
2. Comprueben en PowerShell:
   ```powershell
   java -version
   ```
   Debe decir `21` en la primera línea.
3. Descarguen `metabase.jar` de la página oficial de Metabase (versión Open Source).
4. Creen una carpeta fuera del repositorio, por ejemplo `C:\metabase`, y pongan ahí el JAR. Metabase guarda su configuración en esa carpeta, así que no debe quedar dentro del repo.
5. Abran PowerShell en esa carpeta y corran:
   ```powershell
   java -jar metabase.jar
   ```
6. Esperen a que la consola diga `Metabase Initialization COMPLETE` (de 1 a 3 minutos la primera vez) y abran `http://localhost:3000`.

La ventana de PowerShell debe quedar abierta mientras usen Metabase. Si la cierran, Metabase se apaga. Para volver a usarlo se repite el paso 5.

### Opción B. Docker

```powershell
docker run -d -p 3000:3000 --name metabase metabase/metabase
```

Luego abran `http://localhost:3000`. Para apagarlo y volver a prenderlo se usan `docker stop metabase` y `docker start metabase`.

## 2. Primer ingreso

Metabase pide crear una cuenta de administrador local (nombre, correo y contraseña). Esa cuenta solo existe en su máquina. Cuando pregunte por la base de datos pueden saltar el paso y agregarla después desde **Admin → Databases**.

## 3. Usuario de solo lectura en PostgreSQL (recomendado)

Es mejor que Metabase no se conecte como `postgres`. Así no puede borrar ni cambiar nada. Corran esto una sola vez en psql o en pgAdmin, conectados a `covid20a23sedi` como `postgres`, cambiando la contraseña:

```sql
CREATE ROLE metabase_lector LOGIN PASSWORD 'cambien_esta_contraseña';
GRANT CONNECT ON DATABASE covid20a23sedi TO metabase_lector;
GRANT USAGE ON SCHEMA olap, dw TO metabase_lector;
GRANT SELECT ON ALL TABLES IN SCHEMA olap, dw TO metabase_lector;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA olap GRANT SELECT ON TABLES TO metabase_lector;
```

La última línea hace que las vistas `olap.cubo_*` que se creen después también se puedan leer. El esquema `olap` debe existir antes (lo crea `correr_p4.sql`). Esta contraseña no se guarda en el repositorio.

## 4. Conectar la base

En **Admin → Databases → Add database**:

| Campo | Valor |
|---|---|
| Database type | PostgreSQL |
| Display name | COVID P4 |
| Host | `localhost` con la opción A. `host.docker.internal` con la opción B |
| Port | `5432` |
| Database name | `covid20a23sedi` |
| Username | `metabase_lector` (o `postgres` si no crearon el usuario) |
| Password | la del usuario |
| Schemas | «Only these…» y escriban `olap` y `dw` |

Guarden. Metabase revisa las tablas y vistas. Cada vez que Persona 1 cree vistas nuevas en `olap`, entren a **Admin → Databases → COVID P4 → Sync database schema now** para que aparezcan.

## 5. Preguntas (una por gráfica)

Hay dos formas de hacer una pregunta en **+ New**:

- **Question**: se arma con clics. Se elige la vista (por ejemplo `V Hechos`), la medida (Count, Sum, Average…) y el agrupamiento (por ejemplo, fecha por mes).
- **SQL query**: se pega el SQL de un cubo de `sql/cubos/` o de `sql/olap/`. Es la forma más fiel a lo que generó el script.

Para que una pregunta SQL responda a los filtros del dashboard se usan variables. Por ejemplo:

```sql
SELECT nombre_municipio, count(*) AS casos
FROM olap.v_hechos
WHERE {{tipo_paciente}}
GROUP BY nombre_municipio
ORDER BY casos DESC
LIMIT 20;
```

En el panel de variables, `tipo_paciente` se define como **Field Filter** y se apunta a la columna `tipo_paciente_desc` de `olap.v_hechos`.

Guarden cada pregunta con un nombre claro, por ejemplo «G1 Casos por semana epidemiológica».

## 6. Las cuatro gráficas del enunciado

| Gráfica | Qué muestra | Visualización sugerida |
|---|---|---|
| G1 | Tendencia temporal de casos | Línea por semana epidemiológica o por mes |
| G2 | Casos por municipio | Barras horizontales con los 15 o 20 municipios con más casos |
| G3 | Tipo de paciente × tiempo | Barras agrupadas, línea con una serie por tipo, o heatmap |
| G4 | Cubo 3D: tipo de paciente × municipio × mes | **Pivot table** con municipio en filas, mes en columnas y tipo de paciente como segunda agrupación |

La visualización se cambia con el botón **Visualization** abajo a la izquierda de cada pregunta. La tabla dinámica aparece como «Pivot Table» y solo está disponible en preguntas armadas con clics que tengan al menos dos agrupamientos.

## 7. Dashboard y filtros

1. **+ New → Dashboard**, con el nombre «P4 Lattice COVID».
2. Agreguen las cuatro preguntas con el botón **+** (Add a saved question).
3. Agreguen filtros con el ícono del embudo: **Date** (rango de fechas), **Text or Category** para entidad, municipio y tipo de paciente.
4. Conecten cada filtro con la columna correspondiente de cada tarjeta. Una tarjeta que no se conecta no responde al filtro.
5. Agreguen una tarjeta de texto (ícono «T») sobre cada gráfica con una o dos frases sobre su propósito.
6. Guarden.

### Opción rápida: armarlo con el script

`scripts/metabase_dashboard.py` crea las ocho preguntas, el dashboard, las tarjetas de texto y los cuatro filtros ya conectados, igual que en las secciones 5 a 7. Tarda unos segundos y no necesita instalar nada más que Python. Antes deben estar listos Metabase (secciones 1 y 2), la base conectada con el nombre «COVID P4» (sección 4) y las vistas de `olap` (README, sección 8). En PowerShell, parados en `Practica04_Equipo3_MD`:

```powershell
$env:MB_USUARIO = "el correo de su cuenta de Metabase"
$env:MB_CONTRASENA = "la contraseña de esa cuenta"
python scripts/metabase_dashboard.py
```

Al final imprime la dirección del dashboard, por ejemplo `http://localhost:3000/dashboard/2`. Si se vuelve a correr, manda a la papelera lo anterior de la colección «P4 Lattice COVID» y lo crea de nuevo. Las dos preguntas SQL que usa están en `sql/metabase/`.

Si todavía no conectaron la base, el script la puede conectar. Basta con definir también `$env:PG_CONTRASENA` con la contraseña de `metabase_lector` (y `$env:PG_PUERTO` si PostgreSQL no usa el 5432).

## 8. Capturas para el reporte

- Hagan una captura del dashboard completo sin filtros y otra con un filtro aplicado (por ejemplo, solo HOSPITALIZADO). Esa segunda captura sirve como evidencia de un slice.
- Una captura por gráfica, con el filtro visible.
- En Windows, `Win + Shift + S` recorta una zona de la pantalla.
- Guarden las capturas en `evidencias/metabase/` con la fecha en el nombre, por ejemplo `2026-12-03_dashboard_completo.png`. Si el dashboard falla en la revisión, estas capturas son el respaldo.

## 9. Problemas comunes

| Lo que aparece | Qué pasa y qué hacer |
|---|---|
| `'java' no se reconoce...` | Java no está en el PATH. Reinstalen Temurin marcando «Add to PATH» y abran una terminal nueva |
| `Unsupported class file major version` | La versión de Java es vieja. Instalen Java 21 |
| `Address already in use` o el puerto 3000 ocupado | Otro programa usa el puerto. Corran `$env:MB_JETTY_PORT = "3001"; java -jar metabase.jar` y abran `http://localhost:3001` |
| `Connection refused` al conectar la base con Docker | Dentro de Docker `localhost` es el contenedor. Usen `host.docker.internal` |
| `password authentication failed` | Usuario o contraseña incorrectos. Prueben primero entrar con psql con el mismo usuario |
| `permission denied for view ...` | Falta el `GRANT SELECT`. Repitan la sección 3 después de crear las vistas |
| No aparecen las vistas nuevas | Hagan **Sync database schema now** en Admin |
| Los acentos se ven raros | La base está en UTF-8 y Metabase lo lee bien. Si pasa, revisen que el dato se vea bien en pgAdmin o DBeaver |
| La tabla dinámica no aparece en Visualization | La pregunta es SQL o tiene un solo agrupamiento. Ármenla con clics y dos agrupamientos |
| Al abrir el dashboard ya aparecen filtros puestos | Metabase recuerda los últimos filtros que usó cada persona. Quítenlos con la X de cada filtro antes de la captura «sin filtros» |
| Una pregunta SQL con filtro de campo da `invalid reference to FROM-clause entry for table "v_hechos"` | La tabla tiene alias (`FROM olap.v_hechos h`). Metabase escribe la columna del filtro con el nombre completo de la tabla, así que la tabla va sin alias |
| La gráfica de barras junta municipios en «Other» | No caben todos a esa altura. Agranden la tarjeta o bajen el límite de la pregunta |
