"""
Práctica 05, Equipo 3. Paso 7: arma el dashboard «P5 ML COVID» en Metabase.

Adapta scripts/metabase_dashboard.py de la P4. Crea con la API de Metabase las preguntas SQL de
sql/metabase/ y un dashboard con tres bloques:
  * indicadores generales del proyecto (casos, confirmados y letalidad, de olap.v_hechos) y el modelo
    que muestran las tarjetas;
  * resultados de correlación (ml.resultados_correlacion): correlación de cada variable con el objetivo
    y la matriz de Pearson;
  * resultados del modelo (ml.metricas_modelo y ml.riesgo_por_celda): métricas de todos los modelos
    contra las líneas base, matriz de confusión, importancia por dimensión, riesgo estimado contra tasa
    observada y riesgo estimado por grupo de edad y comorbilidades.
Filtros: objetivo, modelo, dataset, entidad y población de las correlaciones. Si no se elige modelo ni
dataset, las tarjetas de modelos muestran el de mejor AUC ROC del objetivo.

Todas las preguntas son SQL con variables de texto, así que no dependen de que Metabase haya
sincronizado el esquema ml. Así el dashboard se reconstruye igual en cualquier máquina en unos segundos.

Antes de correrlo:
  1. Metabase encendido y con su cuenta de administrador (guía de Metabase de la P4, secciones 1 y 2).
  2. correr_p5.sql, correlaciones.py y evaluar.py ya corridos: las tarjetas leen sus tablas.
  3. Una conexión a covid20a23sedi en Metabase. El script usa la que se llame «COVID P5». Si no existe y
     se define PG_CONTRASENA, la crea con el usuario metabase_lector. Si tampoco, usa «COVID P4».

Las credenciales se toman de variables de entorno, nunca del código:
  MB_USUARIO, MB_CONTRASENA      cuenta de administrador de Metabase (obligatorias)
  MB_URL                         por omisión http://localhost:3000
  PG_USUARIO, PG_CONTRASENA      solo si hay que conectar la base (por omisión metabase_lector)
  PG_HOST, PG_PUERTO             por omisión localhost y 5432

Si ya existe una colección «P5 ML COVID», manda a la papelera lo que tenga y lo vuelve a crear, así
se puede correr varias veces.

Uso, parado en Practica05_Equipo3_MD/ (PowerShell):
    $env:MB_USUARIO = "su correo de Metabase"
    $env:MB_CONTRASENA = "su contraseña de Metabase"
    python scripts/metabase_dashboard.py
"""
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("MB_URL", "http://localhost:3000").rstrip("/")
NOMBRE_BASE = "COVID P5"
BASE_RESPALDO = "COVID P4"
NOMBRE = "P5 ML COVID"
AZUL, NARANJA, VERDE, GRIS = "#2A78D6", "#EB6834", "#1BAF7A", "#9B9B9B"

OBJETIVOS = ["defuncion", "hospitalizacion"]
MODELOS = ["regresion_logistica", "arbol_decision", "random_forest"]
DATASETS = ["d1_edad_sexo", "d2_edad_sexo_comorb", "d3_edad_sexo_comorb_entidad_mes", "d4_caso"]
POBLACIONES = ["nacional", "cdmx", "60_y_mas"]


