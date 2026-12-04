"""Práctica 05, Equipo 3. Pasos 5 y 6: las figuras de los modelos.

Dibuja a partir de los CSV de evidencias/modelos/ (los deja evaluar.py), así cada cifra de una figura
tiene detrás un archivo que se puede abrir. Usa el mismo estilo de artículo que graficar_p5.py:
importa preparar_estilo(), encabezado() y la paleta de Practica04_Equipo3_MD/scripts/graficar_p4.py.

Figuras, en graficas/ (no se sube):
  modelos_auc_por_cubo.png          AUC ROC de cada modelo según el cubo con que se entrenó
  modelos_roc.png                   curvas ROC de los tres modelos entrenados con D3
  modelos_importancia_dimension.png importancia de cada dimensión en los modelos de D3
  modelos_confusion.png             matriz de confusión del mejor modelo de cada objetivo
  modelos_calibracion.png           riesgo estimado contra tasa observada, por deciles
  modelos_riesgo_edad.png           riesgo estimado por grupo de edad y número de comorbilidades

Corre en Windows (necesita pandas y matplotlib), parado en Practica05_Equipo3_MD/:
    python scripts/graficar_modelos.py
"""
import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "evidencias" / "modelos"
SALIDA = RAIZ / "graficas"

_spec = importlib.util.spec_from_file_location(
    "graficar_p4", RAIZ.parent / "Practica04_Equipo3_MD" / "scripts" / "graficar_p4.py")
p4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p4)

DATASETS = ["d1_edad_sexo", "d2_edad_sexo_comorb", "d3_edad_sexo_comorb_entidad_mes", "d4_caso"]
ETIQUETA_DATASET = {"d1_edad_sexo": "D1\nedad\ny sexo", "d2_edad_sexo_comorb": "D2\n+ comor-\nbilidades",
                    "d3_edad_sexo_comorb_entidad_mes": "D3\n+ entidad\ny mes", "d4_caso": "D4\ncasos,\nedad exacta"}
MODELOS = ["regresion_logistica", "arbol_decision", "random_forest"]
NOMBRE_MODELO = {"regresion_logistica": "Regresión logística", "arbol_decision": "Árbol de decisión",
                 "random_forest": "Random forest", "tasa_del_cubo": "Tasa de la celda del cubo",
                 "siempre_negativo": "Siempre negativo"}
COLOR_MODELO = {"regresion_logistica": p4.AZUL, "arbol_decision": p4.VERDE, "random_forest": p4.NARANJA,
                "tasa_del_cubo": p4.GRIS_SUAVE}
OBJETIVOS = {"defuncion": "Defunción", "hospitalizacion": "Hospitalización"}
DIMENSIONES = ["edad", "sexo", "comorbilidad", "espacio", "tiempo"]
NOMBRE_DIMENSION = {"edad": "Edad", "sexo": "Sexo", "comorbilidad": "Comorbilidades", "espacio": "Entidad",
                    "tiempo": "Mes"}
COLOR_DIMENSION = {"edad": p4.AZUL, "sexo": p4.GRIS_SUAVE, "comorbilidad": p4.NARANJA, "espacio": p4.VERDE,
                   "tiempo": p4.LINEA}
PORCENTAJE = FuncFormatter(lambda x, _: f"{x:g} %")


def leer(nombre: str) -> pd.DataFrame:
    ruta = DATOS / f"{nombre}.csv"
    if not ruta.exists():
        raise SystemExit(f"No existe {ruta.relative_to(RAIZ)}. Corran primero evaluar.py en el clúster.")
    return pd.read_csv(ruta)


def guardar(fig, nombre: str) -> None:
    SALIDA.mkdir(exist_ok=True)
    fig.savefig(SALIDA / f"{nombre}.png", dpi=400, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"Generada {nombre}.png")


def mejor(metricas: pd.DataFrame, objetivo: str) -> pd.Series:
    return metricas[(metricas.objetivo == objetivo) & (metricas.mejor_auc)].iloc[0]


def auc_por_cubo(metricas: pd.DataFrame) -> None:
    fig, ejes = plt.subplots(1, 2, figsize=(p4.ANCHO, 3.0), sharey=True)
    x = np.arange(len(DATASETS))
    for ax, (objetivo, titulo) in zip(ejes, OBJETIVOS.items()):
        sub = metricas[metricas.objetivo == objetivo]
        for modelo in ["tasa_del_cubo", *MODELOS]:
            d = sub[sub.modelo == modelo].set_index("dataset").reindex(DATASETS)
            estilo = {"ls": "--", "marker": "o", "mfc": "white"} if modelo == "tasa_del_cubo" else {"marker": "o"}
            ax.plot(x, d.auc_roc, color=COLOR_MODELO[modelo], label=NOMBRE_MODELO[modelo], **estilo)
        m = mejor(metricas, objetivo)
        ax.annotate(f"{m.auc_roc:.3f}", (DATASETS.index(m.dataset), m.auc_roc), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=7.5, color=p4.AZUL)
        ax.set_xticks(x, [ETIQUETA_DATASET[d] for d in DATASETS], fontsize=7.5)
        ax.set_title(titulo)
        ax.set_ylim(0.75, 0.97)
    ejes[0].set_ylabel("AUC ROC en la prueba")
    manijas, nombres = ejes[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(manijas, nombres, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.01))
    p4.encabezado(fig, "Los modelos aprovechan las celdas dispersas de D3. La tasa del cubo, no",
                  "AUC ROC sobre los mismos 175,840 casos de prueba. La línea punteada usa la tasa de la celda como probabilidad.")
    guardar(fig, "modelos_auc_por_cubo")


