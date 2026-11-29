# llm

Evidencia del paso 11: la interpretación automática de tres cubos con modelos de lenguaje. La evaluación (qué inventó cada modelo y qué hipótesis tienen valor) está en [evaluacion.md](evaluacion.md). Aquí están los prompts y las respuestas completas.

## Cómo se corrió

- Se eligieron los tres cubos con los patrones más interesantes de la exploración (`evidencias/olap/hallazgos.md`):
  1. tipo de paciente × semana epidemiológica (`o19`), donde está el desfase entre las curvas.
  2. el roll-up de municipio a entidad con el tipo de paciente (`o13`), donde está la baja hospitalización de la Ciudad de México.
  3. tipo de paciente × grupo de edad (`o06`), donde está el peso de los menores entre los hospitalizados.
- `scripts/llm_cubos.py preparar` arma un prompt por cubo con el mismo contexto, el diccionario de columnas, el CSV del cubo y las mismas cinco tareas que pide el enunciado (historia, hallazgo principal, hipótesis con su dato externo, observado contra supuesto y limitaciones). El prompt no trae nuestras hipótesis, para ver qué propone el modelo por su cuenta.
- `scripts/llm_cubos.py ejecutar` manda cada prompt, en una conversación nueva, a tres modelos libres corridos en local con Ollama 0.40.13. Son los mismos de la comparación de la P3.
- Opciones fijas para poder repetir la corrida: temperatura 0, semilla 42, contexto de 16,384 tokens, hasta 3,000 tokens de respuesta y sin razonamiento (`think` apagado en Qwen3 y Granite, igual que en la P3. Mistral Nemo no razona).
- La primera corrida de Granite tenía el razonamiento encendido y se gastó los 3,000 tokens antes de responder. Se repitió sin razonamiento. El intento queda en `intento_granite_con_razonamiento/` (bitácora, error 6). Aun así, en el cubo 1 Granite dejó pasar un borrador antes de un `</think>` y se cortó en 3,000 tokens, como en la P3.
- Los prompts de `prompts/` están listos para pegarse tal cual en ChatGPT o Gemini, si se quiere agregar un modelo comercial a la comparación.

| Carpeta | Modelo | Licencia |
|---|---|---|
| `respuestas/qwen3_8b/` | qwen3:8b (Alibaba Cloud), 8.2B, Q4_K_M | Apache 2.0 |
| `respuestas/mistral-nemo_12b/` | mistral-nemo:12b (Mistral AI y NVIDIA), 12.2B, Q4_0 | Apache 2.0 |
| `respuestas/granite4.2_8b/` | granite4.2:8b (IBM), 8.8B, Q4_K_M | Apache 2.0 |

## Qué hay en cada carpeta

| Ruta | Qué es |
|---|---|
| `prompts/` | Los tres prompts, tal como se mandaron |
| `respuestas/<modelo>/` | `NN_<cubo>.md` (la respuesta), `NN_<cubo>.json` (lo que devolvió Ollama) y `metadatos.json` (modelo, cuantización, opciones, tokens y segundos de cada prompt) |
| `evaluacion.md` | Revisión de cada respuesta contra el CSV del cubo y contra el contraste de hipótesis de `sql/olap/hipotesis.sql` |
| `intento_granite_con_razonamiento/` | La corrida de Granite que respondió vacío, con su razonamiento extraído |