# ---------------------------------------------------------------------------------------
# API (igual que en la P4)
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
            sys.exit(f"No se pudo conectar con Metabase en {self.url}: {e.reason}. ¿Está encendido? "
                     "(guía de Metabase de la P4, sección 1)")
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
# Base de datos
# ---------------------------------------------------------------------------------------
def base(mb):
    bases = {b["name"]: b["id"] for b in lista(mb("GET", "/database"))}
    if NOMBRE_BASE in bases:
        return bases[NOMBRE_BASE]
    if "PG_CONTRASENA" in os.environ:
        detalles = {"host": os.environ.get("PG_HOST", "localhost"), "port": int(os.environ.get("PG_PUERTO", "5432")),
                    "dbname": "covid20a23sedi", "user": os.environ.get("PG_USUARIO", "metabase_lector"),
                    "password": os.environ["PG_CONTRASENA"], "ssl": False,
                    "schema-filters-type": "inclusion", "schema-filters-patterns": "ml,olap"}
        b = mb("POST", "/database", {"engine": "postgres", "name": NOMBRE_BASE, "details": detalles})
        print(f"Base «{NOMBRE_BASE}» conectada (id {b['id']}).")
        return b["id"]
    if BASE_RESPALDO in bases:
        print(f"No hay una base «{NOMBRE_BASE}» ni PG_CONTRASENA: se usa la conexión «{BASE_RESPALDO}» de la P4.")
        return bases[BASE_RESPALDO]
    sys.exit(f"Metabase no tiene una base «{NOMBRE_BASE}» ni «{BASE_RESPALDO}». Conéctenla (guía de Metabase de "
             "la P4, sección 4) o definan PG_CONTRASENA para que el script la conecte.")


def revisar_tablas(mb, id_base):
    """Corta con un mensaje claro si faltan las tablas de resultados o el usuario no las puede leer."""
    consulta = ("SELECT (SELECT count(*) FROM ml.resultados_correlacion) AS correlaciones, "
                "(SELECT count(*) FROM ml.metricas_modelo) AS metricas, "
                "(SELECT count(*) FROM ml.riesgo_por_celda) AS riesgo")
    r = mb("POST", "/dataset", {"database": id_base, "type": "native", "native": {"query": consulta}})
    if r.get("status") != "completed":
        sys.exit("Metabase no pudo leer las tablas de ml. Revisen que correlaciones.py y evaluar.py se hayan "
                 "corrido y que el usuario de la conexión tenga permiso de lectura en ml "
                 f"(sql/01_vistas_ml.sql lo da a metabase_lector).\n{r.get('error', '')}")
    filas = dict(zip([c["name"] for c in r["data"]["cols"]], r["data"]["rows"][0]))
    vacias = [k for k, v in filas.items() if not v]
    if vacias:
        sys.exit(f"Las tablas de {', '.join(vacias)} están vacías. Corran correlaciones.py y evaluar.py.")
    print(f"Tablas de ml: {filas}")


# ---------------------------------------------------------------------------------------
# Preguntas
# ---------------------------------------------------------------------------------------
ETIQUETA_FILTRO = {"objetivo": "Objetivo", "modelo": "Modelo", "dataset": "Dataset", "entidad": "Entidad",
                   "poblacion": "Población de las correlaciones"}
DEFECTO = {"objetivo": "defuncion", "poblacion": "nacional"}


def leer_sql(nombre):
    """SQL de sql/metabase/ sin los comentarios: en Metabase queda solo la consulta."""
    with open(os.path.join(RAIZ, "sql", "metabase", nombre), encoding="utf-8") as f:
        return "\n".join(l for l in f.read().splitlines() if not l.lstrip().startswith("--")).strip()


def etiquetas(sql):
    """Una variable de texto por cada {{...}} que aparece en la consulta."""
    tags = {}
    for nombre in dict.fromkeys(re.findall(r"{{\s*(\w+)\s*}}", sql)):
        t = {"id": f"tag-{nombre}", "name": nombre, "display-name": ETIQUETA_FILTRO[nombre], "type": "text"}
        if nombre in DEFECTO:
            t.update({"default": DEFECTO[nombre], "required": True})
        tags[nombre] = t
    return tags


def pregunta(id_base, coleccion, nombre, archivo, display, ajustes, descripcion):
    sql = leer_sql(archivo)
    return {"name": nombre, "display": display, "description": descripcion, "collection_id": coleccion,
            "visualization_settings": ajustes,
            "dataset_query": {"database": id_base, "type": "native",
                              "native": {"query": sql, "template-tags": etiquetas(sql)}}}


def decimales(columnas, n, sufijo=""):
    """Formato de número por columna. Sin esto Metabase redondea 0.895 a 0.9."""
    return {json.dumps(["name", c]): {"decimals": n, "suffix": sufijo} for c in columnas}