def curvas_roc(metricas: pd.DataFrame, roc: pd.DataFrame) -> None:
    fig, ejes = plt.subplots(1, 2, figsize=(p4.ANCHO, 3.2), sharey=True)
    dataset = "d3_edad_sexo_comorb_entidad_mes"
    for ax, (objetivo, titulo) in zip(ejes, OBJETIVOS.items()):
        ax.plot([0, 1], [0, 1], color=p4.LINEA, lw=0.8, ls=":")
        for modelo in MODELOS:
            d = roc[(roc.objetivo == objetivo) & (roc.dataset == dataset) & (roc.modelo == modelo)]
            auc = metricas[(metricas.objetivo == objetivo) & (metricas.dataset == dataset)
                           & (metricas.modelo == modelo)].auc_roc.iloc[0]
            ax.plot(d.fpr, d.tpr, color=COLOR_MODELO[modelo], lw=1.3, label=f"{NOMBRE_MODELO[modelo]} ({auc:.3f})")
        ax.set_title(titulo)
        ax.set_xlabel("1 − especificidad (falsos positivos)")
        ax.set_aspect("equal")
        ax.legend(loc="lower right", fontsize=7.5)
    ejes[0].set_ylabel("Recall (verdaderos positivos)")
    fig.tight_layout()
    p4.encabezado(fig, "Curvas ROC de los modelos entrenados con D3",
                  "Entre paréntesis, el AUC ROC. La diagonal punteada es un modelo al azar.")
    guardar(fig, "modelos_roc")


def importancia_dimension(dimension: pd.DataFrame) -> None:
    dataset = "d3_edad_sexo_comorb_entidad_mes"
    fig, ejes = plt.subplots(1, 2, figsize=(p4.ANCHO, 2.4), sharey=True)
    for ax, (objetivo, titulo) in zip(ejes, OBJETIVOS.items()):
        for i, modelo in enumerate(MODELOS):
            d = dimension[(dimension.objetivo == objetivo) & (dimension.dataset == dataset)
                          & (dimension.modelo == modelo)].set_index("dimension").importancia
            izquierda = 0.0
            for dim in DIMENSIONES:
                valor = float(d.get(dim, 0))
                ax.barh(i, valor, left=izquierda, color=COLOR_DIMENSION[dim], height=0.6,
                        label=NOMBRE_DIMENSION[dim] if i == 0 else None, edgecolor="white", lw=0.5)
                if valor >= 0.08:
                    ax.text(izquierda + valor / 2, i, f"{valor:.2f}", ha="center", va="center", fontsize=7,
                            color="white" if dim in ("edad", "comorbilidad", "espacio") else p4.TINTA)
                izquierda += valor
        ax.set_yticks(range(len(MODELOS)), [NOMBRE_MODELO[m] for m in MODELOS])
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.set_title(titulo)
        ax.grid(axis="y", visible=False)
    manijas, nombres = ejes[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(manijas, nombres, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.02))
    p4.encabezado(fig, "La edad es la dimensión que más pesa en los tres modelos",
                  "Participación de cada dimensión. Árboles: featureImportances. Logística: |coeficiente| escalado.")
    guardar(fig, "modelos_importancia_dimension")


def matrices(metricas: pd.DataFrame) -> None:
    fig, ejes = plt.subplots(1, 2, figsize=(p4.ANCHO, 2.7))
    for ax, (objetivo, titulo) in zip(ejes, OBJETIVOS.items()):
        m = mejor(metricas, objetivo)
        valores = np.array([[m.vp, m.fn], [m.fp, m.vn]])
        ax.imshow(np.log10(valores), cmap="Blues", vmin=2, vmax=6)
        positivo = "falleció" if objetivo == "defuncion" else "hospitalizado"
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{valores[i, j]:,}", ha="center", va="center", fontsize=9,
                        color="white" if valores[i, j] > 30000 else p4.TINTA)
        ax.set_xticks([0, 1], [f"predicho:\n{positivo}", "predicho:\nno"])
        ax.set_yticks([0, 1], [f"real: {positivo}", "real: no"])
        ax.tick_params(length=0)
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{titulo}. {NOMBRE_MODELO[m.modelo]}, {m.dataset[:2].upper()}", fontsize=8.5)
        ax.text(0.5, -0.42, f"Recall {m.recall:.3f} · Precision {m.precision:.3f} · F1 {m.f1:.3f} · "
                f"Accuracy {m.accuracy:.3f}", transform=ax.transAxes, ha="center", fontsize=7.5, color=p4.GRIS)
    fig.tight_layout()
    p4.encabezado(fig, "Matriz de confusión del mejor modelo de cada objetivo",
                  "175,840 casos de prueba. Umbral de 0.5 con pesos balanceados.")
    guardar(fig, "modelos_confusion")


