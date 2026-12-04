"""Práctica 05, Equipo 3. Paso 1: de los cubos de la lattice a datasets de entrenamiento.

Lee ml.v_casos una sola vez por JDBC, en paralelo, y con Spark arma:
  - datos/particion/            id_caso, id_registro, conjunto y completo de los 882,022 confirmados
  - datos/d4_caso/              dataset D4: casos completos de entrenamiento, sin agregar
  - datos/prueba/               casos completos de prueba (el mismo conjunto para todos los modelos)
  - datos/d1_edad_sexo/         cubo D1, una fila por celda con n_casos, n_defunciones y n_hospitalizados
  - datos/d2_edad_sexo_comorb/  cubo D2
  - datos/d3_edad_sexo_comorb_entidad_mes/  cubo D3
  - datos/<cubo>/largo/<objetivo>/  el mismo cubo en formato largo para entrenar con pesos:
        cada celda da una fila con etiqueta = 1 y peso = positivos, y otra con etiqueta = 0 y
        peso = n_casos - positivos. Objetivos: defuncion y hospitalizacion.

Los cubos se arman con groupBy en Spark y se comparan contra las vistas ml.ds_* de PostgreSQL
(sql/01_vistas_ml.sql). Deben dar exactamente las mismas celdas.

Uso, con el clúster arriba y después de correr_p5.sql:
    docker exec spark-master spark-submit /opt/p5/scripts/datasets.py
    docker exec spark-master spark-submit /opt/p5/scripts/datasets.py --particiones 8

Salidas en evidencias/datasets/: conteos.csv, celdas.csv, d1_tasas.csv, datasets.txt y tiempos.csv.
"""

import argparse
import csv
import sys

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

import comun

COMORBILIDADES = ["diabetes", "epoc", "asma", "inmusupr", "hipertension", "otra_com",
                  "cardiovascular", "obesidad", "renal_cronica", "tabaquismo"]

CUBOS = {
    # nombre: (dimensiones, vista de PostgreSQL con el mismo cubo)
    "d1_edad_sexo": (["grupo_decenal", "hombre"], "ml.ds_d1_edad_sexo"),
    "d2_edad_sexo_comorb": (["grupo_decenal", "hombre", *COMORBILIDADES], "ml.ds_d2_edad_sexo_comorb"),
    "d3_edad_sexo_comorb_entidad_mes": (["grupo_decenal", "hombre", *COMORBILIDADES,
                                         "cve_entidad", "anio_mes"],
                                        "ml.ds_d3_edad_sexo_comorb_entidad_mes"),
}

OBJETIVOS = {"defuncion": "n_defunciones", "hospitalizacion": "n_hospitalizados"}


def armar_cubo(casos: DataFrame, dimensiones: list[str]) -> DataFrame:
    return (casos.groupBy(*dimensiones)
            .agg(F.count(F.lit(1)).cast("int").alias("n_casos"),
                 F.sum("defuncion").cast("int").alias("n_defunciones"),
                 F.sum("hospitalizado").cast("int").alias("n_hospitalizados")))


def formato_largo(cubo: DataFrame, dimensiones: list[str], medida: str) -> DataFrame:
    """Cada celda en dos filas, positivos y negativos, con su conteo como peso."""
    positivos = cubo.select(*dimensiones, F.lit(1).alias("etiqueta"),
                            F.col(medida).cast("double").alias("peso"))
    negativos = cubo.select(*dimensiones, F.lit(0).alias("etiqueta"),
                            (F.col("n_casos") - F.col(medida)).cast("double").alias("peso"))
    return positivos.unionByName(negativos).where(F.col("peso") > 0)


