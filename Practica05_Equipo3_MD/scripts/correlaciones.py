"""Práctica 05, Equipo 3. Pasos 2 y 3: correlaciones en el clúster de Spark, con tiempos.

Lee de PostgreSQL (ml.v_casos, solo casos completos) por JDBC en paralelo y calcula, para tres
poblaciones (nacional, Ciudad de México y 60 años y más), las matrices de correlación de Pearson
y de Spearman con pyspark.ml.stat.Correlation. Entre dos variables binarias, Pearson es el
coeficiente phi.

Mide por separado cada etapa: lectura JDBC, ensamblado del vector, Pearson y Spearman.

Salidas en evidencias/correlaciones/:
  correlaciones.csv              un renglón por par, población y método (también en la tabla
                                 ml.resultados_correlacion, para el dashboard)
  interpretacion_automatica.md   una frase por par relevante, redactada con reglas fijas
  tiempos_corrida_completa.csv   cada etapa de cada corrida completa (se acumula)
  tiempos_crudos.csv             cada etapa de cada corrida del experimento de tiempos (se acumula)

Uso:
    docker exec spark-master spark-submit /opt/p5/scripts/correlaciones.py
    docker exec spark-master spark-submit /opt/p5/scripts/correlaciones.py --solo-tiempos --particiones 8 --repeticion 2
--solo-tiempos calcula solo la población nacional y no reescribe los resultados. Lo usa
scripts/medir_tiempos.ps1 para el experimento de 1 y 2 workers.
"""

import argparse
import csv
import sys

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.stat import Correlation
from pyspark.sql import functions as F
from pyspark.sql import types as T

import comun

VARIABLES = list(comun.VARIABLES)
BINARIAS = {v for v in VARIABLES if v not in ("edad_anios", "num_comorbilidades")}

# Los cinco pares que pone de ejemplo el enunciado. Tipo de paciente = hospitalizado.
PARES_ENUNCIADO = [("edad_anios", "defuncion"), ("edad_anios", "neumonia"), ("obesidad", "defuncion"),
                   ("diabetes", "defuncion"), ("edad_anios", "hospitalizado")]

NOMBRE = {
    "edad_anios": "la edad", "hombre": "ser hombre", "diabetes": "la diabetes", "epoc": "la EPOC",
    "asma": "el asma", "inmusupr": "la inmunosupresión", "hipertension": "la hipertensión",
    "otra_com": "otra comorbilidad", "cardiovascular": "la enfermedad cardiovascular",
    "obesidad": "la obesidad", "renal_cronica": "la enfermedad renal crónica",
    "tabaquismo": "el tabaquismo", "num_comorbilidades": "el número de comorbilidades",
    "neumonia": "la neumonía", "hospitalizado": "la hospitalización (tipo de paciente)",
    "uci": "el ingreso a UCI", "intubado": "la intubación", "defuncion": "la defunción",
}
NOMBRE_POBLACION = {"nacional": "todo el país", "cdmx": "la Ciudad de México",
                    "60_y_mas": "las personas de 60 años y más"}
TITULO_POBLACION = {"nacional": "Nacional", "cdmx": "Ciudad de México", "60_y_mas": "60 años y más"}


