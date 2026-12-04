"""Práctica 05, Equipo 3. Paso 5: entrenamiento de los modelos en el clúster de Spark.

Entrena tres modelos de clasificación de pyspark.ml para cada objetivo y cada dataset:
  regresion_logistica   la línea base, con coeficientes que se pueden leer. Usa el vector escalado.
  arbol_decision        el método que propusimos en la P1. Sus reglas se pueden explicar.
  random_forest         50 árboles, para ver si un modelo más complejo mejora lo suficiente.
Objetivos: defunción (principal) y hospitalización (secundario). Datasets: los cubos D1, D2 y D3 y
los casos de D4 (datasets.py). 3 modelos × 2 objetivos × 4 datasets = 24 modelos.

Pesos (weightCol). Cada fila entrena con peso_modelo = casos que representa × peso de su clase:
  * casos que representa: en los cubos, el conteo de la celda (una celda de 500 casos pesa como 500
    casos). En D4, 1. Así un cubo de miles de filas entrena con los mismos 700,537 casos.
  * peso de su clase: pesos «balanceados» para el desbalance. En defunción solo el 1.1 % es positivo y
    un modelo sin pesos aprende a decir siempre «no fallece». Con los pesos, las dos clases pesan lo
    mismo en total (preparacion.pesos_clase).

Cada modelo se guarda junto con su pipeline de preparación (paso 4) como un solo PipelineModel. Así
evaluar.py aplica a los casos de prueba exactamente la misma transformación con la que se entrenó.

Uso, con el clúster arriba y después de datasets.py (preparacion.py es opcional: si falta el
pipeline, se ajusta aquí):
    docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py
    docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py --datasets d1_edad_sexo --objetivos defuncion
La segunda forma entrena solo lo pedido (unos segundos), para la revisión en el servidor. Los
modelos que ya estaban guardados se conservan.

Salidas:
  datos/modelos/<objetivo>/<dataset>/<modelo>/   cada modelo con su preparación (no se sube)
  evidencias/modelos/parametros.csv              hiperparámetros, pesos, filas, casos y segundos de cada modelo
  evidencias/modelos/entrenamiento.txt           resumen legible
  evidencias/modelos/arboles/<objetivo>_<dataset>.txt  reglas de cada árbol de decisión, en unidades originales
  evidencias/modelos/tiempos_entrenamiento.csv   segundos de cada etapa (se acumula)
"""

import argparse
import csv
import re
import sys

from pyspark.ml import PipelineModel
from pyspark.ml.classification import (DecisionTreeClassifier, LogisticRegression,
                                       RandomForestClassifier)

import comun
import preparacion as prep

MODELOS = ["regresion_logistica", "arbol_decision", "random_forest"]
LLAVE = ("objetivo", "dataset", "modelo")

# Hiperparámetros fijos, iguales para todos los datasets, para que la comparación entre cubos sea justa.
HIPERPARAMETROS = {
    # Ya llega escalado (StandardScaler), por eso standardization=False. Una regularización L2 muy
    # pequeña evita coeficientes enormes en categorías sin positivos (por ejemplo, 0 a 9 años).
    "regresion_logistica": {"maxIter": 100, "regParam": 0.001, "elasticNetParam": 0.0,
                            "standardization": False, "tol": 1e-6, "family": "binomial"},
    # Profundidad 5 (a lo más 32 hojas) para que las reglas se puedan leer. Cada hoja debe tener al
    # menos el 0.1 % del peso total, para no aprender celdas con muy pocos casos.
    "arbol_decision": {"maxDepth": 5, "maxBins": 32, "impurity": "gini",
                       "minWeightFractionPerNode": 0.001, "seed": comun.SEMILLA},
    "random_forest": {"numTrees": 50, "maxDepth": 8, "maxBins": 32, "impurity": "gini",
                      "featureSubsetStrategy": "sqrt", "subsamplingRate": 1.0,
                      "minWeightFractionPerNode": 0.0005, "seed": comun.SEMILLA},
}
CLASES = {"regresion_logistica": LogisticRegression, "arbol_decision": DecisionTreeClassifier,
          "random_forest": RandomForestClassifier}


