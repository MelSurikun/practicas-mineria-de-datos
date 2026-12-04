"""Práctica 05, Equipo 3. Paso 6: evaluación de los modelos sobre el mismo conjunto de prueba.

Aplica cada modelo guardado por entrenar.py a los 175,840 casos de prueba (datos/prueba). Son los
mismos casos para todos los modelos y ninguno se usó para entrenar ni para ajustar la preparación.

Métricas de cada modelo (clase positiva = falleció o se hospitalizó):
  Accuracy       proporción de aciertos
  Precision      de los casos que el modelo marcó como positivos, cuántos lo eran
  Recall         de los positivos reales, cuántos encontró (sensibilidad)
  F1             media armónica de Precision y Recall
  Especificidad  de los negativos reales, cuántos dejó pasar como negativos
  AUC ROC        qué tan bien ordena a los positivos por encima de los negativos, sin umbral (0.5 = azar)
  AUC PR         área bajo la curva Precision-Recall, más exigente cuando los positivos son pocos
Con los pesos balanceados del entrenamiento, el umbral de 0.5 equivale a marcar como positivo a quien
tenga una probabilidad mayor que la tasa base (1.1 % en defunción).

Dos líneas base, para que las métricas tengan contra qué compararse:
  siempre_negativo  dice «no» a todos. Muestra por qué el Accuracy engaña con clases desbalanceadas.
  tasa_del_cubo     usa como probabilidad la tasa observada de la celda del cubo (D1 a D3) en
                    entrenamiento. Es el cubo usado directamente como modelo, sin aprender nada.

Riesgo estimado. Los pesos por clase inflan la probabilidad que da el modelo. Para el riesgo de
ml.riesgo_por_celda y de los perfiles se corrige con la tasa base:
    p = q·w0 / (q·w0 + (1 − q)·w1)
donde q es la probabilidad del modelo y w1, w0 los pesos de cada clase. La corrección no cambia el
orden de los casos, así que no cambia el AUC. La tabla calibracion.csv compara el riesgo corregido con
lo observado en la prueba.

Importancia por dimensión (edad, sexo, comorbilidad, espacio y tiempo):
  árboles               featureImportances de Spark, sumadas por dimensión (ya suman 1)
  regresión logística   |coeficiente| sobre el vector escalado, sumado por dimensión y dividido entre el
                        total. Es una aproximación: una dimensión con muchas columnas (32 entidades)
                        tiende a sumar más.

Uso, con el clúster arriba y después de entrenar.py:
    docker exec spark-master spark-submit /opt/p5/scripts/evaluar.py
    docker exec spark-master spark-submit /opt/p5/scripts/evaluar.py --sin-tablas
--sin-tablas no escribe ml.metricas_modelo ni ml.riesgo_por_celda.
Si faltan modelos (por ejemplo, después de entrenar un solo dataset para una demostración), evalúa los
que hay y solo muestra el resumen: no reescribe evidencias/modelos/ ni las tablas de ml, que son de la
corrida completa.

Salidas en evidencias/modelos/ (y las tablas ml.metricas_modelo y ml.riesgo_por_celda, para Metabase):
  metricas.csv              una fila por modelo y línea base, con la matriz de confusión y la importancia
  matrices_confusion.csv    la matriz de cada modelo en formato largo
  importancia_dimension.csv, importancia_variables.csv, coeficientes_regresion.csv
  calibracion.csv           riesgo estimado contra tasa observada, por deciles de riesgo
  curvas_roc.csv            puntos de la curva ROC de cada modelo, para las figuras
  riesgo_por_celda.csv      el riesgo por celda del mejor modelo de cada objetivo
  perfiles.csv              probabilidad de cinco perfiles de ejemplo (para el LLM, paso 7)
  evaluacion.txt            resumen legible
  tiempos_evaluacion.csv    segundos de cada etapa (se acumula)
"""

import argparse
import csv
import math
import sys

import numpy as np
import pandas as pd
from pyspark.ml import PipelineModel
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.functions import vector_to_array
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql import types as T

import comun
import entrenar
import preparacion as prep

