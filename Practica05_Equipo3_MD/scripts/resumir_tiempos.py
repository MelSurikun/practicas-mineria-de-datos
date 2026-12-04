"""Práctica 05, Equipo 3. Paso 2: resumen del experimento de tiempos.

Lee evidencias/correlaciones/tiempos_crudos.csv (una fila por etapa de cada corrida) y calcula la
mediana, el mínimo y el máximo de cada combinación de motor, workers y particiones. La repetición 0
es de calentamiento y no se cuenta.

Salidas:
  evidencias/correlaciones/tiempos.csv   la tabla resumida
  evidencias/correlaciones/tiempos.txt   la misma tabla, legible, para el reporte

Solo usa la biblioteca estándar. Corre en Windows o en el contenedor:
    python scripts/resumir_tiempos.py
"""

import csv
import statistics
from collections import defaultdict
from pathlib import Path

CARPETA = Path(__file__).resolve().parent.parent / "evidencias" / "correlaciones"
ORDEN_ETAPAS = ["lectura_jdbc", "lectura_parquet", "ensamblado", "pearson", "spearman"]


def main() -> None:
    with (CARPETA / "tiempos_crudos.csv").open(encoding="utf-8") as f:
        crudos = list(csv.DictReader(f))

    grupos = defaultdict(list)
    for r in crudos:
        if r["repeticion"] == "0":      # corrida de calentamiento, no se cuenta
            continue
        clave = (r["motor"], int(r["executors"]), int(r["nucleos"]), int(r["particiones"]), r["etapa"])
        grupos[clave].append(float(r["segundos"]))

    filas = []
    for (motor, executors, nucleos, particiones, etapa), seg in sorted(
            grupos.items(), key=lambda g: (g[0][0] != "spark", -g[0][1], g[0][3],
                                           ORDEN_ETAPAS.index(g[0][4]))):
        filas.append({"motor": motor, "workers": executors, "nucleos": nucleos, "particiones": particiones,
                      "etapa": etapa, "repeticiones": len(seg), "mediana_s": round(statistics.median(seg), 2),
                      "minimo_s": round(min(seg), 2), "maximo_s": round(max(seg), 2)})

    with (CARPETA / "tiempos.csv").open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)

    lineas = ["Práctica 05, Equipo 3. Tiempos de las correlaciones (mediana en segundos, población nacional)",
              "", f"{'motor':<8}{'workers':>8}{'particiones':>12}  {'etapa':<16}{'n':>3}"
                  f"{'mediana':>10}{'mín':>9}{'máx':>9}"]
    anterior = None
    for r in filas:
        grupo = (r["motor"], r["workers"], r["particiones"])
        if anterior and grupo != anterior:
            lineas.append("")
        anterior = grupo
        lineas.append(f"{r['motor']:<8}{r['workers']:>8}{r['particiones']:>12}  {r['etapa']:<16}"
                      f"{r['repeticiones']:>3}{r['mediana_s']:>10}{r['minimo_s']:>9}{r['maximo_s']:>9}")
    texto = "\n".join(lineas) + "\n"
    (CARPETA / "tiempos.txt").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
