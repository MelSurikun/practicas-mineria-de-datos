"""Práctica 05, Equipo 3. Arquitectura del sistema de Data Mining (diagrama de despliegue UML).

Dibuja el ecosistema de la P2 a la P5 como diagrama de despliegue: dispositivo, sistema operativo,
entornos de ejecución y, dentro, sus componentes y artefactos. Las conexiones llevan su «protocol».
El contenido sale de diagramas/arquitectura_guion.md.

Con las mismas coordenadas genera dos archivos:
  diagramas/arquitectura.png      para el reporte (matplotlib)
  diagramas/arquitectura.drawio   editable en draw.io (app.diagrams.net)

Corre en Windows, parado en Practica05_Equipo3_MD/:
    python scripts/diagrama_arquitectura.py
"""
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "diagramas"
ANCHO, ALTO = 1850, 1270          # lienzo en píxeles (y crece hacia abajo, como en draw.io)

# Colores por práctica (relleno de componentes y artefactos) y de las líneas.
PRACTICA = {"P2": "#ececec", "P3": "#dbe8f6", "P4": "#dcefe3", "P5": "#fde3d3"}
TINTA, GRIS, NARANJA = "#1a1a1a", "#555555", "#eb6834"
CARA_ARRIBA, CARA_LADO = "#e6e6e6", "#cccccc"

nodos, componentes, lineas, textos = [], [], [], []


def nodo(x, y, w, h, d, estereotipo, nombre, detalle="", tam=10, relleno="#ffffff"):
    """Caja 3D (dispositivo, sistema operativo, entorno de ejecución o contenedor)."""
    nodos.append(dict(x=x, y=y, w=w, h=h, d=d, est=estereotipo, nombre=nombre, det=detalle,
                      tam=tam, relleno=relleno))


def comp(x, y, w, h, estereotipo, nombre, detalle="", practica="P5", tipo="componente", pendiente=False):
    """Componente (con el ícono de UML) o artefacto (hoja con la esquina doblada)."""
    componentes.append(dict(x=x, y=y, w=w, h=h, est=estereotipo, nombre=nombre, det=detalle,
                            color=PRACTICA[practica], tipo=tipo, pend=pendiente))


def linea(puntos, p5=False, flecha="fin", punteada=False):
    lineas.append(dict(pts=puntos, color=NARANJA if p5 else GRIS, ancho=2.4 if p5 else 1.3,
                       flecha=flecha, punteada=punteada))


def texto(x, y, cadena, tam=8.5, color=GRIS, fondo=True, alineacion="center"):
    textos.append(dict(x=x, y=y, s=cadena, tam=tam, color=color, fondo=fondo, al=alineacion))


# ------------------------------------------------------------------ contenido

# Dispositivo y sistema operativo
nodo(30, 80, 1430, 1140, 40, "«device»", "Laptop del equipo",
     "4 núcleos lógicos · 12 GB de RAM", tam=12)
nodo(60, 205, 1350, 985, 30, "«OS»", "Windows 11", tam=11)

# Fuente
comp(90, 340, 170, 95, "«artifact»", "CSV de la\nSecretaría de Salud", "2 archivos de casos", "P2", "artefacto")
linea([(260, 387), (330, 387)])
texto(295, 362, "«protocol»\npsql \\copy", tam=7.5)

# PostgreSQL
nodo(300, 270, 360, 470, 20, "«execution environment»", "PostgreSQL 17",
     "base covid20a23sedi")
esquemas = [("public", "covid_historica: 2,099,997 casos", "P2"),
            ("dw", "modelo estrella: hechos y 12 dimensiones", "P3"),
            ("olap", "vista olap.v_hechos (lattice de cubos)", "P4"),
            ("ml", "vistas de casos, partición y cubos\ntablas de resultados para Metabase", "P5")]
for k, (nombre, detalle, practica) in enumerate(esquemas):
    comp(330, 355 + 97 * k, 290, 66, "«schema»", nombre, detalle, practica)
for k, etiqueta in enumerate(["ETL en SQL", "vista", "vistas"]):
    y0 = 355 + 97 * k + 66
    linea([(475, y0), (475, y0 + 31)], p5=(k == 2))
    texto(483, y0 + 15, etiqueta, tam=7.5, fondo=False, alineacion="left")

