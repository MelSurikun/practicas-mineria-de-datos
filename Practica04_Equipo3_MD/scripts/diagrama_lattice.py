"""
Práctica 04, Equipo 3 (Persona 1). Paso 3: el diagrama de la lattice.

Dibuja dos figuras a partir de la misma recursión de lattice.py:
    diagramas/lattice.png      n = 3, los 8 cubos con sus enlaces, jerarquías, medidas y conteo
    diagramas/lattice_n5.png   n = 5, hasta 3 cubos representativos por nivel y el conteo de los 32

Si existe evidencias/lattice/filas_por_cubo_n3.csv (lattice.py --ejecutar), cada caja de la
figura de n = 3 muestra cuántas filas (celdas no vacías) tiene su cubo.

Uso, parado en Practica04_Equipo3_MD/:
    python scripts/diagrama_lattice.py
"""
import csv
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from lattice import DIMENSIONES_EXTRA_N5, DIMENSIONES_N3, nombre_cubo, subconjuntos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Misma paleta que diagrama_flujo_etl.py de la P3.
SUPERFICIE = "#fcfcfb"
TEXTO = "#0b0b0b"
TEXTO_2 = "#52514e"
LINEA = "#6f6e69"
AZUL = "#2a78d6"
AZUL_CLARO = "#eaf2fc"

ETIQUETA = {"tema": "Tipo de paciente", "espacio": "Municipio", "tiempo": "Día",
            "edad": "Grupo de edad", "diagnostico": "Clasificación"}
CORTA = {"tema": "TP", "espacio": "MUN", "tiempo": "DÍA", "edad": "EDAD", "diagnostico": "CLAS"}


def caja(ax, cx, cy, ancho, alto, titulo, detalle="", nota="", punteada=False, relleno="white"):
    ax.add_patch(FancyBboxPatch((cx - ancho / 2, cy - alto / 2), ancho, alto,
                                boxstyle="round,pad=0,rounding_size=0.08", facecolor=relleno,
                                edgecolor=AZUL, linewidth=1.3, linestyle="--" if punteada else "-"))
    lineas = [(titulo, 9.5, "bold", TEXTO, "normal"), (detalle, 8.5, "normal", TEXTO, "normal"),
              (nota, 7.8, "normal", TEXTO_2, "italic")]
    lineas = [l for l in lineas if l[0]]
    paso = 0.27
    y0 = cy + paso * (len(lineas) - 1) / 2
    for i, (texto, tam, peso, color, estilo) in enumerate(lineas):
        ax.text(cx, y0 - i * paso, texto, ha="center", va="center", fontsize=tam, fontweight=peso,
                color=color, style=estilo)


def flecha(ax, a, b, **kw):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=LINEA, linewidth=1.3, **kw))


def clave(cubo):
    """Tupla con los nombres de las dimensiones: sirve como llave de diccionario."""
    return tuple(d["nombre"] for d in cubo)


def posiciones(cubos_por_nivel, centro_x, sep_x, y_arriba, sep_y):
    pos = {}
    for k, cubos in enumerate(cubos_por_nivel):
        m = len(cubos)
        for j, c in enumerate(cubos):
            pos[clave(c)] = (centro_x + (j - (m - 1) / 2) * sep_x, y_arriba - k * sep_y)
    return pos


def enlaces(ax, pos, alto):
    """Une cada cubo con los del nivel siguiente que lo contienen (difieren en una dimensión)."""
    for c, (x, y) in pos.items():
        for d, (x2, y2) in pos.items():
            if len(d) == len(c) + 1 and set(c) <= set(d):
                ax.plot([x, x2], [y - alto / 2, y2 + alto / 2], color=LINEA, linewidth=1.0, alpha=0.7, zorder=0)


def leer_filas():
    ruta = os.path.join(RAIZ, "evidencias", "lattice", "filas_por_cubo_n3.csv")
    if not os.path.exists(ruta):
        return {}
    with open(ruta, encoding="utf-8") as f:
        return {r["cubo"]: int(r["filas"]) for r in csv.DictReader(f)}


