"""Práctica 05, Equipo 3. Paso 2: línea base sin clúster (pandas en un solo proceso).

Calcula las mismas matrices de Pearson y Spearman de la población nacional con pandas, sobre los
mismos 876,377 casos (los parquet de datos/d4_caso y datos/prueba). Sirve para dos cosas:
  1. comparar tiempos: ¿el clúster es más rápido que un solo proceso con estos datos?
  2. validar a Spark: los coeficientes deben coincidir con los de correlaciones.csv.

pandas lee parquet y no PostgreSQL, así que su lectura no es comparable con la lectura JDBC de
Spark. Lo comparable son las etapas de cálculo (pearson y spearman).

Uso (spark-submit solo pone las rutas de Python; este script no usa Spark):
    docker exec spark-master spark-submit /opt/p5/scripts/correlaciones_pandas.py --repeticion 1

Agrega sus tiempos a evidencias/correlaciones/tiempos_crudos.csv con motor = pandas y la
comparación a evidencias/correlaciones/validacion_pandas.txt.
"""

import argparse
import csv
import sys

import pandas as pd

import comun


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repeticion", type=int, default=1)
    args = parser.parse_args()

    variables = list(comun.VARIABLES)
    crono = comun.Cronometro(motor="pandas", executors=0, nucleos=1, particiones=0,
                             repeticion=args.repeticion, poblacion="nacional")

    with crono.etapa("lectura_parquet"):
        casos = pd.concat([pd.read_parquet(comun.DATOS / "d4_caso", columns=variables),
                           pd.read_parquet(comun.DATOS / "prueba", columns=variables)],
                          ignore_index=True).astype("float64")
    matrices = {}
    for metodo in ("pearson", "spearman"):
        with crono.etapa(metodo):
            matrices[metodo] = casos.corr(method=metodo)

    salida = comun.carpeta("evidencias", "correlaciones")
    crono.guardar(salida / "tiempos_crudos.csv")

    # Validación contra Spark.
    ruta = salida / "correlaciones.csv"
    if ruta.exists():
        with ruta.open(encoding="utf-8") as f:
            spark = [r for r in csv.DictReader(f) if r["poblacion"] == "nacional"]
        diferencias = [abs(float(r["coeficiente"]) - matrices[r["metodo"]].loc[r["var_x"], r["var_y"]])
                       for r in spark]
        maxima = max(diferencias)
        texto = (f"Práctica 05, Equipo 3. Validación de Spark contra pandas\n"
                 f"Fecha: {comun.ahora()}\n"
                 f"Casos: {len(casos):,}. Coeficientes comparados (nacional, Pearson y Spearman): "
                 f"{len(diferencias)}\n"
                 f"Diferencia máxima: {maxima:.6f}\n"
                 f"Resultado: {'coinciden' if maxima < 0.001 else 'NO coinciden, revisar'} "
                 f"(tolerancia 0.001; Spark guarda 4 decimales).\n")
        print(texto)
        (salida / "validacion_pandas.txt").write_text(texto, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
