# Guía de instalación y arranque de la Práctica 5

Qué hay que tener instalado para levantar el clúster de Spark, cómo prepararlo la primera vez y cómo prenderlo y apagarlo después. Está pensada para cualquiera del equipo que empiece desde cero en Windows.

Los detalles del clúster (qué hace cada contenedor, capturas, problemas de conexión con PostgreSQL) están en [guia_spark_docker.md](guia_spark_docker.md).

## 1. Qué tener instalado

| Programa | Versión probada | Para qué | Cómo comprobarlo |
|---|---|---|---|
| Windows 10 u 11 de 64 bits | Windows 11 | Con la virtualización activada en el BIOS (la usa WSL 2) | Administrador de tareas → Rendimiento → CPU → «Virtualización: Habilitado» |
| Docker Desktop, con el motor WSL 2 | Docker 29.6 y Compose v5.2 | Corre el clúster de Spark | `docker --version` y `docker compose version` |
| PostgreSQL con psql | 17 (sirve desde la 15) | La base `covid20a23sedi` | `& "C:\Program Files\PostgreSQL\17\bin\psql.exe" --version` |
| Python para Windows | 3.12 | Exportar consultas y dibujar las figuras | `python --version` |
| pandas, numpy y matplotlib | pandas 3.0 y matplotlib 3.11 | Solo para `graficar_p5.py` | `python -c "import pandas, matplotlib"` |
| Git | cualquiera reciente | Bajar el repositorio | `git --version` |

Si falta alguna biblioteca de Python:

```powershell
python -m pip install pandas numpy matplotlib
```

**No hace falta** instalar Java, Spark ni PySpark en Windows. Todo eso viene dentro de la imagen de Docker.

Opcionales, de prácticas anteriores: DBeaver (consultas), Metabase (dashboard, ver la guía de la P4) y Ollama (LLM locales).

### Recursos de la computadora

- **Memoria.** El clúster usa unos 5.5 GB. Docker debe tener al menos 6 GB. Con 12 GB de RAM en el equipo alcanza. Para revisar cuánta tiene Docker, ver la sección 3, paso 1.
- **Disco.** La imagen de Spark ocupa unos 2.4 GB. Los datasets de `datos/` ocupan unos 25 MB.
- **Núcleos.** Se probó con 4 núcleos lógicos.

## 2. Qué debe tener la base de datos

La P5 lee la base `covid20a23sedi` tal como quedó en las prácticas anteriores. Antes de empezar debe tener:

| Esquema | De qué práctica | Cómo se carga |
|---|---|---|
| `public` con `covid_historica` (2,099,997 casos) | P2 | `Practica02_Equipo3_MD/`, pasos 1 a 5 de su README |
| `dw` (modelo estrella) | P3 | `cargar_modelo.sql` de la P3 (sección 1 de su README) |
| `olap` (vista `olap.v_hechos`) | P4 | `correr_p4.sql` de la P4 (sección 8 de su README) |

Para comprobarlo, en PowerShell (pide la contraseña de `postgres`):

```powershell
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
& $psql -h localhost -U postgres -d covid20a23sedi -c "SELECT count(*) FROM olap.v_hechos;"
```

Debe dar `2099997`. Si dice que `olap.v_hechos` no existe, falta la P4. Si dice que la base no existe, faltan la P2 y la P3.

## 3. La primera vez

Todos los comandos se corren en **PowerShell**, parados en la carpeta `Practica05_Equipo3_MD`. No usen Git Bash: cambia las rutas `/opt/p5/...` por rutas de Windows y `docker exec` deja de encontrar los scripts.

**Paso 1. Abrir Docker Desktop** y esperar a que diga «Engine running». Revisar su memoria:

```powershell
docker info --format "{{.MemTotal}} bytes, {{.NCPU}} CPU"
```

Si da menos de 6,000,000,000 bytes, crear el archivo `%USERPROFILE%\.wslconfig` con este contenido y reiniciar Docker Desktop:

```ini
[wsl2]
memory=6GB
processors=4
```

**Paso 2. Escribir la contraseña de PostgreSQL** en un archivo que no se sube:

```powershell
Copy-Item docker\p5.env.ejemplo docker\p5.env
notepad docker\p5.env
```

En la última línea va `PGPASSWORD=` seguido de la contraseña, sin comillas ni espacios. Cada persona usa la suya. La contraseña nunca se pasa por el repositorio.

