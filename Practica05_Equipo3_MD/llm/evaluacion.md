# Evaluación de la interpretación automática (paso 7)

Se leyó cada respuesta completa y se comparó con dos cosas: las tablas que recibió el modelo (las del prompt, que salen de los CSV de `evidencias/`) y lo que el equipo encontró en `evidencias/modelos/hallazgos.md` y `evidencias/correlaciones/interpretacion_revisada.md`. Las líneas citadas son las del archivo `.md` de cada respuesta en `respuestas/<modelo>/`.

Se usan las mismas tres etiquetas que en la P4:

- **Alucinación.** El modelo afirma algo que contradice las tablas o el contexto del prompt: una cifra inventada, una cifra puesta en otra medida, un modelo elegido contra lo que dicen sus métricas o una definición cambiada. Las cifras que el modelo copió bien de las tablas no se cuentan, porque fueron la mayoría en los tres modelos.
- **Hipótesis con valor.** Explica un patrón real de los resultados, se puede comprobar con datos externos y no es una obviedad.
- **Hipótesis débil.** Es genérica, no corresponde al patrón, se contradice o el dato externo que propone no la puede confirmar ni descartar.

En el caso 1 se cuentan las hipótesis de la tarea 5. En el caso 2 se cuentan las explicaciones que da la tarea 2 cuando el riesgo estimado y la tasa observada no coinciden.

## Resumen

| Modelo | Caso | Alucinaciones | Hipótesis con valor | ¿Vio el hallazgo principal del equipo? | Tokens y fin |
|---|---|---|---|---|---|
| qwen3:8b | 1. Correlaciones y métricas | 6 | 0 de 1 | No: eligió el random forest con D3 y no dijo qué dimensión pesa más | 3,000, cortado |
| qwen3:8b | 2. Perfiles y riesgo | 3 | 1 de 5 | A medias: vio que el modelo exagera el riesgo de P4, pero confió más en el modelo | 1,914, terminó |
| mistral-nemo:12b | 1. Correlaciones y métricas | 3 | 0 de 3 | A medias: dijo que la edad pesa más, pero eligió el random forest con D3 | 1,327, terminó |
| mistral-nemo:12b | 2. Perfiles y riesgo | 3 | Ninguna | No: se detuvo antes de comparar | 729, se detuvo a media oración |
| granite4.2:8b | 1. Correlaciones y métricas | 9 | Ninguna | No: eligió el random forest con D4 solo por su Recall | 3,000, cortado |
| granite4.2:8b | 2. Perfiles y riesgo | 4 | 0 de 4 | A medias: desconfió del 90.8 % de P4, pero lo atribuyó a los pesos | 3,000, cortado |
| **Total** | | **28** | **1 de 13** | **0 de 6, 3 a medias** | |

Los hallazgos principales del equipo en cada caso eran estos. En el caso 1, que el mejor modelo de los dos objetivos es la regresión logística con D3 y que la edad es la dimensión que más pesa. En el caso 2, que el riesgo del perfil P4 (90.8 %) está muy por encima de lo que pasó con sus casos parecidos (5 de 13, 38.5 %), que la tabla 3 del prompt muestra el mismo exceso en todos los grupos desde los 50 años, y que las tasas de P2 y P4 salen de muy pocos casos (47 y 13).

## qwen3:8b

### Caso 1. Correlaciones y métricas (`respuestas/qwen3_8b/01_correlaciones_y_metricas.md`)

La respuesta se cortó en los 3,000 tokens, a media tarea 5 (l. 145). No llegó a las tareas 6 (lo observado contra lo supuesto y la causalidad) ni 7 (limitaciones). Gastó buena parte de los tokens en repetir rho igual a r en cada variable binaria.

**Cifras bien citadas.** Los coeficientes con la defunción y la hospitalización de las comorbilidades, del sexo y de las variables de la atención (l. 5 a 37). El riesgo relativo de 19.6 de la enfermedad renal crónica (l. 48). Las métricas del random forest con D3 (l. 57 a 61 y 74 a 78) y las importancias de la regresión logística (l. 93 a 136).

