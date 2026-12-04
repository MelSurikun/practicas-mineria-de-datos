# Evidencias del clúster de Spark

Salidas de la prueba de conexión Spark-PostgreSQL (paso 0) y capturas de la interfaz de Spark. Cada captura lleva la fecha en el nombre.

| Archivo | Qué demuestra |
|---|---|
| `prueba_conexion.txt` | Spark lee `olap.v_hechos` por JDBC en 4 particiones y obtiene los mismos casos, confirmados y letalidad que la P4 |
| `prueba_conexion.png` | La consola de la misma corrida: los dos executors se registran y las tres comprobaciones salen en OK |
| `tiempos_prueba.csv` | Tiempo de la lectura y de la agregación en cada corrida, con executors y particiones. Las dos primeras filas tienen la hora en UTC (bitácora, error 2) |
| `2026-12-03_spark_master.png` | `localhost:8080` con los dos workers en ALIVE, 1 núcleo y 2 GB cada uno |
| `2026-12-03_spark_jobs.png` | `localhost:4040`, pestaña Jobs, con los trabajos de lectura y agregación terminados |
| `2026-12-03_spark_executors.png` | `localhost:4040`, pestaña Executors, con el driver y los dos executors y sus tareas completadas |

Las dos capturas de `localhost:4040` se repiten con `prueba_conexion.py --esperar 120` (bitácora, error 3).

## Experimento de tiempos (pasos 2 y 3)

Capturas tomadas mientras corría `scripts/medir_tiempos.ps1`. Los tiempos están en `../correlaciones/`.

| Archivo | Qué demuestra |
|---|---|
| `2026-12-03_spark_stages_2workers.png` | `localhost:4040`, pestaña Stages, de una corrida con 8 particiones: la lectura JDBC se reparte en 8 tareas |
| `2026-12-03_spark_executors_2workers.png` | `localhost:4040`, pestaña Executors: el driver y los dos executors trabajando al mismo tiempo |
| `2026-12-03_spark_master_1worker.png` | `localhost:8080` en la segunda mitad del experimento: un worker en DEAD y uno en ALIVE, y las corridas anteriores con 2 núcleos |
| `2026-12-03_spark_executors_1worker.png` | `localhost:4040`, pestaña Executors: el driver y un solo executor |