DIMENSIONES = prep.DIMENSIONES
CUBOS = [d for d in prep.DATASETS if d != "d4_caso"]
DIMENSIONES_CUBO = {
    "d1_edad_sexo": ["grupo_decenal", "hombre"],
    "d2_edad_sexo_comorb": ["grupo_decenal", "hombre", *comun.COMORBILIDADES],
    "d3_edad_sexo_comorb_entidad_mes": ["grupo_decenal", "hombre", *comun.COMORBILIDADES, "cve_entidad", "anio_mes"],
}
MEDIDA_CUBO = {"defuncion": "n_defunciones", "hospitalizacion": "n_hospitalizados"}

# Perfiles de ejemplo para el LLM (paso 7). Son combinaciones de variables, no personas reales.
PERFILES = [
    {"perfil": "P1", "edad_anios": 34, "hombre": 0, "cve_entidad": 9, "anio_mes": "2022-01", "comorbilidades": []},
    {"perfil": "P2", "edad_anios": 58, "hombre": 1, "cve_entidad": 19, "anio_mes": "2022-02",
     "comorbilidades": ["diabetes", "obesidad"]},
    {"perfil": "P3", "edad_anios": 71, "hombre": 0, "cve_entidad": 15, "anio_mes": "2022-01",
     "comorbilidades": ["hipertension"]},
    {"perfil": "P4", "edad_anios": 80, "hombre": 1, "cve_entidad": 14, "anio_mes": "2023-01",
     "comorbilidades": ["diabetes", "hipertension", "renal_cronica"]},
    {"perfil": "P5", "edad_anios": 6, "hombre": 1, "cve_entidad": 21, "anio_mes": "2022-01", "comorbilidades": ["asma"]},
]


# ---------------------------------------------------------------- métricas

def metricas(vp: int, fp: int, vn: int, fn: int) -> dict:
    n = vp + fp + vn + fn
    precision = vp / (vp + fp) if vp + fp else None      # sin positivos marcados no está definida
    recall = vp / (vp + fn) if vp + fn else None
    if precision is None or recall is None or precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)
    return {"vp": vp, "fp": fp, "vn": vn, "fn": fn,
            "accuracy": (vp + vn) / n, "precision": precision, "recall": recall, "f1": f1,
            "especificidad": vn / (vn + fp) if vn + fp else None,
            "marcados_pct": 100 * (vp + fp) / n}


def confusion(df: DataFrame) -> dict:
    """VP, FP, VN y FN contados en el clúster (columnas etiqueta y prediccion)."""
    cuenta = {(int(r["etiqueta"]), int(r["prediccion"])): r["n"]
              for r in df.groupBy("etiqueta", "prediccion").agg(F.count(F.lit(1)).alias("n")).collect()}
    return metricas(cuenta.get((1, 1), 0), cuenta.get((0, 1), 0), cuenta.get((0, 0), 0), cuenta.get((1, 0), 0))


def auc_spark(df: DataFrame, columna: str) -> dict:
    """AUC ROC y AUC PR con el evaluador de Spark. La columna puede ser la probabilidad del positivo."""
    resultado = {}
    for nombre, metrica in (("auc_roc", "areaUnderROC"), ("auc_pr", "areaUnderPR")):
        evaluador = BinaryClassificationEvaluator(rawPredictionCol=columna, labelCol="etiqueta",
                                                  metricName=metrica)
        resultado[nombre] = evaluador.evaluate(df)
    return resultado


def auc_numpy(prob: np.ndarray, etiqueta: np.ndarray) -> float:
    """AUC ROC por rangos (Mann-Whitney), con empates promediados. Sirve para validar a Spark."""
    rangos = pd.Series(prob).rank(method="average").to_numpy()
    p = etiqueta.sum()
    n = len(etiqueta) - p
    return float((rangos[etiqueta == 1].sum() - p * (p + 1) / 2) / (p * n))


