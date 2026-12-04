"""Práctica 05, Equipo 3. Paso 4: transformación de los datasets para Machine Learning.

Arma, para cada dataset, el Pipeline de Spark que convierte las columnas de un caso (o de una celda
de un cubo) en el vector numérico que necesitan los modelos de MLlib:

  StringIndexer     grupo de edad, entidad y mes: cada categoría pasa a un número (índice)
  OneHotEncoder     el índice pasa a un vector de ceros y unos, una columna por categoría, para que el
                    modelo no lea «Jalisco = 14» como mayor que «Colima = 6»
  VectorAssembler   junta las categorías, las banderas (sexo y comorbilidades) y la edad en un solo vector
  StandardScaler    divide cada columna del vector entre su desviación estándar. La regresión logística
                    lo necesita para que sus coeficientes se puedan comparar entre sí. A los árboles no
                    les cambia nada, porque solo comparan cada variable contra un umbral.

El pipeline se ajusta UNA sola vez por dataset y SOLO con los casos de entrenamiento (datos/d4_caso):
las categorías que conoce el StringIndexer y las desviaciones del StandardScaler salen de ahí. Después
se aplica igual a las celdas de los cubos, a los casos de entrenamiento y a los de prueba. Los casos de
prueba nunca se usan para ajustar nada.

Qué variables ve cada dataset (las mismas dimensiones de su cubo, sin variables de la atención):
  d1_edad_sexo                      grupo de edad decenal y sexo
  d2_edad_sexo_comorb               lo de D1 y las 10 comorbilidades
  d3_edad_sexo_comorb_entidad_mes   lo de D2, la entidad de residencia y el mes de inicio de síntomas
  d4_caso                           como D3, pero con la edad exacta en años en vez del grupo decenal
El número de comorbilidades no entra: repite lo que dicen las 10 banderas (r = 0.72 con la
hipertensión) y la regresión logística repartiría el efecto entre ellas. La neumonía, el tipo de
paciente, la UCI y la intubación tampoco: ocurren durante la atención (README, sección 5).
El sexo ya viene como bandera 0/1 (hombre), así que va directo al VectorAssembler sin StringIndexer.

Este archivo también tiene las piezas que comparten entrenar.py y evaluar.py: la lectura de cada
dataset con su etiqueta y su peso, los pesos por clase y los nombres de las columnas del vector.

Uso, con el clúster arriba y después de datasets.py:
    docker exec spark-master spark-submit /opt/p5/scripts/preparacion.py

Salidas:
  datos/modelos/preparacion/<dataset>/    el pipeline ajustado (no se sube)
  evidencias/modelos/preparacion.txt      etapas, categorías, tamaño del vector y una fila antes y después
  evidencias/modelos/preparacion_columnas.csv  cada columna del vector: variable, dimensión y desviación
  evidencias/modelos/tiempos_preparacion.csv   segundos de cada etapa (se acumula)
"""

import argparse
import csv
import sys

from pyspark.ml import Pipeline, PipelineModel
from pyspark.ml.feature import OneHotEncoder, StandardScaler, StringIndexer, VectorAssembler
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

import comun

COMORBILIDADES = comun.COMORBILIDADES

# Variables de cada dataset. Los nombres de los datasets son los de datasets.py.
DATASETS = {
    "d1_edad_sexo": {
        "categoricas": ["grupo_decenal"], "binarias": ["hombre"], "numericas": []},
    "d2_edad_sexo_comorb": {
        "categoricas": ["grupo_decenal"], "binarias": ["hombre", *COMORBILIDADES], "numericas": []},
    "d3_edad_sexo_comorb_entidad_mes": {
        "categoricas": ["grupo_decenal", "cve_entidad", "anio_mes"], "binarias": ["hombre", *COMORBILIDADES],
        "numericas": []},
    "d4_caso": {
        "categoricas": ["cve_entidad", "anio_mes"], "binarias": ["hombre", *COMORBILIDADES],
        "numericas": ["edad_anios"]},
}

# Dimensión de cada variable, para sumar la importancia por dimensión (paso 6).
DIMENSION = {"grupo_decenal": "edad", "edad_anios": "edad", "hombre": "sexo",
             **{c: "comorbilidad" for c in COMORBILIDADES},
             "cve_entidad": "espacio", "anio_mes": "tiempo"}
DIMENSIONES = ["edad", "sexo", "comorbilidad", "espacio", "tiempo"]

# Objetivo: columna de los casos con la etiqueta. Los cubos ya traen la suya en largo/<objetivo>/.
OBJETIVOS = {"defuncion": "defuncion", "hospitalizacion": "hospitalizado"}