# Docker y Spark
nodo(790, 270, 590, 470, 20, "«execution environment»", "Docker Desktop (WSL 2)",
     "Apache Spark 3.5.3 · imagen p5-spark:3.5")
nodo(820, 375, 190, 100, 12, "«container»", "spark-master", "master y driver\n:8080 · :4040",
     tam=9, relleno=PRACTICA["P5"])
nodo(1035, 375, 150, 100, 12, "«container»", "spark-worker-1", "1 núcleo · 2 GB", tam=9, relleno=PRACTICA["P5"])
nodo(1205, 375, 150, 100, 12, "«container»", "spark-worker-2", "1 núcleo · 2 GB", tam=9, relleno=PRACTICA["P5"])
linea([(915, 475), (915, 500), (1280, 500), (1280, 475)], p5=True, flecha="ninguna")
linea([(1110, 500), (1110, 475)], p5=True, flecha="ninguna")
texto(1010, 500, "tareas", tam=7.5)
comp(820, 540, 270, 72, "«library»", "MLlib", "VectorAssembler · Correlation · Pipeline", "P5")
comp(1110, 540, 245, 72, "«artifact»", "datos/*.parquet", "partición, D1 a D4 y prueba", "P5", "artefacto")
linea([(1232, 500), (1232, 540)], p5=True)
texto(1240, 520, "parquet", tam=7.5, fondo=False, alineacion="left")
comp(820, 640, 535, 62, "«artifact»", "/opt/p5 (volumen)",
     "scripts de Spark: datasets.py · exploracion.py · correlaciones.py", "P5", "artefacto")

# Spark ↔ PostgreSQL
linea([(620, 677), (735, 677), (735, 425), (820, 425)], p5=True, flecha="ambas")
texto(735, 550, "«protocol»\nJDBC :5432\nlee ml.v_casos\nescribe resultados", tam=7.5, color=NARANJA)

# Clientes de PostgreSQL
nodo(90, 830, 210, 270, 20, "«execution environment»", "Clientes de PostgreSQL")
comp(110, 910, 170, 70, "«tool»", "psql", "scripts .sql (\\copy, ETL)", "P2")
comp(110, 1000, 170, 70, "«tool»", "DBeaver", "consultas exploratorias", "P3")
linea([(195, 810), (195, 775), (370, 775), (370, 740)])
texto(282, 775, "«protocol» JDBC", tam=7.5)

# Python
nodo(340, 830, 330, 270, 20, "«execution environment»", "Python 3.12")
comp(360, 905, 290, 55, "«artifact»", "exportar_consultas.py · lattice.py", "", "P4", "artefacto")
comp(360, 970, 290, 55, "«artifact»", "graficar_p5.py · resumir_tiempos.py", "", "P5", "artefacto")
comp(360, 1035, 290, 55, "«artifact»", "llm_cubos.py · metabase_dashboard.py", "", "P4", "artefacto")
linea([(520, 810), (520, 740)])
texto(528, 775, "psql (CSV)", tam=7.5, fondo=False, alineacion="left")

# Metabase
nodo(760, 830, 270, 270, 20, "«execution environment»", "Metabase (Java 21)")
comp(785, 920, 220, 70, "«component»", "Dashboard P4", "exploración OLAP", "P4")
comp(785, 1005, 220, 70, "«component»", "Dashboard P5", "correlaciones y modelos", "P5", pendiente=True)
linea([(620, 740), (620, 790), (895, 790), (895, 810)])
texto(757, 790, "«protocol» JDBC (solo lectura)", tam=7.5)
linea([(670, 1060), (760, 1060)])
texto(715, 1040, "API\n:3000", tam=7.5, fondo=False)

# Ollama
nodo(1080, 830, 290, 270, 20, "«execution environment»", "Ollama", "LLM locales")
for k, modelo in enumerate(["qwen3:8b", "mistral-nemo:12b", "granite4.2:8b"]):
    comp(1100, 925 + 58 * k, 250, 48, "«model»", modelo, "", "P3")
linea([(505, 1100), (505, 1150), (1225, 1150), (1225, 1100)])
texto(865, 1150, "«protocol» HTTP :11434 (prompt con tablas de resultados)", tam=7.5)