def calibracion(metricas: pd.DataFrame, calib: pd.DataFrame) -> None:
    fig, ejes = plt.subplots(1, 2, figsize=(p4.ANCHO, 3.0))
    for ax, (objetivo, titulo) in zip(ejes, OBJETIVOS.items()):
        m = mejor(metricas, objetivo)
        d = calib[(calib.objetivo == objetivo) & (calib.dataset == m.dataset) & (calib.modelo == m.modelo)]
        tope = max(d.riesgo_estimado_pct.max(), d.tasa_observada_pct.max()) * 1.3
        ax.plot([0.005, tope], [0.005, tope], color=p4.LINEA, lw=0.8, ls=":")
        ax.plot(d.riesgo_estimado_pct, d.tasa_observada_pct, marker="o", color=COLOR_MODELO[m.modelo], lw=1)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.xaxis.set_major_formatter(PORCENTAJE)
        ax.yaxis.set_major_formatter(PORCENTAJE)
        ax.set_xlabel("riesgo estimado promedio del decil")
        ax.set_title(f"{titulo}. {NOMBRE_MODELO[m.modelo]}, {m.dataset[:2].upper()}", fontsize=8.5)
    ejes[0].set_ylabel("tasa observada en la prueba")
    fig.tight_layout()
    p4.encabezado(fig, "El riesgo estimado sigue a la tasa observada, salvo en el decil más alto",
                  "Cada punto es un decil de 17,584 casos de prueba. Sobre la diagonal punteada, estimado = observado.")
    guardar(fig, "modelos_calibracion")


def riesgo_por_edad(metricas: pd.DataFrame, celdas: pd.DataFrame, minimo: int = 50) -> None:
    """Riesgo estimado (líneas) y tasa observada (círculos) por grupo de edad y comorbilidades.

    Solo se dibujan los grupos con al menos `minimo` casos de prueba: con menos, la tasa observada no
    dice nada y el riesgo estimado es una extrapolación del modelo.
    """
    orden = sorted(celdas.grupo_decenal.unique(), key=lambda g: (g == "100+", g))
    fig, ejes = plt.subplots(1, 2, figsize=(p4.ANCHO, 3.0), sharey=False)
    colores = {"0": p4.GRIS_SUAVE, "1": p4.VERDE, "2": p4.AZUL, "3 o más": p4.NARANJA}
    for ax, (objetivo, titulo) in zip(ejes, OBJETIVOS.items()):
        m = mejor(metricas, objetivo)
        d = celdas[celdas.objetivo == objetivo].copy()
        d["riesgo_x_casos"] = d.riesgo_estimado_pct * d.casos
        tabla = d.groupby(["comorbilidades", "grupo_decenal"]).agg(
            casos=("casos", "sum"), positivos=("positivos", "sum"), rx=("riesgo_x_casos", "sum")).reset_index()
        tabla["riesgo"] = tabla.rx / tabla.casos
        tabla["observada"] = 100 * tabla.positivos / tabla.casos
        tabla = tabla[tabla.casos >= minimo]
        for grupo, color in colores.items():
            t = tabla[tabla.comorbilidades == grupo].set_index("grupo_decenal").reindex(orden)
            ax.plot(range(len(orden)), t.riesgo, marker="o", color=color, label=grupo)
            # La tasa observada en 0 no cabe en escala logarítmica: se omite.
            obs = t.observada.where(t.observada > 0)
            ax.scatter(range(len(orden)), obs, s=16, facecolors="white", edgecolors=color, lw=0.9, zorder=3)
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(PORCENTAJE)
        ax.set_xticks(range(len(orden)), orden, rotation=45, ha="right", fontsize=7.5)
        ax.set_title(f"{titulo}. {NOMBRE_MODELO[m.modelo]}, {m.dataset[:2].upper()}", fontsize=8.5)
        ax.set_xlabel("grupo de edad")
    ejes[0].set_ylabel("riesgo estimado (línea) y tasa observada (círculo)", fontsize=8)
    manijas, nombres = ejes[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(manijas, nombres, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.01),
               title="número de comorbilidades", title_fontsize=8)
    p4.encabezado(fig, "El riesgo sube con la edad y las comorbilidades. Con varias, el modelo lo sobreestima",
                  f"Casos de prueba de cada grupo, escala logarítmica. Solo grupos con {minimo} casos o más.")
    guardar(fig, "modelos_riesgo_edad")


if __name__ == "__main__":
    p4.preparar_estilo()
    metricas = leer("metricas")
    metricas["mejor_auc"] = metricas.mejor_auc.astype(str).str.lower() == "true"
    auc_por_cubo(metricas)
    curvas_roc(metricas, leer("curvas_roc"))
    importancia_dimension(leer("importancia_dimension"))
    matrices(metricas)
    calibracion(metricas, leer("calibracion"))
    riesgo_por_edad(metricas, leer("riesgo_por_celda"))