COLUMNAS_MATRIZ = [str(i) for i in range(1, 19)]  # las columnas de C2 llevan el número del renglón
COLUMNAS_METRICAS = ["Accuracy", "Precision", "Recall", "F1", "AUC ROC", "AUC PR"]
SIN_OTROS = {"graph.max_categories_enabled": False}  # que Metabase no junte las últimas barras en «Otros»


def preguntas(id_base, coleccion):
    p = {}
    for clave, columna, ajuste in (("k1", "Casos", {}), ("k2", "Confirmados", {}),
                                    ("k3", "Letalidad entre confirmados (%)", {"decimals": 3, "suffix": " %"})):
        p[clave] = pregunta(id_base, coleccion, f"{clave.upper()} {columna}", "k_indicadores.sql", "scalar",
                            {"scalar.field": columna, "scalar.compact_primary_number": False,
                             "column_settings": {json.dumps(["name", columna]): ajuste}},
                            "Indicador general de olap.v_hechos (P4). Con el filtro de entidad, solo esa entidad.")
    p["k4"] = pregunta(id_base, coleccion, "K4 Modelo mostrado", "k_modelo_mostrado.sql", "scalar", {},
                       "El modelo de las tarjetas M2 a M5 y R1: el de mejor AUC ROC entre los que dejan pasar los filtros.")
    p["c1"] = pregunta(id_base, coleccion, "C1 Correlación de cada variable con el objetivo", "c1_correlacion_objetivo.sql",
                       "row", {"graph.dimensions": ["Variable"], "graph.metrics": ["Pearson", "Spearman"],
                               "graph.show_values": True, "graph.label_value_frequency": "all",
                               "graph.x_axis.title_text": "Variable", "graph.y_axis.title_text": "Correlación",
                               "series_settings": {"Pearson": {"color": AZUL}, "Spearman": {"color": NARANJA}},
                               "column_settings": decimales(["Pearson", "Spearman"], 2), **SIN_OTROS},
                       "Pearson y Spearman de cada variable con la defunción o con la hospitalización, calculados en "
                       "el clúster de Spark (correlaciones.py). Las variables de la atención no entran a los modelos.")
    p["c2"] = pregunta(id_base, coleccion, "C2 Matriz de correlación de Pearson", "c2_matriz_correlacion.sql", "table",
                       {"table.column_formatting": [{"columns": COLUMNAS_MATRIZ, "type": "range",
                                                     "colors": [AZUL, "#FFFFFF", NARANJA],
                                                     "min_type": "custom", "min_value": -1,
                                                     "max_type": "custom", "max_value": 1, "highlight_row": False}],
                        "column_settings": decimales(COLUMNAS_MATRIZ, 2), "table.pivot": False,
                        # Anchos fijos: así caben las 18 columnas sin barra de desplazamiento.
                        "table.column_widths": [200] + [62] * len(COLUMNAS_MATRIZ)},
                       "Pearson entre las 18 variables (entre dos binarias es el coeficiente phi). Cada columna lleva "
                       "el número de su renglón. Azul, negativa. Naranja, positiva.")
    p["c3"] = pregunta(id_base, coleccion, "C3 Pares de variables que pide el enunciado", "c3_pares_enunciado.sql",
                       "table", {"column_settings": decimales(["Pearson", "Spearman"], 3)},
                       "Los pares que el enunciado pide revisar, con los dos métodos y la magnitud de correlaciones.py.")
    p["m1"] = pregunta(id_base, coleccion, "M1 Métricas de los modelos sobre la prueba", "m1_metricas.sql", "table",
                       {"table.column_formatting": [{"columns": ["AUC ROC"], "type": "range",
                                                     "colors": ["#FFFFFF", AZUL], "min_type": "custom",
                                                     "min_value": 0.5, "max_type": "custom", "max_value": 1,
                                                     "highlight_row": False}],
                        "column_settings": {**decimales(COLUMNAS_METRICAS, 3), **decimales(["Marcados (%)"], 2),
                                            **decimales(["Entrenamiento (s)"], 1)},
                        "table.column_widths": [170, 230, 95, 95, 95, 95, 95, 95, 115, 135]},
                       "Accuracy, Precision, Recall, F1 y AUC de cada modelo y de las dos líneas base, sobre los "
                       "mismos 175,840 casos de prueba (evaluar.py).")
    p["m2"] = pregunta(id_base, coleccion, "M2 Matriz de confusión", "m2_confusion.sql", "table", {},
                       "Casos de prueba según lo real y lo que predijo el modelo mostrado (umbral 0.5 con pesos balanceados).")
    p["m3"] = pregunta(id_base, coleccion, "M3 Métricas del modelo mostrado", "m3_metricas_mostrado.sql", "table",
                       {"column_settings": decimales(COLUMNAS_METRICAS, 3)},
                       "Las métricas del modelo de M2, sobre los mismos casos de prueba.")
    p["m4"] = pregunta(id_base, coleccion, "M4 Importancia por dimensión", "m4_importancia.sql", "bar",
                       {"graph.dimensions": ["Dimensión"], "graph.metrics": ["Importancia"], "graph.show_values": True,
                        "graph.label_value_frequency": "all", "graph.x_axis.axis_enabled": True,
                        "graph.y_axis.title_text": "Participación", "graph.x_axis.title_text": "Dimensión",
                        "series_settings": {"Importancia": {"color": NARANJA}},
                        "column_settings": decimales(["Importancia"], 2), **SIN_OTROS},
                       "Árboles: featureImportances sumadas por dimensión. Logística: |coeficiente| escalado.")
    p["m5"] = pregunta(id_base, coleccion, "M5 Riesgo estimado contra tasa observada", "m5_calibracion_edad.sql", "line",
                       {"graph.dimensions": ["Grupo de edad"],
                        "graph.metrics": ["Riesgo estimado (%)", "Tasa observada (%)"],
                        "graph.x_axis.title_text": "Grupo de edad", "graph.y_axis.title_text": "%",
                        "graph.y_axis.scale": "log",
                        "series_settings": {"Riesgo estimado (%)": {"color": AZUL},
                                            "Tasa observada (%)": {"color": GRIS, "line.style": "dashed"}},
                        "column_settings": decimales(["Riesgo estimado (%)", "Tasa observada (%)"], 2)},
                       "Calibración del modelo mostrado: el riesgo promedio que estima contra lo que pasó en la prueba.")
    p["r1"] = pregunta(id_base, coleccion, "R1 Riesgo estimado por grupo de edad y comorbilidades",
                       "r1_riesgo_edad_comorbilidades.sql", "line",
                       {"graph.dimensions": ["Grupo de edad", "Comorbilidades"],
                        "graph.metrics": ["Riesgo estimado (%)"], "graph.y_axis.scale": "log",
                        "graph.x_axis.title_text": "Grupo de edad",
                        "graph.y_axis.title_text": "Riesgo estimado (%)",
                        "series_settings": {"0": {"color": GRIS}, "1": {"color": VERDE}, "2": {"color": AZUL},
                                            "3 o más": {"color": NARANJA}},
                        "column_settings": decimales(["Riesgo estimado (%)"], 2)},
                       "Riesgo estimado promedio de los casos de prueba por grupo de edad y número de comorbilidades. "
                       "Solo grupos con 30 casos o más.")
    return p


