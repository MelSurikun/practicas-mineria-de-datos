"""Práctica 05, Equipo 3. Paso 0: piezas que comparten todos los scripts de Spark.

- crear_sesion(): abre la SparkSession contra el clúster de docker/docker-compose.yml.
- leer(): lee una consulta de PostgreSQL por JDBC, en paralelo si se da una columna numérica.
- escribir_tabla(): guarda un DataFrame como tabla de resultados en PostgreSQL (esquema ml).
- Cronometro: mide cada etapa y deja los tiempos listos para un CSV.

La contraseña nunca va en el código. Sale de las variables PGHOST, PGPORT, PGDATABASE, PGUSER y
PGPASSWORD, que docker-compose carga desde docker/p5.env.

Los scripts se corren dentro del contenedor del master, por ejemplo:
    docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py
"""

import csv
import os
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from pyspark.sql import DataFrame, SparkSession

SEMILLA = 42
ZONA = ZoneInfo("America/Mexico_City")

RAIZ = Path(__file__).resolve().parent.parent          # /opt/p5 dentro del contenedor
DATOS = RAIZ / "datos"                                  # no se sube
EVIDENCIAS = RAIZ / "evidencias"
GRAFICAS = RAIZ / "graficas"                            # no se sube

COMORBILIDADES = ["diabetes", "epoc", "asma", "inmusupr", "hipertension", "otra_com",
                  "cardiovascular", "obesidad", "renal_cronica", "tabaquismo"]

# Variables de ml.v_casos que entran a la exploración y a las correlaciones, con su papel:
#   antecedente  se conoce al llegar a la unidad médica (puede entrar al modelo)
#   atencion     ocurre durante la atención (consecuencia de la gravedad; no entra al modelo)
#   desenlace    lo que se quiere predecir
VARIABLES = {
    "edad_anios": "antecedente", "hombre": "antecedente",
    **{c: "antecedente" for c in COMORBILIDADES},
    "num_comorbilidades": "antecedente",
    "neumonia": "atencion", "hospitalizado": "atencion", "uci": "atencion", "intubado": "atencion",
    "defuncion": "desenlace",
}

# Poblaciones que permite el enunciado («puede filtrar por edad o por ciudad»). La condición sirve
# igual en Spark (DataFrame.where) y en SQL.
POBLACIONES = {
    "nacional": "true",
    "cdmx": "cve_entidad = 9",
    "60_y_mas": "edad_anios >= 60",
}


# ---------------------------------------------------------------- conexión

def _variable(nombre: str, por_defecto: str | None = None) -> str:
    valor = os.environ.get(nombre, por_defecto)
    if valor is None or valor == "":
        raise SystemExit(
            f"Falta la variable {nombre}. Copien docker/p5.env.ejemplo como docker/p5.env, "
            "llenen la contraseña y vuelvan a levantar el clúster con docker compose up -d."
        )
    return valor


def url_jdbc() -> str:
    host = _variable("PGHOST", "host.docker.internal")
    puerto = _variable("PGPORT", "5432")
    base = _variable("PGDATABASE", "covid20a23sedi")
    return f"jdbc:postgresql://{host}:{puerto}/{base}"


def propiedades_jdbc() -> dict:
    return {
        "user": _variable("PGUSER", "postgres"),
        "password": _variable("PGPASSWORD"),
        "driver": "org.postgresql.Driver",
    }


def crear_sesion(nombre: str) -> SparkSession:
    """SparkSession contra el master. La memoria y los núcleos salen de docker/spark-defaults.conf."""
    spark = SparkSession.builder.appName(f"P5 {nombre}").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark


def describir_cluster(spark: SparkSession) -> dict:
    """Workers vivos, núcleos y memoria, para anotarlos junto a cada tiempo."""
    sc = spark.sparkContext
    # getExecutorMemoryStatus incluye al driver, por eso se resta 1.
    executors = sc._jsc.sc().getExecutorMemoryStatus().size() - 1
    conf = sc.getConf()
    return {
        "master": sc.master,
        "version_spark": spark.version,
        "executors": executors,
        "nucleos_por_executor": conf.get("spark.executor.cores", "?"),
        "memoria_por_executor": conf.get("spark.executor.memory", "?"),
        "paralelismo_por_defecto": sc.defaultParallelism,
    }