**Alucinaciones.**

- Pone a «hospitalizado» con r = 0.577 entre las variables que se asocian con la hospitalización (l. 34). Hospitalizado es el propio objetivo. El 0.577 es su correlación con la defunción.
- Elige al random forest con D3 como el mejor modelo de defunción (l. 56). La regresión logística con D3 le gana en todas las métricas de la tabla: AUC ROC de 0.949 contra 0.938, AUC PR de 0.238 contra 0.187, Recall de 0.882 contra 0.864 y F1 de 0.162 contra 0.145.
- Repite la elección en hospitalización (l. 73). La regresión logística con D3 tiene un AUC ROC de 0.886 contra 0.871 y un AUC PR de 0.375 contra 0.304. Hasta el random forest con D4 (0.875) supera al que eligió.
- Le da a «siempre negativo» un AUC PR de 0.000 «al azar» (l. 68 y 85). La tabla lo deja vacío, y el prompt dice que al azar vale la proporción de positivos (0.011 y 0.033).
- Dice que «siempre negativo» tiene «una alta precisión (no marca casos falsos positivos)» (l. 70 y 87). Como no marca a nadie, su Precision no se puede calcular y la tabla la deja vacía. Lo que tiene alto es el Accuracy.
- Afirma que la entidad y el mes «tienen correlación positiva (no se muestra en la tabla, pero se incluye en el modelo)» (l. 107, 113, 131 y 137). La tabla 1 no trae ninguna correlación de la entidad ni del mes. Además, las dos son categorías sin orden y una correlación con signo no tiene sentido para ellas.

**Hipótesis.** Solo alcanzó a escribir una antes del corte: las comorbilidades son un factor clave en la gravedad, y la confirmarían «estudios epidemiológicos» (l. 141 a 143). Es débil: repite lo observado y el dato que propone no la puede descartar.

**Lo que no vio.** No menciona la edad en la tarea 1, aunque es la variable conocida al llegar con mayor correlación con los dos objetivos (0.204 y 0.220). En la tarea 4 copia las importancias de la regresión logística con D3 sin la de la edad (0.412 y 0.359), que es la más alta, y nunca dice qué dimensión pesa más. Su explicación de la enfermedad renal crónica sí es correcta: la correlación es baja porque la variable es binaria y poco frecuente (l. 49). Es la misma explicación de `interpretacion_revisada.md`.

### Caso 2. Perfiles y riesgo (`respuestas/qwen3_8b/02_perfiles_y_riesgo.md`)

**Cifras bien citadas.** Los riesgos de P2 a P5 (l. 7 a 16) y las tasas observadas de P2 a P5 (l. 26 a 35).

**Alucinaciones.**

- Lee el riesgo de P1 en otra escala: «solo un 2 %» de defunción y «un 18 %» de hospitalización (l. 4), y luego «2 %» contra «4 %» (l. 23). La tabla dice 0.02 % y 0.18 %, con 0.04 % observado. Con esa lectura, además, dice que su hospitalización es «un poco más alta que la tasa promedio», cuando 0.18 % es la décima parte del 3.3 %.
- Dice que el asma baja el riesgo de hospitalización (l. 47 y 49). Su razón de momios para la hospitalización es 1.18: lo sube. Solo en la defunción es menor que 1 (0.88).
- Entre lo que el modelo no sabe pone los «antecedentes de enfermedad previa» (l. 58). El modelo usa las diez comorbilidades, que son justamente los antecedentes.

**Hipótesis (tarea 2).** Una de cinco tiene valor a medias. Para P4 propone que el modelo sobreestima a las personas con varias comorbilidades (l. 32). Es el patrón que encontró el equipo, y se puede revisar comparando el riesgo estimado con la tasa observada por número de comorbilidades (`graficas/modelos_riesgo_edad.png`, `hallazgos.md` sección 6). Pero acto seguido dice que el riesgo estimado es «más confiable, ya que refleja el riesgo real», lo que contradice su propia explicación. Las otras cuatro son débiles: para P1, P2 y P3 dice que el modelo «no captura» o «sobreestima» sin decir por qué (l. 23 a 29). Para P5 dice que el modelo sobreestima a los niños con asma porque de 45 casos no falleció ninguno (l. 35). Con un riesgo de 0.22 %, en 45 casos se esperaría 0.1 defunciones, así que ver 0 es justo lo esperado.

