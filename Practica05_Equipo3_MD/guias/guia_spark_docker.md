# Guía del clúster de Spark para la Práctica 5

Apache Spark reparte un cálculo entre varios procesos. En la P5 lo usamos para leer los casos de `covid20a23sedi`, calcular las correlaciones y entrenar los modelos. El enunciado pide que esos cálculos corran en un clúster y que se reporten sus tiempos.

El clúster corre en Docker. Así no hay que instalar Java ni PySpark en Windows, y no choca con el Java 21 que usa Metabase. Las dos personas levantan exactamente lo mismo con un comando.

Todos los comandos se corren en PowerShell, parados en la carpeta `Practica05_Equipo3_MD`.

Si es la primera vez, empiecen por [guia_instalacion.md](guia_instalacion.md): qué tener instalado, qué debe tener la base y el orden completo de la práctica. Esta guía es la referencia del clúster.

## 1. Qué se levanta

| Contenedor | Qué hace | Interfaz |
|---|---|---|
| `spark-master` | Coordina el clúster. Aquí también corre el driver de cada `spark-submit` | `localhost:8080` (clúster) y `localhost:4040` (trabajo en curso) |
| `spark-worker-1` | Ejecuta tareas. 1 núcleo y 2 GB | `localhost:8081` |
| `spark-worker-2` | Ejecuta tareas. 1 núcleo y 2 GB | `localhost:8082` |

Los tres usan la imagen `p5-spark:3.5`, que se construye con `docker/Dockerfile`. Parte de la imagen oficial `apache/spark` 3.5.3 (Java 17 y Python 3) y le agrega el driver JDBC de PostgreSQL y numpy, pandas, pyarrow y matplotlib.

La carpeta `Practica05_Equipo3_MD` se monta en `/opt/p5` dentro de los tres contenedores. Por eso un script que se guarda en `scripts/` se puede correr de inmediato, y lo que el script escribe en `evidencias/` o en `datos/` aparece en Windows.

PostgreSQL no va en Docker. Sigue siendo el de Windows. Los contenedores lo alcanzan con el nombre `host.docker.internal`.

## 2. Requisitos

1. **Docker Desktop** con el motor WSL 2. Comprueben:
   ```powershell
   docker --version
   docker compose version
   ```
2. **Docker Desktop abierto.** Si `docker info` responde `failed to connect to the docker API`, Docker Desktop está cerrado. Ábranlo y esperen a que diga «Engine running».
3. **Memoria para Docker.** El clúster usa unos 5.5 GB (driver 1 GB y dos workers de 2 GB). Revisen cuánta tiene Docker:
   ```powershell
   docker info --format "{{.MemTotal}} bytes, {{.NCPU}} CPU"
   ```
   Si da menos de 6 GB (6,000,000,000 bytes), creen el archivo `%USERPROFILE%\.wslconfig` con este contenido y reinicien Docker Desktop:
   ```ini
   [wsl2]
   memory=6GB
   processors=4
   ```
   Con 12 GB de RAM en el equipo, 6 GB dejan espacio para Windows y PostgreSQL.
4. **La contraseña de PostgreSQL** en `docker/p5.env`. Copien el ejemplo y escriban la contraseña en `PGPASSWORD`:
   ```powershell
   Copy-Item docker\p5.env.ejemplo docker\p5.env
   notepad docker\p5.env
   ```
   `p5.env` no se sube al repositorio (lo ignora el patrón `*.env`). Si falta, `docker compose` no arranca.

## 3. Construir la imagen y levantar el clúster

La primera vez se construye la imagen. Descarga unos 1.2 GB y tarda de 5 a 10 minutos.

```powershell
docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up -d
docker compose -f docker/docker-compose.yml ps
```

`ps` debe mostrar los tres contenedores en `running`. Abran `http://localhost:8080`. Arriba debe decir `Alive Workers: 2`, y en la tabla de workers los dos deben estar en `ALIVE` con 1 núcleo y 2.0 GiB cada uno.

Si se cambia el `Dockerfile`, se vuelve a correr `build`. Si solo se cambia un script, no hace falta nada: el contenedor ya lo ve.

## 4. Prueba de conexión con PostgreSQL

```powershell
docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py
```

El script lee `olap.v_hechos` desde Spark, en cuatro partes en paralelo, y compara con la P4. Al final debe decir `OK` en las tres comprobaciones:

| Comprobación | Esperado |
|---|---|
| casos | 2,099,997 |
| confirmados | 882,022 |
| letalidad_pct | 1.126 |

