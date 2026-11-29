"""
Práctica 04, Equipo 3 (Persona 2). Pasos 5, 6 y 10: las figuras de la exploración OLAP.

Dibuja a partir de los CSV de evidencias/olap/, así cada cifra de una figura tiene detrás un
archivo que se puede abrir. Los CSV salen de sql/olap/. La primera figura no lee datos de un
cubo en particular: es el esquema de las cuatro operaciones OLAP sobre nuestro cubo, con las
cifras de las consultas.

Estilo de artículo: fondo blanco, tipografía Computer Modern (la de LaTeX), título y una línea
gris que dice qué mirar, etiquetas directas en lugar de leyendas cuando se puede, nunca un eje
doble y paneles separados cuando dos medidas tienen escalas distintas. El color sigue al tipo
de paciente en todas las figuras: azul para ambulatorios y naranja para hospitalizados, igual
que en el dashboard de Metabase. Las fuentes (licencia OFL) están en scripts/fuentes/. Si no
estuvieran, se usa la serif de matplotlib.

Uso, parado en Practica04_Equipo3_MD/:
    python scripts/exportar_consultas.py sql/olap olap
    python scripts/graficar_p4.py
"""
import dataclasses
import glob
import logging
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.dates import MonthLocator
from matplotlib.patches import FancyArrowPatch, Polygon
from matplotlib.ticker import FuncFormatter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "evidencias", "olap")
SALIDA = os.path.join(RAIZ, "graficas")
FUENTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuentes")

TINTA = "#1a1a1a"
GRIS = "#6b6b6b"
GRIS_SUAVE = "#9b9b9b"
LINEA = "#c9c9c9"
REJILLA = "#ececec"
AZUL = "#2a78d6"
NARANJA = "#eb6834"
VERDE = "#1baf7a"
COLOR_TIPO = {"AMBULATORIO": AZUL, "HOSPITALIZADO": NARANJA}
NOMBRE_TIPO = {"AMBULATORIO": "Ambulatorios", "HOSPITALIZADO": "Hospitalizados"}
ORDEN_ETARIO = ["0-17 (MENORES DE EDAD)", "18-39", "40-59", "60 Y MÁS (PERSONAS ADULTAS MAYORES)"]
ETIQUETA_ETARIO = {"0-17 (MENORES DE EDAD)": "0 a 17", "18-39": "18 a 39", "40-59": "40 a 59",
                   "60 Y MÁS (PERSONAS ADULTAS MAYORES)": "60 y más"}
MESES = ["2022-01", "2022-02", "2022-03", "2022-04", "2022-05", "2022-06", "2023-01"]
ETIQUETA_MES = dict(zip(MESES, ["ene 22", "feb 22", "mar 22", "abr 22", "may 22", "jun 22", "ene 23"]))
NOMBRE_MES = {1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun", 7: "jul", 8: "ago", 9: "sep",
              10: "oct", 11: "nov", 12: "dic"}
DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MILES = FuncFormatter(lambda x, _: f"{x:,.0f}")
MES_CORTO = FuncFormatter(lambda x, _: NOMBRE_MES[matplotlib.dates.num2date(x).month])
ANCHO = 6.6  # pulgadas: el ancho de texto de una hoja A4 con márgenes de 2.54 cm


# ---------------------------------------------------------------------------------------
# Estilo
# ---------------------------------------------------------------------------------------
def preparar_estilo():
    """Registra Computer Modern Unicode y fija el estilo de todas las figuras."""
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    familia, mono = "serif", "monospace"
    archivos = glob.glob(os.path.join(FUENTES, "*.otf"))
    if archivos:
        for f in archivos:
            font_manager.fontManager.addfont(f)
        # La negrita de CMU viene marcada como «expandida». Sin este ajuste, matplotlib no la
        # encuentra al pedir negritas y usa la regular.
        font_manager.fontManager.ttflist = [
            dataclasses.replace(e, stretch="normal") if os.path.basename(e.fname) == "cmunbx.otf" else e
            for e in font_manager.fontManager.ttflist]
        familia, mono = "CMU Serif", "CMU Typewriter Text"
    plt.rcParams.update({
        "font.family": familia, "font.monospace": [mono], "mathtext.fontset": "cm",
        "font.size": 9, "text.color": TINTA,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.edgecolor": GRIS_SUAVE, "axes.linewidth": 0.6, "axes.labelcolor": GRIS, "axes.labelsize": 9,
        "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "xtick.color": GRIS, "ytick.color": GRIS, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 3,
        "legend.frameon": False, "legend.fontsize": 8.5,
        "lines.linewidth": 1.6, "lines.markersize": 3.5,
    })


def leer(nombre):
    return pd.read_csv(os.path.join(DATOS, f"{nombre}.csv"))


def nombre_propio(texto):
    """IZTAPALAPA -> Iztapalapa, MICHOACÁN DE OCAMPO -> Michoacán de Ocampo."""
    menores = {"de", "del", "la", "las", "los", "y"}
    palabras = texto.lower().split()
    return " ".join(p if (i > 0 and p in menores) else p[:1].upper() + p[1:] for i, p in enumerate(palabras))