def curva_roc(prob: np.ndarray, etiqueta: np.ndarray, puntos: int = 200) -> list[tuple[float, float]]:
    """Puntos (FPR, TPR) en cada umbral distinto, reducidos a unos `puntos` para las figuras."""
    orden = np.argsort(-prob, kind="mergesort")
    prob, etiqueta = prob[orden], etiqueta[orden]
    cortes = np.r_[np.where(np.diff(prob))[0], len(prob) - 1]
    vp = np.cumsum(etiqueta)[cortes]
    fp = (cortes + 1) - vp
    tpr = np.r_[0, vp / etiqueta.sum()]
    fpr = np.r_[0, fp / (len(etiqueta) - etiqueta.sum())]
    if len(fpr) > puntos:
        elegidos = np.unique(np.r_[np.linspace(0, len(fpr) - 1, puntos).astype(int), len(fpr) - 1])
        fpr, tpr = fpr[elegidos], tpr[elegidos]
    return list(zip(fpr.round(5), tpr.round(5)))


def calibracion(riesgo: np.ndarray, etiqueta: np.ndarray) -> list[dict]:
    """Deciles del riesgo estimado: riesgo promedio contra tasa observada en cada decil."""
    decil = pd.qcut(pd.Series(riesgo).rank(method="first"), 10, labels=False) + 1
    tabla = (pd.DataFrame({"decil": decil, "riesgo": riesgo, "etiqueta": etiqueta})
             .groupby("decil").agg(casos=("etiqueta", "size"), positivos=("etiqueta", "sum"),
                                   riesgo_estimado=("riesgo", "mean")).reset_index())
    return [{"decil": int(r.decil), "casos": int(r.casos), "positivos": int(r.positivos),
             "riesgo_estimado_pct": round(100 * r.riesgo_estimado, 3),
             "tasa_observada_pct": round(100 * r.positivos / r.casos, 3)} for r in tabla.itertuples()]


def redondear(valor, cifras: int = 4):
    return None if valor is None or (isinstance(valor, float) and math.isnan(valor)) else round(valor, cifras)


# ---------------------------------------------------------------- importancia

def importancia(modelo_final, columnas: list[dict], desviaciones: np.ndarray, nombre: str) -> tuple[list, dict, list]:
    """Valor por columna del vector, participación por dimensión y, en la logística, los coeficientes."""
    if nombre == "regresion_logistica":
        valores = modelo_final.coefficients.toArray()
        pesos = np.abs(valores)
    else:
        valores = modelo_final.featureImportances.toArray()
        pesos = valores
    total = pesos.sum() or 1.0
    por_variable = [{**c, "valor": round(float(v), 6), "participacion": round(float(w / total), 6)}
                    for c, v, w in zip(columnas, valores, pesos)]
    por_dimension = {d: round(float(sum(w for c, w in zip(columnas, pesos) if c["dimension"] == d) / total), 4)
                     for d in DIMENSIONES if any(c["dimension"] == d for c in columnas)}
    coeficientes = []
    if nombre == "regresion_logistica":
        # Sobre el vector escalado, el coeficiente es por desviación estándar. Entre la desviación da
        # el cambio en el logaritmo de los momios por unidad original (por año, o de 0 a 1 en una bandera).
        coeficientes.append({"columna": "intercepto", "variable": "", "dimension": "",
                             "coef_escalado": round(float(modelo_final.intercept), 6), "desviacion": "",
                             "coef_original": round(float(modelo_final.intercept), 6), "razon_momios": ""})
        for c, b, s in zip(columnas, valores, desviaciones):
            original = b / s if s else 0.0
            coeficientes.append({"columna": c["columna"], "variable": c["variable"], "dimension": c["dimension"],
                                 "coef_escalado": round(float(b), 6), "desviacion": round(float(s), 6),
                                 "coef_original": round(float(original), 6),
                                 "razon_momios": round(math.exp(original), 4) if abs(original) < 50 else ""})
    return por_variable, por_dimension, coeficientes


# ---------------------------------------------------------------- riesgo por celda

def con_grupos(df: DataFrame) -> DataFrame:
    """Columnas con las que se agrupa el riesgo por celda en el dashboard."""
    return (df.withColumn("sexo", F.when(F.col("hombre") == 1, "HOMBRE").otherwise("MUJER"))
              .withColumn("comorbilidades", F.when(F.col("num_comorbilidades") >= 3, "3 o más")
                          .otherwise(F.col("num_comorbilidades").cast("string"))))


COLUMNAS_CELDA = ["grupo_decenal", "sexo", "comorbilidades", "cve_entidad", "nombre_entidad"]


