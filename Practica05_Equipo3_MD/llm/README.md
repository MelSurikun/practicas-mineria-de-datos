# llm

Evidencia del paso 7: la interpretación de las correlaciones y del modelo con modelos de lenguaje. La evaluación (qué inventó cada modelo y qué hipótesis tienen valor) está en [evaluacion.md](evaluacion.md). Aquí están los prompts y las respuestas completas.

## Cómo se corrió

- Se armaron los dos casos que pide el enunciado:
  1. `01_correlaciones_y_metricas`. El modelo recibe cuatro tablas:
     - la correlación de cada variable con la defunción y con la hospitalización (Pearson y Spearman, población nacional, de `correlaciones.csv`),
     - el riesgo relativo de cada antecedente (`exploracion_banderas.csv`),
     - las métricas de los 24 modelos y de las dos líneas base (`metricas.csv`),
     - la importancia de cada dimensión.

     Tiene siete tareas: qué variables se asocian más, por qué una correlación baja puede venir con un riesgo relativo alto, qué modelo es el mejor y por qué el Accuracy no sirve, qué dimensión pesa más, tres hipótesis con su dato externo, lo observado contra lo supuesto, y las limitaciones.
  2. `02_perfiles_y_riesgo`. El modelo recibe tres tablas:
     - cinco perfiles de paciente con el riesgo que estimó el mejor modelo de cada objetivo y la tasa de los casos parecidos de la prueba (`perfiles.csv`),
     - las razones de momios del mejor modelo (`coeficientes_regresion.csv`),
     - el riesgo estimado contra la tasa observada por grupo de edad (`riesgo_por_celda.csv`).

     Tiene cinco tareas: explicar el riesgo de cada perfil en lenguaje simple, compararlo con lo que pasó con los casos parecidos, decir qué lo sube o lo baja, explicar qué no dicen los números, y proponer cómo usarlo en vigilancia epidemiológica.
- `scripts/llm_modelo.py preparar` arma los dos prompts con el mismo contexto de los datos y con los CSV de `evidencias/` tal como salieron de Spark. El prompt no trae los hallazgos ni las hipótesis del equipo, para ver qué propone el modelo por su cuenta.
- `scripts/llm_modelo.py ejecutar` manda cada prompt, en una conversación nueva, a tres modelos libres corridos en local con Ollama 0.40.13. Son los mismos de la P3 y la P4.
- Opciones fijas para poder repetir la corrida, iguales a las de la P4:
  - temperatura 0 y semilla 42,
  - contexto de 16,384 tokens,
  - hasta 3,000 tokens de respuesta,
  - sin razonamiento (`think` apagado en Qwen3 y Granite. Mistral Nemo no razona).
- Cuatro de las seis respuestas quedaron incompletas. Se evalúan tal como están, igual que en la P4:
  - Qwen3 se cortó en los 3,000 tokens en el caso 1, a media tarea 5.
  - Granite se cortó en los 3,000 tokens en los dos casos, en la tarea 3 del caso 1 y en la 5 del caso 2.
  - Mistral Nemo se detuvo a media oración en el caso 2 con fin `stop`. Generó su token de fin. Al repetir el prompt con las mismas opciones dio el mismo texto, así que no es un fallo de la corrida.

  Se dejaron las opciones de la P4 para que las corridas se puedan comparar (ver la síntesis de [evaluacion.md](evaluacion.md)).
- Los prompts de `prompts/` están listos para pegarse tal cual en ChatGPT o Gemini, si se quiere agregar un modelo comercial a la comparación.

| Carpeta | Modelo | Licencia |
|---|---|---|
| `respuestas/qwen3_8b/` | qwen3:8b (Alibaba Cloud), 8.2B, Q4_K_M | Apache 2.0 |
| `respuestas/mistral-nemo_12b/` | mistral-nemo:12b (Mistral AI y NVIDIA), 12.2B, Q4_0 | Apache 2.0 |
| `respuestas/granite4.2_8b/` | granite4.2:8b (IBM), 8.8B, Q4_K_M | Apache 2.0 |

## Qué hay en cada carpeta

| Ruta | Qué es |
|---|---|
| `prompts/` | Los dos prompts, tal como se mandaron |
| `respuestas/<modelo>/` | Por cada prompt `NN_<caso>`: `NN_<caso>.md` (la respuesta) y `NN_<caso>.json` (lo que devolvió Ollama). Además, `metadatos.json` (modelo, cuantización, opciones, tokens, segundos y motivo de fin de cada prompt) |
| `evaluacion.md` | Revisión de cada respuesta contra las tablas del prompt y contra `evidencias/modelos/hallazgos.md` |

## Cómo se repite

Con Ollama encendido (`ollama serve`) y los tres modelos descargados (`ollama pull qwen3:8b`, y lo mismo con los otros dos), parados en `Practica05_Equipo3_MD`:

```
python scripts/llm_modelo.py preparar
python scripts/llm_modelo.py ejecutar qwen3:8b mistral-nemo:12b granite4.2:8b
```

No necesita Spark ni PostgreSQL, solo los CSV de `evidencias/`. En una Mac con 16 GB, los tres modelos tardaron cerca de 19 minutos en total (los segundos de cada prompt están en `metadatos.json`). Si falta un CSV, un prompt o un modelo, o si Ollama está apagado, el script se detiene con un mensaje que dice qué correr.
