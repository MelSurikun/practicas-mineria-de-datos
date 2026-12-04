"""
Práctica 05, Equipo 3. Paso 7: interpretación de las correlaciones y del modelo con un LLM.

Adapta scripts/llm_cubos.py de la P4, con los mismos modelos de Ollama y las mismas opciones. Dos casos:
  01_correlaciones_y_metricas   el LLM recibe la correlación de cada variable con la defunción y la
                                hospitalización, el riesgo relativo de cada antecedente, las métricas
                                de los 24 modelos y de las líneas base, y la importancia por dimensión.
                                Propone una interpretación.
  02_perfiles_y_riesgo          el LLM recibe cinco perfiles de paciente con el riesgo que estimó el
                                mejor modelo de cada objetivo y la tasa observada en los casos de prueba
                                parecidos. Lo explica en lenguaje simple.

Dos pasos:
  preparar   arma los dos prompts en llm/prompts/ con los CSV tal como salieron de evidencias/ (de
             correlaciones.py y evaluar.py). El prompt no trae nuestra interpretación: la idea es ver
             qué propone el modelo por su cuenta. Los .md se pueden pegar tal cual en ChatGPT o Gemini.
  ejecutar   manda cada prompt a uno o varios modelos locales de Ollama y guarda en
             llm/respuestas/<modelo>/ la respuesta (.md), lo que devolvió Ollama (.json) y metadatos.json.
             Cada prompt es una conversación nueva.

Opciones de generación fijas para que la corrida se pueda repetir: temperatura 0, semilla 42,
contexto de 16,384 tokens, hasta 3,000 tokens de respuesta y sin razonamiento («think» apagado
en los modelos que razonan), igual que en la P3 y la P4.

Uso, parado en Practica05_Equipo3_MD/ (con Ollama encendido: ollama serve). No necesita Spark:
    python scripts/llm_modelo.py preparar
    python scripts/llm_modelo.py ejecutar qwen3:8b mistral-nemo:12b granite4.2:8b
"""
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCIAS = os.path.join(RAIZ, "evidencias")
PROMPTS = os.path.join(RAIZ, "llm", "prompts")
RESPUESTAS = os.path.join(RAIZ, "llm", "respuestas")
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OPCIONES = {"temperature": 0, "seed": 42, "num_ctx": 16384, "num_predict": 3000}

NOMBRE = {"edad_anios": "edad", "hombre": "hombre", "diabetes": "diabetes", "epoc": "EPOC", "asma": "asma",
          "inmusupr": "inmunosupresión", "hipertension": "hipertensión", "otra_com": "otra comorbilidad",
          "cardiovascular": "enfermedad cardiovascular", "obesidad": "obesidad",
          "renal_cronica": "enfermedad renal crónica", "tabaquismo": "tabaquismo",
          "num_comorbilidades": "número de comorbilidades", "neumonia": "neumonía", "hospitalizado": "hospitalizado",
          "uci": "ingreso a UCI", "intubado": "intubado", "defuncion": "defunción"}
NOMBRE_MODELO = {"regresion_logistica": "regresión logística", "arbol_decision": "árbol de decisión",
                 "random_forest": "random forest"}
NOMBRE_OBJETIVO = {"defuncion": "defunción", "hospitalizacion": "hospitalización"}
DATASET = {"d1_edad_sexo": "D1", "d2_edad_sexo_comorb": "D2", "d3_edad_sexo_comorb_entidad_mes": "D3",
           "d4_caso": "D4", "ninguno": "ninguno"}

