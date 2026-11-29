"""
Práctica 04, Equipo 3 (Persona 2). Paso 11: interpretación automática de tres cubos con un LLM.

Dos pasos:
  preparar   arma un prompt por cubo en llm/prompts/, con el mismo contexto y las mismas
             tareas, y el CSV del cubo tal como salió de evidencias/olap/. El prompt no trae
             nuestras hipótesis: la idea es ver qué propone el modelo por su cuenta. Los .md
             se pueden pegar tal cual en ChatGPT o Gemini.
  ejecutar   manda cada prompt a uno o varios modelos locales de Ollama (los mismos de la P3)
             y guarda en llm/respuestas/<modelo>/ la respuesta (.md), lo que devolvió Ollama
             (.json) y metadatos.json. Cada prompt es una conversación nueva.

Opciones de generación fijas para que la corrida se pueda repetir: temperatura 0, semilla 42,
contexto de 16,384 tokens, hasta 3,000 tokens de respuesta y sin razonamiento («think» apagado
en los modelos que razonan), igual que en la P3.

Uso, parado en Practica04_Equipo3_MD/ (con Ollama encendido: ollama serve):
    python scripts/llm_cubos.py preparar
    python scripts/llm_cubos.py ejecutar qwen3:8b mistral-nemo:12b granite4.2:8b
"""
import csv
import io
import json
import os
import sys
import time
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLAP = os.path.join(RAIZ, "evidencias", "olap")
PROMPTS = os.path.join(RAIZ, "llm", "prompts")
RESPUESTAS = os.path.join(RAIZ, "llm", "respuestas")
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OPCIONES = {"temperature": 0, "seed": 42, "num_ctx": 16384, "num_predict": 3000}

CONTEXTO = """Eres analista de datos de salud pública. Te paso el resultado de un cubo de datos (una consulta \
agregada) construido con el registro de casos de COVID-19 de la Secretaría de Salud de México.

Contexto de los datos:
- Cada registro es una persona estudiada por sospecha de COVID-19 en una unidad de salud. Hay 2,099,997 \
registros en total.
- Son dos extractos que entregó el profesor. Uno cubre casos con inicio de síntomas de enero a junio de 2022 \
y el otro casi solo enero de 2023. No sabemos cómo se eligieron los registros de cada extracto.
- El tipo de paciente es AMBULATORIO (se atendió y se fue a su casa) u HOSPITALIZADO.
- La fecha es la de inicio de síntomas.
- Un caso confirmado tiene clasificación final de COVID-19 confirmado (por laboratorio, antígeno, \
asociación clínica o dictaminación).
- La letalidad es defunciones de casos confirmados entre casos confirmados.
- No hay población de referencia: son conteos de casos, no tasas por habitante."""

TAREAS = """Tareas:
1. Describe en 5 a 8 oraciones qué historia cuentan estos datos. Cita los números del CSV que uses.
2. Di cuál es el hallazgo principal: una tendencia, un pico, una concentración, variabilidad o una anomalía.
3. Propón al menos tres hipótesis que expliquen los patrones. Para cada una, di qué dato externo la \
confirmaría o la descartaría.
4. Separa con claridad lo que se observa en los datos de lo que es una hipótesis.
5. Señala qué limitaciones de estos datos podrían producir un patrón engañoso.

Responde en español. No inventes cifras que no estén en el CSV."""

CUBOS = [
    {"archivo": "01_tipo_paciente_por_semana", "csv": "o19_2d_tipo_por_semana",
     "columnas": ["anio_epi", "semana_epi", "inicio_semana", "ambulatorios", "hospitalizados",
                  "hospitalizacion_pct", "defunciones_confirmados"],
     "titulo": "Cubo de nivel 2: tipo de paciente x semana epidemiológica de inicio de síntomas",
     "diccionario": """- anio_epi, semana_epi: año y semana epidemiológica (de domingo a sábado).
- inicio_semana: domingo con que empieza la semana.
- ambulatorios, hospitalizados: casos de cada tipo de paciente con inicio de síntomas en esa semana.
- hospitalizacion_pct: hospitalizados entre el total de casos de la semana, en porcentaje.
- defunciones_confirmados: defunciones de casos confirmados con inicio de síntomas en esa semana.
Solo se incluyen las semanas que cubren los extractos."""},
    {"archivo": "02_entidad_por_tipo_paciente", "csv": "o13_2d_rollup_municipio_entidad",
     "columnas": ["nivel", "ambito", "casos", "pct_casos_nacional", "ambulatorios", "hospitalizados",
                  "hospitalizacion_pct"],
     "titulo": "Cubo de nivel 2 tipo de paciente x municipio, con roll-up de municipio a entidad y a país",
     "diccionario": """- nivel: entidad o país (la última fila es el total nacional).
- ambito: entidad federativa de residencia del paciente.
- casos: casos con residencia en esa entidad. pct_casos_nacional: su porcentaje del total nacional.
- ambulatorios, hospitalizados: casos de cada tipo de paciente.
- hospitalizacion_pct: hospitalizados entre casos, en porcentaje."""},
    {"archivo": "03_tipo_paciente_por_edad", "csv": "o06_1d_slice_hospitalizado",
     "columnas": ["tipo_paciente_desc", "grupo_etario", "casos", "pct_del_tipo", "confirmados",
                  "defunciones_confirmados", "letalidad_pct", "uci_pct", "intubados_pct"],
     "titulo": "Cubo de nivel 2 tipo de paciente x grupo de edad (slice en cada tipo de paciente)",
     "diccionario": """- tipo_paciente_desc: AMBULATORIO u HOSPITALIZADO.
- grupo_etario: grupo de edad en años.
- casos: casos del tipo y grupo. pct_del_tipo: porcentaje que representa el grupo dentro de su tipo de paciente.
- confirmados, defunciones_confirmados: casos confirmados y defunciones entre ellos.
- letalidad_pct: defunciones_confirmados entre confirmados, en porcentaje.
- uci_pct, intubados_pct: porcentaje de los casos que ingresó a terapia intensiva o fue intubado.
Se excluyen 34 casos con edad no válida."""},
]