**Lo que no vio.** No mira el número de casos parecidos. Confía en el modelo para P2 (47 casos, 1 defunción) y P4 (13 casos), y en la tasa observada para P1, P3 y P5, sin un criterio. No usa la tabla 3, que muestra que el modelo estima de más en todos los grupos desde los 50 años (13.77 % contra 10.66 % de 70 a 79). Solo compara la defunción y deja fuera la hospitalización. Para P4 recomienda «hospitalización inmediata y atención intensiva» (l. 13), que es una indicación clínica y no algo que diga el modelo. Para la vigilancia propone «detectar brotes tempranos» (l. 72), y el modelo no predice contagios, solo la gravedad de los casos ya confirmados.

## mistral-nemo:12b

### Caso 1. Correlaciones y métricas (`respuestas/mistral-nemo_12b/01_correlaciones_y_metricas.md`)

Es la respuesta más corta (1,327 tokens). Responde las siete tareas, aunque las numera mal (dos veces la 1).

**Cifras bien citadas.** Los coeficientes de la edad, la diabetes, la enfermedad renal crónica y las variables de la atención (l. 4 a 17). Las métricas del random forest con D3 (l. 27 y 32). Separa bien las variables que se conocen al llegar de las que pasan durante la atención (l. 19).

**Alucinaciones.**

- Elige al random forest con D3 como el mejor modelo de defunción (l. 26), igual que Qwen3. La regresión logística con D3 tiene un AUC ROC de 0.949 contra 0.938 y un AUC PR de 0.238 contra 0.187.
- Repite la elección en hospitalización (l. 31), con 0.871 contra 0.886.
- Dice que en la regresión logística «la edad y las comorbilidades son las dimensiones más importantes» y que «la entidad de residencia y el mes de inicio de síntomas pesan menos» (l. 35). En la regresión logística con D3 la entidad pesa más que las comorbilidades (0.249 contra 0.152 en defunción). Con D4 la entidad es la que más pesa (0.316 y 0.366).

**Hipótesis.** Las tres son débiles (l. 38 a 44). La edad y las comorbilidades aumentan las complicaciones: repite lo observado. La neumonía como factor importante: la neumonía no entra en los modelos, como decía el prompt, así que no explica sus resultados. El dato externo de las tres es el mismo y es vago: «datos externos sobre la edad, las comorbilidades y la neumonía».

**Lo que no vio.** Deja fuera de la tarea 1 al número de comorbilidades, que es la variable conocida al llegar con mayor correlación con la hospitalización (0.243, arriba de la edad). Sí dice que la edad es la dimensión que más pesa (l. 35), que es el hallazgo del equipo. Para el Accuracy no compara el Recall de 0 de «siempre negativo» (l. 34). Su respuesta sobre la causalidad es correcta pero genérica (l. 45), y no separa lo observado de lo supuesto. Entre las limitaciones (l. 46) está la vacunación, el motivo de ingreso y la falta de población. No menciona que no se sabe cómo se eligieron los registros de los extractos, que el prompt sí decía.

### Caso 2. Perfiles y riesgo (`respuestas/mistral-nemo_12b/02_perfiles_y_riesgo.md`)

La respuesta se detiene a media oración en la tarea 2 (l. 6), aunque Ollama marcó el fin como `stop` y no como `length`: el modelo generó su token de fin con 729 tokens. Se volvió a mandar el mismo prompt con las mismas opciones y dio el mismo texto, carácter por carácter. El corte es del modelo y no de la corrida. Solo la tarea 1 está completa.