CONTEXTO = """Eres analista de datos de salud pública. Te paso los resultados de un proyecto de Machine Learning \
construido con el registro de casos de COVID-19 de la Secretaría de Salud de México.

Contexto de los datos:
- Se usan los 876,377 casos confirmados de COVID-19 con datos completos. Vienen de dos extractos que entregó \
el profesor: uno cubre casos con inicio de síntomas de enero a junio de 2022 y el otro casi solo enero de 2023. \
No sabemos cómo se eligieron los registros de cada extracto.
- Hay dos objetivos. Defunción: el caso confirmado falleció (1.12 % de los casos). Hospitalización: el tipo de \
paciente es HOSPITALIZADO y no AMBULATORIO (3.29 % de los casos).
- Los casos se dividieron al azar en entrenamiento (700,537) y prueba (175,840). Todos los modelos se evaluaron \
con los mismos casos de prueba.
- Los modelos solo usan lo que se sabe cuando el paciente llega a la unidad de salud: edad, sexo, diez \
comorbilidades (diabetes, EPOC, asma, inmunosupresión, hipertensión, otra comorbilidad, enfermedad \
cardiovascular, obesidad, enfermedad renal crónica y tabaquismo), entidad de residencia y mes de inicio de \
síntomas. La neumonía, la UCI, la intubación y el tipo de paciente pasan durante la atención y no entran.
- Los modelos se entrenaron con cuatro datasets:
  D1: cubo de grupo de edad (decenal) x sexo.
  D2: D1 más las diez comorbilidades.
  D3: D2 más la entidad y el mes. Es un cubo muy disperso: el 77 % de sus 39,212 celdas tiene menos de 5 casos.
  D4: los casos uno por uno, con la edad exacta en años.
  En los cubos, cada celda entra con su número de casos como peso, así que los cuatro datasets representan \
los mismos 700,537 casos de entrenamiento.
- Modelos: regresión logística, árbol de decisión (profundidad 5) y random forest (50 árboles). Como hay muy \
pocos positivos, se entrenaron con pesos balanceados por clase. Por eso marcan como positivos a muchos casos \
que no lo son.
- Hay dos líneas base. «Siempre negativo» dice que nadie fallece o se hospitaliza. «Tasa del cubo» usa como \
probabilidad la tasa de la celda del cubo en el entrenamiento, sin ningún modelo.
- No hay población de referencia (son casos, no tasas por habitante), ni vacunación, ni motivo de ingreso."""

TAREAS = {
    "01_correlaciones_y_metricas": """Tareas:
1. ¿Qué variables se asocian más con la defunción y con la hospitalización? Cita los coeficientes. Distingue \
las que se conocen al llegar el paciente de las que pasan durante la atención.
2. Algunas comorbilidades tienen una correlación baja pero un riesgo relativo alto. Explica por qué puede pasar \
y qué importa más para un modelo que quiere predecir.
3. ¿Qué dataset y qué modelo dieron el mejor resultado en cada objetivo? Justifícalo con las métricas. \
Explica por qué el Accuracy no sirve para elegir aquí, comparando con la línea base «siempre negativo».
4. ¿Qué dimensión pesa más en los modelos? ¿Coincide con lo que dicen las correlaciones?
5. Propón al menos tres hipótesis que expliquen estos resultados. Para cada una, di qué dato externo la \
confirmaría o la descartaría.
6. Separa con claridad lo que se observa en las tablas de lo que es una hipótesis. ¿Estas correlaciones \
implican causalidad?
7. Señala qué limitaciones de estos datos podrían producir una conclusión engañosa.

Responde en español. No inventes cifras que no estén en las tablas.""",
    "02_perfiles_y_riesgo": """Tareas:
1. Para cada perfil, escribe un párrafo de 3 a 5 oraciones, en lenguaje simple, para el personal de una unidad \
de salud que no sabe estadística. Di qué tan alto es su riesgo estimado de defunción y de hospitalización y qué \
quiere decir en la práctica.
2. Para cada perfil, compara el riesgo estimado con la tasa observada en los casos parecidos de la prueba. Di si \
coinciden. Si no coinciden, explica por qué podría pasar y cuál de los dos números confiarías más.
3. Con las tablas 2 y 3, di qué características del perfil suben o bajan su riesgo.
4. Explica qué NO dicen estos números: lo que el modelo no sabe del paciente y por qué no son un diagnóstico.
5. Propón cómo usaría una unidad de salud o un sistema de vigilancia epidemiológica este modelo, y qué \
cuidados tendría que tener.

Responde en español. No inventes cifras que no estén en las tablas.""",
}