def csv_del_cubo(cubo):
    with open(os.path.join(OLAP, f"{cubo['csv']}.csv"), encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    salida = io.StringIO()
    w = csv.writer(salida, lineterminator="\n")
    w.writerow(cubo["columnas"])
    for fila in filas:
        w.writerow([fila[c] for c in cubo["columnas"]])
    return salida.getvalue().strip()


def preparar():
    os.makedirs(PROMPTS, exist_ok=True)
    for cubo in CUBOS:
        texto = (f"{CONTEXTO}\n\n{cubo['titulo']}.\n\nColumnas:\n{cubo['diccionario']}\n\n"
                 f"Datos (CSV):\n```csv\n{csv_del_cubo(cubo)}\n```\n\n{TAREAS}\n")
        ruta = os.path.join(PROMPTS, f"{cubo['archivo']}.md")
        with open(ruta, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        print(f"Prompt listo: llm/prompts/{cubo['archivo']}.md ({len(texto):,} caracteres)")


def ollama(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(OLLAMA + ruta, data=datos, method="POST" if datos else "GET",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.loads(r.read().decode("utf-8"))


def ejecutar(modelos):
    version = ollama("/api/version")["version"]
    for modelo in modelos:
        carpeta = os.path.join(RESPUESTAS, modelo.replace(":", "_"))
        os.makedirs(carpeta, exist_ok=True)
        detalles = ollama("/api/show", {"model": modelo})
        meta = {"modelo": modelo, "ollama": version, "opciones": OPCIONES,
                "parametros": detalles.get("details", {}).get("parameter_size"),
                "cuantizacion": detalles.get("details", {}).get("quantization_level"),
                "licencia": (detalles.get("license") or "").splitlines()[0] if detalles.get("license") else None,
                "corridas": []}
        for cubo in CUBOS:
            with open(os.path.join(PROMPTS, f"{cubo['archivo']}.md"), encoding="utf-8") as f:
                prompt = f.read()
            cuerpo = {"model": modelo, "messages": [{"role": "user", "content": prompt}],
                      "stream": False, "options": OPCIONES}
            if "thinking" in detalles.get("capabilities", []):
                # Sin razonamiento, igual que en la P3. Granite razona si no se apaga y gastó
                # los 3,000 tokens antes de responder (llm/intento_granite_con_razonamiento/).
                cuerpo["think"] = False
            t0 = time.time()
            r = ollama("/api/chat", cuerpo)
            segundos = round(time.time() - t0, 1)
            texto = r["message"]["content"].strip()
            with open(os.path.join(carpeta, f"{cubo['archivo']}.md"), "w", encoding="utf-8", newline="\n") as f:
                f.write(texto + "\n")
            with open(os.path.join(carpeta, f"{cubo['archivo']}.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(r, f, ensure_ascii=False, indent=1)
            meta["corridas"].append({"prompt": cubo["archivo"], "tokens_prompt": r.get("prompt_eval_count"),
                                     "tokens_respuesta": r.get("eval_count"), "fin": r.get("done_reason"),
                                     "segundos": segundos})
            print(f"{modelo} {cubo['archivo']}: {r.get('eval_count')} tokens, {segundos} s, fin = {r.get('done_reason')}")
        with open(os.path.join(carpeta, "metadatos.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("preparar", "ejecutar"):
        sys.exit(__doc__)
    if sys.argv[1] == "preparar":
        preparar()
    else:
        if len(sys.argv) < 3:
            sys.exit("Indica al menos un modelo, por ejemplo: python scripts/llm_cubos.py ejecutar qwen3:8b")
        ejecutar(sys.argv[2:])