COLUMNA_CRUDA = "variables_crudas"   # salida del VectorAssembler
COLUMNA_VECTOR = "variables"         # salida del StandardScaler: la que leen los modelos

# Va al principio de preparacion.txt.
EXPLICACION = [
    "Para qué sirve cada etapa:",
    "  StringIndexer: cambia cada categoría (grupo de edad, entidad, mes) por un número. Los modelos de",
    "    Spark solo leen números. Las categorías se ordenan alfabéticamente y una categoría que no estuvo",
    "    en el entrenamiento no rompe el modelo (handleInvalid='keep').",
    "  OneHotEncoder: convierte ese número en una columna de 0 y 1 por categoría. Así el modelo no",
    "    supone que la entidad 15 está «más lejos» de la 1 que la 2.",
    "  VectorAssembler: junta todas las columnas en un solo vector por fila, que es lo que reciben los",
    "    modelos de pyspark.ml. Las banderas 0/1 y la edad en años entran directo, sin las dos etapas",
    "    anteriores.",
    "  StandardScaler: divide cada columna entre su desviación estándar en el entrenamiento, sin restar la",
    "    media para que el vector siga siendo disperso.",
    "Quién necesita el escalamiento: la regresión logística, porque usa regularización (regParam) y su",
    "  penalización depende de la escala de cada columna. Escaladas, la edad en años y una bandera 0/1",
    "  se castigan parejo y sus coeficientes se pueden comparar. El árbol y el random forest no lo",
    "  necesitan: cortan por umbrales, y dividir una columna entre una constante no cambia qué casos",
    "  quedan de cada lado. Se les da el mismo vector para que todos los modelos compartan la preparación.",
]


# ---------------------------------------------------------------- pipeline

def etapas(dataset: str) -> list:
    """Las cuatro etapas sin ajustar, en orden."""
    v = DATASETS[dataset]
    indices = [f"{c}_indice" for c in v["categoricas"]]
    vectores = [f"{c}_vector" for c in v["categoricas"]]
    return [
        # alphabetAsc: el mismo orden de categorías en cada corrida y en cada computadora.
        # keep: una categoría que no se vio al entrenar no detiene la evaluación. Queda como
        # «__unknown» y el OneHotEncoder la convierte en un vector de ceros.
        StringIndexer(inputCols=v["categoricas"], outputCols=indices, stringOrderType="alphabetAsc",
                      handleInvalid="keep"),
        # dropLast quita la última columna, que es la de «__unknown». Cada categoría real queda con
        # su propia columna.
        OneHotEncoder(inputCols=indices, outputCols=vectores, dropLast=True),
        VectorAssembler(inputCols=[*vectores, *v["binarias"], *v["numericas"]], outputCol=COLUMNA_CRUDA),
        # withMean=False conserva los ceros del one-hot (el vector sigue disperso).
        StandardScaler(inputCol=COLUMNA_CRUDA, outputCol=COLUMNA_VECTOR, withMean=False, withStd=True),
    ]


def ruta_preparacion(dataset: str) -> str:
    return str(comun.DATOS / "modelos" / "preparacion" / dataset)


def ajustar(casos_entrenamiento: DataFrame, dataset: str, guardar: bool = True) -> PipelineModel:
    """Ajusta el pipeline del dataset con los casos de entrenamiento y lo guarda."""
    modelo = Pipeline(stages=etapas(dataset)).fit(casos_entrenamiento)
    if guardar:
        modelo.write().overwrite().save(ruta_preparacion(dataset))
    return modelo


def cargar_o_ajustar(spark: SparkSession, dataset: str) -> PipelineModel:
    """El pipeline guardado. Si no existe (no se corrió este script), lo ajusta y lo guarda."""
    ruta = comun.DATOS / "modelos" / "preparacion" / dataset
    if (ruta / "metadata").exists():
        return PipelineModel.load(str(ruta))
    print(f"  No existe el pipeline de {dataset}: se ajusta con los casos de entrenamiento.")
    return ajustar(leer_casos(spark, "d4_caso"), dataset)


# ---------------------------------------------------------------- datos

def revisar_datos() -> None:
    """Corta con un mensaje claro si datasets.py no se ha corrido en esta computadora."""
    faltan = [d for d in ("d4_caso", "prueba", *[ds for ds in DATASETS if ds != "d4_caso"])
              if not (comun.DATOS / d).exists()]
    if faltan:
        raise SystemExit(f"Faltan los datos de {', '.join(faltan)} en datos/. Corran primero:\n"
                         "    docker exec spark-master spark-submit /opt/p5/scripts/datasets.py")


def leer_casos(spark: SparkSession, carpeta: str) -> DataFrame:
    """Casos completos de datos/d4_caso (entrenamiento) o datos/prueba."""
    return spark.read.parquet(str(comun.DATOS / carpeta))