def encabezado(fig, titulo, subtitulo, y=None):
    """Título en negritas y una línea gris que dice qué mirar, alineados a la izquierda.

    Se colocan justo arriba de todo lo que ya se dibujó (paneles, títulos de panel y etiquetas)
    y a la izquierda de las etiquetas más largas, para que el bloque quede alineado con la figura.
    Si se da y, es la altura (fracción de la figura) desde donde se mide.
    """
    fig.canvas.draw()
    caja = [a.get_tightbbox(fig.canvas.get_renderer()) for a in fig.axes]
    ancho, alto = fig.bbox.width, fig.bbox.height
    izquierda = min(c.x0 for c in caja) / ancho
    arriba = max(c.y1 for c in caja) / alto if y is None else y
    pulgada = 1 / fig.get_figheight()
    fig.text(izquierda, arriba + 0.30 * pulgada, titulo, fontsize=11.5, fontweight="bold", ha="left", va="bottom")
    fig.text(izquierda, arriba + 0.09 * pulgada, subtitulo, fontsize=9, color=GRIS, ha="left", va="bottom")


def letra(ax, texto, x=-0.02, y=1.02):
    ax.text(x, y, texto, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="right", va="bottom")


def guardar(fig, nombre):
    fig.savefig(os.path.join(SALIDA, f"{nombre}.png"), dpi=400, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"Generada {nombre}.png")


def solo_eje_y(ax):
    ax.grid(axis="x", visible=False)
    ax.tick_params(axis="x", length=0)


# ---------------------------------------------------------------------------------------
# Figura 1. Las cuatro operaciones OLAP sobre el cubo (esquema)
# ---------------------------------------------------------------------------------------
FONDO_CELDA, BORDE_CELDA = "#f4f4f4", "#b9b9b9"
KX, KY = 0.46, 0.34  # proyección oblicua: cuánto se corre una unidad de profundidad


def _mezcla(color, blanco):
    r, g, b = to_rgb(color)
    return (r + (1 - r) * blanco, g + (1 - g) * blanco, b + (1 - b) * blanco)


def _oscuro(color, f):
    r, g, b = to_rgb(color)
    return (r * f, g * f, b * f)


def cubo(ax, x0, y0, anchos, ny, nz, color, alto=1.0):
    """Dibuja un bloque de celdas en proyección oblicua.

    anchos: ancho de cada columna (eje del tiempo). ny: renglones (municipios, el 0 arriba).
    nz: capas de profundidad (tipo de paciente, la 0 al frente). color(i, r, k) da el color de
    la celda o None para dejarla gris. Se dibujan las tres caras visibles: frente, techo y lado.
    """
    xs = np.concatenate([[0], np.cumsum(anchos)])
    nx = len(anchos)

    def p(x, y, z):
        return (x0 + x + z * KX, y0 + y + z * KY)

    def cara(puntos, c, base):
        relleno = base if c is None else c
        borde = BORDE_CELDA if c is None else _oscuro(c, 0.72)
        ax.add_patch(Polygon([p(*q) for q in puntos], closed=True, facecolor=relleno, edgecolor=borde,
                             linewidth=0.5, joinstyle="round"))

    for k in range(nz - 1, -1, -1):  # techo y lado, de atrás hacia adelante
        for i in range(nx):
            c = color(i, 0, k)
            cara([(xs[i], ny * alto, k), (xs[i + 1], ny * alto, k), (xs[i + 1], ny * alto, k + 1),
                  (xs[i], ny * alto, k + 1)], None if c is None else _mezcla(c, 0.25), "#fafafa")
        for r in range(ny):
            ya = (ny - 1 - r) * alto
            c = color(nx - 1, r, k)
            cara([(xs[-1], ya, k), (xs[-1], ya + alto, k), (xs[-1], ya + alto, k + 1), (xs[-1], ya, k + 1)],
                 None if c is None else _oscuro(c, 0.86), "#e4e4e4")
    for i in range(nx):  # frente
        for r in range(ny):
            ya = (ny - 1 - r) * alto
            cara([(xs[i], ya, 0), (xs[i + 1], ya, 0), (xs[i + 1], ya + alto, 0), (xs[i], ya + alto, 0)],
                 color(i, r, 0), FONDO_CELDA)
    return xs


def ejes_cubo(ax, x0, y0, ancho, ny, nz, txt_x, txt_y, txt_z, alto=1.0):
    """Nombres de las tres dimensiones junto a sus aristas."""
    ax.text(x0 + ancho / 2, y0 - 0.25, txt_x, ha="center", va="top", fontsize=8, color=GRIS)
    ax.text(x0 - 0.3, y0 + ny * alto / 2, txt_y, ha="right", va="center", fontsize=8, color=GRIS, rotation=90)
    ax.text(x0 + ancho + nz * KX / 2 + 0.3, y0 + nz * KY / 2 - 0.2, txt_z, ha="left", va="center",
            fontsize=8, color=GRIS, rotation=np.degrees(np.arctan2(KY, KX)))


def flecha(ax, a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, lw=1.1, color=GRIS))


def texto_panel(ax, x, y, operacion, explicacion, codigo, resultado):
    """Nombre de la operación, qué hace, su SQL y lo que dio con nuestros datos."""
    ax.text(x, y, operacion, fontsize=10.5, fontweight="bold", ha="left", va="top")
    ax.text(x, y - 0.95, explicacion, fontsize=8.6, ha="left", va="top", linespacing=1.35)
    lineas = codigo.count("\n") + 1
    ax.text(x, y - 2.75, codigo, fontsize=7.4, ha="left", va="top", family="monospace", color=TINTA,
            linespacing=1.3)
    ax.text(x, y - 2.75 - 0.56 * lineas - 0.35, resultado, fontsize=8.6, ha="left", va="top", color=GRIS,
            linespacing=1.35)