**Cifras bien citadas.** Los riesgos de los cinco perfiles (l. 1 a 5), con sus dos decimales.

**Alucinaciones.**

- Trata a P1 y a P5 como si no tuvieran COVID: «cualquier persona puede contraer la enfermedad» y recomienda cubrebocas y distanciamiento (l. 1 y 5). Los perfiles son casos confirmados.
- Dice que el riesgo de hospitalización de P5 es bajo y que «es poco probable» que necesite hospital (l. 5). El modelo sí lo marca, porque su 5.19 % pasa la tasa de 3.3 %. De sus 45 casos parecidos se hospitalizó el 8.89 %.
- Compara a P1 con tasas observadas de 0.21 % y 1.78 % (l. 6), y dice que el 0.02 % estimado «coincide» con el 0.21 %. Las tasas de P1 son 0.04 % y 0.83 %. Las que citó son de otras filas de la tabla 3: la defunción de 0 a 9 años y la hospitalización de 10 a 19.

**Hipótesis.** Ninguna. La respuesta se detiene al empezar la primera explicación.

**Lo que no vio.** No llegó a la comparación de P4 ni a las tareas 3 a 5. Las recomendaciones de la tarea 1 son las mismas para P2, P3 y P4 («atención médica inmediata si presenta síntomas»), aunque el riesgo de P4 es 19 veces el de P2.

## granite4.2:8b

Las dos respuestas de Granite son las más largas y las dos se cortaron en los 3,000 tokens. La del caso 1 empieza asegurando que responde «basada únicamente en los datos proporcionados (sin inventar cifras)» (l. 1) y es la que más cifras equivocadas tiene, como pasó en la P4.

### Caso 1. Correlaciones y métricas (`respuestas/granite4.2_8b/01_correlaciones_y_metricas.md`)

Se cortó a media tarea 3 (l. 77). No llegó a la importancia por dimensión, a las hipótesis, a la causalidad ni a las limitaciones.

**Cifras bien citadas.** La mayoría de los coeficientes de las variables que se conocen al llegar (l. 10 a 23). Las métricas de las líneas base y de los modelos de D1 (l. 56 a 59 y 68 a 72). La explicación del Accuracy es la más completa de los tres modelos: «siempre negativo» tiene 0.989 y Recall 0, así que no encuentra ningún caso (l. 77).

**Alucinaciones.**

- Da para la enfermedad renal crónica un rho de 0.163 con la hospitalización (l. 21). En la tabla es 0.202. El 0.163 es el de la edad.
- Dice que la diabetes y la hipertensión son las comorbilidades con correlación más alta con los dos desenlaces (l. 25). La enfermedad renal crónica las supera en los dos (0.146 y 0.202), como muestra su propia lista.
- Llama a la neumonía «la mayor entre todas» con 0.463 (l. 29) y en la misma línea pone a hospitalizado con 0.577.
- Pone a «hospitalizado» entre las variables asociadas con la hospitalización (l. 30 y 34), igual que Qwen3. Es el propio objetivo.
- Le da a la intubación un r de 0.352 con la hospitalización (l. 30). En la tabla es 0.263. El 0.352 es su correlación con la defunción.
- Dice que la correlación del asma con la defunción «no se muestra en Tabla 1» (l. 40). Está: −0.002.
- Dice que no se reporta el Accuracy de «siempre negativo» (l. 55). La tabla lo trae (0.989) y el mismo modelo lo cita después (l. 77).
- Dice que el AUC PR del random forest con D4 (0.182) es «ligeramente mejor que los otros en D4» (l. 62). La regresión logística con D4 tiene 0.235.
- Dice que el random forest con D4 tiene el mejor Recall de hospitalización (0.739, l. 74). La regresión logística con D3 y el random forest con D2 tienen 0.770.

**Hipótesis.** Ninguna. Se cortó antes de la tarea 5.