def magnitud(r: float) -> str:
    a = abs(r)
    if a < 0.1:
        return "despreciable"
    if a < 0.3:
        return "débil"
    if a < 0.5:
        return "moderada"
    return "fuerte"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--particiones", type=int, default=4)
    parser.add_argument("--repeticion", type=int, default=1)
    parser.add_argument("--workers", type=int, default=2, help="workers que se esperan en el clúster")
    parser.add_argument("--solo-tiempos", action="store_true")
    parser.add_argument("--sin-spearman", action="store_true",
                        help="solo Pearson (Spearman tarda unas 22 veces más; se mide aparte)")
    parser.add_argument("--sin-tabla", action="store_true", help="no escribe ml.resultados_correlacion")
    args = parser.parse_args()
    if args.sin_spearman and not args.solo_tiempos:
        sys.exit("--sin-spearman solo se usa junto con --solo-tiempos.")

    spark = comun.crear_sesion(f"correlaciones p{args.particiones} r{args.repeticion}")
    comun.esperar_executors(spark, minimo=args.workers, segundos=60)
    cluster = comun.describir_cluster(spark)
    print("Clúster:", cluster)
    crono = comun.Cronometro(motor="spark", executors=cluster["executors"],
                             nucleos=cluster["executors"] * int(cluster["nucleos_por_executor"]),
                             particiones=args.particiones, repeticion=args.repeticion, poblacion="todas")

    consulta = f"SELECT id_caso, cve_entidad, {', '.join(VARIABLES)} FROM ml.v_casos WHERE completo"
    with crono.etapa("lectura_jdbc"):
        casos = comun.leer(spark, consulta, "id_caso", args.particiones).cache()
        total = casos.count()

    ensamblador = VectorAssembler(inputCols=VARIABLES, outputCol="v")
    poblaciones = {"nacional": "true"} if args.solo_tiempos else comun.POBLACIONES
    filas, tamanos = [], {}
    for poblacion, condicion in poblaciones.items():
        with crono.etapa("ensamblado", poblacion=poblacion):
            # Correlation trabaja con double; los smallint de PostgreSQL se convierten al ensamblar.
            vectores = ensamblador.transform(
                casos.where(condicion).select([F.col(c).cast("double") for c in VARIABLES])
            ).select("v").cache()
            n = vectores.count()
        tamanos[poblacion] = n
        for metodo in ("pearson",) if args.sin_spearman else ("pearson", "spearman"):
            with crono.etapa(metodo, poblacion=poblacion):
                matriz = Correlation.corr(vectores, "v", metodo).head()[0].toArray()
            for i, x in enumerate(VARIABLES):
                for j in range(i + 1, len(VARIABLES)):
                    y = VARIABLES[j]
                    r = float(matriz[i, j])
                    filas.append({
                        "poblacion": poblacion, "metodo": metodo, "var_x": x, "var_y": y,
                        "papel_x": comun.VARIABLES[x], "papel_y": comun.VARIABLES[y],
                        "coeficiente": round(r, 4), "abs_coeficiente": round(abs(r), 4),
                        "magnitud": magnitud(r), "signo": "positiva" if r >= 0 else "negativa",
                        "n": n, "par_enunciado": (x, y) in PARES_ENUNCIADO or (y, x) in PARES_ENUNCIADO,
                        "ambas_binarias": x in BINARIAS and y in BINARIAS,
                    })
        vectores.unpersist()

    salida = comun.carpeta("evidencias", "correlaciones")
    # El experimento (--solo-tiempos) y las corridas completas se guardan aparte para no mezclarlos.
    crono.guardar(salida / ("tiempos_crudos.csv" if args.solo_tiempos else "tiempos_corrida_completa.csv"))

    if not args.solo_tiempos:
        fecha = comun.ahora()
        for f in filas:
            f["fecha"] = fecha
        comun.escribir_csv(salida / "correlaciones.csv", filas)
        texto = interpretar(filas, tamanos, total, leer_banderas(salida / "exploracion_banderas.csv"))
        (salida / "interpretacion_automatica.md").write_text(texto, encoding="utf-8")
        if not args.sin_tabla:
            esquema = T.StructType([
                T.StructField(k, {str: T.StringType(), float: T.DoubleType(), int: T.IntegerType(),
                                  bool: T.BooleanType()}[type(v)])
                for k, v in filas[0].items()])
            comun.escribir_tabla(spark.createDataFrame(filas, esquema), "ml.resultados_correlacion")
            print("Tabla ml.resultados_correlacion actualizada.")

    print(f"\n{len(filas)} coeficientes, {total:,} casos leídos.")
    spark.stop()
    return 0


# ---------------------------------------------------------------- interpretación semiautomática

def leer_banderas(ruta) -> dict:
    """Prevalencia y letalidad con y sin cada bandera, si ya se corrió exploracion.py."""
    if not ruta.exists():
        return {}
    with ruta.open(encoding="utf-8") as f:
        return {(r["poblacion"], r["variable"]): r for r in csv.DictReader(f)}


def mayuscula(texto: str) -> str:
    """Solo la primera letra; capitalize() pasaría «UCI» y «EPOC» a minúsculas."""
    return texto[:1].upper() + texto[1:]


def numero(valor: float, cifras: int = 2) -> str:
    return f"{valor:.{cifras}f}".replace("-", "−")


def frase(par: dict, spearman: float, banderas: dict) -> str:
    x, y, r = par["var_x"], par["var_y"], par["coeficiente"]
    poblacion = par["poblacion"]
    if par["magnitud"] == "despreciable":
        texto = f"{mayuscula(NOMBRE[x])} y {NOMBRE[y]} prácticamente no se asocian"
    else:
        sentido = "a la par" if r > 0 else "en sentido contrario"
        texto = (f"{mayuscula(NOMBRE[x])} y {NOMBRE[y]} tienen una asociación {par['magnitud']} "
                 f"y se mueven {sentido}")
    texto += f" en {NOMBRE_POBLACION[poblacion]} (r = {numero(r)}, ρ = {numero(spearman)}, n = {par['n']:,})."

    notas = []
    if par["ambas_binarias"]:
        notas.append("Las dos son binarias, así que r es el coeficiente phi.")
    if abs(spearman) - abs(r) >= 0.05:
        notas.append("Con rangos (Spearman) la asociación es más fuerte. La relación es constante en "
                     "una dirección, pero no sigue una línea recta.")
    elif abs(r) - abs(spearman) >= 0.05:
        notas.append("Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores "
                     "extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades "
                     "más altas) y no en un aumento parejo.")
    binaria = x if y == "defuncion" and x in BINARIAS else None
    b = banderas.get((poblacion, binaria)) if binaria else None
    if b and b["rr_letalidad"] and b["letalidad_sin_pct"] not in ("", "0.0"):
        nota = (f"La letalidad de quien la tiene es de {float(b['letalidad_con_pct']):.2f} % contra "
                f"{float(b['letalidad_sin_pct']):.2f} % de quien no la tiene "
                f"({float(b['rr_letalidad']):.1f} veces).")
        if float(b["prevalencia_pct"]) < 10 and par["magnitud"] in ("despreciable", "débil"):
            nota += (f" El coeficiente queda bajo porque solo el {float(b['prevalencia_pct']):.1f} % "
                     "la tiene.")
        notas.append(nota)
    if "atencion" in (par["papel_x"], par["papel_y"]) and "desenlace" in (par["papel_x"], par["papel_y"]):
        notas.append("Es una variable de la atención. Ocurre en los casos graves, así que se asocia con "
                     "el desenlace pero no sirve para predecirlo antes de la atención.")
    return " ".join([texto, *notas])