def operaciones_olap():
    slice_ = leer("o07_1d_slice_hospitalizado_resumen").iloc[0]
    dice = leer("o24_3d_dice_hospitalizacion")
    dice_hosp = int(dice[dice["ambito"] != "OTRAS 14 ALCALDÍAS"]["hospitalizados"].sum())
    total = int(leer("o01_total").iloc[0]["casos"])
    municipios = len(leer("o13_2d_rollup_municipio_entidad"))  # solo para comprobar que el CSV existe

    fig, ejes = plt.subplots(2, 2, figsize=(ANCHO, 6.9))
    plt.subplots_adjust(wspace=0.04, hspace=0.0, top=0.9, bottom=0.0)
    for ax in ejes.flat:
        ax.set_xlim(-1.4, 11.6)
        ax.set_ylim(-6.9, 7.0)
        ax.set_aspect("equal")
        ax.axis("off")

    # (a) Slice: se fija el tipo de paciente en HOSPITALIZADO (la capa del frente)
    ax = ejes[0, 0]
    # La capa de atrás (ambulatorio) se queda en su lugar. La del frente (hospitalizado) se
    # dibuja separada, como una rebanada que se saca del cubo.
    cubo(ax, 1.2 + KX, 1.6 + KY, [1] * 7, 5, 1, lambda i, r, k: None)
    cubo(ax, 0.2, 0.85, [1] * 7, 5, 1, lambda i, r, k: NARANJA)
    ax.text(1.2 + KX + 7 + KX + 0.15, 1.6 + KY + 5 + KY + 0.05, "ambulatorio", fontsize=7.2, color=GRIS,
            ha="left", va="bottom")
    ax.text(0.2 + 3.5, 0.85 + 2.5, "hospitalizado", fontsize=8.5, color="white", ha="center", va="center",
            fontweight="bold")
    ax.text(0.2 + 3.5, 0.85 - 0.25, "mes", ha="center", va="top", fontsize=8, color=GRIS)
    ax.text(0.2 - 0.3, 0.85 + 2.5, "municipio", ha="right", va="center", fontsize=8, color=GRIS, rotation=90)
    texto_panel(ax, -1.0, -1.1, "(a)  Slice",
                "Se fija una dimensión en un solo valor.\nQueda una rebanada con una dimensión menos.",
                "WHERE tipo_paciente = 'HOSPITALIZADO'",
                f"{int(slice_['casos']):,} casos ({slice_['pct_de_casos']:.2f} %),\nrepartidos en mes × municipio.")

    # (b) Dice: Iztapalapa y GAM, enero a marzo, hospitalizados
    ax = ejes[0, 1]
    cubo(ax, 1.6, 1.2, [1] * 7, 5, 2, lambda i, r, k: NARANJA if (i < 3 and r < 2 and k == 0) else None)
    ejes_cubo(ax, 1.6, 1.2, 7, 5, 2, "", "", "tipo")
    for j, m in enumerate(["ene", "feb", "mar"]):
        ax.text(1.6 + j + 0.5 + 2 * KX, 1.2 + 5 + 2 * KY + 0.08, m, fontsize=6.8, color=NARANJA, ha="center",
                va="bottom")
    ax.text(1.6 + 3.5, 1.2 - 0.25, "mes", ha="center", va="top", fontsize=8, color=GRIS)
    ax.text(1.6 - 0.15, 1.2 + 4.5, "Iztapalapa", fontsize=6.8, color=NARANJA, ha="right", va="center")
    ax.text(1.6 - 0.15, 1.2 + 3.5, "G. A. Madero", fontsize=6.8, color=NARANJA, ha="right", va="center")
    ax.text(1.6 - 0.15, 1.2 + 1.5, "otros\nmunicipios", fontsize=6.8, color=GRIS, ha="right", va="center")
    texto_panel(ax, -0.7, -1.1, "(b)  Dice",
                "Se filtran varias dimensiones a la vez.\nQueda un subcubo más chico.",
                "WHERE municipio IN ('IZTAPALAPA', 'GUSTAVO A. MADERO')\n  AND mes IN ('2022-01', '2022-02', '2022-03')\n"
                "  AND tipo_paciente = 'HOSPITALIZADO'",
                f"2 × 3 × 1 = 6 celdas y {dice_hosp:,} casos.")

    # (c) Roll-up: municipio -> entidad
    ax = ejes[1, 0]
    tono = {0: _mezcla(AZUL, 0.30), 1: _mezcla(AZUL, 0.55), 2: _mezcla(AZUL, 0.30),
            3: _mezcla(VERDE, 0.30), 4: _mezcla(VERDE, 0.55)}
    cubo(ax, 0.9, 1.4, [1] * 3, 5, 2, lambda i, r, k: tono[r])
    cubo(ax, 6.9, 1.4 + 0.75, [1] * 3, 2, 2, lambda i, r, k: AZUL if r == 0 else VERDE, alto=1.75)
    ax.text(0.9 - 0.15, 1.4 + 3.5, "3 alcaldías\nde la CDMX", fontsize=6.8, color=AZUL, ha="right", va="center")
    ax.text(0.9 - 0.15, 1.4 + 1.0, "2 municipios\ndel Edo. Méx.", fontsize=6.8, color=VERDE, ha="right",
            va="center")
    ax.text(0.9 + 1.5, 1.4 + 5 + 2 * KY + 0.2, "municipio", fontsize=7.5, color=GRIS, ha="center", va="bottom")
    ax.text(6.9 + 1.5, 1.4 + 0.75 + 3.5 + 2 * KY + 0.2, "entidad", fontsize=7.5, color=GRIS, ha="center",
            va="bottom")
    flecha(ax, (5.0, 3.9), (6.6, 3.9))
    texto_panel(ax, -1.0, -0.4, "(c)  Roll-up",
                "Se sube un nivel en la jerarquía y se suma.\nSe pierde detalle y se gana claridad.",
                "GROUP BY entidad    -- en vez de municipio",
                f"{2368:,} municipios quedan en 32 entidades.\nLos casos se conservan: {total:,}.")

    # (d) Drill-down: mes -> semana epidemiológica (enero a marzo de 2022)
    ax = ejes[1, 1]
    meses = {0: AZUL, 1: VERDE, 2: NARANJA}
    cubo(ax, 0.3, 1.9, [1.15] * 3, 3, 2, lambda i, r, k: _mezcla(meses[i], 0.45))
    # 14 semanas: la 52 de 2021 y de la 1 a la 13 de 2022. Cuatro cruzan de un mes al siguiente.
    mes_de_semana = [0] * 5 + [1] * 4 + [2] * 5
    cruza = {0, 4, 8, 13}
    cubo(ax, 5.5, 1.9, [0.33] * 14, 3, 2,
         lambda i, r, k: _oscuro(meses[mes_de_semana[i]], 0.78) if i in cruza else _mezcla(meses[mes_de_semana[i]], 0.45))
    for j, m in enumerate(["ene", "feb", "mar"]):
        ax.text(0.3 + 1.15 * j + 0.575, 1.9 - 0.12, m, fontsize=6.8, color=GRIS, ha="center", va="top")
    ax.text(0.3 + 1.7, 1.9 + 3 + 2 * KY + 0.2, "3 meses", fontsize=7.5, color=GRIS, ha="center", va="bottom")
    ax.text(5.5 + 2.3, 1.9 + 3 + 2 * KY + 0.2, "14 semanas", fontsize=7.5, color=GRIS, ha="center", va="bottom")
    ax.text(5.5 + 2.3, 1.9 - 0.12, "oscuras: caen en dos meses", fontsize=6.6, color=GRIS, ha="center", va="top")
    flecha(ax, (4.5, 3.4), (5.35, 3.4))
    texto_panel(ax, -0.7, -0.4, "(d)  Drill-down",
                "Se baja un nivel en la jerarquía.\nAparece el detalle que el total escondía.",
                "GROUP BY semana_epi    -- en vez de mes",
                "Por mes, los hospitalizados parecen llegar\nun mes tarde. Por semana, el máximo coincide.")
    encabezado(fig, "Las cuatro operaciones OLAP sobre el cubo tipo de paciente × municipio × mes",
               "Cada celda es una combinación de las tres dimensiones. En color, lo que queda después de cada operación.",
               y=0.9)
    assert municipios > 0
    guardar(fig, "p4_01_operaciones_olap")