def construir(modelo: str):
    return CLASES[modelo](featuresCol=prep.COLUMNA_VECTOR, labelCol="etiqueta", weightCol="peso_modelo",
                          **HIPERPARAMETROS[modelo])


def ruta_modelo(objetivo: str, dataset: str, modelo: str) -> str:
    return str(comun.DATOS / "modelos" / objetivo / dataset / modelo)


def detalle(modelo: str, ajustado) -> str:
    """Lo que dice el modelo ya entrenado sobre sí mismo."""
    if modelo == "regresion_logistica":
        resumen = ajustado.summary
        return (f"iteraciones={resumen.totalIterations}, "
                f"perdida_final={resumen.objectiveHistory[-1]:.6f}, coeficientes={ajustado.numFeatures}")
    if modelo == "arbol_decision":
        return f"profundidad={ajustado.depth}, nodos={ajustado.numNodes}"
    return f"arboles={ajustado.getNumTrees}, nodos_totales={ajustado.totalNumNodes}"


def reglas_legibles(arbol, columnas: list[dict], desviaciones) -> str:
    """toDebugString con el nombre de cada variable y el umbral en sus unidades originales.

    El árbol se entrenó con el vector escalado, así que sus umbrales están divididos entre la
    desviación de cada columna. Multiplicarlos de vuelta da, por ejemplo, «edad_anios <= 57.50» en vez
    de «feature 50 <= 3.53». En una bandera o una columna del one-hot, «<= 0.50» quiere decir «no».
    """
    def reemplazar(m):
        i = int(m.group(1))
        return f"{columnas[i]['columna']} {m.group(2)} {float(m.group(3)) * desviaciones[i]:.2f}"
    return re.sub(r"feature (\d+) (<=|>) ([-\d.E]+)", reemplazar, arbol.toDebugString)