# Nube
nodo(1530, 270, 260, 420, 30, "«device»", "Servicios en la nube", tam=11)
comp(1550, 350, 210, 80, "«component»", "GitHub", "código, SQL y evidencias", "P2")
comp(1550, 450, 210, 80, "«component»", "Google Drive", "reportes de cada práctica", "P2")
comp(1550, 550, 210, 95, "«component»", "Datos abiertos", "Secretaría de Salud\n(origen de los CSV)", "P2")
linea([(1460, 1000), (1660, 1000), (1660, 690)], flecha="ambas")
texto(1668, 860, "«protocol»\nHTTPS\n(git y Drive)", tam=7.5, fondo=False, alineacion="left")

# Leyenda
LEYENDA = (1500, 1050)

# ------------------------------------------------------------------ matplotlib


def dibujar_png(ruta):
    fig = plt.figure(figsize=(ANCHO / 100, ALTO / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, ANCHO)
    ax.set_ylim(ALTO, 0)
    ax.axis("off")
    plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]

    for n in nodos:
        x, y, w, h, d = n["x"], n["y"], n["w"], n["h"], n["d"]
        ax.add_patch(Polygon([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)],
                             fc=CARA_ARRIBA, ec="#333333", lw=1))
        ax.add_patch(Polygon([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)],
                             fc=CARA_LADO, ec="#333333", lw=1))
        ax.add_patch(Rectangle((x, y), w, h, fc=n["relleno"], ec="#333333", lw=1))
        lineas_txt = [n["est"], n["nombre"]] + ([n["det"]] if n["det"] else [])
        ax.text(x + w / 2, y + 10, n["est"], ha="center", va="top", fontsize=n["tam"] - 1, color=GRIS)
        ax.text(x + w / 2, y + 10 + (n["tam"] + 6), n["nombre"], ha="center", va="top",
                fontsize=n["tam"], color=TINTA, fontweight="bold")
        if n["det"]:
            ax.text(x + w / 2, y + 10 + 2 * (n["tam"] + 6), n["det"], ha="center", va="top",
                    fontsize=n["tam"] - 2, color=GRIS, linespacing=1.3)

    for c in componentes:
        x, y, w, h = c["x"], c["y"], c["w"], c["h"]
        estilo = dict(ec="#333333", lw=1, ls=(0, (4, 3)) if c["pend"] else "-")
        if c["tipo"] == "artefacto":
            doblez = 12
            ax.add_patch(Polygon([(x, y), (x + w - doblez, y), (x + w, y + doblez), (x + w, y + h), (x, y + h)],
                                 fc=c["color"], **estilo))
            ax.add_patch(Polygon([(x + w - doblez, y), (x + w - doblez, y + doblez), (x + w, y + doblez)],
                                 fc="#ffffff", ec="#333333", lw=1))
            izq = x + 8
        else:
            ax.add_patch(Rectangle((x + 10, y), w - 10, h, fc=c["color"], **estilo))
            for k in (0.28, 0.62):
                ax.add_patch(Rectangle((x, y + h * k - 6), 20, 12, fc="#ffffff", ec="#333333", lw=1))
            izq = x + 28
        cx = (izq + x + w) / 2
        partes = [(c["est"], 8, GRIS, "normal"), (c["nombre"], 9, TINTA, "bold")]
        if c["det"]:
            partes.append((c["det"], 7.5, GRIS, "normal"))
        if c["pend"]:
            partes.append(("(pendiente, Persona 2)", 7.5, GRIS, "normal"))
        # Alto de cada renglón en píxeles: tamaño en puntos × 100/72 (dpi 100) más aire.
        def alto(tam):
            return tam * 100 / 72 * 1.22
        alto_txt = sum((cad.count("\n") + 1) * alto(tam) for cad, tam, _, _ in partes)
        yy = y + (h - alto_txt) / 2
        for cadena, tam, color, peso in partes:
            ax.text(cx, yy, cadena, ha="center", va="top", fontsize=tam, color=color, fontweight=peso,
                    linespacing=1.22)
            yy += (cadena.count("\n") + 1) * alto(tam)

    for l in lineas:
        xs, ys = zip(*l["pts"])
        ax.plot(xs, ys, color=l["color"], lw=l["ancho"], solid_capstyle="round",
                ls="--" if l["punteada"] else "-", zorder=3)
        if l["flecha"] in ("fin", "ambas"):
            ax.annotate("", xy=l["pts"][-1], xytext=l["pts"][-2],
                        arrowprops=dict(arrowstyle="-|>", color=l["color"], lw=l["ancho"],
                                        mutation_scale=12, shrinkA=0, shrinkB=0), zorder=4)
        if l["flecha"] == "ambas":
            ax.annotate("", xy=l["pts"][0], xytext=l["pts"][1],
                        arrowprops=dict(arrowstyle="-|>", color=l["color"], lw=l["ancho"],
                                        mutation_scale=12, shrinkA=0, shrinkB=0), zorder=4)

    for t in textos:
        caja = dict(boxstyle="round,pad=0.25", fc="white", ec="none") if t["fondo"] else None
        ax.text(t["x"], t["y"], t["s"], ha=t["al"], va="center", fontsize=t["tam"], color=t["color"],
                bbox=caja, zorder=5, linespacing=1.2)

    # Leyenda
    lx, ly = LEYENDA
    ax.text(lx, ly, "Práctica en que apareció", fontsize=9, fontweight="bold", color=TINTA, va="top")
    for k, (p, color) in enumerate(PRACTICA.items()):
        ax.add_patch(Rectangle((lx + k * 80, ly + 25), 22, 16, fc=color, ec="#333333", lw=1))
        ax.text(lx + k * 80 + 28, ly + 33, p, fontsize=9, va="center", color=TINTA)
    ax.plot([lx, lx + 40], [ly + 70, ly + 70], color=NARANJA, lw=2.4)
    ax.text(lx + 48, ly + 70, "flujo que agregó la P5", fontsize=8.5, va="center", color=TINTA)
    ax.add_patch(Rectangle((lx, ly + 90), 40, 16, fc="white", ec="#333333", lw=1, ls=(0, (4, 3))))
    ax.text(lx + 48, ly + 98, "pendiente (Persona 2)", fontsize=8.5, va="center", color=TINTA)

    fig.savefig(ruta, dpi=200, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ draw.io


def dibujar_drawio(ruta):
    archivo = ET.Element("mxfile", host="app.diagrams.net")
    diagrama = ET.SubElement(archivo, "diagram", name="Arquitectura P5", id="arquitectura")
    modelo = ET.SubElement(diagrama, "mxGraphModel", dx="0", dy="0", grid="1", gridSize="10",
                           page="1", pageWidth=str(ANCHO), pageHeight=str(ALTO), background="#ffffff")
    raiz = ET.SubElement(modelo, "root")
    ET.SubElement(raiz, "mxCell", id="0")
    ET.SubElement(raiz, "mxCell", id="1", parent="0")
    contador = iter(range(2, 10000))

    def celda(valor, estilo, x, y, w, h):
        c = ET.SubElement(raiz, "mxCell", id=f"c{next(contador)}", value=valor, style=estilo,
                          vertex="1", parent="1")
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    def px(pt):
        return round(pt * 1.33)

    for n in nodos:
        html = (f'<font color="{GRIS}" style="font-size:{px(n["tam"] - 1)}px">{n["est"]}</font><br>'
                f'<b>{n["nombre"]}</b>')
        if n["det"]:
            html += f'<br><font color="{GRIS}" style="font-size:{px(n["tam"] - 2)}px">{n["det"].replace(chr(10), "<br>")}</font>'
        estilo = (f"shape=cube;size={n['d']};direction=south;whiteSpace=wrap;html=1;verticalAlign=top;"
                  f"align=center;spacingTop={n['d'] + 4};spacingRight={n['d']};fillColor={n['relleno']};"
                  f"strokeColor=#333333;fontSize={px(n['tam'])};fontFamily=Arial;darkOpacity=0.05;darkOpacity2=0.15;")
        celda(html, estilo, n["x"], n["y"] - n["d"], n["w"] + n["d"], n["h"] + n["d"])

    for c in componentes:
        html = f'<font color="{GRIS}">{c["est"]}</font><br><b>{c["nombre"]}</b>'
        if c["det"]:
            html += f'<br><font color="{GRIS}" style="font-size:10px">{c["det"].replace(chr(10), "<br>")}</font>'
        if c["pend"]:
            html += f'<br><font color="{GRIS}" style="font-size:10px">(pendiente, Persona 2)</font>'
        base = (f"whiteSpace=wrap;html=1;fillColor={c['color']};strokeColor=#333333;fontSize=11;"
                f"fontFamily=Arial;{'dashed=1;' if c['pend'] else ''}")
        if c["tipo"] == "artefacto":
            estilo = "shape=note;size=12;" + base
        else:
            estilo = "shape=component;align=center;spacingLeft=20;" + base
        celda(html, estilo, c["x"], c["y"], c["w"], c["h"])

    for l in lineas:
        inicio = "block" if l["flecha"] == "ambas" else "none"
        fin = "block" if l["flecha"] in ("fin", "ambas") else "none"
        estilo = (f"html=1;rounded=0;endArrow={fin};endFill=1;startArrow={inicio};startFill=1;"
                  f"strokeColor={l['color']};strokeWidth={2.5 if l['ancho'] > 2 else 1.3};"
                  f"{'dashed=1;' if l['punteada'] else ''}")
        e = ET.SubElement(raiz, "mxCell", id=f"c{next(contador)}", value="", style=estilo, edge="1", parent="1")
        g = ET.SubElement(e, "mxGeometry", relative="1", **{"as": "geometry"})
        (x0, y0), (x1, y1) = l["pts"][0], l["pts"][-1]
        ET.SubElement(g, "mxPoint", x=str(x0), y=str(y0), **{"as": "sourcePoint"})
        ET.SubElement(g, "mxPoint", x=str(x1), y=str(y1), **{"as": "targetPoint"})
        if len(l["pts"]) > 2:
            arr = ET.SubElement(g, "Array", **{"as": "points"})
            for (x, y) in l["pts"][1:-1]:
                ET.SubElement(arr, "mxPoint", x=str(x), y=str(y))

    for t in textos:
        renglones = t["s"].count("\n") + 1
        ancho = max(len(r) for r in t["s"].split("\n")) * 6.5 + 10
        alto = renglones * 14 + 6
        x = t["x"] - ancho / 2 if t["al"] == "center" else t["x"]
        estilo = (f"text;html=1;align={t['al']};verticalAlign=middle;fontSize={px(t['tam'])};"
                  f"fontFamily=Arial;fontColor={t['color']};"
                  f"{'labelBackgroundColor=#ffffff;' if t['fondo'] else ''}")
        celda(t["s"].replace("\n", "<br>"), estilo, round(x), round(t["y"] - alto / 2), round(ancho), alto)

    lx, ly = LEYENDA
    celda("<b>Práctica en que apareció</b>", "text;html=1;align=left;fontSize=12;fontFamily=Arial;",
          lx, ly - 4, 250, 24)
    for k, (p, color) in enumerate(PRACTICA.items()):
        celda("", f"rounded=0;fillColor={color};strokeColor=#333333;", lx + k * 80, ly + 25, 22, 16)
        celda(p, "text;html=1;align=left;fontSize=12;fontFamily=Arial;", lx + k * 80 + 26, ly + 22, 40, 22)
    celda("", f"line;strokeColor={NARANJA};strokeWidth=2.5;", lx, ly + 65, 40, 10)
    celda("flujo que agregó la P5", "text;html=1;align=left;fontSize=11;fontFamily=Arial;", lx + 48, ly + 58, 200, 24)
    celda("", "rounded=0;dashed=1;fillColor=#ffffff;strokeColor=#333333;", lx, ly + 90, 40, 16)
    celda("pendiente (Persona 2)", "text;html=1;align=left;fontSize=11;fontFamily=Arial;", lx + 48, ly + 86, 200, 24)

    ET.indent(archivo)
    ET.ElementTree(archivo).write(ruta, encoding="utf-8", xml_declaration=False)


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    dibujar_png(SALIDA / "arquitectura.png")
    dibujar_drawio(SALIDA / "arquitectura.drawio")
    print("Generados diagramas/arquitectura.png y diagramas/arquitectura.drawio")