# ---------------------------------------------------------------------------------------
# Figura 2. Cubo 1D de tema: slice en HOSPITALIZADO, abierto por edad
# ---------------------------------------------------------------------------------------
def slice_hospitalizado():
    df = leer("o06_1d_slice_hospitalizado")
    fig, (izq, der) = plt.subplots(1, 2, figsize=(ANCHO, 2.9), width_ratios=[1.25, 1])
    plt.subplots_adjust(wspace=0.32)
    x = np.arange(4)
    for k, tipo in enumerate(["AMBULATORIO", "HOSPITALIZADO"]):
        d = df[df["tipo_paciente_desc"] == tipo].set_index("grupo_etario").loc[ORDEN_ETARIO]
        barras = izq.bar(x + (k - 0.5) * 0.36, d["pct_del_tipo"], width=0.34, color=COLOR_TIPO[tipo])
        for b, v in zip(barras, d["pct_del_tipo"]):
            izq.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.1f}", ha="center", fontsize=7.5,
                     color=COLOR_TIPO[tipo])
    izq.set_xticks(x, [ETIQUETA_ETARIO[g] for g in ORDEN_ETARIO])
    izq.set_ylim(0, 55)
    izq.set_ylabel("% de los casos de su tipo")
    izq.set_xlabel("Grupo de edad (años)")
    solo_eje_y(izq)
    izq.text(0.98, 0.97, "Ambulatorios", color=AZUL, transform=izq.transAxes, ha="right", va="top", fontsize=8.5)
    izq.text(0.98, 0.88, "Hospitalizados", color=NARANJA, transform=izq.transAxes, ha="right", va="top", fontsize=8.5)
    letra(izq, "a")
    d = df[df["tipo_paciente_desc"] == "HOSPITALIZADO"].set_index("grupo_etario").loc[ORDEN_ETARIO]
    der.bar(x, d["letalidad_pct"], color=NARANJA, width=0.55)
    for xi, v, n in zip(x, d["letalidad_pct"], d["confirmados"]):
        der.text(xi, v + 1.2, f"{v:.1f} %", ha="center", fontsize=8, color=TINTA)
        der.text(xi, v + 4.6, f"de {n:,}", ha="center", fontsize=6.6, color=GRIS)
    der.set_xticks(x, [ETIQUETA_ETARIO[g] for g in ORDEN_ETARIO])
    der.set_ylim(0, 58)
    der.set_ylabel("Letalidad entre confirmados (%)")
    der.set_xlabel("Grupo de edad (años)")
    solo_eje_y(der)
    letra(der, "b")
    encabezado(fig, "Slice en HOSPITALIZADO: quién llega al hospital y cuántos mueren",
               "(a) Reparto por edad en cada tipo de paciente. (b) Letalidad dentro de la rebanada.")
    guardar(fig, "p4_02_slice_hospitalizado")