def guardar(df: DataFrame, *ruta: str, particiones: int | None = None) -> str:
    destino = str(comun.DATOS.joinpath(*ruta))
    if particiones:
        df = df.coalesce(particiones)
    df.write.mode("overwrite").parquet(destino)
    return destino


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--particiones", type=int, default=4)
    args = parser.parse_args()

    spark = comun.crear_sesion("datasets")
    comun.esperar_executors(spark, minimo=2, segundos=30)
    cluster = comun.describir_cluster(spark)
    crono = comun.Cronometro(script="datasets", executors=cluster["executors"],
                             particiones=args.particiones)
    print("Clúster:", cluster)

    # 1. Una sola lectura de PostgreSQL.
    with crono.etapa("lectura_jdbc_v_casos"):
        casos = comun.leer(spark, "SELECT * FROM ml.v_casos", "id_caso", args.particiones).cache()
        total = casos.count()

    completos = casos.where("completo")
    entrenamiento = completos.where(F.col("conjunto") == "entrenamiento").cache()
    prueba = completos.where(F.col("conjunto") == "prueba")

    # 2. Partición y datasets a nivel caso.
    with crono.etapa("escritura_particion_d4_prueba"):
        guardar(casos.select("id_caso", "id_registro", "conjunto", "completo"), "particion",
                particiones=1)
        guardar(entrenamiento, "d4_caso", particiones=args.particiones)
        guardar(prueba, "prueba", particiones=args.particiones)

    conteos = []
    for conjunto, df in (("entrenamiento", entrenamiento), ("prueba", prueba)):
        r = df.agg(F.count(F.lit(1)).alias("n"), F.sum("defuncion").alias("d"),
                   F.sum("hospitalizado").alias("h")).first()
        for objetivo, positivos in (("defuncion", r["d"]), ("hospitalizacion", r["h"])):
            conteos.append({"dataset": "d4_caso" if conjunto == "entrenamiento" else "prueba",
                            "conjunto": conjunto, "objetivo": objetivo, "filas": r["n"],
                            "casos": r["n"], "positivos": positivos,
                            "pct_positivos": round(100.0 * positivos / r["n"], 3)})

    # 3. Cubos en Spark, comparados con las vistas de PostgreSQL.
    celdas, diferencias = [], 0
    for nombre, (dimensiones, vista) in CUBOS.items():
        with crono.etapa(f"cubo_{nombre}"):
            cubo = armar_cubo(entrenamiento, dimensiones).cache()
            n_celdas = cubo.count()
            guardar(cubo, nombre, "celdas", particiones=1)
            for objetivo, medida in OBJETIVOS.items():
                largo = formato_largo(cubo, dimensiones, medida)
                guardar(largo, nombre, "largo", objetivo, particiones=1)
                r = largo.agg(F.count(F.lit(1)).alias("filas"), F.sum("peso").alias("casos"),
                              F.sum(F.when(F.col("etiqueta") == 1, F.col("peso"))).alias("pos")).first()
                conteos.append({"dataset": nombre, "conjunto": "entrenamiento", "objetivo": objetivo,
                                "filas": r["filas"], "casos": int(r["casos"]), "positivos": int(r["pos"]),
                                "pct_positivos": round(100.0 * r["pos"] / r["casos"], 3)})

        with crono.etapa(f"comparacion_sql_{nombre}"):
            sql = comun.leer(spark, f"SELECT * FROM {vista}")
            columnas = [*dimensiones, "n_casos", "n_defunciones", "n_hospitalizados"]
            faltan = sql.select(columnas).exceptAll(cubo.select(columnas)).count()
            sobran = cubo.select(columnas).exceptAll(sql.select(columnas)).count()
        diferencias += faltan + sobran
        celdas.append({"dataset": nombre, "dimensiones": len(dimensiones), "celdas_spark": n_celdas,
                       "celdas_sql": sql.count(), "diferencias": faltan + sobran})

        if nombre == "d1_edad_sexo":
            tasas = (cubo.withColumn("sexo", F.when(F.col("hombre") == 1, "HOMBRE").otherwise("MUJER"))
                     .withColumn("letalidad_pct", F.round(100 * F.col("n_defunciones") / F.col("n_casos"), 3))
                     .withColumn("hospitalizacion_pct",
                                 F.round(100 * F.col("n_hospitalizados") / F.col("n_casos"), 3))
                     .select("grupo_decenal", "sexo", "n_casos", "n_defunciones", "letalidad_pct",
                             "n_hospitalizados", "hospitalizacion_pct")
                     .orderBy("grupo_decenal", "sexo").collect())
        cubo.unpersist()

    # 4. Evidencias.
    salida = comun.carpeta("evidencias", "datasets")
    escribir_csv(salida / "conteos.csv", conteos)
    escribir_csv(salida / "celdas.csv", celdas)
    escribir_csv(salida / "d1_tasas.csv", [f.asDict() for f in tasas])
    crono.guardar(salida / "tiempos.csv")

    n_completos = entrenamiento.count() + prueba.count()
    lineas = [
        "Práctica 05, Equipo 3. Datasets a partir de cubos",
        f"Fecha: {comun.ahora()}",
        f"Spark {cluster['version_spark']}, {cluster['executors']} executors, "
        f"{args.particiones} particiones de lectura",
        "",
        f"Confirmados leídos de ml.v_casos: {total:,}",
        f"Completos: {n_completos:,}  (excluidos: {total - n_completos:,})",
        "",
        f"{'dataset':<34}{'celdas Spark':>14}{'celdas SQL':>12}{'diferencias':>13}",
        *[f"{c['dataset']:<34}{c['celdas_spark']:>14,}{c['celdas_sql']:>12,}{c['diferencias']:>13}"
          for c in celdas],
        "",
        f"{'dataset':<34}{'objetivo':<17}{'filas':>9}{'casos':>10}{'positivos':>11}{'%':>8}",
        *[f"{c['dataset']:<34}{c['objetivo']:<17}{c['filas']:>9,}{c['casos']:>10,}"
          f"{c['positivos']:>11,}{c['pct_positivos']:>8}" for c in conteos],
        "",
        "Tiempos (segundos):",
        *[f"  {f['etapa']}: {f['segundos']}" for f in crono.filas],
        "",
        "Resultado: " + ("los cubos de Spark son idénticos a las vistas ml.ds_* de PostgreSQL."
                         if diferencias == 0 else
                         f"hay {diferencias} celdas distintas entre Spark y PostgreSQL. Anotar en la bitácora."),
    ]
    texto = "\n".join(lineas)
    print("\n" + texto)
    (salida / "datasets.txt").write_text(texto + "\n", encoding="utf-8")

    spark.stop()
    return 0 if diferencias == 0 else 1


def escribir_csv(ruta, filas: list[dict]) -> None:
    with ruta.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)


if __name__ == "__main__":
    sys.exit(main())
