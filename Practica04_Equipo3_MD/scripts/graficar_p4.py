"""
Práctica 04, Equipo 3 (Persona 2). Pasos 5, 6 y 10: una gráfica por cubo explorado.

Dibuja a partir de los CSV de evidencias/olap/, así cada cifra de una gráfica tiene detrás un
archivo que se puede abrir. Los CSV salen de sql/olap/. Mismo estilo que graficar_p3.py de la
P3 (paleta, tipografía y reglas): una sola tinta por categoría en todas las gráficas, nunca un
eje doble, y paneles separados cuando dos medidas tienen escalas distintas.

Uso, parado en Practica04_Equipo3_MD/:
    python scripts/exportar_consultas.py sql/olap olap
    python scripts/graficar_p4.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.dates import DateFormatter
from matplotlib.ticker import FuncFormatter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "evidencias", "olap")
SALIDA = os.path.join(RAIZ, "graficas")

SUPERFICIE = "#fcfcfb"
TEXTO = "#0b0b0b"
TEXTO_2 = "#52514e"
REJILLA = "#e4e3df"
AZUL = "#2a78d6"
NARANJA = "#eb6834"
AQUA = "#1baf7a"
AMARILLO = "#eda100"
NEUTRO = "#9c9b95"
SECUENCIAL = LinearSegmentedColormap.from_list("azules", ["#eef4fc", "#8db8ec", AZUL, "#0f3f7a"])
SECUENCIAL_NARANJA = LinearSegmentedColormap.from_list("naranjas", ["#fdf0ea", "#f5b394", NARANJA, "#8a3110"])
# El color sigue al tipo de paciente en todas las gráficas.
COLOR_TIPO = {"AMBULATORIO": AZUL, "HOSPITALIZADO": NARANJA}
ETIQUETA_TIPO = {"AMBULATORIO": "Ambulatorios", "HOSPITALIZADO": "Hospitalizados"}
ORDEN_ETARIO = ["0-17 (MENORES DE EDAD)", "18-39", "40-59", "60 Y MÁS (PERSONAS ADULTAS MAYORES)"]
ETIQUETA_ETARIO = {"0-17 (MENORES DE EDAD)": "0-17", "18-39": "18-39", "40-59": "40-59",
                   "60 Y MÁS (PERSONAS ADULTAS MAYORES)": "60 y más"}
MESES = ["2022-01", "2022-02", "2022-03", "2022-04", "2022-05", "2022-06", "2023-01"]
ETIQUETA_MES = dict(zip(MESES, ["Ene 22", "Feb 22", "Mar 22", "Abr 22", "May 22", "Jun 22", "Ene 23"]))
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]

plt.rcParams.update({
    "figure.facecolor": SUPERFICIE, "axes.facecolor": SUPERFICIE, "savefig.facecolor": SUPERFICIE,
    "font.size": 10, "text.color": TEXTO, "axes.labelcolor": TEXTO_2,
    "xtick.color": TEXTO_2, "ytick.color": TEXTO_2, "axes.edgecolor": REJILLA,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False,
})
MILES = FuncFormatter(lambda x, _: f"{x:,.0f}")


def nombre_propio(texto):
    """IZTAPALAPA -> Iztapalapa, MICHOACÁN DE OCAMPO -> Michoacán de Ocampo."""
    menores = {"de", "del", "la", "las", "los", "y"}
    palabras = texto.lower().split()
    return " ".join(p if (i > 0 and p in menores) else p[:1].upper() + p[1:] for i, p in enumerate(palabras))


def leer(nombre):
    return pd.read_csv(os.path.join(DATOS, f"{nombre}.csv"))


def guardar(fig, nombre):
    fig.savefig(os.path.join(SALIDA, f"{nombre}.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Generada {nombre}.png")


def nota(fig, texto, y=-0.02):
    fig.text(0.01, y, texto, fontsize=8.5, color=TEXTO_2, va="top", wrap=True)


def titulo(fig, texto):
    fig.suptitle(texto, x=0.01, ha="left", fontsize=12, fontweight="bold")


def sin_marco(ax):
    ax.grid(False)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)


def rotular_barras_h(ax, valores, formato="{:,.0f}", tope=None):
    tope = tope or max(valores)
    for i, v in enumerate(valores):
        ax.text(v + tope * 0.01, i, formato.format(v), va="center", fontsize=9, color=TEXTO_2)
    ax.set_xlim(0, tope * 1.16)


# ---------------------------------------------------------------------------------------
# 0D
# ---------------------------------------------------------------------------------------
def cubo_0d():
    t = leer("o02_total_indicadores").iloc[0]
    etapas = [("Casos", t["casos"]), ("Confirmados", t["confirmados"]),
              ("Hospitalizados", t["hospitalizados"]), ("Defunciones de confirmados", t["defunciones_confirmados"])]
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    nombres = [e[0] for e in etapas][::-1]
    valores = [e[1] for e in etapas][::-1]
    ax.barh(nombres, valores, color=[NEUTRO, NARANJA, AZUL, AZUL], height=0.6)
    for i, v in enumerate(valores):
        ax.text(v + t["casos"] * 0.01, i, f"{v:,.0f}  ({100 * v / t['casos']:.2f} % de los casos)",
                va="center", fontsize=9, color=TEXTO_2)
    ax.set_xlim(0, t["casos"] * 1.45)
    ax.xaxis.set_major_formatter(MILES)
    ax.grid(axis="y", visible=False)
    ax.set_title("Cubo 0D: el total de la lattice en una sola fila")
    nota(fig, f"Positividad {t['positividad_pct']:.2f} %. Hospitalización {t['hospitalizacion_pct']:.2f} %. "
              f"Letalidad entre confirmados {t['letalidad_pct']:.3f} % (con sum(defunciones) saldría "
              f"{t['letalidad_mal_calculada_pct']:.3f} %). Edad promedio {t['edad_prom']:.1f} años.")
    guardar(fig, "p4_01_cubo_0d_total")


# ---------------------------------------------------------------------------------------
# 1D
# ---------------------------------------------------------------------------------------
def slice_hospitalizado():
    df = leer("o06_1d_slice_hospitalizado")
    fig, (izq, der) = plt.subplots(1, 2, figsize=(11, 4.2), width_ratios=[1.3, 1])
    x = np.arange(len(ORDEN_ETARIO))
    for k, tipo in enumerate(["AMBULATORIO", "HOSPITALIZADO"]):
        d = df[df["tipo_paciente_desc"] == tipo].set_index("grupo_etario").loc[ORDEN_ETARIO]
        barras = izq.bar(x + (k - 0.5) * 0.38, d["pct_del_tipo"], width=0.38, color=COLOR_TIPO[tipo],
                         label=ETIQUETA_TIPO[tipo])
        for b, v in zip(barras, d["pct_del_tipo"]):
            izq.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.1f}", ha="center", fontsize=8.5, color=TEXTO_2)
    izq.set_xticks(x, [ETIQUETA_ETARIO[g] for g in ORDEN_ETARIO])
    izq.set_ylabel("% de los casos del tipo")
    izq.set_xlabel("Grupo de edad (años)")
    izq.grid(axis="x", visible=False)
    izq.legend(loc="upper left")
    izq.set_title("Distribución por edad", fontsize=10)
    d = df[df["tipo_paciente_desc"] == "HOSPITALIZADO"].set_index("grupo_etario").loc[ORDEN_ETARIO]
    der.bar(x, d["letalidad_pct"], color=NARANJA, width=0.6)
    for xi, v, n in zip(x, d["letalidad_pct"], d["confirmados"]):
        der.text(xi, v + 1, f"{v:.1f} %\nn={n:,.0f}", ha="center", fontsize=8.5, color=TEXTO_2)
    der.set_xticks(x, [ETIQUETA_ETARIO[g] for g in ORDEN_ETARIO])
    der.set_ylim(0, d["letalidad_pct"].max() * 1.25)
    der.set_ylabel("Letalidad entre confirmados (%)")
    der.set_xlabel("Grupo de edad (años)")
    der.grid(axis="x", visible=False)
    der.set_title("Slice HOSPITALIZADO: letalidad", fontsize=10)
    titulo(fig, "Cubo 1D tipo de paciente: slice en HOSPITALIZADO, abierto por grupo de edad")
    fig.tight_layout()
    nota(fig, "Entre los ambulatorios no hay defunciones de confirmados, así que su letalidad es 0 en todos los grupos. "
              "n = confirmados del grupo.")
    guardar(fig, "p4_02_slice_hospitalizado")


def rollup_tiempo():
    df = leer("o09_1d_rollup_tiempo")
    meses = df[df["nivel"] == "mes"]
    trimestres = df[df["nivel"] == "trimestre"]
    anios = df[df["nivel"] == "año"]
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4), width_ratios=[2.6, 1.3, 0.7], sharey=True)
    colores = [AZUL if m in MESES else NEUTRO for m in meses["anio_mes"]]
    ejes[0].bar(meses["anio_mes"], meses["casos"], color=colores, width=0.8)
    ejes[0].tick_params(axis="x", rotation=70)
    ejes[0].set_title("Mes", fontsize=10)
    etiquetas_t = [f"{int(a)}-T{int(t)}" for a, t in zip(trimestres["anio"], trimestres["trimestre"])]
    colores_t = [AZUL if m > 0 else NEUTRO for m in trimestres["meses_con_extracto"]]
    ejes[1].bar(etiquetas_t, trimestres["casos"], color=colores_t, width=0.7)
    ejes[1].tick_params(axis="x", rotation=70)
    ejes[1].set_title("Trimestre", fontsize=10)
    ejes[2].bar(anios["anio"].astype(int).astype(str), anios["casos"], color=AZUL, width=0.6)
    for xi, (v, m) in enumerate(zip(anios["casos"], anios["meses_con_extracto"])):
        ejes[2].text(xi, v, f"{v / 1e6:.2f} M\n({int(m)} mes{'es' if m != 1 else ''})", ha="center", va="bottom",
                     fontsize=8.5, color=TEXTO_2)
    ejes[2].set_title("Año", fontsize=10)
    for ax in ejes:
        ax.grid(axis="x", visible=False)
    ejes[0].yaxis.set_major_formatter(MILES)
    ejes[0].set_ylabel("Casos")
    ejes[2].set_ylim(0, anios["casos"].max() * 1.18)
    titulo(fig, "Cubo 1D tiempo: roll-up mes → trimestre → año")
    fig.tight_layout()
    nota(fig, "En gris, los meses y trimestres que no cubre ningún extracto (255 casos en total). "
              "El año 2022 junta seis meses de datos y 2023 solo uno: la comparación entre años no es justa.")
    guardar(fig, "p4_03_rollup_tiempo")


# ---------------------------------------------------------------------------------------
# 2D municipio x tipo de paciente
# ---------------------------------------------------------------------------------------
def rollup_entidad():
    df = leer("o13_2d_rollup_municipio_entidad")
    nacional = df[df["nivel"] == "país"].iloc[0]
    ent = df[df["nivel"] == "entidad"].sort_values("hospitalizacion_pct")
    cdmx = leer("o15_2d_drilldown_cdmx")
    cdmx = cdmx[cdmx["casos"] >= 100].sort_values("hospitalizacion_pct")
    fig, (izq, der) = plt.subplots(1, 2, figsize=(12, 8), width_ratios=[1.25, 1])
    colores = [NARANJA if e == "CIUDAD DE MÉXICO" else AZUL for e in ent["ambito"]]
    izq.barh(ent["ambito"].map(nombre_propio), ent["hospitalizacion_pct"], color=colores, height=0.75)
    izq.axvline(nacional["hospitalizacion_pct"], color=TEXTO_2, linewidth=1, linestyle="--")
    izq.text(nacional["hospitalizacion_pct"] + 0.15, -1.1, f"Nacional {nacional['hospitalizacion_pct']:.2f} %",
             fontsize=8.5, color=TEXTO_2)
    rotular_barras_h(izq, ent["hospitalizacion_pct"].tolist(), "{:.2f}")
    izq.tick_params(axis="y", labelsize=8.5)
    izq.grid(axis="y", visible=False)
    izq.set_xlabel("Hospitalizados / casos (%)")
    izq.set_title("Roll-up a entidad", fontsize=10)
    der.barh(cdmx["nombre_municipio"].map(nombre_propio), cdmx["hospitalizacion_pct"], color=NARANJA, height=0.7)
    rotular_barras_h(der, cdmx["hospitalizacion_pct"].tolist(), "{:.2f}", tope=ent["hospitalizacion_pct"].max())
    der.tick_params(axis="y", labelsize=8.5)
    der.grid(axis="y", visible=False)
    der.set_xlabel("Hospitalizados / casos (%)")
    der.set_title("Drill-down: alcaldías de la Ciudad de México", fontsize=10)
    titulo(fig, "Cubo 2D municipio × tipo de paciente: porcentaje de hospitalizados")
    fig.tight_layout()
    nota(fig, "Las dos gráficas usan la misma escala. La Ciudad de México tiene el 31.9 % de los casos y una "
              "hospitalización de 1.78 %. Se omite el municipio NO ESPECIFICADO (4 casos).")
    guardar(fig, "p4_04_rollup_entidad_drilldown_cdmx")


def dice_iztapalapa_gam():
    df = leer("o12_2d_dice_hospitalizados_iztapalapa_gam").set_index("ambito")
    orden = ["IZTAPALAPA", "GUSTAVO A. MADERO", "CIUDAD DE MÉXICO", "NACIONAL"]
    df = df.loc[orden]
    medidas = [("letalidad_pct", "Letalidad entre\nconfirmados (%)", "{:.1f}"),
               ("uci_pct", "Ingreso a UCI (%)", "{:.2f}"),
               ("edad_prom", "Edad promedio (años)", "{:.1f}"),
               ("dias_ingreso_prom", "Días de síntomas\na ingreso", "{:.2f}")]
    fig, ejes = plt.subplots(1, 4, figsize=(12, 3.6), sharey=True)
    colores = [NARANJA, NARANJA, NEUTRO, NEUTRO]
    etiquetas = ["Iztapalapa", "Gustavo A. Madero", "CDMX completa", "Nacional"]
    for ax, (col, nombre, fmt) in zip(ejes, medidas):
        ax.barh(etiquetas[::-1], df[col].values[::-1], color=colores[::-1], height=0.6)
        rotular_barras_h(ax, df[col].values[::-1].tolist(), fmt)
        ax.set_title(nombre, fontsize=10)
        ax.grid(axis="y", visible=False)
    titulo(fig, "Dice: hospitalizados de Iztapalapa y Gustavo A. Madero contra su entidad y el país")
    fig.tight_layout()
    nota(fig, "Hospitalizados: Iztapalapa 1,983, Gustavo A. Madero 1,966, Ciudad de México 11,902 y nacional 101,630.")
    guardar(fig, "p4_05_dice_iztapalapa_gam")


# ---------------------------------------------------------------------------------------
# 2D tipo de paciente x tiempo
# ---------------------------------------------------------------------------------------
def drilldown_tiempo():
    mes = leer("o18_2d_tipo_por_mes")
    mes = mes[mes["anio_mes"].isin(MESES)]
    sem = leer("o19_2d_tipo_por_semana")
    sem["inicio_semana"] = pd.to_datetime(sem["inicio_semana"])
    sem = sem[(sem["ambulatorios"] + sem["hospitalizados"]) >= 1000]
    dia = leer("o20_2d_tipo_por_dia")
    dia["fecha"] = pd.to_datetime(dia["fecha"])
    dia = dia[(dia["fecha"] >= "2022-01-01") & (dia["fecha"] <= "2022-06-15")]

    fig = plt.figure(figsize=(10, 10.5))
    rejilla = fig.add_gridspec(3, 2, height_ratios=[1, 1.1, 1.1], width_ratios=[4.2, 1])
    ax = fig.add_subplot(rejilla[0, :])
    x = np.arange(len(mes))
    for k, (tipo, col) in enumerate([("AMBULATORIO", "ambulatorios"), ("HOSPITALIZADO", "hospitalizados")]):
        indice = 100 * mes[col] / mes[col].max()
        barras = ax.bar(x + (k - 0.5) * 0.38, indice, width=0.38, color=COLOR_TIPO[tipo], label=ETIQUETA_TIPO[tipo])
        for b, v, n in zip(barras, indice, mes[col]):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{n:,.0f}", ha="center", fontsize=7.5, color=TEXTO_2,
                    rotation=90, va="bottom")
    ax.set_xticks(x, [ETIQUETA_MES[m] for m in mes["anio_mes"]])
    ax.set_ylim(0, 135)
    ax.set_ylabel("% del máximo mensual del tipo")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    ax.set_title("Mes: el máximo de ambulatorios cae en enero y el de hospitalizados en febrero", fontsize=10)

    ax22 = fig.add_subplot(rejilla[1, 0])
    ax23 = fig.add_subplot(rejilla[1, 1], sharey=ax22)
    for ax, anio in [(ax22, 2022), (ax23, 2023)]:
        d = sem[sem["anio_epi"] == anio] if anio == 2023 else sem[sem["anio_epi"] <= 2022]
        for tipo, col in [("AMBULATORIO", "indice_ambulatorios"), ("HOSPITALIZADO", "indice_hospitalizados")]:
            ax.plot(d["inicio_semana"], d[col], color=COLOR_TIPO[tipo], linewidth=2, marker="o", markersize=3.5,
                    label=ETIQUETA_TIPO[tipo])
        ax.xaxis.set_major_formatter(DateFormatter("%d/%m/%y"))
        ax.tick_params(axis="x", rotation=30)
        if anio == 2023:
            ax.set_xticks(d["inicio_semana"])
            ax.set_xlim(d["inicio_semana"].min() - pd.Timedelta(days=3), d["inicio_semana"].max() + pd.Timedelta(days=3))
    ax22.axvline(pd.Timestamp("2022-01-30"), color=TEXTO_2, linewidth=1, linestyle=":")
    ax22.text(pd.Timestamp("2022-02-03"), 103, "Semana 5 (30 ene a 5 feb): máximo de los dos", fontsize=8.5, color=TEXTO_2)
    ax22.set_ylim(0, 112)
    ax22.set_ylabel("% del máximo semanal del tipo")
    ax22.legend(loc="center right")
    ax22.set_title("Semana: los máximos coinciden, pero los hospitalizados suben después y bajan lento", fontsize=10)
    ax23.set_title("Ene 2023", fontsize=10)
    ax23.tick_params(axis="y", labelleft=False)

    ax = fig.add_subplot(rejilla[2, :])
    ax.plot(dia["fecha"], dia["ambulatorios"], color=AZUL, linewidth=1.2)
    lunes = dia[dia["dia_semana"] == 1]
    ax.scatter(lunes["fecha"], lunes["ambulatorios"], color=AZUL, s=14, zorder=3, label="Lunes")
    ax.yaxis.set_major_formatter(MILES)
    ax.xaxis.set_major_formatter(DateFormatter("%d/%m/%y"))
    ax.set_ylabel("Ambulatorios por día")
    ax.legend(loc="upper right")
    ax.set_title("Día: aparece un ciclo semanal con máximos en lunes que no se ve en semanas ni meses", fontsize=10)
    titulo(fig, "Cubo 2D tipo de paciente × tiempo: drill-down mes → semana → día")
    fig.tight_layout()
    nota(fig, "Semanas con menos de 1,000 casos omitidas. En el panel de día se muestra enero a junio de 2022.", y=-0.005)
    guardar(fig, "p4_06_drilldown_tiempo")


def slice_hospitalizados_semana():
    df = leer("o22_2d_slice_hospitalizados_por_semana")
    df["inicio_semana"] = pd.to_datetime(df["inicio_semana"])
    df = df[df["hospitalizados"] >= 500]
    res = leer("h06_hospitalizados_por_resultado_y_mes")
    fig, ejes = plt.subplots(1, 3, figsize=(13, 4.4), width_ratios=[1.5, 0.35, 1.2])
    for ax, d in [(ejes[0], df[df["anio_epi"] <= 2022]), (ejes[1], df[df["anio_epi"] == 2023])]:
        ax.plot(d["inicio_semana"], d["confirmados_pct"], color=NARANJA, linewidth=2, marker="o", markersize=3.5,
                label="Confirmados entre hospitalizados")
        ax.plot(d["inicio_semana"], d["letalidad_pct"], color=TEXTO_2, linewidth=2, marker="o", markersize=3.5,
                label="Letalidad entre hospitalizados confirmados")
        ax.set_ylim(0, 80)
        ax.xaxis.set_major_formatter(DateFormatter("%d/%m/%y"))
        ax.tick_params(axis="x", rotation=30)
    ejes[1].set_xticks(df[df["anio_epi"] == 2023]["inicio_semana"])
    ejes[1].set_xlim(pd.Timestamp("2022-12-29"), pd.Timestamp("2023-01-11"))
    ejes[0].set_ylabel("%")
    ejes[0].legend(loc="upper right")
    ejes[0].set_title("Slice HOSPITALIZADO por semana", fontsize=10)
    ejes[1].set_title("Ene 2023", fontsize=10)
    ejes[1].tick_params(axis="y", labelleft=False)
    ax = ejes[2]
    x = np.arange(len(res))
    abajo = np.zeros(len(res))
    for col, color, nombre in [("confirmados_pct", NARANJA, "Confirmado"), ("negativos_pct", AZUL, "Negativo"),
                               ("sin_resultado_pct", NEUTRO, "Sin resultado")]:
        ax.bar(x, res[col], bottom=abajo, color=color, width=0.65, label=nombre)
        abajo += res[col].values
    for xi, v in zip(x, res["confirmados_pct"]):
        ax.text(xi, v / 2, f"{v:.0f}", ha="center", va="center", fontsize=8.5, color="white")
    ax.set_xticks(x, [ETIQUETA_MES[m] for m in res["anio_mes"]])
    ax.set_ylim(0, 100)
    ax.set_ylabel("% de los hospitalizados")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    ax.set_title("Resultado de los hospitalizados por mes", fontsize=10)
    titulo(fig, "Después de la ola, la mayoría de los hospitalizados del registro no tenía COVID confirmado")
    fig.tight_layout()
    nota(fig, "Semanas con menos de 500 hospitalizados omitidas. Resultado según la clasificación final.", y=-0.06)
    guardar(fig, "p4_07_slice_hospitalizados_semana")


# ---------------------------------------------------------------------------------------
# 3D tipo de paciente x municipio x mes
# ---------------------------------------------------------------------------------------
def heatmap_3d():
    df = leer("o27_3d_matriz_top15")
    df["etiqueta"] = [nombre_propio(m) + ("" if e == "CIUDAD DE MÉXICO" else f" ({nombre_propio(e)})")
                      for m, e in zip(df["nombre_municipio"], df["nombre_entidad"])]
    fig, ejes = plt.subplots(1, 2, figsize=(13, 6.8), sharey=True)
    for ax, tipo, mapa in [(ejes[0], "AMBULATORIO", SECUENCIAL), (ejes[1], "HOSPITALIZADO", SECUENCIAL_NARANJA)]:
        d = df[df["tipo_paciente_desc"] == tipo].set_index("etiqueta")[MESES].fillna(0)
        # Porcentaje de los casos de ese municipio y tipo que cae en cada mes: así se ve cuándo,
        # sin que los municipios grandes dominen la escala.
        pct = d.div(d.sum(axis=1), axis=0) * 100
        img = ax.imshow(pct.values, cmap=mapa, aspect="auto", vmin=0, vmax=60)
        for i in range(pct.shape[0]):
            for j in range(pct.shape[1]):
                v = pct.iat[i, j]
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.5, color="white" if v > 33 else TEXTO)
        ax.set_xticks(range(len(MESES)), [ETIQUETA_MES[m] for m in MESES], rotation=45)
        ax.set_yticks(range(len(pct)), pct.index, fontsize=8.5)
        sin_marco(ax)
        ax.set_title(f"{ETIQUETA_TIPO[tipo]}: % de sus casos en cada mes", fontsize=10)
        fig.colorbar(img, ax=ax, shrink=0.6, pad=0.02)
    titulo(fig, "Cubo 3D tipo de paciente × municipio × mes: los 15 municipios con más casos")
    fig.tight_layout()
    nota(fig, "Cada renglón suma 100 dentro de su panel. Los ambulatorios se concentran en enero y los hospitalizados "
              "en febrero en casi todos los municipios.")
    guardar(fig, "p4_08_heatmap_3d")


def dice_3d_semana():
    df = leer("o25_3d_drilldown_semana")
    df["inicio_semana"] = pd.to_datetime(df["inicio_semana"])
    # Tres medidas de escala distinta: un panel para cada una, con el eje x compartido.
    fig, ejes = plt.subplots(3, 1, figsize=(10, 8), sharex=True, height_ratios=[1.1, 1, 1])
    estilos = {"IZTAPALAPA": "-", "GUSTAVO A. MADERO": "--"}
    for mun, d in df.groupby("nombre_municipio"):
        ejes[0].plot(d["inicio_semana"], d["ambulatorios"], color=AZUL, linestyle=estilos[mun], linewidth=2,
                     marker="o", markersize=3.5, label=nombre_propio(mun))
        ejes[1].plot(d["inicio_semana"], d["hospitalizados"], color=NARANJA, linestyle=estilos[mun], linewidth=2,
                     marker="o", markersize=3.5, label=nombre_propio(mun))
        ejes[2].plot(d["inicio_semana"], d["hospitalizacion_pct"], color=TEXTO_2, linestyle=estilos[mun], linewidth=2,
                     marker="o", markersize=3.5, label=nombre_propio(mun))
    ejes[0].yaxis.set_major_formatter(MILES)
    ejes[0].set_ylabel("Ambulatorios")
    ejes[1].set_ylabel("Hospitalizados")
    ejes[2].set_ylabel("Hospitalizados / casos (%)")
    for ax in ejes:
        ax.legend(loc="upper right" if ax is not ejes[2] else "upper left", fontsize=8.5)
    ejes[2].xaxis.set_major_formatter(DateFormatter("%d/%m/%y"))
    ejes[2].set_xlabel("Inicio de la semana epidemiológica")
    titulo(fig, "Dice 3D: Iztapalapa y Gustavo A. Madero, enero a marzo de 2022, drill-down a semana")
    fig.tight_layout()
    nota(fig, "Línea continua: Iztapalapa. Línea discontinua: Gustavo A. Madero. Cada panel tiene su propia escala.")
    guardar(fig, "p4_09_dice_3d_semana")


def dia_de_semana():
    df = leer("h04_dia_de_semana_sintomas_e_ingreso")
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    x = np.arange(7)
    ax.bar(x - 0.2, df["pct_inicios_sintomas"], width=0.4, color=AZUL, label="Inicio de síntomas")
    ax.bar(x + 0.2, df["pct_ingresos"], width=0.4, color=NEUTRO, label="Ingreso a la unidad")
    ax.axhline(100 / 7, color=TEXTO_2, linewidth=1, linestyle=":")
    ax.text(6.45, 100 / 7 + 0.3, "14.3 %", fontsize=8.5, color=TEXTO_2, ha="right")
    ax.set_xticks(x, DIAS)
    ax.set_ylabel("% de los casos")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")
    ax.set_title("Casos por día de la semana de inicio de síntomas y de ingreso")
    nota(fig, "La línea punteada es el 14.3 % que tendría cada día si los casos se repartieran igual.")
    guardar(fig, "p4_10_dia_de_semana")


if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    cubo_0d()
    slice_hospitalizado()
    rollup_tiempo()
    rollup_entidad()
    dice_iztapalapa_gam()
    drilldown_tiempo()
    slice_hospitalizados_semana()
    heatmap_3d()
    dice_3d_semana()
    dia_de_semana()
    print("Listo. Revisa la carpeta graficas/.")
