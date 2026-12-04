"""Práctica 05, Equipo 3. Pasos 2 y 3: las figuras de las correlaciones y de los tiempos de Spark.

Dibuja a partir de los CSV de evidencias/correlaciones/, así cada cifra de una figura tiene detrás
un archivo que se puede abrir. Usa el mismo estilo de artículo que las figuras de la P4: importa
preparar_estilo(), encabezado() y la paleta de Practica04_Equipo3_MD/scripts/graficar_p4.py, con
sus fuentes Computer Modern.

Figuras, en graficas/ (no se sube):
  correlacion_nacional.png, correlacion_cdmx.png, correlacion_60_y_mas.png
      matriz de Pearson de cada población, con la misma escala de color en las tres
  correlacion_con_defuncion.png
      r de cada variable con la defunción, comparando las tres poblaciones
  tiempos_spark.png
      mediana de cada etapa con 1 y 2 workers (solo si ya existe tiempos.csv)

Corre en Windows (necesita pandas y matplotlib), parado en Practica05_Equipo3_MD/:
    python scripts/graficar_p5.py
"""
import importlib.util
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "evidencias" / "correlaciones"
SALIDA = RAIZ / "graficas"

_spec = importlib.util.spec_from_file_location(
    "graficar_p4", RAIZ.parent / "Practica04_Equipo3_MD" / "scripts" / "graficar_p4.py")
p4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p4)

ETIQUETA = {
    "edad_anios": "Edad", "hombre": "Hombre", "diabetes": "Diabetes", "epoc": "EPOC", "asma": "Asma",
    "inmusupr": "Inmunosupresión", "hipertension": "Hipertensión", "otra_com": "Otra comorbilidad",
    "cardiovascular": "Cardiovascular", "obesidad": "Obesidad", "renal_cronica": "Renal crónica",
    "tabaquismo": "Tabaquismo", "num_comorbilidades": "N.º de comorbilidades", "neumonia": "Neumonía",
    "hospitalizado": "Hospitalizado", "uci": "UCI", "intubado": "Intubado", "defuncion": "Defunción",
}
ORDEN = list(ETIQUETA)
POBLACION = {"nacional": "Nacional", "cdmx": "Ciudad de México", "60_y_mas": "60 años y más"}
COLOR_POBLACION = {"nacional": p4.TINTA, "cdmx": p4.AZUL, "60_y_mas": p4.NARANJA}
# Azul para negativas, naranja para positivas, blanco en cero. Mismos colores que la P4.
DIVERGENTE = LinearSegmentedColormap.from_list("p5", [p4.AZUL, "#ffffff", p4.NARANJA])


def guardar(fig, nombre: str) -> None:
    SALIDA.mkdir(exist_ok=True)
    fig.savefig(SALIDA / f"{nombre}.png", dpi=400, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"Generada {nombre}.png")


def matriz(df: pd.DataFrame, poblacion: str) -> pd.DataFrame:
    sub = df[(df.poblacion == poblacion) & (df.metodo == "pearson")]
    m = pd.DataFrame(np.eye(len(ORDEN)), index=ORDEN, columns=ORDEN)
    for r in sub.itertuples():
        m.loc[r.var_x, r.var_y] = m.loc[r.var_y, r.var_x] = r.coeficiente
    return m


def mapas_de_calor(df: pd.DataFrame) -> None:
    pearson = df[df.metodo == "pearson"]
    limite = math.ceil(pearson.abs_coeficiente.max() * 10) / 10
    for poblacion, titulo in POBLACION.items():
        m = matriz(df, poblacion)
        n = int(pearson[pearson.poblacion == poblacion].n.iloc[0])
        fig, ax = plt.subplots(figsize=(p4.ANCHO, p4.ANCHO * 0.86))
        # Solo el triángulo de abajo. La primera fila y la última columna siempre quedan vacías,
        # así que se recortan: filas 1..n-1 y columnas 0..n-2.
        filas, columnas = ORDEN[1:], ORDEN[:-1]
        valores = np.array([[m.loc[f, c] if ORDEN.index(c) < ORDEN.index(f) else np.nan
                             for c in columnas] for f in filas])
        img = ax.imshow(valores, cmap=DIVERGENTE, vmin=-limite, vmax=limite)
        ax.grid(False)
        for i in range(len(filas)):
            for j in range(len(columnas)):
                v = valores[i, j]
                if not np.isnan(v):
                    ax.text(j, i, f"{v:.2f}".replace("0.", ".").replace("-", "−"), ha="center",
                            va="center", fontsize=5.6, color="white" if abs(v) > limite * 0.6 else p4.TINTA)
        ax.set_xticks(range(len(columnas)), [ETIQUETA[v] for v in columnas], rotation=60, ha="right",
                      rotation_mode="anchor")
        ax.set_yticks(range(len(filas)), [ETIQUETA[v] for v in filas])
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        # Separadores entre antecedentes (12), variables de la atención (4) y desenlace.
        for fila_corte, col_corte in ((11.5, 12.5), (15.5, 16.5)):
            ax.axhline(fila_corte, color=p4.GRIS_SUAVE, lw=0.6)
            ax.axvline(col_corte, color=p4.GRIS_SUAVE, lw=0.6)
        barra = fig.colorbar(img, ax=ax, shrink=0.6, pad=0.02)
        barra.outline.set_visible(False)
        barra.ax.tick_params(labelsize=7.5, length=0)
        barra.set_label("r de Pearson (phi entre binarias)", fontsize=8, color=p4.GRIS)
        p4.encabezado(fig, f"Correlación entre las variables de los confirmados. {titulo}",
                      f"Spark, Pearson, n = {n:,} casos. Las líneas separan antecedentes, atención y desenlace.")
        guardar(fig, f"correlacion_{poblacion}")