# ---------------------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------------------
def entidades():
    """Las 32 entidades para la lista del filtro, de la exploración de la Fase 3."""
    ruta = os.path.join(RAIZ, "evidencias", "correlaciones", "exploracion_entidades.csv")
    with open(ruta, encoding="utf-8") as f:
        return [r["nombre_entidad"] for r in sorted(csv.DictReader(f), key=lambda r: int(r["cve_entidad"]))]


def filtros():
    def lista_fija(valores):
        return {"values_query_type": "list", "values_source_type": "static-list",
                "values_source_config": {"values": valores}}
    return [
        {"id": "f_objetivo", "name": "Objetivo", "slug": "objetivo", "type": "string/=", "sectionId": "string",
         "default": [DEFECTO["objetivo"]], "required": True, **lista_fija(OBJETIVOS)},
        {"id": "f_modelo", "name": "Modelo", "slug": "modelo", "type": "string/=", "sectionId": "string",
         **lista_fija(MODELOS)},
        {"id": "f_dataset", "name": "Dataset", "slug": "dataset", "type": "string/=", "sectionId": "string",
         **lista_fija(DATASETS)},
        {"id": "f_entidad", "name": "Entidad", "slug": "entidad", "type": "string/=", "sectionId": "string",
         **lista_fija(entidades())},
        {"id": "f_poblacion", "name": "Población de las correlaciones", "slug": "poblacion", "type": "string/=",
         "sectionId": "string", "default": [DEFECTO["poblacion"]], "required": True, **lista_fija(POBLACIONES)},
    ]