**Lo que no vio.** Elige el mejor modelo solo por su Recall (l. 64), sin mirar el AUC ROC ni el AUC PR. El Recall no sirve para comparar modelos que marcan a distinta proporción de casos: el random forest con D4 marca al 13.6 % y la regresión logística con D3 al 11.3 %. Como ejemplo de correlación baja y riesgo relativo alto usa el asma (riesgo relativo de 0.88), la obesidad (1.89) y el tabaquismo (1.85), y no los casos claros de la tabla: la enfermedad renal crónica (19.6), la EPOC (13.95) o la inmunosupresión (9.36).

### Caso 2. Perfiles y riesgo (`respuestas/granite4.2_8b/02_perfiles_y_riesgo.md`)

Se cortó en la tarea 5 (l. 60). Es la respuesta más completa del caso 2: es la única que compara también la hospitalización y que dice bien cuándo el modelo marca o no a cada perfil.

**Cifras bien citadas.** Los riesgos y las marcas de P2 a P5 (l. 7 a 16), incluido que P5 se marca para la hospitalización y no para la defunción. Las tasas observadas de P2 a P5 con su número de casos (l. 24 a 30). Las once razones de momios (l. 38).

**Alucinaciones.**

- Lee el riesgo de P1 en otra escala, como Qwen3: «2 % de morir» y «18 % de necesitar hospitalización» (l. 4 y 22). La tabla dice 0.02 % y 0.18 %. Además inventa un umbral: no lo marca «como el riesgo es bajo (menos del 5 %)». Los umbrales son 1.1 % y 3.3 %, y con su propia lectura del 18 % lo habría marcado.
- Dice que de los casos parecidos a P1 fallecieron «0 de 20153» y que hubo «ningún fallecimiento» (l. 22). Fallecieron 8. Con eso concluye que el modelo exagera el riesgo de P1, cuando su 0.02 % está por debajo del 0.04 % observado.
- Atribuye las diferencias a los pesos balanceados: el modelo «tiende a subir probabilidades en grupos pequeños» (l. 22, 24, 28, 32, 49 y 58). El prompt dice que el riesgo ya está corregido para quitar el efecto de los pesos y que es comparable con una tasa observada.
- Dice que el grupo de P4 tiene «solo 13 casos» en el entrenamiento (l. 28). Los 13 son los casos parecidos de la prueba.

**Hipótesis (tarea 2).** Ninguna de cuatro tiene valor. Para P3 dice bien que el riesgo y la tasa coinciden (l. 26). Las explicaciones de P1, P2, P4 y P5 se apoyan en el efecto de los pesos, que el prompt descartaba. Además se contradice: para P5 dice que los pesos hacen que el modelo subestime (l. 30), y en el resumen pone a P5 entre los grupos donde el modelo exagera (l. 32). Llama grupo «numeroso» a P2 (47 casos) y «pequeño» a P5 (45).

**Lo que vio.** Desconfía del 90.8 % de P4 y recomienda no creer «ciegamente en un riesgo del 90 %» sin revisar al paciente (l. 28 y 58). Coincide con lo que encontró el equipo: con todos los confirmados completos de ese perfil (56), falleció el 42.9 %. Su propuesta de uso (l. 56 a 59) tiene valor: el modelo solo como apoyo, revisar los signos del paciente cuando lo marca, y comparar siempre el riesgo estimado con la tasa observada de casos parecidos. Es lo que hace la tarjeta M5 del dashboard.

**Lo que no vio.** Saca una regla general al revés: «cuando el grupo tiene pocos casos, confiar más en la tasa observada» (l. 32). Una tasa de pocos casos es la más ruidosa. Es lo que el equipo encontró con la línea base de la tasa del cubo D3 (`hallazgos.md`, sección 2). Con P4 acertó porque el modelo sí exagera en esas edades, como muestra la tabla 3 del prompt (29.56 % contra 23.40 % de 80 a 89 años), no por el tamaño del grupo.

## Síntesis

Los tres modelos copiaron bien la mayoría de las cifras de las tablas. Los errores aparecieron al leerlas y al compararlas: 28 alucinaciones en 6 respuestas. Se repiten cinco tipos de error.

