# Intento de Granite con razonamiento

Primera corrida de granite4.2:8b con el prompt `prompts/01_tipo_paciente_por_semana.md`, con las mismas opciones que los otros modelos (temperatura 0, semilla 42 y hasta 3,000 tokens de respuesta), pero sin apagar el razonamiento. Granite razona aunque no se le pida, y en Ollama ese texto va aparte del de la respuesta.

Los 3,000 tokens se fueron en razonamiento (9,099 caracteres, en inglés) y la respuesta quedó vacía (`done_reason = length`). Se detuvo la corrida antes de los otros dos prompts y se repitió con el razonamiento apagado, igual que Qwen3 (`think: false`). Esa es la corrida que se evaluó, en `respuestas/granite4.2_8b/`.

| Archivo | Qué es |
|---|---|
| `01_tipo_paciente_por_semana.json` | Lo que devolvió Ollama: respuesta vacía y el razonamiento en el campo `thinking` |
| `01_tipo_paciente_por_semana_razonamiento.md` | El razonamiento, extraído del JSON para leerlo |

Se conserva porque el razonamiento cortado ya traía una idea que la respuesta final de un modelo debería dar: que la caída de las últimas semanas de 2023 podría ser un corte del extracto y no una caída real de casos.