def riesgo_por_celda(pred: DataFrame, objetivo: str, dataset: str, modelo: str) -> DataFrame:
    return (pred.groupBy(*COLUMNAS_CELDA)
            .agg(F.count(F.lit(1)).cast("int").alias("casos"), F.sum("etiqueta").cast("int").alias("positivos"),
                 F.avg("riesgo").alias("riesgo"))
            .select(F.lit(objetivo).alias("objetivo"), F.lit(dataset).alias("dataset"), F.lit(modelo).alias("modelo"),
                    "grupo_decenal", "sexo", "comorbilidades", F.col("cve_entidad").cast("int").alias("cve_entidad"),
                    "nombre_entidad", "casos", "positivos",
                    F.round(100 * F.col("positivos") / F.col("casos"), 3).alias("tasa_observada_pct"),
                    F.round(100 * F.col("riesgo"), 3).alias("riesgo_estimado_pct")))


# ---------------------------------------------------------------- principal

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sin-tablas", action="store_true",
                        help="no escribe ml.metricas_modelo ni ml.riesgo_por_celda")
    args = parser.parse_args()

    prep.revisar_datos()
    disponibles = [(o, d, m) for o in prep.OBJETIVOS for d in prep.DATASETS for m in entrenar.MODELOS
                   if (comun.DATOS / "modelos" / o / d / m / "metadata").exists()]
    if not disponibles:
        raise SystemExit("No hay modelos guardados en datos/modelos/. Corran primero:\n"
                         "    docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py")
    faltan = 2 * len(prep.DATASETS) * len(entrenar.MODELOS) - len(disponibles)
    if faltan:
        print(f"Aviso: faltan {faltan} de los 24 modelos. Se evalúan los {len(disponibles)} que existen, "
              "solo en pantalla.")

    spark = comun.crear_sesion("evaluacion")
    spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")   # toPandas más rápido
    comun.esperar_executors(spark, minimo=2, segundos=30)
    cluster = comun.describir_cluster(spark)
    print("Clúster:", cluster)
    crono = comun.Cronometro(script="evaluar", executors=cluster["executors"],
                             objetivo="todos", dataset="todos", modelo="todos")

    segundos_entrenamiento = {}
    ruta_parametros = comun.EVIDENCIAS / "modelos" / "parametros.csv"
    if ruta_parametros.exists():
        with ruta_parametros.open(encoding="utf-8") as f:
            segundos_entrenamiento = {(r["objetivo"], r["dataset"], r["modelo"]): float(r["segundos_entrenamiento"])
                                      for r in csv.DictReader(f)}

    with crono.etapa("lectura_prueba"):
        prueba = con_grupos(prep.leer_casos(spark, "prueba")).cache()
        n_prueba = prueba.count()
        nombres_entidad = {r["cve_entidad"]: r["nombre_entidad"]
                           for r in prueba.select("cve_entidad", "nombre_entidad").distinct().collect()}

    filas, imp_dim, imp_var, coefs, roc, calib, celdas, validacion = [], [], [], [], [], [], [], []
    for objetivo, columna in prep.OBJETIVOS.items():
        print(f"\n== {objetivo}")
        casos = prueba.withColumn("etiqueta", F.col(columna).cast("int"))
        with crono.etapa("tasa_base", objetivo=objetivo):
            pesos = prep.pesos_clase(prep.leer_entrenamiento(spark, "d4_caso", objetivo))
        tasa_base = pesos["positivos"] / pesos["n"]
        w1, w0 = pesos["peso_positivo"], pesos["peso_negativo"]
        comun_fila = {"objetivo": objetivo, "casos_prueba": n_prueba}

        # Línea base 1: siempre negativo.
        base = casos.withColumn("prediccion", F.lit(0)).withColumn("p", F.lit(0.0))
        m = confusion(base)
        filas.append({**comun_fila, "dataset": "ninguno", "modelo": "siempre_negativo", "tipo": "linea_base",
                      "umbral": "ninguno: dice no a todos", **m, "auc_roc": 0.5, "auc_pr": None,
                      "riesgo_promedio_pct": 0.0})

        # Línea base 2: la tasa de la celda del cubo en entrenamiento.
        for dataset in CUBOS:
            dims = DIMENSIONES_CUBO[dataset]
            with crono.etapa("tasa_del_cubo", objetivo=objetivo, dataset=dataset):
                celdas_cubo = (spark.read.parquet(str(comun.DATOS / dataset / "celdas"))
                               .select(*dims, (F.col(MEDIDA_CUBO[objetivo]) / F.col("n_casos")).alias("tasa_celda")))
                pred = (casos.join(celdas_cubo, on=dims, how="left")
                        .withColumn("sin_celda", F.col("tasa_celda").isNull())
                        .withColumn("p", F.coalesce("tasa_celda", F.lit(tasa_base)))
                        .withColumn("prediccion", (F.col("p") > tasa_base).cast("int"))
                        .cache())
                m = {**confusion(pred), **auc_spark(pred, "p")}
                sin_celda = pred.where("sin_celda").count()
                riesgo_prom = pred.agg(F.avg("p")).first()[0]
                pred.unpersist()
            filas.append({**comun_fila, "dataset": dataset, "modelo": "tasa_del_cubo", "tipo": "linea_base",
                          "umbral": f"tasa de la celda > tasa base; {sin_celda} casos sin celda",
                          **m, "riesgo_promedio_pct": 100 * riesgo_prom})

        # Los modelos.
        for (o, dataset, modelo) in [x for x in disponibles if x[0] == objetivo]:
            contexto = {"objetivo": objetivo, "dataset": dataset, "modelo": modelo}
            with crono.etapa("prediccion_y_metricas", **contexto):
                tuberia = PipelineModel.load(entrenar.ruta_modelo(objetivo, dataset, modelo))
                transformado = tuberia.transform(casos)
                q = vector_to_array("probability")[1]
                pred = (transformado
                        .select("etiqueta", F.col("prediction").cast("int").alias("prediccion"), q.alias("p"),
                                (q * w0 / (q * w0 + (1 - q) * w1)).alias("riesgo"), *COLUMNAS_CELDA)
                        .cache())
                m = {**confusion(pred), **auc_spark(pred, "p")}
                local = pred.select("p", "riesgo", "etiqueta").toPandas()
            prob, riesgo, etiqueta = (local.p.to_numpy(), local.riesgo.to_numpy(), local.etiqueta.to_numpy())
            validacion.append({**contexto, "auc_spark": m["auc_roc"], "auc_numpy": auc_numpy(prob, etiqueta)})

            columnas = prep.columnas_del_vector(transformado, dataset)
            desviaciones = tuberia.stages[-2].std.toArray()
            por_variable, por_dimension, coeficientes = importancia(tuberia.stages[-1], columnas, desviaciones, modelo)
            imp_var += [{**contexto, **v} for v in por_variable]
            imp_dim += [{**contexto, "dimension": d, "importancia": v,
                         "metodo": "coeficientes" if modelo == "regresion_logistica" else "featureImportances"}
                        for d, v in por_dimension.items()]
            coefs += [{**contexto, **c} for c in coeficientes]
            roc += [{**contexto, "fpr": x, "tpr": y} for x, y in curva_roc(prob, etiqueta)]
            calib += [{**contexto, **c} for c in calibracion(riesgo, etiqueta)]

            with crono.etapa("riesgo_por_celda", **contexto):
                celdas.append(riesgo_por_celda(pred, objetivo, dataset, modelo).toPandas())
            pred.unpersist()
            filas.append({**comun_fila, "dataset": dataset, "modelo": modelo, "tipo": "modelo",
                          "umbral": "0.5 con pesos balanceados", **m,
                          "riesgo_promedio_pct": 100 * float(riesgo.mean()),
                          "segundos_entrenamiento": segundos_entrenamiento.get((objetivo, dataset, modelo)),
                          **{f"imp_{d}": por_dimension.get(d) for d in DIMENSIONES}})
            print(f"  {dataset:<34}{modelo:<21} AUC {m['auc_roc']:.4f}  Recall {m['recall']:.3f}  "
                  f"Precision {m['precision'] or 0:.3f}  F1 {m['f1']:.3f}")

        # Tasa observada en la prueba (para comparar con el riesgo promedio).
        observada = casos.agg(F.avg("etiqueta")).first()[0]
        for f in filas:
            if f["objetivo"] == objetivo:
                f["tasa_observada_pct"] = 100 * observada

    # ------------------------------------------------------------ mejor modelo y perfiles
    mejores = {}
    for objetivo in prep.OBJETIVOS:
        candidatos = [f for f in filas if f["objetivo"] == objetivo and f["tipo"] == "modelo"]
        if candidatos:
            mejores[objetivo] = max(candidatos, key=lambda f: f["auc_roc"])
    for f in filas:
        f["mejor_auc"] = mejores.get(f["objetivo"]) is f

    with crono.etapa("perfiles"):
        perfiles = evaluar_perfiles(spark, mejores, prueba, nombres_entidad)

    # ------------------------------------------------------------ salidas
    columnas_metricas = ["objetivo", "dataset", "modelo", "tipo", "mejor_auc", "umbral", "casos_prueba", "vp", "fp",
                         "vn", "fn", "accuracy", "precision", "recall", "f1", "especificidad", "auc_roc", "auc_pr",
                         "marcados_pct", "riesgo_promedio_pct", "tasa_observada_pct", "segundos_entrenamiento",
                         *[f"imp_{d}" for d in DIMENSIONES]]
    metricas_finales = []
    for f in filas:
        fila = {c: f.get(c) for c in columnas_metricas}
        for c in ("accuracy", "precision", "recall", "f1", "especificidad", "auc_roc", "auc_pr"):
            fila[c] = redondear(fila[c], 5)
        for c in ("marcados_pct", "riesgo_promedio_pct", "tasa_observada_pct"):
            fila[c] = redondear(fila[c], 3)
        for c in ("auc_roc", "segundos_entrenamiento", *[f"imp_{d}" for d in DIMENSIONES]):
            fila[c] = None if fila[c] is None else float(fila[c])
        fila["fecha"] = comun.ahora()
        metricas_finales.append(fila)

    if faltan:
        # Como correlaciones.py --solo-tiempos: una corrida parcial no reemplaza lo de la corrida completa.
        print("\n" + resumen(metricas_finales, mejores, perfiles, validacion, imp_dim, cluster, n_prueba, crono))
        print(f"\nCorrida parcial ({len(disponibles)} de 24 modelos): no se reescribe evidencias/modelos/ ni las "
              "tablas de ml. Para eso hay que entrenar los 24 con entrenar.py y volver a correr evaluar.py.")
        spark.stop()
        return 0

    salida = comun.carpeta("evidencias", "modelos")
    comun.escribir_csv(salida / "metricas.csv", metricas_finales)
    comun.escribir_csv(salida / "matrices_confusion.csv", [
        {"objetivo": f["objetivo"], "dataset": f["dataset"], "modelo": f["modelo"], "real": real,
         "predicho": predicho, "casos": f[clave]}
        for f in filas for real, predicho, clave in
        (("positivo", "positivo", "vp"), ("positivo", "negativo", "fn"),
         ("negativo", "positivo", "fp"), ("negativo", "negativo", "vn"))])
    comun.escribir_csv(salida / "importancia_dimension.csv", imp_dim)
    comun.escribir_csv(salida / "importancia_variables.csv", imp_var)
    if coefs:
        comun.escribir_csv(salida / "coeficientes_regresion.csv", coefs)
    comun.escribir_csv(salida / "calibracion.csv", calib)
    comun.escribir_csv(salida / "curvas_roc.csv", roc)
    comun.escribir_csv(salida / "validacion_auc.csv", [
        {**v, "auc_spark": round(v["auc_spark"], 6), "auc_numpy": round(v["auc_numpy"], 6),
         "diferencia": f"{abs(v['auc_spark'] - v['auc_numpy']):.2e}"} for v in validacion])
    comun.escribir_csv(salida / "perfiles.csv", perfiles)

    todas_celdas = pd.concat(celdas, ignore_index=True)
    del_mejor = pd.concat([todas_celdas[(todas_celdas.objetivo == o) & (todas_celdas.dataset == f["dataset"])
                                        & (todas_celdas.modelo == f["modelo"])] for o, f in mejores.items()])
    # 100+ va al final y no entre 10-19 y 20-29, como lo pondría el orden alfabético.
    del_mejor["orden_grupo"] = del_mejor.grupo_decenal.map(lambda g: (g == "100+", g))
    del_mejor = (del_mejor.sort_values(["objetivo", "cve_entidad", "orden_grupo", "sexo", "comorbilidades"])
                 .drop(columns="orden_grupo"))
    del_mejor.to_csv(salida / "riesgo_por_celda.csv", index=False, encoding="utf-8")

    if not args.sin_tablas:
        with crono.etapa("escritura_tablas"):
            comun.escribir_tabla(spark.createDataFrame(metricas_finales, esquema_metricas(columnas_metricas)),
                                 "ml.metricas_modelo")
            comun.escribir_tabla(spark.createDataFrame(todas_celdas), "ml.riesgo_por_celda")
        print("Tablas ml.metricas_modelo y ml.riesgo_por_celda actualizadas.")
    crono.guardar(salida / "tiempos_evaluacion.csv")

    texto = resumen(metricas_finales, mejores, perfiles, validacion, imp_dim, cluster, n_prueba, crono)
    print("\n" + texto)
    (salida / "evaluacion.txt").write_text(texto + "\n", encoding="utf-8")
    spark.stop()
    return 0