1. **Elegir el mejor modelo sin leer las métricas.** Los tres eligieron un random forest: Qwen3 y Mistral Nemo el de D3, y Granite el de D4. Ninguno eligió la regresión logística con D3, que tiene el AUC ROC y el AUC PR más altos en los dos objetivos. Una posible explicación es que el random forest tiene fama de ser el modelo más fuerte y esa idea pesó más que la tabla. Granite, además, eligió solo por el Recall, que favorece al modelo que marca a más casos.
2. **Poner una cifra en otra escala o en otra columna.** Qwen3 y Granite leen el riesgo de P1 (0.02 %) como 2 %. Mistral Nemo le pone a P1 tasas de otras filas. Granite le pone a la hospitalización la correlación de la intubación con la defunción, y llama «de entrenamiento» a los 13 casos de prueba de P4.
3. **Tomar el objetivo como si fuera una variable.** Qwen3 y Granite ponen a «hospitalizado» entre las variables asociadas con la hospitalización.
4. **Cambiar lo que dice el prompt.** Granite culpa a los pesos balanceados de las diferencias, aunque el prompt dice que el riesgo ya está corregido. Mistral Nemo trata a los perfiles como personas que todavía podrían contagiarse. Qwen3 dice que el modelo no tiene los antecedentes, que son justamente las comorbilidades.
5. **No pesar el número de casos.** Ningún modelo revisó si una tasa observada sale de 13 casos o de 20,153 antes de confiar en ella. Qwen3 confía en el modelo o en la tasa sin un criterio. Granite propone la regla al revés: con pocos casos, confiar en la tasa observada.

Tres de las seis respuestas se cortaron en los 3,000 tokens y la de Mistral Nemo en el caso 2 se detuvo a media oración. En la P4, con las mismas opciones, solo se cortó una de nueve. Una posible explicación es que estos prompts piden más (siete tareas en el caso 1 y cinco perfiles con cinco tareas en el caso 2) y traen más tablas (unos 5,000 tokens el caso 1). Se dejaron las opciones de la P4 para que las corridas se puedan comparar. Partir las tareas en varios prompts quedaría para una corrida nueva.

De las 13 hipótesis contadas, solo una tiene valor: la de Qwen3 de que el modelo exagera el riesgo de P4 por sus varias comorbilidades, que coincide con la del equipo (`hallazgos.md`, sección 6). Lo que sí sirvió:
- Los tres explicaron bien por qué el Accuracy engaña con «siempre negativo». Granite fue el más claro: Recall de 0.
- Qwen3 y Mistral Nemo explicaron bien por qué una comorbilidad poco frecuente tiene correlación baja aunque su riesgo relativo sea alto.
- Granite fue el único que comparó también la hospitalización y que propuso revisar el riesgo estimado contra la tasa observada antes de usarlo, que es lo que hace la tarjeta M5.

Ningún modelo encontró lo que el equipo encontró al cruzar los resultados:
- que la tasa del cubo D3 no sirve para predecir, pero la regresión logística sobre el mismo cubo sí,
- que el efecto de la EPOC o la hipertensión se encoge al comparar personas de la misma edad,
- que la logística con la edad en años no puede dibujar la U de la hospitalización.

Las tablas que recibieron no traían esos cruces, y ningún modelo los pidió.

En resumen, el modelo de lenguaje no sirve para leer las métricas y elegir un modelo: los tres se equivocaron en eso. Para explicar el riesgo de un paciente en lenguaje simple (caso 2), los párrafos son claros cuando la cifra está bien copiada, pero dos de tres leyeron mal un riesgo de 0.02 %. Si se conectara a un sistema real, la forma más segura sería que Spark calcule el riesgo y la tasa observada de casos parecidos, que una plantilla fija ponga esas cifras, y que el LLM solo redacte la explicación alrededor, sin escribir números. Es una propuesta y no se probó. Cada cifra de sus respuestas tiene que revisarse contra las tablas, y ninguna de sus hipótesis puede presentarse como conclusión.