# ---------------------------------------------------------------------------------------
# Figura 3. Cubo 1D de tiempo: roll-up mes -> trimestre -> año
# ---------------------------------------------------------------------------------------
def rollup_tiempo():
    df = leer("o09_1d_rollup_tiempo")
    meses = df[df["nivel"] == "mes"].reset_index(drop=True)
    trimestres = df[df["nivel"] == "trimestre"].reset_index(drop=True)
    anios = df[df["nivel"] == "año"].reset_index(drop=True)
    fig, ejes = plt.subplots(1, 3, figsize=(ANCHO, 2.8), width_ratios=[2.8, 1.35, 0.7], sharey=True)
    plt.subplots_adjust(wspace=0.1)
    en_periodo = meses["anio_mes"].isin(MESES)
    ejes[0].bar(range(len(meses)), meses["casos"], color=np.where(en_periodo, AZUL, LINEA), width=0.75)
    etiquetas = [ETIQUETA_MES[m] if m in MESES else "" for m in meses["anio_mes"]]
    ejes[0].set_xticks(range(len(meses)), etiquetas, rotation=90, fontsize=7.2)
    ejes[0].text(9.5, 160000, "11 meses fuera de\nlos extractos:\n255 casos en total", fontsize=7.4, color=GRIS,
                 ha="center", va="bottom")
    ejes[0].set_title("a   mes", fontsize=9.5)
    etq_t = [f"T{int(t)} {int(a) % 100}" for a, t in zip(trimestres["anio"], trimestres["trimestre"])]
    ejes[1].bar(range(len(trimestres)), trimestres["casos"],
                color=np.where(trimestres["meses_con_extracto"] > 0, AZUL, LINEA), width=0.7)
    ejes[1].set_xticks(range(len(trimestres)), etq_t, rotation=90, fontsize=7.2)
    ejes[1].set_title("b   trimestre", fontsize=9.5)
    ejes[2].bar(range(len(anios)), anios["casos"], color=AZUL, width=0.6)
    ejes[2].set_xticks(range(len(anios)), [str(int(a)) for a in anios["anio"]], rotation=90, fontsize=7.2)
    for xi, (v, m) in enumerate(zip(anios["casos"], anios["meses_con_extracto"])):
        dentro = v > 1e6
        ejes[2].text(xi, v - 70000 if dentro else v + 40000, f"{int(m)} mes" + ("es" if m != 1 else ""),
                     ha="center", va="top" if dentro else "bottom", fontsize=7.2, rotation=90 if dentro else 0,
                     color="white" if dentro else GRIS)
    ejes[2].set_title("c   año", fontsize=9.5)
    for ax in ejes:
        solo_eje_y(ax)
    ejes[0].set_yticks(np.arange(0, 2.01e6, 0.5e6))
    ejes[0].yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x / 1e6:.1f} M" if x else "0"))
    ejes[0].set_ylabel("Casos por inicio de síntomas")
    ejes[0].set_ylim(0, 2.3e6)
    encabezado(fig, "Roll-up del tiempo: mes, trimestre y año",
               "Al subir, los meses se suman. En el año, 2022 junta seis meses de datos y 2023 solo uno.")
    guardar(fig, "p4_03_rollup_tiempo")


# ---------------------------------------------------------------------------------------
# Figura 4. Cubo 2D municipio x tipo: roll-up a entidad y drill-down a la CDMX
# ---------------------------------------------------------------------------------------
def rollup_entidad():
    df = leer("o13_2d_rollup_municipio_entidad")
    nacional = float(df[df["nivel"] == "país"].iloc[0]["hospitalizacion_pct"])
    ent = df[df["nivel"] == "entidad"].sort_values("hospitalizacion_pct").reset_index(drop=True)
    cdmx = leer("o15_2d_drilldown_cdmx")
    cdmx = cdmx[cdmx["casos"] >= 100].sort_values("hospitalizacion_pct").reset_index(drop=True)
    fig, (izq, der) = plt.subplots(1, 2, figsize=(ANCHO, 6.3), width_ratios=[1.2, 1])
    plt.subplots_adjust(wspace=0.62)
    for ax, d, etiqueta, destacar in [(izq, ent, "ambito", "CIUDAD DE MÉXICO"), (der, cdmx, "nombre_municipio", None)]:
        y = np.arange(len(d))
        colores = [NARANJA if destacar is None or n == destacar else AZUL for n in d[etiqueta]]
        ax.hlines(y, 0, d["hospitalizacion_pct"], color=colores, lw=1.1)
        for yi, v, c in zip(y, d["hospitalizacion_pct"], colores):
            ax.plot(v, yi, "o", color=c, markersize=4.2, zorder=4)
            ax.text(v + 0.3, yi, f"{v:.2f}", va="center", fontsize=6.8, color=GRIS)
        ax.set_yticks(y, [nombre_propio(n) for n in d[etiqueta]], fontsize=7.4)
        ax.set_ylim(-0.7, len(d) - 0.3)
        ax.set_xlim(0, 13)
        ax.set_xticks([0, 4, 8, 12])
        ax.text(nacional, len(d) - 0.25, f"nacional {nacional:.2f} %", fontsize=6.8, color=GRIS, ha="center",
                va="bottom")
        ax.axvline(nacional, color=GRIS_SUAVE, lw=0.8, ls=(0, (3, 2)))
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Hospitalizados entre casos (%)")
    izq.set_title("Roll-up a entidad", fontsize=9, pad=14)
    der.set_title("Drill-down: las alcaldías de la CDMX", fontsize=9, pad=14)
    letra(izq, "a", x=-0.47)
    letra(der, "b", x=-0.45)
    fila = int(ent.index[ent["ambito"] == "CIUDAD DE MÉXICO"][0])
    izq.text(5.4, fila, "con el 31.9 % de los casos del país", fontsize=7.2, color=NARANJA, va="center")
    encabezado(fig, "Cubo municipio × tipo de paciente: qué parte de los casos termina en el hospital",
               "Las dos escalas son iguales. La CDMX tiene casi un tercio de los casos y una de las proporciones más bajas.")
    guardar(fig, "p4_04_rollup_entidad_drilldown_cdmx")