def leer_entrenamiento(spark: SparkSession, dataset: str, objetivo: str) -> DataFrame:
    """Filas de entrenamiento con las variables del dataset, `etiqueta` (0 o 1) y `peso` (casos).

    Los cubos vienen en formato largo (datasets.py): cada celda da una fila positiva y otra negativa
    con su conteo de casos como peso. En D4 cada fila es un caso y pesa 1.
    """
    v = DATASETS[dataset]
    columnas = [*v["categoricas"], *v["binarias"], *v["numericas"]]
    if dataset == "d4_caso":
        return (leer_casos(spark, "d4_caso")
                .select(*columnas, F.col(OBJETIVOS[objetivo]).cast("int").alias("etiqueta"),
                        F.lit(1.0).alias("peso")))
    return (spark.read.parquet(str(comun.DATOS / dataset / "largo" / objetivo))
            .select(*columnas, F.col("etiqueta").cast("int").alias("etiqueta"),
                    F.col("peso").cast("double").alias("peso")))


def pesos_clase(entrenamiento: DataFrame) -> dict:
    """Pesos «balanceados»: cada clase pesa lo mismo en total.

    w1 = N / (2 P) y w0 = N / (2 (N - P)), con N casos y P positivos. En defunción los positivos son
    el 1.1 %, así que un caso que falleció pesa unas 44 veces más que uno que no.
    """
    r = entrenamiento.agg(F.sum("peso").alias("n"),
                          F.sum(F.when(F.col("etiqueta") == 1, F.col("peso")).otherwise(0.0)).alias("p")).first()
    n, p = float(r["n"]), float(r["p"])
    if p == 0 or p == n:
        raise SystemExit("El conjunto de entrenamiento tiene una sola clase; no se puede entrenar.")
    return {"n": n, "positivos": p, "peso_positivo": n / (2 * p), "peso_negativo": n / (2 * (n - p))}


def con_peso_de_clase(entrenamiento: DataFrame, pesos: dict) -> DataFrame:
    """Agrega `peso_modelo` = casos de la fila × peso de su clase. Es la columna weightCol."""
    return entrenamiento.withColumn(
        "peso_modelo",
        F.col("peso") * F.when(F.col("etiqueta") == 1, F.lit(pesos["peso_positivo"]))
                         .otherwise(F.lit(pesos["peso_negativo"])))


# ---------------------------------------------------------------- nombres del vector

def columnas_del_vector(transformado: DataFrame, dataset: str) -> list[dict]:
    """Cada posición del vector con su nombre, su variable de origen y su dimensión.

    Sale de los metadatos que VectorAssembler deja en la columna. Por ejemplo, la posición 0 de D3 es
    «grupo_decenal_vector_00-09»: la columna del one-hot del grupo de 0 a 9 años.
    """
    atributos = transformado.schema[COLUMNA_CRUDA].metadata["ml_attr"]["attrs"]
    por_posicion = {a["idx"]: a["name"] for grupo in atributos.values() for a in grupo}
    v = DATASETS[dataset]
    filas = []
    for idx in range(len(por_posicion)):
        nombre = por_posicion[idx]
        variable = next((c for c in v["categoricas"] if nombre.startswith(f"{c}_vector_")), nombre)
        filas.append({"posicion": idx, "columna": nombre, "variable": variable,
                      "categoria": nombre[len(f"{variable}_vector_"):] if variable != nombre else "",
                      "dimension": DIMENSION[variable]})
    return filas


# ---------------------------------------------------------------- evidencia

def ejemplo(casos: DataFrame) -> DataFrame:
    """Un caso fijo para mostrar una fila antes y después: hombre de 60 a 69 años con diabetes e
    hipertensión, de Jalisco, con síntomas en enero de 2022 (el de menor id_caso que cumple)."""
    return (casos.where("hombre = 1 AND grupo_decenal = '60-69' AND diabetes = 1 AND hipertension = 1 "
                        "AND cve_entidad = 14 AND anio_mes = '2022-01'")
            .orderBy("id_caso").limit(1))


