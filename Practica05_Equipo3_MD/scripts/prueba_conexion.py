"""Práctica 05, Equipo 3. Paso 0: prueba de conexión Spark-PostgreSQL.

Lee olap.v_hechos de la P4 desde el clúster, en paralelo por JDBC, y comprueba que Spark vea lo
mismo que PostgreSQL: 2,099,997 casos, 882,022 confirmados y letalidad de 1.126 %.

Uso, con el clúster arriba y parados en Practica05_Equipo3_MD:
    docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py
    docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py --particiones 8
    docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py --esperar 120

--esperar deja viva la interfaz de localhost:4040 esos segundos al terminar, para capturar las
pestañas Jobs y Executors con el trabajo ya hecho.

Salida: evidencias/spark/prueba_conexion.txt (se reemplaza) y evidencias/spark/tiempos_prueba.csv
(se acumula). Mientras corre, la interfaz del trabajo está en http://localhost:4040.
"""

import argparse
import sys
import time

from pyspark.sql import functions as F

import comun

ESPERADO = {"casos": 2099997, "confirmados": 882022, "letalidad_pct": 1.126}

# olap.v_hechos no tiene una llave numérica. Se une con la tabla de hechos para traer
# id_fact_covid (bigint) y así repartir la lectura por rangos entre las tareas.
CONSULTA = """
    SELECT f.id_fact_covid, h.casos, h.confirmados, h.defunciones_confirmados
    FROM olap.v_hechos h
    JOIN dw.fact_casos_covid f ON f.id_registro = h.id_registro
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--particiones", type=int, default=4)
    parser.add_argument("--esperar", type=int, default=0,
                        help="segundos que la interfaz de localhost:4040 sigue viva al terminar")
    args = parser.parse_args()

    spark = comun.crear_sesion("prueba de conexion")
    comun.esperar_executors(spark, minimo=2, segundos=30)
    cluster = comun.describir_cluster(spark)
    print("Clúster:", cluster)

    crono = comun.Cronometro(prueba="conexion", executors=cluster["executors"],
                             particiones=args.particiones)

    with crono.etapa("lectura_jdbc"):
        df = comun.leer(spark, CONSULTA, "id_fact_covid", args.particiones).cache()
        df.count()      # obliga a Spark a leer todo; sin esto la lectura es perezosa

    with crono.etapa("agregacion"):
        fila = df.agg(F.sum("casos").alias("casos"),
                      F.sum("confirmados").alias("confirmados"),
                      F.sum("defunciones_confirmados").alias("def_conf")).first()

    obtenido = {
        "casos": int(fila["casos"]),
        "confirmados": int(fila["confirmados"]),
        "letalidad_pct": round(100.0 * fila["def_conf"] / fila["confirmados"], 3),
    }
    particiones_reales = df.rdd.getNumPartitions()
    filas_por_particion = df.rdd.glom().map(len).collect()

    lineas = [
        "Práctica 05, Equipo 3. Prueba de conexión Spark-PostgreSQL",
        f"Fecha: {comun.ahora()}",
        f"Spark {cluster['version_spark']} en {cluster['master']}",
        f"Executors registrados: {cluster['executors']} "
        f"({cluster['nucleos_por_executor']} núcleo y {cluster['memoria_por_executor']} cada uno)",
        f"Origen: {comun.url_jdbc()} , vista olap.v_hechos",
        f"Particiones de la lectura: {particiones_reales}  (filas por partición: {filas_por_particion})",
        "",
        f"{'comprobación':<16}{'esperado':>14}{'obtenido':>14}  resultado",
    ]
    todo_ok = True
    for clave, esperado in ESPERADO.items():
        ok = obtenido[clave] == esperado
        todo_ok &= ok
        lineas.append(f"{clave:<16}{esperado:>14,}{obtenido[clave]:>14,}  {'OK' if ok else 'REVISAR'}")
    lineas += ["", "Tiempos (segundos):"]
    lineas += [f"  {f['etapa']}: {f['segundos']}" for f in crono.filas]
    lineas += ["", "Resultado: " + ("Spark lee PostgreSQL y coincide con la P4."
                                    if todo_ok else "Hay comprobaciones en REVISAR. Anotar en la bitácora.")]

    texto = "\n".join(lineas)
    print("\n" + texto)
    salida = comun.carpeta("evidencias", "spark")
    (salida / "prueba_conexion.txt").write_text(texto + "\n", encoding="utf-8")
    crono.guardar(salida / "tiempos_prueba.csv")

    if args.esperar > 0:
        print(f"\nLa interfaz sigue en http://localhost:4040 durante {args.esperar} s. "
              "Capturen Jobs y Executors.")
        time.sleep(args.esperar)
    spark.stop()
    return 0 if todo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