TEXTOS = {
    "titulo": ("**Práctica 5, Equipo 3. Machine Learning sobre cubos de datos de COVID-19.** Casos confirmados de "
               "los extractos de la Secretaría de Salud (enero a junio de 2022 y enero de 2023). Los modelos se "
               "entrenaron en el clúster de Spark con los cubos D1 a D3 de la lattice y con los casos de D4, y se "
               "probaron con los mismos 175,840 casos. **Objetivo** cambia todo el tablero. **Modelo** y "
               "**Dataset** eligen el modelo de las tarjetas M2 a M5 y R1: vacíos, se muestra el de mejor AUC ROC. "
               "**Entidad** filtra los indicadores y el riesgo. **Población** solo cambia las correlaciones."),
    "c": ("**Resultados de correlación.** Calculados en Spark sobre los confirmados completos (correlaciones.py)."),
    "c_guia": ("**Cómo leer C1 a C3**\n\n"
               "* Van de −1 a 1. Cerca de 0, la variable casi no se mueve junto con el objetivo.\n"
               "* Las variables marcadas «atención» (hospitalizado, neumonía, UCI e intubado) se registran durante "
               "la enfermedad. Se correlacionan mucho con la defunción, pero no entran a los modelos porque no se "
               "conocen cuando llega el paciente.\n"
               "* Una correlación baja no quiere decir que la variable no sirva. A nivel nacional, la EPOC tiene "
               "r = 0.09 y la inmunosupresión r = 0.06, pero entre quienes las tienen falleció el 14.8 % y el "
               "10.1 % (cerca del 1 % sin ellas). Son raras: cada una está en menos del 0.5 % de los casos "
               "(evidencias/correlaciones/exploracion_banderas.csv).\n"
               "* Spearman usa el orden y no el valor. En las banderas 0/1 coincide con Pearson. Se separa en la "
               "edad y en el número de comorbilidades.\n"
               "* Ninguna correlación prueba una causa."),
    "m": ("**Resultados del modelo.** Con defunción, decir «no» a todos da 98.9 % de Accuracy y Recall de 0. Por "
          "eso se comparan Recall, Precision, F1 y AUC contra las dos líneas base: siempre negativo y la tasa de "
          "la celda del cubo sin modelo."),
    "r": ("**Riesgo estimado.** Probabilidad del modelo corregida por los pesos de clase, promediada en los casos "
          "de prueba de cada grupo. Sirve para priorizar el seguimiento, nunca como diagnóstico. Los tres modelos "
          "ordenan bien a los casos (AUC alto), pero no todos atinan al nivel del riesgo. En los confirmados de "
          "prueba de 70 años o más falleció el 15.6 %. Con D3, la regresión logística estima 20.0 % y el random "
          "forest 4.3 %. M5 muestra esta comparación para el modelo elegido."),
}


def texto(contenido, fila, col, ancho, alto):
    return {"card_id": None, "row": fila, "col": col, "size_x": ancho, "size_y": alto,
            "visualization_settings": {"virtual_card": {"name": None, "display": "text", "visualization_settings": {},
                                                        "dataset_query": {}, "archived": False},
                                       "text": contenido, "dashcard.background": False},
            "parameter_mappings": []}