def flecha_rollup(ax, x, y_arriba, y_abajo):
    flecha(ax, (x, y_abajo), (x, y_arriba))
    ax.text(x - 0.22, (y_arriba + y_abajo) / 2, "roll-up (quitar dimensión o subir de nivel)",
            rotation=90, ha="center", va="center", fontsize=8.5, color=TEXTO_2)
    flecha(ax, (x + 0.35, y_arriba), (x + 0.35, y_abajo))
    ax.text(x + 0.6, (y_arriba + y_abajo) / 2, "drill-down (agregar dimensión o bajar de nivel)",
            rotation=90, ha="center", va="center", fontsize=8.5, color=TEXTO_2)


def figura_n3():
    dims = DIMENSIONES_N3
    n = len(dims)
    cubos = sorted(subconjuntos(dims), key=len)
    por_nivel = [[c for c in cubos if len(c) == k] for k in range(n + 1)]
    filas = leer_filas()

    fig, ax = plt.subplots(figsize=(16.5, 9.2), facecolor=SUPERFICIE)
    ax.set_xlim(0, 17.9)
    ax.set_ylim(0, 9.6)
    ax.axis("off")

    ancho, alto = 3.4, 1.15
    pos = posiciones(por_nivel, centro_x=7.35, sep_x=3.65, y_arriba=8.3, sep_y=2.25)
    enlaces(ax, pos, alto)
    for c in cubos:
        x, y = pos[clave(c)]
        titulo = " × ".join(ETIQUETA[d["nombre"]] for d in c) or "Total (sin dimensiones)"
        nombre = nombre_cubo(c)
        detalle = (f"{filas[nombre]:,} fila{'s' if filas[nombre] != 1 else ''}" if nombre in filas else "")
        nota = " × ".join(d["nombre"] for d in c) or "AVG, MIN, MAX, COUNT"
        caja(ax, x, y, ancho, alto, titulo, detalle, nota, relleno=AZUL_CLARO if not c else "white")

    for k, cubos_k in enumerate(por_nivel):
        y = 8.3 - k * 2.25
        ax.text(0.95, y + 0.15, f"Nivel {k} ({k}D)", ha="center", va="center", fontsize=10,
                fontweight="bold", color=AZUL)
        ax.text(0.95, y - 0.2, f"C({n},{k}) = {len(cubos_k)} cubo{'s' if len(cubos_k) != 1 else ''}",
                ha="center", va="center", fontsize=8.8, color=TEXTO_2)
    flecha_rollup(ax, 13.15, 8.3, 8.3 - 3 * 2.25)

    # Panel derecho: conteo, jerarquías y medidas.
    x0 = 14.2
    producto = math.prod(len(d["jerarquia"]) + 1 for d in dims)
    bloques = [
        ("Conteo", [f"2^n = 2^{n} = {2 ** n} cubos",
                    "Por nivel: 1, 3, 3, 1",
                    "Con niveles de jerarquía:",
                    f"(1+1) × (3+1) × (4+1) = {producto} cuboides"]),
        ("Jerarquías", ["Tema: tipo de paciente",
                        "Espacio: municipio → entidad → país",
                        "Tiempo: día → mes → trimestre → año",
                        "    y día → semana epi → año epi"]),
        ("Medidas de cada cubo", ["COUNT(*), SUM de confirmados,",
                                  "hospitalizados y defunciones",
                                  "AVG, MIN, MAX y STDDEV de edad",
                                  "y de días de síntomas a ingreso",
                                  "Letalidad = Σ def. confirmadas / Σ conf."]),
        ("Fuente", ["olap.v_hechos (vista sobre la", "estrella de la P3, 2,099,997 casos)",
                    "Ningún cubo se guarda como tabla"]),
    ]
    y = 8.85
    for titulo, renglones in bloques:
        ax.text(x0, y, titulo, ha="left", va="center", fontsize=10, fontweight="bold", color=AZUL)
        y -= 0.36
        for r in renglones:
            ax.text(x0, y, r, ha="left", va="center", fontsize=8.6, color=TEXTO)
            y -= 0.31
        y -= 0.22

    nota_filas = " Las filas son las celdas no vacías de cada cubo con el tiempo a nivel día." if filas else ""
    ax.text(0.3, 0.25, "Cada línea une dos cubos que difieren en una sola dimensión." + nota_filas,
            ha="left", va="center", fontsize=8.6, color=TEXTO_2)
    ax.set_title("Lattice de cubos (n = 3): tipo de paciente, municipio de residencia y fecha de síntomas",
                 loc="left", fontsize=13, fontweight="bold", color=TEXTO)
    guardar(fig, "lattice.png")