def esquema_metricas(columnas: list[str]) -> T.StructType:
    texto = {"objetivo", "dataset", "modelo", "tipo", "umbral", "fecha"}
    enteros = {"casos_prueba", "vp", "fp", "vn", "fn"}
    campos = []
    for c in [*columnas, "fecha"]:
        tipo = (T.StringType() if c in texto else T.IntegerType() if c in enteros
                else T.BooleanType() if c == "mejor_auc" else T.DoubleType())
        campos.append(T.StructField(c, tipo))
    return T.StructType(campos)


def evaluar_perfiles(spark, mejores: dict, prueba: DataFrame, nombres_entidad: dict) -> list[dict]:
    """Probabilidad de cada perfil con el mejor modelo de cada objetivo, y la tasa observada en la
    prueba de los casos con el mismo grupo de edad, sexo y comorbilidades (la celda de D2)."""
    filas_perfil = []
    for p in PERFILES:
        grupo = "100+" if p["edad_anios"] >= 100 else f"{p['edad_anios'] // 10 * 10:02d}-{p['edad_anios'] // 10 * 10 + 9:02d}"
        fila = {"perfil": p["perfil"], "edad_anios": p["edad_anios"], "grupo_decenal": grupo, "hombre": p["hombre"],
                **{c: int(c in p["comorbilidades"]) for c in comun.COMORBILIDADES},
                "cve_entidad": p["cve_entidad"], "anio_mes": p["anio_mes"]}
        filas_perfil.append(fila)
    esquema = T.StructType([T.StructField("perfil", T.StringType()), T.StructField("edad_anios", T.ShortType()),
                            T.StructField("grupo_decenal", T.StringType()), T.StructField("hombre", T.ShortType()),
                            *[T.StructField(c, T.ShortType()) for c in comun.COMORBILIDADES],
                            T.StructField("cve_entidad", T.ShortType()), T.StructField("anio_mes", T.StringType())])
    perfiles = spark.createDataFrame(filas_perfil, esquema)

    resultado = []
    for objetivo, mejor in mejores.items():
        columna = prep.OBJETIVOS[objetivo]
        pesos = prep.pesos_clase(prep.leer_entrenamiento(spark, "d4_caso", objetivo))
        w1, w0 = pesos["peso_positivo"], pesos["peso_negativo"]
        tuberia = PipelineModel.load(entrenar.ruta_modelo(objetivo, mejor["dataset"], mejor["modelo"]))
        q = vector_to_array("probability")[1]
        probas = {r["perfil"]: (r["q"], r["riesgo"]) for r in tuberia.transform(perfiles)
                  .select("perfil", q.alias("q"), (q * w0 / (q * w0 + (1 - q) * w1)).alias("riesgo")).collect()}
        for p, fila in zip(PERFILES, filas_perfil):
            condicion = (F.col("grupo_decenal") == fila["grupo_decenal"]) & (F.col("hombre") == fila["hombre"])
            for c in comun.COMORBILIDADES:
                condicion &= F.col(c) == fila[c]
            parecidos = prueba.where(condicion).agg(F.count(F.lit(1)).alias("n"),
                                                    F.sum(columna).alias("pos")).first()
            q_perfil, riesgo = probas[p["perfil"]]
            resultado.append({
                "objetivo": objetivo, "dataset": mejor["dataset"], "modelo": mejor["modelo"], "perfil": p["perfil"],
                "edad_anios": p["edad_anios"], "sexo": "HOMBRE" if p["hombre"] else "MUJER",
                "comorbilidades": ", ".join(p["comorbilidades"]) or "ninguna",
                "entidad": nombres_entidad.get(p["cve_entidad"], str(p["cve_entidad"])), "anio_mes": p["anio_mes"],
                "probabilidad_modelo_pct": round(100 * q_perfil, 2), "riesgo_estimado_pct": round(100 * riesgo, 3),
                "casos_parecidos_prueba": parecidos["n"], "positivos_parecidos_prueba": int(parecidos["pos"] or 0),
                "tasa_parecidos_pct": round(100 * (parecidos["pos"] or 0) / parecidos["n"], 3) if parecidos["n"] else None,
            })
    return resultado