def con_defuncion(df: pd.DataFrame) -> None:
    sub = df[(df.metodo == "pearson") & ((df.var_x == "defuncion") | (df.var_y == "defuncion"))].copy()
    sub["variable"] = np.where(sub.var_x == "defuncion", sub.var_y, sub.var_x)
    sub["papel"] = np.where(sub.var_x == "defuncion", sub.papel_y, sub.papel_x)
    orden = (sub[sub.poblacion == "nacional"].sort_values(["papel", "coeficiente"], ascending=[True, True])
             .variable.tolist())
    fig, ax = plt.subplots(figsize=(p4.ANCHO, 4.6))
    y = {v: i for i, v in enumerate(orden)}
    for (poblacion, nombre), desfase in zip(POBLACION.items(), (0, -0.22, 0.22)):
        d = sub[sub.poblacion == poblacion]
        ax.scatter(d.coeficiente, [y[v] + desfase for v in d.variable], s=14, color=COLOR_POBLACION[poblacion],
                   label=nombre, zorder=3)
    ax.set_yticks(range(len(orden)), [ETIQUETA[v] for v in orden])
    ax.axvline(0, color=p4.GRIS_SUAVE, lw=0.6)
    for corte in (0.1, 0.3, 0.5):
        ax.axvline(corte, color=p4.LINEA, lw=0.6, ls=":")
        ax.text(corte, len(orden) - 0.4, {0.1: "débil", 0.3: "moderada", 0.5: "fuerte"}[corte],
                fontsize=7, color=p4.GRIS, ha="left", va="bottom")
    atencion = sum(1 for v in orden if sub[sub.variable == v].papel.iloc[0] == "antecedente")
    ax.axhline(atencion - 0.5, color=p4.GRIS_SUAVE, lw=0.6)
    ax.text(ax.get_xlim()[1], atencion - 0.35, "variables de la atención (no entran al modelo)",
            fontsize=7, color=p4.GRIS, ha="right", va="bottom")
    ax.set_xlabel("r de Pearson con la defunción")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", ncol=3, bbox_to_anchor=(1, -0.2))
    p4.encabezado(fig, "Ninguna variable conocida al ingreso pasa de una correlación débil con la defunción",
                  "Las variables de la atención sí, porque son consecuencia de la gravedad.")
    guardar(fig, "correlacion_con_defuncion")


def tiempos() -> None:
    ruta = DATOS / "tiempos.csv"
    if not ruta.exists():
        print("No hay tiempos.csv todavía. Corran scripts/medir_tiempos.ps1.")
        return
    t = pd.read_csv(ruta)
    spark = t[t.motor == "spark"]
    etapas = [e for e in ("lectura_jdbc", "ensamblado", "pearson") if e in set(spark.etapa)]
    fig, ejes = plt.subplots(1, len(etapas) + 1, figsize=(p4.ANCHO, 2.6), sharey=False)
    colores = {2: p4.AZUL, 1: p4.NARANJA}
    for ax, etapa in zip(ejes, etapas):
        d = spark[spark.etapa == etapa]
        for workers, desfase in ((2, -0.18), (1, 0.18)):
            w = d[d.workers == workers].sort_values("particiones")
            x = np.arange(len(w)) + desfase
            ax.bar(x, w.mediana_s, width=0.34, color=colores[workers],
                   label=f"{workers} worker{'s' if workers > 1 else ''}")
            ax.errorbar(x, w.mediana_s, yerr=[w.mediana_s - w.minimo_s, w.maximo_s - w.mediana_s],
                        fmt="none", ecolor=p4.GRIS, lw=0.7, capsize=1.5)
        ax.set_xticks(range(len(w)), w.particiones)
        ax.set_xlabel("particiones")
        ax.set_title({"lectura_jdbc": "Lectura JDBC", "ensamblado": "Ensamblado", "pearson": "Pearson"}[etapa])
        p4.solo_eje_y(ax)
    ax = ejes[-1]
    d = spark[spark.etapa == "spearman"]
    pd_ = t[(t.motor == "pandas") & t.etapa.isin(["pearson", "spearman"])]
    barras = [(f"Spark {w}w", d[d.workers == w].mediana_s.iloc[0], colores[w]) for w in (2, 1)
              if len(d[d.workers == w])]
    barras += [(f"pandas {e[:4]}.", v, p4.GRIS_SUAVE) for e, v in zip(pd_.etapa, pd_.mediana_s)]
    ax.bar(range(len(barras)), [b[1] for b in barras], color=[b[2] for b in barras], width=0.6)
    for i, b in enumerate(barras):
        ax.text(i, b[1], f"{b[1]:.0f}" if b[1] >= 10 else f"{b[1]:.1f}", ha="center", va="bottom",
                fontsize=7.5, color=p4.GRIS)
    ax.set_xticks(range(len(barras)), [b[0] for b in barras], rotation=30, ha="right")
    ax.set_title("Spearman y pandas")
    p4.solo_eje_y(ax)
    ejes[0].set_ylabel("segundos (mediana)")
    manijas, nombres = ejes[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.legend(manijas, nombres, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.02))
    p4.encabezado(fig, "Con estos datos, dos workers no son más rápidos que uno",
                  "Población nacional, 876,377 casos. Barras: mediana de 3 corridas. Líneas: mínimo y máximo.")
    guardar(fig, "tiempos_spark")


if __name__ == "__main__":
    p4.preparar_estilo()
    datos = pd.read_csv(DATOS / "correlaciones.csv")
    mapas_de_calor(datos)
    con_defuncion(datos)
    tiempos()
