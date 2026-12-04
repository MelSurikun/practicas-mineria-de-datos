# Bitácora de errores, Práctica 05

Mismo formato que en la P2, la P3 y la P4: evidencia, causa probable, solución y verificación. Cada entrada corresponde a un error real que apareció al montar el clúster, preparar los datos o entrenar los modelos.

Plantilla:

```
## Error N. <título corto>

**Parte:** <script o paso del enunciado>.

**Evidencia.** <mensaje de error o resultado inesperado, copiado tal cual>

**Causa probable.** <por qué pasó>

**Solución.** <qué se cambió>

**Verificación.** <cómo se comprobó que quedó resuelto>
```

## Error 1. El contenedor no encontraba `spark-submit`

**Parte:** paso 0, `docker/Dockerfile` y prueba de conexión.

**Evidencia.** Con el clúster arriba, `docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py` respondió:

```
OCI runtime exec failed: exec failed: unable to start container process: exec: "spark-submit": executable file not found in $PATH
```

Dentro del contenedor, `echo $PATH` dio `/opt/java/openjdk/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin`, y el programa sí existía en `/opt/spark/bin/spark-submit`.

**Causa probable.** La imagen oficial `apache/spark` instala Spark en `/opt/spark` pero no agrega `/opt/spark/bin` al `PATH`. `docker exec` busca el comando solo en el `PATH`, así que no lo encontraba.

**Solución.** Se agregó `ENV PATH="/opt/spark/bin:${PATH}"` al `Dockerfile`, se reconstruyó la imagen y se recrearon los contenedores con `docker compose ... build` y `up -d`.

**Verificación.** Después de reconstruir, `docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py` corrió completo el 3 de diciembre de 2026. Dio las tres comprobaciones en OK (2,099,997 casos, 882,022 confirmados y letalidad de 1.126 %) con 2 executors. Ver `spark/prueba_conexion.txt` y `spark/prueba_conexion.png`.

## Error 2. La hora de las evidencias salía en UTC

**Parte:** paso 0, `scripts/comun.py` y `docker/Dockerfile`.

**Evidencia.** `spark/prueba_conexion.txt` decía `Fecha: 2026-12-03 22:41:47`, y los registros de Spark en la consola decían `26/12/03 22:40:09`. La captura de la misma corrida, tomada en Windows, marca las 04:42 p. m. (16:42).

**Causa probable.** Los contenedores no tienen zona horaria configurada y usan UTC, que va seis horas adelante de la Ciudad de México. `datetime.now()` de Python y los registros de Java toman esa hora.

**Solución.** Se agregó `TZ=America/Mexico_City` y el paquete `tzdata` al `Dockerfile`. `comun.ahora()` ahora pide la hora en la zona `America/Mexico_City` de forma explícita. Las dos filas que ya estaban en `spark/tiempos_prueba.csv` se dejan como están, con la hora en UTC.

**Verificación.** Después de `build` y `up -d`, `date` dentro de `spark-master` dio `Thu Dec  3 04:59:23 PM CST 2026`, igual que Windows. `datasets/datasets.txt` dice `Fecha: 2026-12-03 17:09:31`, y los registros de Spark de esa corrida salen en la misma hora.

## Error 3. Las capturas de `localhost:4040` salían vacías

**Parte:** paso 0, capturas de la prueba de conexión.

**Evidencia.** En `2026-12-03_spark_jobs.png` la pestaña Jobs no muestra ningún trabajo (`Total Uptime: 10 s`). En `2026-12-03_spark_executors.png` solo aparece el `driver`, sin los dos executors.

**Causa probable.** Las capturas se tomaron en los primeros segundos de la aplicación, antes de que se registraran los executors y de que empezara la lectura. La interfaz de `localhost:4040` desaparece en cuanto termina el script, así que no quedaba tiempo para capturarla con el trabajo hecho.

**Solución.** Se agregó la opción `--esperar N` a `prueba_conexion.py`. Mantiene viva la interfaz N segundos después de terminar el trabajo.

**Verificación.** Las dos capturas se repitieron el 3 de diciembre de 2026 a las 17:22. Jobs muestra la lectura con 2 de sus 4 tareas corriendo en paralelo y un trabajo ya terminado. Executors muestra el driver y los dos executors con tareas completadas.
