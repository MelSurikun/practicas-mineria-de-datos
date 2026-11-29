"""
Práctica 04, Equipo 3 (Persona 2). Paso 8: arma el dashboard «P4 Lattice COVID» en Metabase.

Crea, con la API de Metabase, las preguntas y el dashboard que se describen en
guias/guia_metabase.md (secciones 5 a 7): cuatro indicadores del cubo 0D, las cuatro gráficas
del enunciado, una tarjeta de texto con el propósito de cada una y cuatro filtros conectados a
todas las tarjetas (fecha de síntomas, entidad, municipio y tipo de paciente). Así el dashboard
se puede reconstruir igual en cualquier máquina en unos segundos, sin hacerlo con clics.

Las tarjetas leen las vistas de la lattice que crea lattice.py (no tablas):
  * olap.cubo_3d_tipo_paciente_municipio_dia, el cubo base. Metabase hace el roll-up que pide
    cada gráfica (a semana, a municipio, a mes) y el dice que piden los filtros.
  * olap.v_hechos, solo para la letalidad, que no se puede sumar desde un cubo.
Las dos preguntas SQL están en sql/metabase/.

Antes de correrlo:
  1. Metabase encendido y con su cuenta de administrador (guía, secciones 1 y 2).
  2. Las vistas de olap creadas: correr_p4.sql y lattice.py --vistas (README, sección 8).
  3. La base conectada en Metabase con el nombre «COVID P4» (guía, sección 4). Si no existe y
     se define PG_CONTRASENA, el script la conecta con el usuario metabase_lector.

Las credenciales se toman de variables de entorno, nunca del código:
  MB_USUARIO, MB_CONTRASENA      cuenta de administrador de Metabase (obligatorias)
  MB_URL                         por omisión http://localhost:3000
  PG_USUARIO, PG_CONTRASENA      solo si hay que conectar la base (por omisión metabase_lector)
  PG_HOST, PG_PUERTO             por omisión localhost y 5432 (con Docker: host.docker.internal)

Si ya existe una colección «P4 Lattice COVID», manda a la papelera lo que tenga y lo vuelve a
crear, así se puede correr varias veces.

Uso, parado en Practica04_Equipo3_MD/ (PowerShell):
    $env:MB_USUARIO = "su correo de Metabase"
    $env:MB_CONTRASENA = "su contraseña de Metabase"
    python scripts/metabase_dashboard.py
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("MB_URL", "http://localhost:3000").rstrip("/")
NOMBRE_BASE = "COVID P4"
NOMBRE = "P4 Lattice COVID"
CUBO = "cubo_3d_tipo_paciente_municipio_dia"
AZUL, NARANJA, GRIS = "#2A78D6", "#EB6834", "#52514E"
MESES = ["2022-01", "2022-02", "2022-03", "2022-04", "2022-05", "2022-06", "2023-01"]


# ---------------------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------------------
class Metabase:
    def __init__(self, url):
        self.url = url
        self.sesion = None

    def __call__(self, metodo, ruta, cuerpo=None):
        datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
        cabeceras = {"Content-Type": "application/json"}
        if self.sesion:
            cabeceras["X-Metabase-Session"] = self.sesion
        req = urllib.request.Request(self.url + "/api" + ruta, data=datos, method=metodo, headers=cabeceras)
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                texto = r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            sys.exit(f"Metabase respondió {e.code} en {metodo} {ruta}:\n{e.read().decode('utf-8', 'replace')[:2000]}")
        except urllib.error.URLError as e:
            sys.exit(f"No se pudo conectar con Metabase en {self.url}: {e.reason}. ¿Está encendido? (guía, sección 1)")
        return json.loads(texto) if texto.strip() else None


def lista(respuesta):
    """Algunas rutas regresan una lista y otras {"data": [...]}, según la versión."""
    return respuesta["data"] if isinstance(respuesta, dict) and "data" in respuesta else respuesta


def variable(nombre, defecto=None):
    valor = os.environ.get(nombre, defecto)
    if valor is None:
        sys.exit(f"Falta la variable de entorno {nombre}. Ver el encabezado de este script.")
    return valor


# ---------------------------------------------------------------------------------------
# Base de datos y campos
# ---------------------------------------------------------------------------------------
def base(mb):
    for b in lista(mb("GET", "/database")):
        if b["name"] == NOMBRE_BASE:
            return b["id"]
    if "PG_CONTRASENA" not in os.environ:
        sys.exit(f"Metabase no tiene una base llamada «{NOMBRE_BASE}». Conéctenla (guía, sección 4) "
                 "o definan PG_CONTRASENA para que el script la conecte.")
    detalles = {"host": os.environ.get("PG_HOST", "localhost"), "port": int(os.environ.get("PG_PUERTO", "5432")),
                "dbname": "covid20a23sedi", "user": os.environ.get("PG_USUARIO", "metabase_lector"),
                "password": os.environ["PG_CONTRASENA"], "ssl": False,
                "schema-filters-type": "inclusion", "schema-filters-patterns": "olap,dw"}
    b = mb("POST", "/database", {"engine": "postgres", "name": NOMBRE_BASE, "details": detalles})
    print(f"Base «{NOMBRE_BASE}» conectada (id {b['id']}).")
    return b["id"]


NOMBRES_CAMPOS = {"tipo_paciente_desc": "Tipo de paciente", "nombre_entidad": "Entidad",
                  "nombre_municipio": "Municipio", "fecha": "Fecha de síntomas", "casos": "Casos",
                  "hospitalizados": "Hospitalizados"}


def nombrar_campos(mb, ids):
    """Nombres en español para las columnas que se ven en las gráficas, la tabla dinámica y los filtros."""
    for (tabla, columna), id_campo in ids.items():
        if tabla in (CUBO, "v_hechos") and columna in NOMBRES_CAMPOS:
            mb("PUT", f"/field/{id_campo}", {"display_name": NOMBRES_CAMPOS[columna]})


def campos(mb, id_base):
    """{(tabla, columna): id de campo} de las vistas olap. Espera a que Metabase las sincronice."""
    mb("POST", f"/database/{id_base}/sync_schema")
    necesarias = {("v_hechos", "fecha"), (CUBO, "fecha"), (CUBO, "nombre_municipio")}
    for _ in range(60):
        meta = mb("GET", f"/database/{id_base}/metadata")
        ids, tablas = {}, {}
        for t in meta["tables"]:
            if t.get("schema") != "olap":
                continue
            tablas[t["name"]] = t["id"]
            for f in t["fields"]:
                ids[(t["name"], f["name"])] = f["id"]
        if necesarias <= ids.keys():
            return ids, tablas
        time.sleep(2)
    sys.exit("Metabase no ve las vistas de olap. Revisen que correr_p4.sql y lattice.py --vistas se hayan corrido "
             "y que el usuario tenga permiso de lectura (guía, sección 3).")


# ---------------------------------------------------------------------------------------
# Preguntas
# ---------------------------------------------------------------------------------------
def leer_sql(nombre):
    """SQL de sql/metabase/ sin los comentarios del encabezado: en Metabase queda solo la consulta."""
    with open(os.path.join(RAIZ, "sql", "metabase", nombre), encoding="utf-8") as f:
        return "\n".join(l for l in f.read().splitlines() if not l.lstrip().startswith("--")).strip()


def etiquetas(ids, tabla):
    """Filtros de campo de una pregunta SQL, apuntando a las columnas de la tabla que lee."""
    definicion = [("fecha", "Fecha de síntomas", "fecha", "date/all-options"),
                  ("entidad", "Entidad", "nombre_entidad", "string/="),
                  ("municipio", "Municipio", "nombre_municipio", "string/="),
                  ("tipo_paciente", "Tipo de paciente", "tipo_paciente_desc", "string/=")]
    return {n: {"id": f"tag-{n}", "name": n, "display-name": d, "type": "dimension",
                "dimension": ["field", ids[(tabla, c)], None], "widget-type": w}
            for n, d, c, w in definicion}


def pregunta_mbql(id_base, tablas, ids, nombre, display, consulta, ajustes, descripcion, coleccion):
    q = {"source-table": tablas[CUBO], **consulta}
    return {"name": nombre, "display": display, "description": descripcion, "collection_id": coleccion,
            "visualization_settings": ajustes,
            "dataset_query": {"database": id_base, "type": "query", "query": q}}


def pregunta_sql(id_base, ids, nombre, display, archivo, tabla, ajustes, descripcion, coleccion):
    return {"name": nombre, "display": display, "description": descripcion, "collection_id": coleccion,
            "visualization_settings": ajustes,
            "dataset_query": {"database": id_base, "type": "native",
                              "native": {"query": leer_sql(archivo), "template-tags": etiquetas(ids, tabla)}}}


def preguntas(id_base, tablas, ids, coleccion):
    f = lambda col: ["field", ids[(CUBO, col)], None]
    suma = lambda col: ["sum", f(col)]
    en_periodo = ["or"] + [["=", ["field", ids[(CUBO, "fecha")], {"temporal-unit": "month"}], f"{m}-01"] for m in MESES]
    p = {}
    p["k1"] = pregunta_mbql(id_base, tablas, ids, "K1 Casos", "scalar",
                            {"aggregation": [["aggregation-options", suma("casos"), {"name": "casos", "display-name": "Casos"}]]},
                            {"scalar.compact_primary_number": False},
                            "Cubo 0D: suma de casos del cubo base con los filtros del dashboard.", coleccion)
    p["k2"] = pregunta_mbql(id_base, tablas, ids, "K2 Hospitalizados", "scalar",
                            {"aggregation": [["aggregation-options", suma("hospitalizados"),
                                              {"name": "hospitalizados", "display-name": "Hospitalizados"}]]},
                            {"scalar.compact_primary_number": False},
                            "Cubo 0D: suma de hospitalizados.", coleccion)
    p["k3"] = pregunta_mbql(id_base, tablas, ids, "K3 Porcentaje de hospitalizados", "scalar",
                            {"aggregation": [["aggregation-options", ["/", suma("hospitalizados"), suma("casos")],
                                              {"name": "pct_hosp", "display-name": "Hospitalizados / casos"}]]},
                            {"column_settings": {'["name","pct_hosp"]': {"number_style": "percent", "decimals": 2}}},
                            "Cociente de dos sumas: se puede calcular desde el cubo.", coleccion)
    p["k4"] = pregunta_sql(id_base, ids, "K4 Letalidad entre confirmados (%)", "scalar", "k4_letalidad.sql", "v_hechos",
                           {"column_settings": {'["name","Letalidad entre confirmados (%)"]': {"decimals": 3, "suffix": " %"}}},
                           "Medida no aditiva: se recalcula desde olap.v_hechos, no desde un cubo.", coleccion)
    p["g1"] = pregunta_mbql(id_base, tablas, ids, "G1 Tendencia temporal: casos por semana", "line",
                            {"aggregation": [["aggregation-options", suma("casos"), {"name": "casos", "display-name": "Casos"}]],
                             "breakout": [["field", ids[(CUBO, "fecha")], {"temporal-unit": "week"}]],
                             "filter": en_periodo},
                            {"graph.dimensions": ["fecha"], "graph.metrics": ["casos"],
                             "graph.x_axis.title_text": "Semana de inicio de síntomas", "graph.y_axis.title_text": "Casos",
                             "graph.show_values": False, "series_settings": {"casos": {"color": AZUL, "line.missing": "none"}}},
                            "Roll-up del cubo base de día a semana (Metabase empieza la semana en domingo, como la "
                            "semana epidemiológica). Solo los meses que cubren los extractos.", coleccion)
    p["g2"] = pregunta_mbql(id_base, tablas, ids, "G2 Tendencia espacial: los 15 municipios con más casos", "row",
                            {"expressions": {"Municipio": ["concat", f("nombre_municipio"), ", ", f("nombre_entidad")]},
                             "aggregation": [["aggregation-options", suma("casos"), {"name": "casos", "display-name": "Casos"}]],
                             "breakout": [["expression", "Municipio"]],
                             "order-by": [["desc", ["aggregation", 0]]],
                             "limit": 15},
                            {"graph.dimensions": ["Municipio"], "graph.metrics": ["casos"], "graph.show_values": True,
                             "graph.x_axis.title_text": "Municipio de residencia", "graph.y_axis.title_text": "Casos",
                             "series_settings": {"casos": {"color": AZUL}}},
                            "Roll-up del cubo base a municipio (se suman tipos de paciente y días). Se nombra con la "
                            "entidad porque hay municipios con el mismo nombre en entidades distintas.", coleccion)
    p["g3"] = pregunta_sql(id_base, ids, "G3 Tipo de paciente por semana (índice al máximo)", "line",
                           "g3_tipo_por_semana.sql", CUBO,
                           {"graph.dimensions": ["Semana epidemiológica"], "graph.metrics": ["Ambulatorios", "Hospitalizados"],
                            "graph.y_axis.title_text": "% del máximo semanal del tipo",
                            "graph.x_axis.title_text": "Semana epidemiológica de inicio de síntomas",
                            "series_settings": {"Ambulatorios": {"color": AZUL, "line.missing": "none"},
                                                "Hospitalizados": {"color": NARANJA, "line.missing": "none"}}},
                           "Cubo tema x tiempo: cada serie escalada a su propio máximo semanal para comparar la forma "
                           "de las curvas sin usar dos ejes.", coleccion)
    p["g4"] = pregunta_mbql(id_base, tablas, ids, "G4 Cubo 3D: tipo de paciente × municipio × mes", "pivot",
                            {"aggregation": [["aggregation-options", suma("casos"), {"name": "casos", "display-name": "Casos"}]],
                             "breakout": [f("nombre_entidad"), f("nombre_municipio"),
                                          ["field", ids[(CUBO, "fecha")], {"temporal-unit": "month"}],
                                          f("tipo_paciente_desc")],
                             "filter": en_periodo},
                            {"pivot_table.column_split": {"rows": ["nombre_entidad", "nombre_municipio"],
                                                          "columns": ["fecha", "tipo_paciente_desc"],
                                                          "values": ["casos"]},
                             "pivot.show_row_totals": True, "pivot.show_column_totals": True,
                             # Empieza contraída a nivel entidad (roll-up). Con el botón + se abre cada
                             # entidad en sus municipios (drill-down).
                             "pivot_table.collapsed_rows": {"rows": ["nombre_entidad", "nombre_municipio"], "value": ["1"]},
                             "pivot_table.column_widths": {"leftHeaderWidths": [300, 220], "totalLeftHeaderWidths": 520,
                                                           "valueHeaderWidths": {}}},
                            "El cubo base completo con el tiempo subido a mes. Entidad y municipio en renglones "
                            "(contraer una entidad es un roll-up a entidad y abrirla es un drill-down a sus "
                            "municipios), mes y tipo de paciente en columnas.", coleccion)
    return p


# ---------------------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------------------
FILTROS = [
    {"id": "f_fecha", "name": "Fecha de síntomas", "slug": "fecha", "type": "date/all-options", "sectionId": "date"},
    {"id": "f_entidad", "name": "Entidad", "slug": "entidad", "type": "string/=", "sectionId": "string"},
    {"id": "f_municipio", "name": "Municipio", "slug": "municipio", "type": "string/=", "sectionId": "string",
     "filteringParameters": ["f_entidad"]},
    {"id": "f_tipo", "name": "Tipo de paciente", "slug": "tipo_paciente", "type": "string/=", "sectionId": "string"},
]
COLUMNA_FILTRO = {"f_fecha": "fecha", "f_entidad": "nombre_entidad", "f_municipio": "nombre_municipio",
                  "f_tipo": "tipo_paciente_desc"}
ETIQUETA_FILTRO = {"f_fecha": "fecha", "f_entidad": "entidad", "f_municipio": "municipio", "f_tipo": "tipo_paciente"}

TEXTOS = {
    "titulo": ("Práctica 4, Equipo 3. Casos de COVID-19 de la Secretaría de Salud (extractos de enero a junio de "
               "2022 y enero de 2023). Las tarjetas leen vistas de la lattice, no tablas: el cubo base "
               "`olap.cubo_3d_tipo_paciente_municipio_dia` y, para la letalidad, `olap.v_hechos`. "
               "Los filtros hacen un **dice** sobre el cubo. Con un solo valor en un filtro es un **slice**."),
    "g1": ("**G1. Tendencia temporal.** Casos por semana de inicio de síntomas: roll-up del cubo de día a semana. "
           "Sirve para ubicar la ola de enero de 2022, la bajada de marzo y abril y el repunte de junio."),
    "g2": ("**G2. Tendencia espacial.** Los 15 municipios con más casos: roll-up del cubo a municipio. "
           "Con el filtro de entidad se vuelve un drill-down de la entidad a sus municipios."),
    "g3": ("**G3. Tipo de paciente × tiempo.** Cada línea está escalada a su propio máximo semanal (100). "
           "Compara la forma de las curvas: los hospitalizados suben después y bajan más lento que los ambulatorios."),
    "g4": ("**G4. Cubo 3D.** Tipo de paciente × municipio × mes como tabla dinámica. Contraer una entidad es un "
           "roll-up de municipio a entidad y abrirla es un drill-down. Los totales de renglón y columna son los "
           "cubos 2D que quedan al quitar una dimensión."),
}


def texto(contenido, fila, col, ancho, alto):
    return {"card_id": None, "row": fila, "col": col, "size_x": ancho, "size_y": alto,
            "visualization_settings": {"virtual_card": {"name": None, "display": "text", "visualization_settings": {},
                                                        "dataset_query": {}, "archived": False},
                                       "text": contenido, "dashcard.background": False},
            "parameter_mappings": []}


def tarjeta(pregunta, ids, fila, col, ancho, alto, titulo=None):
    mapeos = []
    for fid in COLUMNA_FILTRO:
        if pregunta.get("query_type") == "native":
            destino = ["dimension", ["template-tag", ETIQUETA_FILTRO[fid]]]
        else:
            destino = ["dimension", ["field", ids[(CUBO, COLUMNA_FILTRO[fid])], None]]
        mapeos.append({"parameter_id": fid, "card_id": pregunta["id"], "target": destino})
    return {"card_id": pregunta["id"], "row": fila, "col": col, "size_x": ancho, "size_y": alto,
            "visualization_settings": {"card.title": titulo} if titulo else {}, "parameter_mappings": mapeos}


def limpiar(mb, coleccion):
    """Manda a la papelera lo que haya en la colección, para que el script se pueda repetir."""
    for item in lista(mb("GET", f"/collection/{coleccion}/items")):
        if item["model"] in ("card", "dataset"):
            mb("PUT", f"/card/{item['id']}", {"archived": True})
        elif item["model"] == "dashboard":
            mb("PUT", f"/dashboard/{item['id']}", {"archived": True})


def main():
    mb = Metabase(URL)
    mb.sesion = mb("POST", "/session", {"username": variable("MB_USUARIO"), "password": variable("MB_CONTRASENA")})["id"]
    id_base = base(mb)
    ids, tablas = campos(mb, id_base)
    nombrar_campos(mb, ids)

    coleccion = next((c["id"] for c in lista(mb("GET", "/collection")) if c.get("name") == NOMBRE and not c.get("archived")), None)
    if coleccion is None:
        coleccion = mb("POST", "/collection", {"name": NOMBRE, "description": "Práctica 4, Equipo 3: preguntas y dashboard de la lattice."})["id"]
    else:
        limpiar(mb, coleccion)

    creadas = {}
    for clave, cuerpo in preguntas(id_base, tablas, ids, coleccion).items():
        creadas[clave] = mb("POST", "/card", cuerpo)
        print(f"Pregunta creada: {cuerpo['name']}")

    tablero = mb("POST", "/dashboard", {"name": NOMBRE, "collection_id": coleccion,
                                        "description": "Práctica 4, Equipo 3. Lattice de cubos de COVID-19: cuatro "
                                                       "indicadores del cubo 0D y las cuatro gráficas del enunciado."})
    tarjetas = [
        texto(TEXTOS["titulo"], 0, 0, 24, 3),
        tarjeta(creadas["k1"], ids, 3, 0, 6, 3, "Casos"), tarjeta(creadas["k2"], ids, 3, 6, 6, 3, "Hospitalizados"),
        tarjeta(creadas["k3"], ids, 3, 12, 6, 3, "Hospitalizados / casos"),
        tarjeta(creadas["k4"], ids, 3, 18, 6, 3, "Letalidad (%)"),
        texto(TEXTOS["g1"], 6, 0, 24, 2), tarjeta(creadas["g1"], ids, 8, 0, 24, 7),
        texto(TEXTOS["g2"], 15, 0, 24, 2), tarjeta(creadas["g2"], ids, 17, 0, 24, 11),
        texto(TEXTOS["g3"], 28, 0, 24, 2), tarjeta(creadas["g3"], ids, 30, 0, 24, 7),
        texto(TEXTOS["g4"], 37, 0, 24, 2), tarjeta(creadas["g4"], ids, 39, 0, 24, 13),
    ]
    for i, t in enumerate(tarjetas):
        t["id"] = -(i + 1)  # ids negativos: tarjetas nuevas
    mb("PUT", f"/dashboard/{tablero['id']}", {"parameters": FILTROS, "dashcards": tarjetas})
    print(f"Dashboard listo: {URL}/dashboard/{tablero['id']}")


if __name__ == "__main__":
    main()