# ---------------------------------------------------------------------------------------
# Figura 5. Cubo 2D tipo x tiempo: drill-down mes -> semana -> día
# ---------------------------------------------------------------------------------------
def drilldown_tiempo():
    mes = leer("o18_2d_tipo_por_mes")
    mes = mes[mes["anio_mes"].isin(MESES)].reset_index(drop=True)
    sem = leer("o19_2d_tipo_por_semana")
    sem["inicio_semana"] = pd.to_datetime(sem["inicio_semana"])
    sem = sem[(sem["ambulatorios"] + sem["hospitalizados"]) >= 1000]
    dia = leer("o20_2d_tipo_por_dia")
    dia["fecha"] = pd.to_datetime(dia["fecha"])
    dia = dia[(dia["fecha"] >= "2022-01-01") & (dia["fecha"] <= "2022-06-15")]

    fig = plt.figure(figsize=(ANCHO, 7.8))
    rej = fig.add_gridspec(3, 2, height_ratios=[1, 1.05, 1.0], width_ratios=[4.3, 1], hspace=0.62, wspace=0.06)
    ax = fig.add_subplot(rej[0, :])
    x = np.arange(len(mes))
    for k, (tipo, col) in enumerate([("AMBULATORIO", "ambulatorios"), ("HOSPITALIZADO", "hospitalizados")]):
        indice = 100 * mes[col] / mes[col].max()
        ax.bar(x + (k - 0.5) * 0.36, indice, width=0.34, color=COLOR_TIPO[tipo])
    ax.set_xticks(x, [ETIQUETA_MES[m] for m in mes["anio_mes"]])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 112)
    ax.set_ylabel("% del máximo del tipo")
    ax.grid(axis="x", visible=False)
    ax.set_title("Mes: el máximo de ambulatorios cae en enero y el de hospitalizados en febrero", fontsize=9)
    ax.text(6.45, 104, "Ambulatorios", color=AZUL, ha="right", fontsize=8.5)
    ax.text(6.45, 92, "Hospitalizados", color=NARANJA, ha="right", fontsize=8.5)
    letra(ax, "a", x=-0.05)

    ax22 = fig.add_subplot(rej[1, 0])
    ax23 = fig.add_subplot(rej[1, 1], sharey=ax22)
    for axs, d in [(ax22, sem[sem["anio_epi"] <= 2022]), (ax23, sem[sem["anio_epi"] == 2023])]:
        for tipo, col in [("AMBULATORIO", "indice_ambulatorios"), ("HOSPITALIZADO", "indice_hospitalizados")]:
            axs.plot(d["inicio_semana"], d[col], color=COLOR_TIPO[tipo], marker="o")
    ax22.axvline(pd.Timestamp("2022-01-30"), color=GRIS_SUAVE, lw=0.8, ls=(0, (3, 2)))
    ax22.text(pd.Timestamp("2022-02-03"), 103, "semana 5 (30 ene a 5 feb):\nel máximo de los dos", fontsize=7.2,
              color=GRIS, va="top")
    ax22.set_ylim(0, 110)
    ax22.set_ylabel("% del máximo semanal")
    ax22.xaxis.set_major_locator(MonthLocator())
    ax22.xaxis.set_major_formatter(MES_CORTO)
    ax23.set_xticks(sem[sem["anio_epi"] == 2023]["inicio_semana"])
    ax23.xaxis.set_major_formatter(FuncFormatter(lambda v, _: matplotlib.dates.num2date(v).strftime("%d") + " ene"))
    ax23.set_xlim(pd.Timestamp("2022-12-28"), pd.Timestamp("2023-01-12"))
    ax23.tick_params(axis="y", labelleft=False)
    ax23.text(0.5, 0.97, "2023", transform=ax23.transAxes, fontsize=8, color=GRIS, ha="center", va="top")
    ax22.set_title("Semana: el máximo coincide y los hospitalizados bajan más lento", fontsize=9)
    letra(ax22, "b", x=-0.06)

    ax = fig.add_subplot(rej[2, :])
    ax.plot(dia["fecha"], dia["ambulatorios"], color=AZUL, lw=0.9)
    lunes = dia[dia["dia_semana"] == 1]
    ax.plot(lunes["fecha"], lunes["ambulatorios"], "o", color=AZUL, markersize=3.0)
    ax.yaxis.set_major_formatter(MILES)
    ax.xaxis.set_major_locator(MonthLocator())
    ax.xaxis.set_major_formatter(MES_CORTO)
    ax.set_ylabel("Ambulatorios por día")
    ax.text(pd.Timestamp("2022-06-14"), 36000, "cada punto es un lunes", fontsize=7.5, color=GRIS, ha="right")
    ax.set_title("Día: aparece un ciclo semanal, con máximos en lunes, que no se ve por semana ni por mes",
                 fontsize=9)
    letra(ax, "c", x=-0.05)
    encabezado(fig, "Drill-down del tiempo en el cubo tipo de paciente × tiempo",
               "En (a) y (b), cada serie está escalada a su propio máximo (100) para comparar su forma.")
    guardar(fig, "p4_05_drilldown_tiempo")