def tarjeta(creada, fila, col, ancho, alto, titulo=None):
    """Conecta cada filtro del dashboard con la variable del mismo nombre, si la pregunta la tiene.

    `creada` es (id de la pregunta, cuerpo que se mandó). Las variables se toman del cuerpo y no de la
    respuesta, porque Metabase 0.65 regresa la consulta en otro formato (MBQL 5, con "stages").
    """
    id_pregunta, cuerpo = creada
    tags = cuerpo["dataset_query"]["native"]["template-tags"]
    mapeos = [{"parameter_id": f"f_{nombre}", "card_id": id_pregunta,
               "target": ["variable", ["template-tag", nombre]]} for nombre in tags]
    return {"card_id": id_pregunta, "row": fila, "col": col, "size_x": ancho, "size_y": alto,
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
    revisar_tablas(mb, id_base)

    coleccion = next((c["id"] for c in lista(mb("GET", "/collection")) if c.get("name") == NOMBRE and not c.get("archived")), None)
    if coleccion is None:
        coleccion = mb("POST", "/collection", {"name": NOMBRE, "description": "Práctica 5, Equipo 3: preguntas y dashboard de los modelos."})["id"]
    else:
        limpiar(mb, coleccion)

    creadas = {}
    for clave, cuerpo in preguntas(id_base, coleccion).items():
        creadas[clave] = (mb("POST", "/card", cuerpo)["id"], cuerpo)
        print(f"Pregunta creada: {cuerpo['name']}")

    tablero = mb("POST", "/dashboard", {"name": NOMBRE, "collection_id": coleccion,
                                        "description": "Práctica 5, Equipo 3. Indicadores generales, resultados de "
                                                       "correlación y resultados de los modelos de Machine Learning."})
    tarjetas = [
        texto(TEXTOS["titulo"], 0, 0, 24, 3),
        tarjeta(creadas["k1"], 3, 0, 5, 3, "Casos"), tarjeta(creadas["k2"], 3, 5, 5, 3, "Confirmados"),
        tarjeta(creadas["k3"], 3, 10, 5, 3, "Letalidad entre confirmados"),
        tarjeta(creadas["k4"], 3, 15, 9, 3, "Modelo mostrado en M2 a M5 y R1"),
        texto(TEXTOS["c"], 6, 0, 24, 1),
        tarjeta(creadas["c2"], 7, 0, 24, 13, "C2. Matriz de correlación de Pearson"),
        # La gráfica de barras horizontales junta en «Otros» las barras que no caben: necesita altura.
        tarjeta(creadas["c1"], 20, 0, 12, 17, "C1. Correlación de cada variable con el objetivo"),
        texto(TEXTOS["c_guia"], 20, 12, 12, 10),
        tarjeta(creadas["c3"], 30, 12, 12, 7, "C3. Pares de variables que pide el enunciado"),
        texto(TEXTOS["m"], 37, 0, 24, 2),
        tarjeta(creadas["m1"], 39, 0, 24, 12, "M1. Métricas de los modelos sobre la prueba"),
        tarjeta(creadas["m2"], 51, 0, 7, 4, "M2. Matriz de confusión"),
        tarjeta(creadas["m3"], 55, 0, 7, 4, "M3. Métricas del modelo mostrado"),
        tarjeta(creadas["m4"], 51, 7, 8, 8, "M4. Importancia por dimensión"),
        tarjeta(creadas["m5"], 51, 15, 9, 8, "M5. Riesgo estimado contra tasa observada"),
        texto(TEXTOS["r"], 59, 0, 24, 2),
        tarjeta(creadas["r1"], 61, 0, 24, 9, "R1. Riesgo estimado por grupo de edad y comorbilidades"),
    ]
    for i, t in enumerate(tarjetas):
        t["id"] = -(i + 1)  # ids negativos: tarjetas nuevas
    mb("PUT", f"/dashboard/{tablero['id']}", {"parameters": filtros(), "dashcards": tarjetas, "width": "full"})
    print(f"Dashboard listo: {URL}/dashboard/{tablero['id']}")


if __name__ == "__main__":
    main()