El resultado queda en `evidencias/spark/prueba_conexion.txt` y el tiempo se agrega a `evidencias/spark/tiempos_prueba.csv`. Se puede repetir con otro número de particiones:

```powershell
docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py --particiones 8
```

Si la prueba falla por la conexión, vean la sección 6.

## 5. Capturas para las evidencias

Cada captura va en `evidencias/spark/` con la fecha en el nombre (por ejemplo `2026-12-03_spark_master.png`) y una línea en `evidencias/spark/README.md` que diga qué demuestra.

1. **`localhost:8080`** con los dos workers en `ALIVE`. Después de correr la prueba, la misma página muestra la aplicación «P5 prueba de conexion» en `Completed Applications`.
2. **`localhost:4040`** mientras corre la prueba. Esta interfaz solo existe mientras el `spark-submit` está vivo. Para tener tiempo de capturarla, corran la prueba con `--esperar 120`: al terminar deja la interfaz abierta dos minutos más (bitácora, error 3). Las pestañas útiles son **Jobs** (el trabajo de lectura con sus 4 tareas) y **Executors** (los dos workers con sus tareas).
3. La salida de la consola de la prueba con las tres comprobaciones en `OK`.

## 6. Problemas comunes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `failed to connect to the docker API` | Docker Desktop está cerrado | Abrirlo y esperar a «Engine running» |
| `env file ... p5.env not found` | Falta `docker/p5.env` | Copiar el ejemplo (sección 2, paso 4) |
| `Falta la variable PGPASSWORD` | `p5.env` sin contraseña, o se llenó después de levantar el clúster | Llenarla y correr `up -d` otra vez para que los contenedores la lean |
| `Connection refused` a `host.docker.internal:5432` | PostgreSQL solo escucha en `localhost` | Ver la sección 7 |
| `no pg_hba.conf entry for host "172.x.x.x"` | PostgreSQL recibe la conexión pero no la permite | Ver la sección 7 |
| `password authentication failed` | Contraseña equivocada en `p5.env` | Corregirla y correr `up -d` |
| Los workers no aparecen en `localhost:8080` | El master tardó en arrancar | `docker compose -f docker/docker-compose.yml restart spark-worker-1 spark-worker-2` |
| `Initial job has not accepted any resources` | Docker no tiene memoria para los executors | Revisar la memoria (sección 2, paso 3) |
| La prueba se queda en la lectura varios minutos | PostgreSQL está ocupado con otra consulta o Windows está sin memoria | Cerrar DBeaver y Metabase y repetir |

Cada error que aparezca se anota en `evidencias/bitacora_errores_p5.md`.

## 7. Abrir PostgreSQL a Docker (solo si la prueba no conecta)

Primero se prueba sin tocar nada. Docker Desktop suele entregar la conexión a PostgreSQL como si viniera del mismo equipo, y entonces no hay que cambiar nada. Si sale `Connection refused` o `no pg_hba.conf entry`, se hacen estos tres cambios.

1. **Que PostgreSQL escuche fuera de `localhost`.** En `C:\Program Files\PostgreSQL\17\data\postgresql.conf`, la línea `listen_addresses` debe quedar así:
   ```
   listen_addresses = '*'
   ```
2. **Permitir la red de Docker.** Al final de `C:\Program Files\PostgreSQL\17\data\pg_hba.conf` se agrega una línea. La dirección es la que aparece en el error (`172.x.x.x` o `192.168.65.x`). Se permite solo esa red y solo la base de la práctica:
   ```
   # Práctica 5: clúster de Spark en Docker
   host    covid20a23sedi    postgres    192.168.65.0/24    scram-sha-256
   host    covid20a23sedi    postgres    172.16.0.0/12      scram-sha-256
   ```
3. **Reiniciar PostgreSQL.** En PowerShell como administrador:
   ```powershell
   Restart-Service postgresql-x64-17
   ```
   Si Windows pregunta por el firewall para `postgres.exe`, se permite solo en redes privadas.

Después se repite la prueba de la sección 4. Estos cambios se pueden revertir al terminar la práctica.

## 8. Apagar el clúster

```powershell
docker compose -f docker/docker-compose.yml down
```

`down` borra los contenedores pero no la imagen ni los archivos de `datos/` y `evidencias/`, que viven en Windows. La siguiente vez basta con `up -d`, sin `build`.

Para medir tiempos con un solo worker (Fase 3), se apaga solo el segundo y luego se vuelve a prender:

```powershell
docker compose -f docker/docker-compose.yml stop spark-worker-2
docker compose -f docker/docker-compose.yml start spark-worker-2
```