# ---------------------------------------------------------------------------------------
# Figura 6. Slice HOSPITALIZADO en el tiempo: quiénes eran los hospitalizados
# ---------------------------------------------------------------------------------------
def slice_hospitalizados_semana():
    df = leer("o22_2d_slice_hospitalizados_por_semana")
    df["inicio_semana"] = pd.to_datetime(df["inicio_semana"])
    df = df[(df["hospitalizados"] >= 500) & (df["anio_epi"] <= 2022)]
    res = leer("h06_hospitalizados_por_resultado_y_mes")
    fig, (izq, der) = plt.subplots(1, 2, figsize=(ANCHO, 2.95), width_ratios=[1.35, 1])
    plt.subplots_adjust(wspace=0.3)
    izq.plot(df["inicio_semana"], df["confirmados_pct"], color=NARANJA, marker="o")
    izq.plot(df["inicio_semana"], df["letalidad_pct"], color=TINTA, marker="o")
    izq.text(pd.Timestamp("2022-01-27"), 74, "confirmados entre\nhospitalizados", color=NARANJA, fontsize=7.8)
    izq.text(pd.Timestamp("2022-03-25"), 27, "letalidad entre hospitalizados\nconfirmados", color=TINTA, fontsize=7.8)
    izq.set_ylim(0, 85)
    izq.set_ylabel("%")
    izq.xaxis.set_major_locator(MonthLocator())
    izq.xaxis.set_major_formatter(MES_CORTO)
    izq.set_title("a   Por semana, enero a junio de 2022", fontsize=9)
    x = np.arange(len(res))
    abajo = np.zeros(len(res))
    for col, color in [("confirmados_pct", NARANJA), ("negativos_pct", "#a9c9ee"), ("sin_resultado_pct", LINEA)]:
        der.bar(x, res[col], bottom=abajo, color=color, width=0.66)
        abajo += res[col].values
    for xi, v in zip(x, res["confirmados_pct"]):
        der.text(xi, v + 1.5, f"{v:.0f}", ha="center", va="bottom", fontsize=7.2, color=TINTA)
    der.set_xticks(x, [ETIQUETA_MES[m] for m in res["anio_mes"]], fontsize=7.2, rotation=90)
    der.set_ylim(0, 100)
    der.set_ylabel("% de los hospitalizados")
    solo_eje_y(der)
    der.text(3, 55, "negativo", ha="center", fontsize=8, color="#1d4f8f")
    der.text(0, 30, "confirmado", ha="center", va="center", fontsize=7.4, color="white", rotation=90)
    der.set_title("b   Resultado por mes", fontsize=9)
    encabezado(fig, "Slice en HOSPITALIZADO a lo largo del tiempo",
               "Después de la ola, la mayoría de los hospitalizados del registro salió negativa a COVID-19.")
    guardar(fig, "p4_06_slice_hospitalizados_resultado")