# ---------------------------------------------------------------------------------------
# Tablas para los prompts
# ---------------------------------------------------------------------------------------
def leer(*ruta):
    archivo = os.path.join(EVIDENCIAS, *ruta)
    if not os.path.exists(archivo):
        sys.exit(f"No existe evidencias/{'/'.join(ruta)}. Corran antes correlaciones.py y evaluar.py.")
    with open(archivo, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tabla(columnas, filas):
    salida = io.StringIO()
    w = csv.writer(salida, lineterminator="\n")
    w.writerow(columnas)
    w.writerows(filas)
    return salida.getvalue().strip()


def num(valor, decimales=3):
    return "" if valor in ("", None) else f"{float(valor):.{decimales}f}"


def correlaciones_con_objetivos():
    """r y ρ de cada variable con la defunción y con la hospitalización, a nivel nacional."""
    filas = [r for r in leer("correlaciones", "correlaciones.csv") if r["poblacion"] == "nacional"]
    coef, papel = {}, {}
    for r in filas:
        papel[r["var_x"]], papel[r["var_y"]] = r["papel_x"], r["papel_y"]
        coef[(r["metodo"], r["var_x"], r["var_y"])] = coef[(r["metodo"], r["var_y"], r["var_x"])] = r["coeficiente"]
    salida = []
    for v in NOMBRE:
        salida.append([NOMBRE[v], {"antecedente": "al llegar", "atencion": "durante la atención",
                                   "desenlace": "desenlace"}[papel[v]],
                       *[num(coef.get((m, v, o)), 3) for o in ("defuncion", "hospitalizado") for m in ("pearson", "spearman")]])
    return tabla(["variable", "se conoce", "r_defuncion", "rho_defuncion", "r_hospitalizacion", "rho_hospitalizacion"],
                 salida)


def riesgo_relativo():
    filas = [r for r in leer("correlaciones", "exploracion_banderas.csv")
             if r["poblacion"] == "nacional" and r["papel"] == "antecedente"]
    return tabla(["variable", "casos_con", "prevalencia_pct", "letalidad_con_pct", "letalidad_sin_pct", "rr_letalidad",
                  "hospitalizacion_con_pct", "hospitalizacion_sin_pct", "rr_hospitalizacion"],
                 [[NOMBRE[r["variable"]], r["con"], r["prevalencia_pct"], r["letalidad_con_pct"], r["letalidad_sin_pct"],
                   r["rr_letalidad"], r["hospitalizacion_con_pct"], r["hospitalizacion_sin_pct"], r["rr_hospitalizacion"]]
                  for r in filas])


def metricas():
    filas = leer("modelos", "metricas.csv")
    tabla_metricas = tabla(
        ["objetivo", "dataset", "modelo", "accuracy", "precision", "recall", "f1", "auc_roc", "auc_pr", "marcados_pct"],
        [[r["objetivo"], DATASET[r["dataset"]], r["modelo"], num(r["accuracy"]), num(r["precision"]), num(r["recall"]),
          num(r["f1"]), num(r["auc_roc"]), num(r["auc_pr"]), num(r["marcados_pct"], 2)] for r in filas])
    tabla_importancia = tabla(
        ["objetivo", "dataset", "modelo", "edad", "sexo", "comorbilidades", "entidad", "mes"],
        [[r["objetivo"], DATASET[r["dataset"]], r["modelo"], *[num(r[c], 3) for c in
          ("imp_edad", "imp_sexo", "imp_comorbilidad", "imp_espacio", "imp_tiempo")]]
         for r in filas if r["tipo"] == "modelo"])
    return tabla_metricas, tabla_importancia


def mejores():
    return {r["objetivo"]: r for r in leer("modelos", "metricas.csv") if r["mejor_auc"] == "True"}


def comorbilidades(texto):
    return "ninguna" if texto == "ninguna" else ", ".join(NOMBRE[c.strip()] for c in texto.split(","))


def perfiles():
    filas = leer("modelos", "perfiles.csv")
    por_perfil = {}
    for r in filas:
        p = por_perfil.setdefault(r["perfil"], {"datos": [r["perfil"], r["edad_anios"], r["sexo"].lower(),
                                                           comorbilidades(r["comorbilidades"]), r["entidad"],
                                                           r["anio_mes"]]})
        p[r["objetivo"]] = r
    salida = []
    for nombre in sorted(por_perfil):
        p = por_perfil[nombre]
        fila = list(p["datos"]) + [p["defuncion"]["casos_parecidos_prueba"]]
        for objetivo in ("defuncion", "hospitalizacion"):
            r = p[objetivo]
            fila += [num(r["riesgo_estimado_pct"], 2), "sí" if float(r["probabilidad_modelo_pct"]) >= 50 else "no",
                     r["positivos_parecidos_prueba"], num(r["tasa_parecidos_pct"], 2)]
        salida.append(fila)
    return tabla(["perfil", "edad", "sexo", "comorbilidades", "entidad", "mes_inicio_sintomas", "casos_parecidos",
                  "riesgo_defuncion_pct", "marcado_defuncion", "defunciones_parecidos", "tasa_defuncion_parecidos_pct",
                  "riesgo_hospitalizacion_pct", "marcado_hospitalizacion", "hospitalizados_parecidos",
                  "tasa_hospitalizacion_parecidos_pct"], salida)


def razones_de_momios(elegidos):
    """Razón de momios de cada comorbilidad y del sexo en el mejor modelo de cada objetivo."""
    filas = leer("modelos", "coeficientes_regresion.csv")
    valores = {}
    for r in filas:
        m = elegidos.get(r["objetivo"])
        if m and r["dataset"] == m["dataset"] and r["modelo"] == m["modelo"] and r["dimension"] in ("comorbilidad", "sexo"):
            valores.setdefault(r["variable"], {})[r["objetivo"]] = r["razon_momios"]
    return tabla(["variable", "razon_momios_defuncion", "razon_momios_hospitalizacion"],
                 [[NOMBRE[v], num(o.get("defuncion"), 2), num(o.get("hospitalizacion"), 2)] for v, o in valores.items()])


def riesgo_por_edad():
    """Riesgo estimado promedio y tasa observada por grupo de edad, con el mejor modelo de cada objetivo."""
    suma = {}
    for r in leer("modelos", "riesgo_por_celda.csv"):
        s = suma.setdefault((r["grupo_decenal"], r["objetivo"]), [0, 0, 0.0])
        casos = int(r["casos"])
        s[0] += casos
        s[1] += int(r["positivos"])
        s[2] += float(r["riesgo_estimado_pct"]) * casos
    grupos = sorted({g for g, _ in suma}, key=lambda g: (g == "100+", g))
    filas = []
    for g in grupos:
        d, h = suma[(g, "defuncion")], suma[(g, "hospitalizacion")]
        filas.append([g, d[0], num(d[2] / d[0], 2), num(100 * d[1] / d[0], 2), num(h[2] / h[0], 2), num(100 * h[1] / h[0], 2)])
    return tabla(["grupo_edad", "casos_prueba", "riesgo_defuncion_pct", "tasa_defuncion_pct", "riesgo_hospitalizacion_pct",
                  "tasa_hospitalizacion_pct"], filas)


def bloque(titulo, diccionario, datos):
    return f"{titulo}\n\nColumnas:\n{diccionario}\n\n```csv\n{datos}\n```"


def prompt_correlaciones():
    tabla_metricas, tabla_importancia = metricas()
    partes = [
        bloque("Tabla 1. Correlación de cada variable con la defunción y con la hospitalización, en los 876,377 casos.",
               """- variable: la variable. edad es en años. hombre vale 1 si es hombre. Las comorbilidades valen 1 si la \
persona la tiene. número de comorbilidades cuenta las diez.
- se conoce: «al llegar» si se sabe cuando el paciente llega a la unidad de salud, «durante la atención» si pasa \
después, «desenlace» si es uno de los objetivos.
- r_*: coeficiente de Pearson. rho_*: coeficiente de Spearman (usa rangos). Entre dos variables 0/1, r es el \
coeficiente phi. Vacío: la variable es el propio objetivo.""",
               correlaciones_con_objetivos()),
        bloque("Tabla 2. Riesgo de quien tiene cada antecedente contra quien no lo tiene, en los 876,377 casos.",
               """- casos_con, prevalencia_pct: cuántos casos tienen el antecedente y qué porcentaje del total son.
- letalidad_con_pct, letalidad_sin_pct: porcentaje de defunciones entre quienes lo tienen y entre quienes no.
- rr_letalidad: riesgo relativo, letalidad_con entre letalidad_sin.
- hospitalizacion_con_pct, hospitalizacion_sin_pct, rr_hospitalizacion: lo mismo con la hospitalización.""",
               riesgo_relativo()),
        bloque("Tabla 3. Métricas de los 24 modelos y de las líneas base sobre los 175,840 casos de prueba "
               "(2,008 defunciones y 5,841 hospitalizados).",
               """- objetivo: defuncion u hospitalizacion. dataset: D1 a D4 (ver el contexto). «ninguno» en la línea base \
siempre negativo.
- modelo: regresion_logistica, arbol_decision, random_forest, tasa_del_cubo (línea base) o siempre_negativo \
(línea base).
- accuracy: aciertos entre todos los casos. precision: de los que el modelo marca como positivos, cuántos lo son.
- recall: de los positivos reales, cuántos marca el modelo. f1: media armónica de precision y recall.
- auc_roc: qué tan bien ordena a los positivos por encima de los negativos (0.5 es al azar, 1 es perfecto).
- auc_pr: área bajo la curva precision contra recall. Al azar vale lo mismo que la proporción de positivos \
(0.011 en defunción y 0.033 en hospitalización).
- marcados_pct: porcentaje de los casos de prueba que el modelo marca como positivos.""",
               tabla_metricas),
        bloque("Tabla 4. Importancia de cada dimensión en los 24 modelos (cada fila suma 1).",
               """- En los árboles es la importancia de las variables (featureImportances de Spark) sumada por dimensión. \
En la regresión logística es la suma del valor absoluto de los coeficientes de cada dimensión, con las variables \
escaladas, entre la suma de todos.
- edad: grupo de edad o edad exacta. sexo. comorbilidades: las diez banderas. entidad: entidad de residencia. \
mes: mes de inicio de síntomas.
- Vacío: el dataset no tiene esa dimensión.""",
               tabla_importancia),
    ]
    return "\n\n".join(partes)


def prompt_perfiles():
    elegidos = mejores()
    descripcion = " ".join(
        f"Para {NOMBRE_OBJETIVO[o]} es {NOMBRE_MODELO[m['modelo']]} con {DATASET[m['dataset']]} "
        f"(AUC ROC {float(m['auc_roc']):.3f}, "
        f"recall {float(m['recall']):.3f}, precision {float(m['precision']):.3f})." for o, m in elegidos.items())
    partes = [
        f"El mejor modelo de cada objetivo es el de mayor AUC ROC sobre los casos de prueba. {descripcion}",
        bloque("Tabla 1. Cinco perfiles de paciente con su riesgo estimado y lo que pasó con los casos parecidos.",
               """- perfil, edad, sexo, comorbilidades, entidad (de residencia), mes_inicio_sintomas: el paciente. Son \
perfiles inventados para la prueba, no personas reales.
- casos_parecidos: casos de prueba con el mismo grupo de edad de diez años, el mismo sexo y exactamente las mismas \
comorbilidades, de cualquier entidad y mes.
- riesgo_defuncion_pct, riesgo_hospitalizacion_pct: probabilidad que da el modelo, corregida para quitar el efecto \
de los pesos balanceados. Es comparable con una tasa observada.
- marcado_*: si el modelo lo marca como positivo. Lo marca cuando su riesgo estimado pasa la tasa del \
entrenamiento (1.1 % en defunción y 3.3 % en hospitalización).
- defunciones_parecidos, tasa_defuncion_parecidos_pct: cuántos de los casos parecidos fallecieron y qué porcentaje \
son. hospitalizados_parecidos, tasa_hospitalizacion_parecidos_pct: lo mismo con la hospitalización.""",
               perfiles()),
        bloque("Tabla 2. Razón de momios de cada comorbilidad y del sexo en el mejor modelo de cada objetivo.",
               """- razon_momios_*: cuántas veces se multiplican los momios del desenlace cuando la persona tiene esa \
característica, con lo demás igual. Mayor que 1 sube el riesgo y menor que 1 lo baja.""",
               razones_de_momios(elegidos)),
        bloque("Tabla 3. Riesgo estimado promedio y tasa observada por grupo de edad, en los 175,840 casos de prueba, "
               "con el mejor modelo de cada objetivo.",
               """- grupo_edad: grupo de diez años. casos_prueba: casos de prueba del grupo.
- riesgo_*_pct: promedio del riesgo estimado de los casos del grupo. tasa_*_pct: porcentaje que de verdad \
falleció o se hospitalizó.""",
               riesgo_por_edad()),
    ]
    return "\n\n".join(partes)


CASOS = {"01_correlaciones_y_metricas": prompt_correlaciones, "02_perfiles_y_riesgo": prompt_perfiles}


def preparar():
    os.makedirs(PROMPTS, exist_ok=True)
    for archivo, armar in CASOS.items():
        texto = f"{CONTEXTO}\n\n{armar()}\n\n{TAREAS[archivo]}\n"
        with open(os.path.join(PROMPTS, f"{archivo}.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        print(f"Prompt listo: llm/prompts/{archivo}.md ({len(texto):,} caracteres)")


# ---------------------------------------------------------------------------------------
# Ollama (igual que en la P4)
# ---------------------------------------------------------------------------------------
def ollama(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(OLLAMA + ruta, data=datos, method="POST" if datos else "GET",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=3600) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        modelo = (cuerpo or {}).get("model", "")
        sys.exit(f"Ollama respondió {e.code} en {ruta}. Si el modelo no está descargado: ollama pull {modelo}\n"
                 f"{e.read().decode('utf-8', 'replace')[:500]}")
    except urllib.error.URLError as e:
        sys.exit(f"No se pudo conectar con Ollama en {OLLAMA}: {e.reason}. Enciéndanlo con: ollama serve")


def ejecutar(modelos):
    faltan = [a for a in CASOS if not os.path.exists(os.path.join(PROMPTS, f"{a}.md"))]
    if faltan:
        sys.exit(f"Faltan los prompts {', '.join(faltan)}. Corran primero: python scripts/llm_modelo.py preparar")
    version = ollama("/api/version")["version"]
    for modelo in modelos:
        # Primero se pregunta por el modelo: si no está descargado, no queda una carpeta vacía.
        detalles = ollama("/api/show", {"model": modelo})
        carpeta = os.path.join(RESPUESTAS, modelo.replace(":", "_"))
        os.makedirs(carpeta, exist_ok=True)
        licencia = [linea.strip() for linea in (detalles.get("license") or "").splitlines() if linea.strip()]
        meta = {"modelo": modelo, "ollama": version, "opciones": OPCIONES,
                "parametros": detalles.get("details", {}).get("parameter_size"),
                "cuantizacion": detalles.get("details", {}).get("quantization_level"),
                "licencia": licencia[0] if licencia else None,
                "corridas": []}
        for archivo in CASOS:
            with open(os.path.join(PROMPTS, f"{archivo}.md"), encoding="utf-8") as f:
                prompt = f.read()
            cuerpo = {"model": modelo, "messages": [{"role": "user", "content": prompt}],
                      "stream": False, "options": OPCIONES}
            if "thinking" in detalles.get("capabilities", []):
                # Sin razonamiento, igual que en la P3 y la P4: Granite con razonamiento gastó los
                # 3,000 tokens antes de responder (P4, llm/intento_granite_con_razonamiento/).
                cuerpo["think"] = False
            t0 = time.time()
            r = ollama("/api/chat", cuerpo)
            segundos = round(time.time() - t0, 1)
            texto = r["message"]["content"].strip()
            with open(os.path.join(carpeta, f"{archivo}.md"), "w", encoding="utf-8", newline="\n") as f:
                f.write(texto + "\n")
            with open(os.path.join(carpeta, f"{archivo}.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(r, f, ensure_ascii=False, indent=1)
            meta["corridas"].append({"prompt": archivo, "tokens_prompt": r.get("prompt_eval_count"),
                                     "tokens_respuesta": r.get("eval_count"), "fin": r.get("done_reason"),
                                     "segundos": segundos})
            print(f"{modelo} {archivo}: {r.get('prompt_eval_count')} tokens de prompt, {r.get('eval_count')} de "
                  f"respuesta, {segundos} s, fin = {r.get('done_reason')}")
        with open(os.path.join(carpeta, "metadatos.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("preparar", "ejecutar"):
        sys.exit(__doc__)
    if sys.argv[1] == "preparar":
        preparar()
    else:
        if len(sys.argv) < 3:
            sys.exit("Indica al menos un modelo, por ejemplo: python scripts/llm_modelo.py ejecutar qwen3:8b")
        ejecutar(sys.argv[2:])