def figura_n5():
    dims = DIMENSIONES_N3 + DIMENSIONES_EXTRA_N5
    n = len(dims)
    cubos = sorted(subconjuntos(dims), key=len)
    por_nivel_todos = [[c for c in cubos if len(c) == k] for k in range(n + 1)]
    mostrar = 3
    por_nivel = [cs[:mostrar] for cs in por_nivel_todos]

    sep_y = 1.55
    y_arriba = 9.3
    fig, ax = plt.subplots(figsize=(16, 10.6), facecolor=SUPERFICIE)
    ax.set_xlim(0, 17.2)
    ax.set_ylim(0, 10.2)
    ax.axis("off")

    ancho, alto = 2.7, 0.85
    pos = posiciones(por_nivel, centro_x=5.9, sep_x=3.0, y_arriba=y_arriba, sep_y=sep_y)
    enlaces(ax, pos, alto)
    for c in (c for cs in por_nivel for c in cs):
        x, y = pos[clave(c)]
        titulo = " × ".join(CORTA[d["nombre"]] for d in c) or "Total"
        nota = " × ".join(d["nombre"] for d in c) if 0 < len(c) <= 2 else ("AVG, MIN, MAX, COUNT" if not c else "")
        caja(ax, x, y, ancho if len(c) < 5 else 3.4, alto, titulo, nota=nota, relleno=AZUL_CLARO if not c else "white")

    for k, todos in enumerate(por_nivel_todos):
        y = y_arriba - k * sep_y
        ax.text(0.75, y + 0.15, f"Nivel {k} ({k}D)", ha="center", va="center", fontsize=10,
                fontweight="bold", color=AZUL)
        ax.text(0.75, y - 0.2, f"C({n},{k}) = {len(todos)}", ha="center", va="center", fontsize=8.8, color=TEXTO_2)
        faltan = len(todos) - len(por_nivel[k])
        if faltan:
            x_ultimo = max(px for c, (px, py) in pos.items() if len(c) == k)
            caja(ax, x_ultimo + 2.55, y, 1.7, alto, f"+ {faltan} más", nota="no se dibujan", punteada=True)
    flecha_rollup(ax, 12.6, y_arriba, y_arriba - n * sep_y)

    x0 = 13.9
    renglones = [("Conteo", True), (f"2^{n} = {2 ** n} cubos", False),
                 ("Por nivel: " + ", ".join(str(len(t)) for t in por_nivel_todos), False), ("", False),
                 ("Dimensiones", True), ("TP: tipo de paciente (tema)", False), ("MUN: municipio (espacio)", False),
                 ("DÍA: fecha de síntomas (tiempo)", False), ("EDAD: grupo de edad", False),
                 ("CLAS: grupo de clasificación", False),
                 ("", False), ("Se dibujan hasta 3 cubos", True), ("por nivel. Los 32 se generan", False),
                 ("con python scripts/lattice.py --n5", False)]
    y = 9.3
    for texto, es_titulo in renglones:
        ax.text(x0, y, texto, ha="left", va="center", fontsize=10 if es_titulo else 8.8,
                fontweight="bold" if es_titulo else "normal", color=AZUL if es_titulo else TEXTO)
        y -= 0.34
    ax.set_title("Lattice de cubos (n = 5): cubos representativos por nivel", loc="left", fontsize=13,
                 fontweight="bold", color=TEXTO)
    guardar(fig, "lattice_n5.png")


def guardar(fig, nombre):
    carpeta = os.path.join(RAIZ, "diagramas")
    os.makedirs(carpeta, exist_ok=True)
    salida = os.path.join(carpeta, nombre)
    fig.savefig(salida, dpi=170, bbox_inches="tight", facecolor=SUPERFICIE)
    plt.close(fig)
    print(f"Generado {salida}")


if __name__ == "__main__":
    figura_n3()
    figura_n5()