def interpretar(filas: list[dict], tamanos: dict, total: int, banderas: dict) -> str:
    pearson = [f for f in filas if f["metodo"] == "pearson"]
    rho = {(f["poblacion"], f["var_x"], f["var_y"]): f["coeficiente"]
           for f in filas if f["metodo"] == "spearman"}

    def con_rho(f):
        return frase(f, rho[(f["poblacion"], f["var_x"], f["var_y"])], banderas)

    def involucra(f, v):
        return v in (f["var_x"], f["var_y"])

    def otra(f, v):
        return f["var_y"] if f["var_x"] == v else f["var_x"]

    lineas = [
        "# Interpretación automática de las correlaciones",
        "",
        f"Generada por `scripts/correlaciones.py` el {filas[0]['fecha']}. Es un **borrador**: cada frase",
        "sale de reglas fijas y se revisa a mano en `interpretacion_revisada.md` antes de usarla en el reporte.",
        "",
        "Reglas: |r| menor a 0.1 es despreciable, menor a 0.3 débil, menor a 0.5 moderada y desde 0.5 fuerte.",
        "r es el coeficiente de Pearson y ρ el de Spearman. Una asociación no prueba que una variable cause la otra.",
        "",
        f"Casos leídos: {total:,}. " + ", ".join(f"{TITULO_POBLACION[p]}: {n:,}" for p, n in tamanos.items()) + ".",
        "",
        "## 1. Los pares del enunciado",
        "",
    ]
    for p in tamanos:
        lineas.append(f"### {TITULO_POBLACION[p]}")
        lineas.append("")
        for x, y in PARES_ENUNCIADO:
            f = next(f for f in pearson if f["poblacion"] == p and {f["var_x"], f["var_y"]} == {x, y})
            lineas += [f"- {con_rho(f)}", ""]

    lineas += ["## 2. Antecedentes más asociados con la defunción", "",
               "Solo variables que se conocen al llegar a la unidad médica, ordenadas por |r|.", ""]
    for p in tamanos:
        top = sorted((f for f in pearson if f["poblacion"] == p and involucra(f, "defuncion")
                      and "atencion" not in (f["papel_x"], f["papel_y"])),
                     key=lambda f: -f["abs_coeficiente"])[:5]
        lineas += [f"### {TITULO_POBLACION[p]}", "", *[f"- {con_rho(f)}" for f in top], ""]

    lineas += ["## 3. Variables de la atención y defunción", "",
               "Se reportan aparte porque son consecuencia de la gravedad y no entran al modelo.", ""]
    for p in tamanos:
        aten = sorted((f for f in pearson if f["poblacion"] == p and involucra(f, "defuncion")
                       and "atencion" in (f["papel_x"], f["papel_y"])),
                      key=lambda f: -f["abs_coeficiente"])
        lineas += [f"### {TITULO_POBLACION[p]}", "", *[f"- {con_rho(f)}" for f in aten], ""]

    lineas += ["## 4. Antecedentes más asociados con la hospitalización", "",
               "Objetivo secundario. Solo antecedentes, ordenados por |r|.", ""]
    for p in tamanos:
        top = sorted((f for f in pearson if f["poblacion"] == p and involucra(f, "hospitalizado")
                      and comun.VARIABLES[otra(f, "hospitalizado")] == "antecedente"),
                     key=lambda f: -f["abs_coeficiente"])[:5]
        lineas += [f"### {TITULO_POBLACION[p]}", "", *[f"- {con_rho(f)}" for f in top], ""]

    lineas += ["## 5. Antecedentes asociados entre sí", "",
               "Pares de antecedentes con |r| de 0.3 o más. Si dos variables se mueven juntas, el modelo",
               "puede repartir su efecto entre ellas, y sus coeficientes se leen con cuidado.", ""]
    for p in tamanos:
        pares = sorted((f for f in pearson if f["poblacion"] == p and f["papel_x"] == "antecedente"
                        and f["papel_y"] == "antecedente" and f["abs_coeficiente"] >= 0.3),
                       key=lambda f: -f["abs_coeficiente"])
        lineas += [f"### {TITULO_POBLACION[p]}", ""]
        lineas += [f"- {con_rho(f)}" for f in pares] or ["- Ningún par llega a 0.3."]
        lineas.append("")
    return "\n".join(lineas)


if __name__ == "__main__":
    sys.exit(main())