# ---------------------------------------------------------------------------------------
# Figura 7. Cubo 3D: tipo x municipio x mes (los 15 municipios con más casos)
# ---------------------------------------------------------------------------------------
def heatmap_3d():
    df = leer("o27_3d_matriz_top15")
    df["etiqueta"] = [nombre_propio(m) + ("" if e == "CIUDAD DE MÉXICO" else f" ({nombre_propio(e)})")
                      for m, e in zip(df["nombre_municipio"], df["nombre_entidad"])]
    mapas = {"AMBULATORIO": LinearSegmentedColormap.from_list("az", ["#ffffff", "#cfe1f7", "#6ea4e6", AZUL, "#123f78"]),
             "HOSPITALIZADO": LinearSegmentedColormap.from_list("na", ["#ffffff", "#fbd9c8", "#f39a70", NARANJA, "#8f3410"])}
    fig, ejes = plt.subplots(1, 2, figsize=(ANCHO, 4.9), sharey=True)
    plt.subplots_adjust(wspace=0.05)
    for ax, tipo in zip(ejes, ["AMBULATORIO", "HOSPITALIZADO"]):
        d = df[df["tipo_paciente_desc"] == tipo].set_index("etiqueta")[MESES].fillna(0)
        pct = d.div(d.sum(axis=1), axis=0) * 100
        ax.imshow(pct.values, cmap=mapas[tipo], aspect="auto", vmin=0, vmax=55)
        for i in range(pct.shape[0]):
            for j in range(pct.shape[1]):
                v = pct.iat[i, j]
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6.8,
                        color="white" if v > 30 else TINTA)
        ax.set_xticks(range(len(MESES)), [ETIQUETA_MES[m] for m in MESES], fontsize=7.2, rotation=45, ha="right",
                      rotation_mode="anchor")
        ax.set_yticks(range(len(pct)), pct.index, fontsize=7.4)
        ax.set_xticks(np.arange(-0.5, len(MESES)), minor=True)
        ax.set_yticks(np.arange(-0.5, len(pct)), minor=True)
        ax.grid(which="minor", color="white", linewidth=1.2)
        ax.grid(which="major", visible=False)
        ax.tick_params(which="both", length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(NOMBRE_TIPO[tipo], fontsize=9, color=COLOR_TIPO[tipo])
    letra(ejes[0], "a", x=-0.02)
    letra(ejes[1], "b", x=-0.02)
    encabezado(fig, "Cubo 3D: en qué mes se concentraron los casos de cada municipio",
               "Los 15 municipios con más casos. Cada renglón suma 100 dentro de su panel.")
    guardar(fig, "p4_07_heatmap_3d")


# ---------------------------------------------------------------------------------------
# Figura 8. Contraste de la hipótesis de la Ciudad de México
# ---------------------------------------------------------------------------------------
def hipotesis_cdmx():
    df = leer("h01_mezcla_de_atencion_por_entidad")
    r = leer("h02_correlacion_entre_entidades").set_index("factor")["r_con_hospitalizacion"]
    fig, ejes = plt.subplots(1, 2, figsize=(ANCHO, 2.9), sharey=True)
    plt.subplots_adjust(wspace=0.08)
    tam = 8 + 140 * df["casos"] / df["casos"].max()
    destacar = {"CIUDAD DE MÉXICO": "CDMX", "MÉXICO": "Edo. de México", "NUEVO LEÓN": "Nuevo León",
                "TABASCO": "Tabasco", "CHIAPAS": "Chiapas"}
    for ax, col, nombre, clave in [(ejes[0], "antigeno_pct", "Casos con prueba de antígeno (%)", "prueba de antígeno"),
                                   (ejes[1], "sector_privado_pct", "Casos atendidos en unidad privada (%)", "sector privado")]:
        colores = [NARANJA if e == "CIUDAD DE MÉXICO" else AZUL for e in df["nombre_entidad"]]
        ax.scatter(df[col], df["hospitalizacion_pct"], s=tam, c=colores, alpha=0.55, edgecolors="white",
                   linewidths=0.6)
        for _, f in df[df["nombre_entidad"].isin(destacar)].iterrows():
            nombre_e = f["nombre_entidad"]
            dx, dy, ha = 6, 3, "left"
            if col == "antigeno_pct" and nombre_e in ("NUEVO LEÓN", "MÉXICO"):
                dx, ha = -7, "right"
            if col == "sector_privado_pct" and nombre_e == "NUEVO LEÓN":
                dy = -10
            ax.annotate(destacar[nombre_e], (f[col], f["hospitalizacion_pct"]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=7.2, ha=ha,
                        color=NARANJA if nombre_e == "CIUDAD DE MÉXICO" else GRIS)
        ax.set_xlabel(nombre)
    ejes[0].set_ylabel("Hospitalizados entre casos (%)")
    ejes[0].set_ylim(0, 12.5)
    ejes[0].set_title(f"a   Prueba de antígeno:  $r = {r['prueba de antígeno']:.2f}$", fontsize=9)
    ejes[1].set_title(f"b   Unidad privada:  $r = {r['sector privado']:.2f}$", fontsize=9)
    encabezado(fig, "¿Por qué la CDMX hospitaliza tan poco? Dos explicaciones frente a los datos",
               "Cada punto es una entidad, de tamaño proporcional a sus casos. El antígeno no separa a la CDMX. El sector privado sí.")
    guardar(fig, "p4_08_hipotesis_cdmx")


# ---------------------------------------------------------------------------------------
# Figura 9. El ciclo semanal: inicio de síntomas contra ingreso
# ---------------------------------------------------------------------------------------
def dia_de_semana():
    df = leer("h04_dia_de_semana_sintomas_e_ingreso")
    fig, ax = plt.subplots(figsize=(ANCHO, 2.7))
    x = np.arange(7)
    ax.bar(x - 0.19, df["pct_inicios_sintomas"], width=0.36, color=AZUL)
    ax.bar(x + 0.19, df["pct_ingresos"], width=0.36, color=LINEA)
    ax.axhline(100 / 7, color=GRIS_SUAVE, lw=0.8, ls=(0, (3, 2)))
    for xi, v in zip(x, df["pct_inicios_sintomas"]):
        ax.text(xi - 0.19, v + 0.3, f"{v:.1f}", ha="center", fontsize=6.8, color=AZUL)
    for xi, v in zip(x, df["pct_ingresos"]):
        ax.text(xi + 0.19, v + 0.3, f"{v:.1f}", ha="center", fontsize=6.8, color=GRIS)
    ax.set_xticks(x, DIAS)
    ax.set_ylabel("% de los casos")
    ax.set_ylim(0, 23.5)
    solo_eje_y(ax)
    ax.text(0.995, 0.99, "inicio de síntomas", color=AZUL, transform=ax.transAxes, ha="right", va="top", fontsize=8.5)
    ax.text(0.995, 0.90, "ingreso a la unidad", color=GRIS, transform=ax.transAxes, ha="right", va="top", fontsize=8.5)
    encabezado(fig, "El lunes y el fin de semana",
               "Casos por día de inicio de síntomas y por día de ingreso. Punteado: 14.3 %, si todos los días pesaran igual.")
    guardar(fig, "p4_09_dia_de_semana")


if __name__ == "__main__":
    preparar_estilo()
    os.makedirs(SALIDA, exist_ok=True)
    operaciones_olap()
    slice_hospitalizado()
    rollup_tiempo()
    rollup_entidad()
    drilldown_tiempo()
    slice_hospitalizados_semana()
    heatmap_3d()
    hipotesis_cdmx()
    dia_de_semana()
    print("Listo. Revisa la carpeta graficas/.")
