"""Práctica 05, Equipo 3. Paso 2: exploración estadística de los confirmados en Spark.

Antes de las correlaciones, describe las variables con groupBy y agregaciones en el clúster:
  - exploracion_edad.csv       conteo, media, desviación, mínimo, cuartiles y máximo de la edad,
                               por población y por desenlace
  - exploracion_banderas.csv   para cada variable binaria: prevalencia, letalidad y hospitalización
                               con y sin ella, y la razón entre las dos (riesgo relativo)
  - exploracion_comorbilidades.csv  letalidad y hospitalización según el número de comorbilidades
  - exploracion_entidades.csv  casos, letalidad y hospitalización por entidad
  - exploracion.txt            resumen legible

El riesgo relativo explica por qué una comorbilidad rara puede tener una correlación baja aunque
quien la tiene muera varias veces más: el coeficiente phi depende también de la prevalencia.

Lee los parquet de datos/d4_caso y datos/prueba (los 876,377 confirmados completos), que dejó
datasets.py. No vuelve a consultar PostgreSQL.

Uso:
    docker exec spark-master spark-submit /opt/p5/scripts/exploracion.py
"""

import sys

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

import comun

BINARIAS = ["hombre", *comun.COMORBILIDADES, "neumonia", "hospitalizado", "uci", "intubado"]


def tasas(df: DataFrame, *grupos: str) -> DataFrame:
    return (df.groupBy(*grupos)
            .agg(F.count(F.lit(1)).alias("casos"),
                 F.sum("defuncion").alias("defunciones"),
                 F.sum("hospitalizado").alias("hospitalizados"))
            .withColumn("letalidad_pct", F.round(100 * F.col("defunciones") / F.col("casos"), 3))
            .withColumn("hospitalizacion_pct", F.round(100 * F.col("hospitalizados") / F.col("casos"), 3)))


def main() -> int:
    spark = comun.crear_sesion("exploracion")
    comun.esperar_executors(spark, minimo=2, segundos=30)
    cluster = comun.describir_cluster(spark)
    crono = comun.Cronometro(script="exploracion", executors=cluster["executors"], poblacion="todas")

    with crono.etapa("lectura_parquet"):
        casos = (spark.read.parquet(str(comun.DATOS / "d4_caso"))
                 .unionByName(spark.read.parquet(str(comun.DATOS / "prueba")))
                 .select("edad_anios", "cve_entidad", "nombre_entidad", "num_comorbilidades",
                         *BINARIAS, "defuncion")
                 .cache())
        total = casos.count()

    # 1. Edad
    filas_edad = []
    with crono.etapa("edad"):
        for poblacion, condicion in comun.POBLACIONES.items():
            df = casos.where(condicion)
            for desenlace, filtro in (("todos", "true"), ("fallecio", "defuncion = 1"),
                                      ("sobrevivio", "defuncion = 0")):
                r = (df.where(filtro)
                     .agg(F.count(F.lit(1)).alias("n"), F.avg("edad_anios").alias("media"),
                          F.stddev("edad_anios").alias("desviacion"), F.min("edad_anios").alias("minimo"),
                          F.percentile_approx("edad_anios", [0.25, 0.5, 0.75], 10000).alias("q"),
                          F.max("edad_anios").alias("maximo"))
                     .first())
                filas_edad.append({"poblacion": poblacion, "desenlace": desenlace, "n": r["n"],
                                   "media": round(r["media"], 2), "desviacion": round(r["desviacion"], 2),
                                   "minimo": r["minimo"], "q1": r["q"][0], "mediana": r["q"][1],
                                   "q3": r["q"][2], "maximo": r["maximo"]})

    # 2. Banderas: una sola pasada con todas las sumas condicionales.
    filas_banderas = []
    with crono.etapa("banderas"):
        for poblacion, condicion in comun.POBLACIONES.items():
            df = casos.where(condicion)
            expresiones = [F.count(F.lit(1)).alias("n")]
            for b in BINARIAS:
                for valor in (1, 0):
                    s = f"{b}_{valor}"
                    expresiones += [
                        F.sum(F.when(F.col(b) == valor, 1).otherwise(0)).alias(f"n_{s}"),
                        F.sum(F.when(F.col(b) == valor, F.col("defuncion")).otherwise(0)).alias(f"d_{s}"),
                        F.sum(F.when(F.col(b) == valor, F.col("hospitalizado")).otherwise(0)).alias(f"h_{s}"),
                    ]
            r = df.agg(*expresiones).first()
            for b in BINARIAS:
                n1, n0 = r[f"n_{b}_1"], r[f"n_{b}_0"]
                let1 = 100 * r[f"d_{b}_1"] / n1 if n1 else None
                let0 = 100 * r[f"d_{b}_0"] / n0 if n0 else None
                hos1 = 100 * r[f"h_{b}_1"] / n1 if n1 else None
                hos0 = 100 * r[f"h_{b}_0"] / n0 if n0 else None
                filas_banderas.append({
                    "poblacion": poblacion, "variable": b, "papel": comun.VARIABLES[b],
                    "con": n1, "prevalencia_pct": round(100 * n1 / r["n"], 3),
                    "letalidad_con_pct": redondear(let1), "letalidad_sin_pct": redondear(let0),
                    "rr_letalidad": redondear(let1 / let0 if let1 is not None and let0 else None, 2),
                    "hospitalizacion_con_pct": redondear(hos1), "hospitalizacion_sin_pct": redondear(hos0),
                    "rr_hospitalizacion": redondear(hos1 / hos0 if hos1 is not None and hos0 else None, 2),
                })

    # 3. Número de comorbilidades y 4. entidades.
    with crono.etapa("comorbilidades_y_entidades"):
        grupo = F.when(F.col("num_comorbilidades") >= 3, "3 o más").otherwise(
            F.col("num_comorbilidades").cast("string"))
        filas_num = [f.asDict() for f in tasas(casos.withColumn("num_comorbilidades", grupo),
                                                "num_comorbilidades")
                     .orderBy("num_comorbilidades").collect()]
        filas_ent = [f.asDict() for f in tasas(casos, "cve_entidad", "nombre_entidad")
                     .orderBy("cve_entidad").collect()]

    salida = comun.carpeta("evidencias", "correlaciones")
    comun.escribir_csv(salida / "exploracion_edad.csv", filas_edad)
    comun.escribir_csv(salida / "exploracion_banderas.csv", filas_banderas)
    comun.escribir_csv(salida / "exploracion_comorbilidades.csv", filas_num)
    comun.escribir_csv(salida / "exploracion_entidades.csv", filas_ent)
    crono.guardar(salida / "tiempos_exploracion.csv")

    nacional = [f for f in filas_banderas if f["poblacion"] == "nacional"]
    nacional.sort(key=lambda f: -(f["rr_letalidad"] or 0))
    edad = {(f["poblacion"], f["desenlace"]): f for f in filas_edad}
    ent = sorted(filas_ent, key=lambda f: -f["casos"])[:5]
    lineas = [
        "Práctica 05, Equipo 3. Exploración estadística en Spark",
        f"Fecha: {comun.ahora()}",
        f"Spark {cluster['version_spark']}, {cluster['executors']} executors",
        f"Confirmados completos: {total:,}",
        "",
        "Edad (mediana) por desenlace:",
        *[f"  {p:<10} fallecidos {edad[(p, 'fallecio')]['mediana']} años, "
          f"sobrevivientes {edad[(p, 'sobrevivio')]['mediana']} años"
          for p in comun.POBLACIONES],
        "",
        "Banderas, nacional, ordenadas por riesgo relativo de defunción:",
        f"  {'variable':<16}{'prevalencia %':>14}{'let. con %':>12}{'let. sin %':>12}{'RR':>7}",
        *[f"  {f['variable']:<16}{como_texto(f['prevalencia_pct']):>14}{como_texto(f['letalidad_con_pct']):>12}"
          f"{como_texto(f['letalidad_sin_pct']):>12}{como_texto(f['rr_letalidad']):>7}" for f in nacional],
        "",
        "Letalidad por número de comorbilidades:",
        *[f"  {f['num_comorbilidades']:<8}{f['casos']:>10,} casos  {f['letalidad_pct']}%" for f in filas_num],
        "",
        "Las cinco entidades con más confirmados:",
        *[f"  {f['nombre_entidad']:<22}{f['casos']:>9,} casos  letalidad {f['letalidad_pct']}%  "
          f"hospitalización {f['hospitalizacion_pct']}%" for f in ent],
        "",
        "Tiempos (segundos):",
        *[f"  {f['etapa']}: {f['segundos']}" for f in crono.filas],
    ]
    texto = "\n".join(lineas)
    print("\n" + texto)
    (salida / "exploracion.txt").write_text(texto + "\n", encoding="utf-8")

    spark.stop()
    return 0


def como_texto(valor) -> str:
    return "n/d" if valor is None else str(valor)


def redondear(valor, cifras: int = 3):
    return None if valor is None else round(valor, cifras)


if __name__ == "__main__":
    sys.exit(main())