def vector_legible(vector, nombres: list[dict], decimales: int = 4) -> str:
    """Las posiciones distintas de cero de un vector, con su nombre."""
    arreglo = vector.toArray()
    return "; ".join(f"[{i}] {nombres[i]['columna']} = {round(float(x), decimales)}"
                     for i, x in enumerate(arreglo) if x != 0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--datasets", nargs="+", choices=list(DATASETS), default=list(DATASETS))
    args = parser.parse_args()

    revisar_datos()
    spark = comun.crear_sesion("preparacion")
    comun.esperar_executors(spark, minimo=2, segundos=30)
    cluster = comun.describir_cluster(spark)
    print("Clúster:", cluster)
    crono = comun.Cronometro(script="preparacion", executors=cluster["executors"], dataset="todos")

    with crono.etapa("lectura_parquet"):
        entrenamiento = leer_casos(spark, "d4_caso").cache()
        n_entrenamiento = entrenamiento.count()
        caso = ejemplo(leer_casos(spark, "prueba")).cache()
        hay_ejemplo = caso.count() == 1

    columnas_csv, bloques = [], []
    for dataset in args.datasets:
        with crono.etapa("ajuste_pipeline", dataset=dataset):
            modelo = ajustar(entrenamiento, dataset)
        indexador, codificador, ensamblador, escalador = modelo.stages
        v = DATASETS[dataset]

        # transform() es perezoso: aquí solo se leen los metadatos del vector, no se calcula nada.
        nombres = columnas_del_vector(modelo.transform(entrenamiento), dataset)
        desviaciones = escalador.std.toArray()
        for c, d in zip(nombres, desviaciones):
            columnas_csv.append({"dataset": dataset, **c, "desviacion_entrenamiento": round(float(d), 6)})

        lineas = [f"== {dataset}",
                  f"Etapas: {' -> '.join(type(e).__name__ for e in modelo.stages)}",
                  f"Categóricas (StringIndexer + OneHotEncoder): {', '.join(v['categoricas'])}",
                  f"Binarias (directo al vector): {', '.join(v['binarias'])}",
                  f"Numéricas (directo al vector): {', '.join(v['numericas']) or 'ninguna'}"]
        for columna, etiquetas in zip(v["categoricas"], indexador.labelsArray):
            lineas.append(f"  {columna}: {len(etiquetas)} categorías -> {', '.join(etiquetas)}")
        lineas.append(f"Tamaño del vector: {len(nombres)} columnas "
                      + "(" + ", ".join(f"{dim} {sum(1 for c in nombres if c['dimension'] == dim)}"
                                        for dim in DIMENSIONES if any(c['dimension'] == dim for c in nombres))
                      + ")")
        for c, d in zip(nombres, desviaciones):
            if c["variable"] in v["numericas"]:
                lineas.append(f"  Desviación estándar de {c['variable']} en entrenamiento: {d:.4f}")

        if hay_ejemplo:
            fila = modelo.transform(caso).first()
            antes = {c: fila[c] for c in [*v["categoricas"], *v["binarias"], *v["numericas"]]}
            lineas += ["Ejemplo (un caso de prueba):",
                       f"  Antes: {antes}",
                       *[f"  StringIndexer: {c} = {fila[c]!r} -> índice {fila[c + '_indice']:.0f}"
                         for c in v["categoricas"]],
                       *[f"  OneHotEncoder: {c} -> vector de {fila[c + '_vector'].size} con un 1 en la "
                         f"posición {list(fila[c + '_vector'].indices)}" for c in v["categoricas"]],
                       f"  VectorAssembler ({len(nombres)} columnas, solo las distintas de cero): "
                       f"{vector_legible(fila[COLUMNA_CRUDA], nombres)}",
                       f"  StandardScaler (cada columna entre su desviación): "
                       f"{vector_legible(fila[COLUMNA_VECTOR], nombres)}"]
        bloques.append("\n".join(lineas))

    salida = comun.carpeta("evidencias", "modelos")
    # Si se corre solo para algunos datasets, se conservan las columnas de los demás.
    previas = []
    ruta_csv = salida / "preparacion_columnas.csv"
    if ruta_csv.exists() and len(args.datasets) < len(DATASETS):
        with ruta_csv.open(encoding="utf-8") as f:
            previas = [r for r in csv.DictReader(f) if r["dataset"] not in args.datasets]
    comun.escribir_csv(ruta_csv, previas + columnas_csv)
    crono.guardar(salida / "tiempos_preparacion.csv")

    texto = "\n".join([
        "Práctica 05, Equipo 3. Preparación de los datasets para Machine Learning",
        f"Fecha: {comun.ahora()}",
        f"Spark {cluster['version_spark']}, {cluster['executors']} executors",
        f"Pipeline ajustado con los {n_entrenamiento:,} casos de entrenamiento (datos/d4_caso). "
        "Ningún caso de prueba se usa para ajustarlo.",
        "",
        *EXPLICACION,
        "",
        *[b + "\n" for b in bloques],
        "Tiempos (segundos):",
        *[f"  {f['etapa']} {f['dataset']}: {f['segundos']}" for f in crono.filas],
    ])
    print("\n" + texto)
    if len(args.datasets) == len(DATASETS):
        (salida / "preparacion.txt").write_text(texto + "\n", encoding="utf-8")
    spark.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
