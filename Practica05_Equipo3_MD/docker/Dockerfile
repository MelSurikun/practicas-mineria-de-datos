# Práctica 05, Equipo 3. Paso 0: imagen del clúster de Spark.
#
# Parte de la imagen oficial de Apache Spark 3.5 (Java 17 y Python 3) y le agrega dos cosas:
#   1. el driver JDBC de PostgreSQL, para que Spark lea covid20a23sedi sin --packages ni internet;
#   2. numpy, pandas, pyarrow y matplotlib, porque pyspark.ml necesita numpy y la imagen no lo trae.
# El master y los dos workers usan esta misma imagen, así todos tienen las mismas bibliotecas.
#
# Se construye desde docker-compose.yml:
#   docker compose -f docker/docker-compose.yml build

ARG SPARK_TAG=3.5.3-scala2.12-java17-python3-ubuntu
FROM apache/spark:${SPARK_TAG}

USER root

ARG PG_JDBC=42.7.4
ADD --chmod=644 https://jdbc.postgresql.org/download/postgresql-${PG_JDBC}.jar /opt/spark/jars/

# Versiones fijas y compatibles con PySpark 3.5 (numpy 2 todavía da problemas con Spark 3.5).
RUN pip3 install --no-cache-dir \
        numpy==1.26.4 \
        pandas==2.1.4 \
        pyarrow==14.0.2 \
        matplotlib==3.8.4 \
        tzdata==2024.2

# La imagen oficial no pone /opt/spark/bin en el PATH, así que `spark-submit` no se encontraba
# (bitácora, error 1). matplotlib necesita una carpeta de caché con permiso de escritura.
# TZ pone la hora de México en los registros de Spark (bitácora, error 2).
ENV PATH="/opt/spark/bin:${PATH}" \
    TZ=America/Mexico_City \
    MPLCONFIGDIR=/tmp/matplotlib \
    PYTHONIOENCODING=utf-8

USER spark