def resumen(metricas_finales, mejores, perfiles, validacion, imp_dim, cluster, n_prueba, crono) -> str:
    def num(v, cifras=3):
        return "n/d" if v is None else f"{v:.{cifras}f}"

    lineas = [
        "Práctica 05, Equipo 3. Evaluación de los modelos",
        f"Fecha: {comun.ahora()}",
        f"Spark {cluster['version_spark']}, {cluster['executors']} executors",
        f"Conjunto de prueba: {n_prueba:,} casos confirmados completos (el mismo para todos los modelos).",
        "Umbral: 0.5 sobre la probabilidad con pesos balanceados (equivale a la tasa base).",
        "",
    ]
    for objetivo in prep.OBJETIVOS:
        sub = [f for f in metricas_finales if f["objetivo"] == objetivo]
        if not sub:
            continue
        lineas += [f"== {objetivo} (tasa observada en la prueba: {sub[0]['tasa_observada_pct']:.3f} %)",
                   f"{'dataset':<34}{'modelo':<21}{'Accuracy':>9}{'Precision':>10}{'Recall':>8}{'F1':>8}"
                   f"{'AUC ROC':>9}{'AUC PR':>8}{'marcados %':>11}"]
        for f in sub:
            lineas.append(f"{f['dataset']:<34}{f['modelo']:<21}{num(f['accuracy']):>9}{num(f['precision']):>10}"
                          f"{num(f['recall']):>8}{num(f['f1']):>8}{num(f['auc_roc']):>9}{num(f['auc_pr']):>8}"
                          f"{num(f['marcados_pct'], 2):>11}")
        if objetivo in mejores:
            m = mejores[objetivo]
            lineas += [f"Mejor AUC ROC: {m['modelo']} con {m['dataset']} ({m['auc_roc']:.4f}).",
                       "Importancia por dimensión del mejor modelo: "
                       + ", ".join(f"{d['dimension']} {d['importancia']:.3f}" for d in imp_dim
                                   if (d["objetivo"], d["dataset"], d["modelo"]) == (objetivo, m["dataset"], m["modelo"]))]
        lineas.append("")
    diferencia = max((abs(v["auc_spark"] - v["auc_numpy"]) for v in validacion), default=0)
    lineas += [f"Validación del AUC de Spark contra numpy (rangos): diferencia máxima {diferencia:.2e} "
               f"en {len(validacion)} modelos.", "",
               "Perfiles de ejemplo con el mejor modelo de cada objetivo (riesgo corregido por los pesos):",
               *[f"  {p['objetivo']:<16}{p['perfil']} {p['sexo'].lower()} de {p['edad_anios']} años, "
                 f"{p['comorbilidades']}, {p['entidad']}: {p['riesgo_estimado_pct']} % "
                 f"(casos parecidos en la prueba: {p['casos_parecidos_prueba']}, tasa {num(p['tasa_parecidos_pct'], 2)} %)"
                 for p in perfiles],
               "", "Tiempos (segundos):",
               *[f"  {f['etapa']} {f['objetivo']} {f['dataset']} {f['modelo']}: {f['segundos']}" for f in crono.filas]]
    return "\n".join(lineas)


if __name__ == "__main__":
    sys.exit(main())