def esperar_executors(spark: SparkSession, minimo: int, segundos: int = 60) -> int:
    """Espera a que se registren los executors antes de medir, para no medir el arranque."""
    sc = spark.sparkContext
    limite = time.time() + segundos
    while True:
        n = sc._jsc.sc().getExecutorMemoryStatus().size() - 1
        if n >= minimo or time.time() > limite:
            return n
        time.sleep(1)


# ---------------------------------------------------------------- lectura y escritura

def leer(spark: SparkSession, consulta: str, columna_particion: str | None = None,
         n_particiones: int = 4, tamano_lote: int = 10000) -> DataFrame:
    """Lee una consulta de PostgreSQL.

    Si se da `columna_particion` (numérica), Spark pide primero su mínimo y su máximo y divide el
    rango en `n_particiones` consultas que corren en paralelo, una por tarea. Sin ella, todo se lee
    en una sola tarea.
    """
    tabla = f"({consulta}) AS q"
    lector = (spark.read.format("jdbc")
              .option("url", url_jdbc())
              .option("dbtable", tabla)
              .option("fetchsize", tamano_lote))
    for clave, valor in propiedades_jdbc().items():
        lector = lector.option(clave, valor)

    if columna_particion:
        limites = (spark.read.format("jdbc")
                   .option("url", url_jdbc())
                   .option("dbtable", f"(SELECT min({columna_particion}) AS lo, "
                                      f"max({columna_particion}) AS hi FROM ({consulta}) AS q0) AS l")
                   .options(**propiedades_jdbc())
                   .load().first())
        lector = (lector
                  .option("partitionColumn", columna_particion)
                  .option("lowerBound", int(limites["lo"]))
                  .option("upperBound", int(limites["hi"]) + 1)
                  .option("numPartitions", n_particiones))
    return lector.load()


def escribir_tabla(df: DataFrame, tabla: str) -> None:
    """Reemplaza el contenido de una tabla de resultados (por ejemplo ml.resultados_correlacion).

    truncate=true conserva la tabla y sus permisos (Metabase la sigue viendo) y solo cambia las filas.
    """
    (df.write.format("jdbc")
       .option("url", url_jdbc())
       .option("dbtable", tabla)
       .option("truncate", "true")
       .options(**propiedades_jdbc())
       .mode("overwrite")
       .save())


# ---------------------------------------------------------------- tiempos y salidas

class Cronometro:
    """Junta los tiempos de cada etapa para guardarlos en un CSV."""

    def __init__(self, **contexto):
        self.contexto = contexto      # workers, particiones, repetición, etc.
        self.filas: list[dict] = []

    @contextmanager
    def etapa(self, nombre: str, **extra):
        """`extra` reemplaza valores del contexto solo para esta etapa (por ejemplo, la población)."""
        inicio = time.perf_counter()
        yield
        segundos = time.perf_counter() - inicio
        self.filas.append({**self.contexto, **extra, "etapa": nombre, "segundos": round(segundos, 3)})
        print(f"  {nombre} {' '.join(map(str, extra.values()))}: {segundos:.2f} s")

    def guardar(self, ruta: Path) -> None:
        """Agrega las filas al CSV; escribe el encabezado solo si el archivo es nuevo."""
        if not self.filas:
            return
        ruta.parent.mkdir(parents=True, exist_ok=True)
        nuevo = not ruta.exists()
        campos = ["fecha", *self.filas[0].keys()]
        with ruta.open("a", newline="", encoding="utf-8") as f:
            escritor = csv.DictWriter(f, fieldnames=campos)
            if nuevo:
                escritor.writeheader()
            for fila in self.filas:
                escritor.writerow({"fecha": ahora(), **fila})


def escribir_csv(ruta: Path, filas: list[dict]) -> None:
    """Escribe una lista de diccionarios como CSV en UTF-8 (reemplaza el archivo)."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)


def ahora() -> str:
    """Fecha y hora de la Ciudad de México. El contenedor corre en UTC (bitácora, error 2)."""
    return datetime.now(ZONA).strftime("%Y-%m-%d %H:%M:%S")


def carpeta(*partes: str) -> Path:
    ruta = RAIZ.joinpath(*partes)
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta
