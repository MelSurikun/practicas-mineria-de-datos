# Evidencias del clúster de Spark

Salidas de la prueba de conexión Spark-PostgreSQL (paso 0) y capturas de la interfaz de Spark. Cada captura lleva la fecha en el nombre.

| Archivo | Qué demuestra |
|---|---|
| `prueba_conexion.txt` | Spark lee `olap.v_hechos` por JDBC y obtiene los mismos casos, confirmados y letalidad que la P4 |
| `tiempos_prueba.csv` | Tiempo de la lectura y de la agregación en cada corrida de la prueba, con executors y particiones |
| `AAAA-MM-DD_spark_master.png` | *Pendiente.* `localhost:8080` con los dos workers en ALIVE |
| `AAAA-MM-DD_spark_jobs.png` | *Pendiente.* `localhost:4040` con el trabajo de lectura y sus tareas |
| `AAAA-MM-DD_spark_executors.png` | *Pendiente.* `localhost:4040`, pestaña Executors, con los dos workers |