def actualizar_csv(ruta, nuevas: list[dict]) -> list[dict]:
    """Reemplaza en el CSV las filas de los modelos que se volvieron a entrenar y conserva las demás."""
    llaves = {tuple(f[k] for k in LLAVE) for f in nuevas}
    previas = []
    if ruta.exists():
        with ruta.open(encoding="utf-8") as f:
            previas = [r for r in csv.DictReader(f) if tuple(r[k] for k in LLAVE) not in llaves]
    orden = {o: i for i, o in enumerate(prep.OBJETIVOS)} | {d: i for i, d in enumerate(prep.DATASETS)} \
        | {m: i for i, m in enumerate(MODELOS)}
    filas = sorted(previas + nuevas, key=lambda f: tuple(orden.get(f[k], 99) for k in LLAVE))
    comun.escribir_csv(ruta, filas)
    return filas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--objetivos", nargs="+", choices=list(prep.OBJETIVOS), default=list(prep.OBJETIVOS))
    parser.add_argument("--datasets", nargs="+", choices=list(prep.DATASETS), default=list(prep.DATASETS))
    parser.add_argument("--modelos", nargs="+", choices=MODELOS, default=MODELOS)
    args = parser.parse_args()

    prep.revisar_datos()
    spark = comun.crear_sesion("entrenamiento")
    comun.esperar_executors(spark, minimo=2, segundos=30)
    cluster = comun.describir_cluster(spark)
    print("Clúster:", cluster)
    crono = comun.Cronometro(script="entrenar", executors=cluster["executors"],
                             objetivo="todos", dataset="todos", modelo="todos")

    salida = comun.carpeta("evidencias", "modelos")
    carpeta_arboles = comun.carpeta("evidencias", "modelos", "arboles")
    filas = []
    for objetivo in args.objetivos:
        for dataset in args.datasets:
            contexto = {"objetivo": objetivo, "dataset": dataset}
            print(f"\n== {objetivo} · {dataset}")
            with crono.etapa("lectura_y_preparacion", **contexto, modelo="todos"):
                preparacion = prep.cargar_o_ajustar(spark, dataset)
                entrenamiento = prep.leer_entrenamiento(spark, dataset, objetivo)
                pesos = prep.pesos_clase(entrenamiento)
                datos = (preparacion.transform(prep.con_peso_de_clase(entrenamiento, pesos))
                         .select(prep.COLUMNA_CRUDA, prep.COLUMNA_VECTOR, "etiqueta", "peso", "peso_modelo")
                         .cache())
                n_filas = datos.count()
            columnas = prep.columnas_del_vector(datos, dataset)
            desviaciones = preparacion.stages[-1].std.toArray()
            print(f"  {n_filas:,} filas que representan {pesos['n']:,.0f} casos "
                  f"({pesos['positivos']:,.0f} positivos). Peso de un positivo: {pesos['peso_positivo']:.3f}; "
                  f"de un negativo: {pesos['peso_negativo']:.4f}")

            for modelo in args.modelos:
                with crono.etapa("entrenamiento", **contexto, modelo=modelo):
                    ajustado = construir(modelo).fit(datos)
                with crono.etapa("guardado", **contexto, modelo=modelo):
                    PipelineModel(stages=[*preparacion.stages, ajustado]).write().overwrite().save(
                        ruta_modelo(objetivo, dataset, modelo))
                if modelo == "arbol_decision":
                    (carpeta_arboles / f"{objetivo}_{dataset}.txt").write_text(
                        f"Árbol de decisión. Objetivo: {objetivo}. Dataset: {dataset}.\n"
                        "Umbrales en unidades originales. En una bandera o una columna del one-hot, "
                        "«<= 0.50» quiere decir «no» y «> 0.50» quiere decir «sí».\n"
                        "Predict: 1.0 es la clase positiva (con los pesos balanceados).\n\n"
                        + reglas_legibles(ajustado, columnas, desviaciones) + "\n", encoding="utf-8")
                segundos = crono.filas[-2]["segundos"]
                filas.append({
                    **contexto, "modelo": modelo, "filas": n_filas, "casos": int(pesos["n"]),
                    "positivos": int(pesos["positivos"]), "pct_positivos": round(100 * pesos["positivos"] / pesos["n"], 3),
                    "peso_positivo": round(pesos["peso_positivo"], 6), "peso_negativo": round(pesos["peso_negativo"], 6),
                    "columnas_vector": len(columnas), "segundos_entrenamiento": segundos,
                    "hiperparametros": ", ".join(f"{k}={v}" for k, v in HIPERPARAMETROS[modelo].items()),
                    "detalle": detalle(modelo, ajustado), "executors": cluster["executors"],
                    "fecha": comun.ahora(),
                })
            datos.unpersist()

    todas = actualizar_csv(salida / "parametros.csv", filas)
    crono.guardar(salida / "tiempos_entrenamiento.csv")

    lineas = [
        "Práctica 05, Equipo 3. Entrenamiento de los modelos",
        f"Fecha: {comun.ahora()}",
        f"Spark {cluster['version_spark']}, {cluster['executors']} executors "
        f"({cluster['nucleos_por_executor']} núcleo y {cluster['memoria_por_executor']} cada uno)",
        "Pesos: casos de la fila × peso balanceado de su clase. Semilla 42.",
        "",
        "Hiperparámetros:",
        *[f"  {m}: {', '.join(f'{k}={v}' for k, v in HIPERPARAMETROS[m].items())}" for m in MODELOS],
        "",
        f"{'objetivo':<16}{'dataset':<34}{'modelo':<21}{'filas':>9}{'columnas':>9}{'segundos':>10}  detalle",
        *[f"{f['objetivo']:<16}{f['dataset']:<34}{f['modelo']:<21}{int(f['filas']):>9,}"
          f"{int(f['columnas_vector']):>9}{float(f['segundos_entrenamiento']):>10.2f}  {f['detalle']}"
          for f in todas],
        "",
        f"Modelos entrenados en esta corrida: {len(filas)}. Modelos con parámetros guardados: {len(todas)}.",
    ]
    texto = "\n".join(lineas)
    print("\n" + texto)
    (salida / "entrenamiento.txt").write_text(texto + "\n", encoding="utf-8")
    spark.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
