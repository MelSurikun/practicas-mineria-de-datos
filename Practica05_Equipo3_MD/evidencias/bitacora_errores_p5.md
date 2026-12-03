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

**Verificación.** *Pendiente.* `docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py` debe arrancar y terminar con las tres comprobaciones en OK.