**Paso 3. Construir la imagen.** Descarga unos 1.2 GB y tarda de 5 a 10 minutos:

```powershell
docker compose -f docker/docker-compose.yml build
```

**Paso 4. Prender el clúster y probar la conexión:**

```powershell
docker compose -f docker/docker-compose.yml up -d
docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py
```

La prueba debe terminar con tres comprobaciones en `OK`. En `http://localhost:8080` deben verse dos workers en ALIVE.

**Paso 5. Crear el esquema `ml` y los datasets.** `datos/` no se sube al repositorio, así que cada persona lo genera en su computadora:

```powershell
$env:PGCLIENTENCODING = "UTF8"
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
& $psql -q -h localhost -U postgres -d covid20a23sedi -f correr_p5.sql 2>&1 | Out-File -Encoding utf8 evidencias/verificacion/correr_p5.txt
docker exec spark-master spark-submit /opt/p5/scripts/datasets.py
```

`correr_p5.txt` debe tener todas sus comprobaciones en `OK`. `datasets.py` debe terminar con «los cubos de Spark son idénticos a las vistas ml.ds_* de PostgreSQL».

## 4. Prender y apagar, el resto de las veces

La imagen y los datos se quedan guardados. No hay que volver a construir nada.

**Para prender:**

1. Abrir Docker Desktop y esperar a «Engine running».
2. En PowerShell, parados en `Practica05_Equipo3_MD`:
   ```powershell
   docker compose -f docker/docker-compose.yml up -d
   ```
3. Esperar unos 10 segundos y abrir `http://localhost:8080`. Deben verse dos workers en ALIVE.

**Para apagar:**

```powershell
docker compose -f docker/docker-compose.yml down
```

Después se puede cerrar Docker Desktop. Así Windows recupera la memoria. Para comprobar que no quedó nada prendido:

```powershell
docker ps
```

Si no lista ningún contenedor, el clúster está apagado.

**Cuándo hay que volver a construir.** Solo si cambia `docker/Dockerfile`. Si solo cambia un script de `scripts/`, el contenedor ya lo ve, porque la carpeta está montada.

## 5. Correr la práctica completa, en orden

Con el clúster prendido. Los tiempos son los de una laptop con 4 núcleos y 12 GB.

| # | Qué hace | Comando | Tiempo |
|---|---|---|---|
| 1 | Prueba de conexión Spark-PostgreSQL | `docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py` | 1.5 min |
| 2 | Esquema `ml`, partición y vistas de los cubos | `& $psql -q -h localhost -U postgres -d covid20a23sedi -f correr_p5.sql` | 2 min |
| 3 | Consultas de calidad y partición | `python scripts/exportar_consultas.py sql/02_consultas_ml.sql datasets` | 1 min |
| 4 | Datasets en parquet | `docker exec spark-master spark-submit /opt/p5/scripts/datasets.py` | 7 min |
| 5 | Exploración estadística | `docker exec spark-master spark-submit /opt/p5/scripts/exploracion.py` | 1.5 min |
| 6 | Correlaciones y tabla `ml.resultados_correlacion` | `docker exec spark-master spark-submit /opt/p5/scripts/correlaciones.py` | 6 min |
| 7 | Experimento de tiempos con 1 y 2 workers | `powershell -ExecutionPolicy Bypass -File scripts/medir_tiempos.ps1` | 50 min |
| 8 | Comprobación en PostgreSQL | `python scripts/exportar_consultas.py sql/03_consultas_correlacion.sql correlaciones` | 15 s |
| 9 | Figuras en `graficas/` | `python scripts/graficar_p5.py` | 30 s |

Para `exportar_consultas.py`, antes hay que dar la contraseña en esa ventana de PowerShell: `$env:PGPASSWORD = "..."`. No se escribe en ningún archivo.

Mientras corre el paso 7 no conviene usar la base ni el clúster para otra cosa, porque cambia los tiempos.

## 6. Si algo falla

- Problemas de Docker, de memoria o de conexión con PostgreSQL: [guia_spark_docker.md](guia_spark_docker.md), secciones 6 y 7.
- Errores que ya nos pasaron y cómo se resolvieron: [evidencias/bitacora_errores_p5.md](../evidencias/bitacora_errores_p5.md).
- Cada error nuevo se anota en esa bitácora con evidencia, causa probable, solución y verificación.
