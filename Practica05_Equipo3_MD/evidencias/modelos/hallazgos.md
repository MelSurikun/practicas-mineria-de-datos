# Modelos: hallazgos e hipótesis (pasos 5 y 6)

Interpretación de los 24 modelos (3 modelos × 2 objetivos × 4 datasets) y de las dos líneas base. Cada cifra sale de un archivo de esta carpeta o de `evidencias/correlaciones/`. Las que no deja `evaluar.py` las calcula `sql/04_consultas_modelos.sql`, que las exporta a esta misma carpeta. Las figuras se generan con `scripts/graficar_modelos.py` en `graficas/`, que no se sube.

Igual que en los hallazgos de la P4, se separa lo observado de lo supuesto. Lo observado es lo que dicen los datos. Una hipótesis es una explicación posible que no se ha comprobado. Algunas se pudieron contrastar con los mismos datos, y ese contraste dice si son compatibles con ellos. No prueba la causa.

Todos los modelos se evaluaron con los mismos 175,840 casos de prueba: 2,008 defunciones (1.142 %) y 5,841 hospitalizados (3.322 %). Nada de la prueba se usó para entrenar ni para ajustar la preparación.

## Resumen

| Pregunta | Respuesta corta | Dónde se ve |
|---|---|---|
| ¿Qué cubo produjo el mejor modelo? | D3 (edad, sexo, comorbilidades, entidad y mes) con regresión logística, en los dos objetivos. AUC ROC de 0.949 en defunción y 0.886 en hospitalización | `metricas.csv`, `modelos_auc_por_cubo.png` |
| ¿Qué dimensión fue más útil? | La edad. Es la de más peso en los tres modelos de D3 y, sola con el sexo, ya da un AUC de 0.912 en defunción | `importancia_dimension.csv`, `modelos_importancia_dimension.png` |
| ¿Los cubos sirven tanto como los casos? | Sí, salvo para los árboles. Con regresión logística y random forest, D3 iguala o supera a D4 con unas 42,000 filas en lugar de 700,537, y entrena más rápido. Los árboles de decisión mejoran con la edad exacta de D4 | `metricas.csv`, `parametros.csv`, secciones 1 y 7 |
| ¿Qué no se veía en la lattice? | El efecto de cada comorbilidad, de la entidad y del mes con lo demás igual. También que la tasa de una celda dispersa no sirve para predecir, pero un modelo sobre el mismo cubo sí | `coeficientes_regresion.csv`, secciones 2 y 4 |
| ¿El Accuracy engaña? | Sí. «Siempre negativo» tiene el mejor Accuracy (0.989) y no encuentra ninguna defunción | `metricas.csv`, `modelos_confusion.png` |
| ¿El riesgo estimado es una probabilidad? | Solo en parte. La regresión logística lo sobreestima en edades altas y el random forest lo subestima mucho | `calibracion.csv`, `modelos_calibracion.png`, `modelos_riesgo_edad.png` |

## 1. Qué cubo produjo el mejor modelo

**Lo observado.** La regresión logística con D3 tiene el AUC ROC más alto en los dos objetivos (0.949 y 0.886). En defunción, el orden de los cubos es el mismo para la regresión logística y el random forest: D1 queda abajo, D2 sube, y D3 y D4 quedan casi iguales.

| AUC ROC | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| Defunción, línea base «tasa del cubo» | 0.912 | 0.886 | 0.792 | sin cubo |
| Defunción, regresión logística | 0.912 | 0.938 | **0.949** | 0.946 |
| Defunción, árbol de decisión | 0.859 | 0.888 | 0.888 | 0.911 |
| Defunción, random forest | 0.904 | 0.932 | 0.938 | 0.939 |
| Hospitalización, línea base «tasa del cubo» | 0.816 | 0.839 | 0.777 | sin cubo |
| Hospitalización, regresión logística | 0.813 | 0.851 | **0.886** | 0.850 |
| Hospitalización, árbol de decisión | 0.771 | 0.790 | 0.816 | 0.848 |
| Hospitalización, random forest | 0.797 | 0.846 | 0.871 | 0.875 |

Tabla 1. AUC ROC sobre los 175,840 casos de prueba. Fuente: `metricas.csv` y `comparacion_cubos.csv`.

No todas las diferencias se pueden separar del azar. Con un solo conjunto de prueba y 2,008 defunciones, el error estándar del AUC ROC es de unos 0.0034 (fórmula de Hanley y McNeil, `error_estandar_auc.csv`). En defunción, la regresión logística con D3 (0.949) y con D4 (0.946) empatan en la práctica. En hospitalización hay más positivos y el error estándar baja a 0.003. Ahí la ventaja de D3 sobre el mejor modelo de D4 (0.875) sí es clara.

**La quinta hipótesis del README se cumple.** Los cubos agregados dieron modelos tan buenos como los casos individuales. D3 entrena con 42,235 filas en defunción y 45,617 en hospitalización. D4 entrena con 700,537. Los dos representan a los mismos casos (`parametros.csv`). El random forest de defunción tardó 3.5 s con D3 y 27.7 s con D4 (`parametros.csv`), con el mismo AUC (0.938 y 0.939). En la corrida anterior fueron 2.6 s y 19.8 s (`tiempos_entrenamiento.csv`). Los segundos cambian de una corrida a otra, pero D4 tardó unas ocho veces más en las dos. Los árboles de decisión son la excepción: con D4 suben de 0.888 a 0.911 en defunción y de 0.816 a 0.848 en hospitalización (sección 7).

**Un resultado inesperado: la regresión logística empeora con la edad exacta en hospitalización.** Con D4 su AUC baja a 0.850, contra 0.886 con D3. Se observó que la hospitalización tiene forma de U con la edad: 6.68 % de 0 a 9 años, 0.86 % de 20 a 29 y 43.87 % de 80 a 89 (`riesgo_por_celda.csv`, mejor modelo). Una posible explicación es que la regresión logística con la edad en años solo puede dibujar un riesgo que siempre sube (o siempre baja) con la edad. Con D3 cada grupo de edad tiene su propio coeficiente y la U cabe. El contraste es compatible con la hipótesis: la logística con D4 estima 0.82 % de hospitalización para los niños de 0 a 9 años, cuando se hospitalizó el 6.68 % (`riesgo_por_edad_y_modelo.csv`). En defunción no pasa, porque el riesgo sí sube casi siempre con la edad. Los árboles no tienen ese problema y mejoran con la edad exacta (0.848 contra 0.816).

## 2. La tasa del cubo contra un modelo sobre el mismo cubo

**Lo observado.** La línea base «tasa del cubo» usa como probabilidad la tasa de la celda en el entrenamiento, sin modelo. Con D1 da lo mismo que la regresión logística (AUC 0.912 y la misma matriz de confusión). Con D3 se desploma a 0.792, la peor de todas, mientras que la regresión logística sobre el mismo cubo llega a 0.949. Su Recall baja a 0.450: deja pasar más de la mitad de las defunciones.

La causa se ve en cómo caen los casos de prueba en las celdas de D3. El 77 % de las 39,212 celdas de D3 tiene menos de 5 casos (`evidencias/datasets/celdas_por_dataset.csv`). Las celdas con menos de 5 casos de entrenamiento, o que no aparecen en el entrenamiento, tienen solo el 7.2 % de los casos de prueba. Pero ahí están 941 de las 2,008 defunciones, el 46.9 % (`celdas_d3_en_prueba.csv`). Las defunciones se concentran en las combinaciones raras de edad avanzada y varias comorbilidades, justo donde la tasa de una celda se calcula con 0 a 4 casos.

**Hipótesis.** Una posible explicación es que el modelo aprende de todas las celdas a la vez. La regresión logística estima un efecto para cada grupo de edad, cada comorbilidad, cada entidad y cada mes, y los suma. Una celda con pocos casos recibe el riesgo que le toca por sus partes, aunque nunca se haya visto entera. Esto no se podía ver en la lattice. Ahí cada celda se lee sola, y un cubo fino parece más informativo cuando en realidad es más ruidoso.

## 3. Qué dimensión fue más útil

**Lo observado.** La edad es la dimensión con más peso en los tres modelos de D3 y en los dos objetivos (`importancia_dimension.csv`).

| Modelo con D3 | Edad | Sexo | Comorbilidades | Entidad | Mes |
|---|---|---|---|---|---|
| Defunción, regresión logística | 0.41 | 0.04 | 0.15 | 0.25 | 0.14 |
| Defunción, árbol de decisión | 0.62 | 0.00 | 0.37 | 0.01 | 0.00 |
| Defunción, random forest | 0.54 | 0.02 | 0.37 | 0.02 | 0.05 |
| Hospitalización, regresión logística | 0.36 | 0.02 | 0.18 | 0.29 | 0.14 |
| Hospitalización, árbol de decisión | 0.43 | 0.00 | 0.40 | 0.00 | 0.17 |
| Hospitalización, random forest | 0.43 | 0.00 | 0.42 | 0.03 | 0.12 |

Tabla 2. Participación de cada dimensión. En los árboles son las importancias de Spark sumadas por dimensión. En la regresión logística es la suma de |coeficiente| de cada dimensión, con las variables escaladas, entre la suma total. Las dos medidas no son comparables entre sí, solo dentro de cada modelo.

Las ganancias de AUC al pasar de un cubo al siguiente dicen lo mismo. Solo con la edad y el sexo (D1), la regresión logística ya llega a 0.912 en defunción y 0.813 en hospitalización. Las comorbilidades suman 0.026 y 0.038. La entidad y el mes juntos suman 0.011 y 0.035.

**Primera hipótesis del README (la edad pesa más): se cumple también en los modelos.** En las correlaciones se cumplía en parte, porque para la hospitalización el número de comorbilidades quedaba un poco arriba de la edad (`interpretacion_revisada.md`, sección 2).

**Segunda hipótesis (las comorbilidades tienen correlación baja pero ayudan): se cumple.** Pasar de D1 a D2 sube el AUC en los tres modelos y en los dos objetivos. En los árboles, las comorbilidades se llevan entre 0.37 y 0.42 de la importancia. En la regresión logística con D3, la enfermedad renal crónica multiplica los momios de defunción por 14.4 y la inmunosupresión por 12.5, aunque su correlación con la defunción es de 0.15 y 0.06 (sección 4).

**Cuarta hipótesis (la entidad pesa más para la hospitalización): se cumple en parte.** En la regresión logística con D3, la entidad pesa 0.29 en hospitalización y 0.25 en defunción. El mes pesa igual en los dos (0.14). Agregar entidad y mes sube el AUC 0.035 en hospitalización y solo 0.011 en defunción. Pero D3 agrega las dos dimensiones juntas, así que estos modelos no pueden separar cuánto aporta cada una. Haría falta un modelo con D2 más la entidad sola.

En los árboles la entidad casi no aparece (0.00 a 0.03). Una posible explicación es que entra partida en 32 columnas de one-hot y cada columna separa a pocos casos. Con profundidad 5, el árbol prefiere cortes de edad y comorbilidades, que separan a muchos más.

## 4. Lo que el modelo muestra y la lattice no

La lattice da tasas por celda. La regresión logística da el efecto de cada variable **con lo demás igual**: misma edad, sexo, comorbilidades, entidad y mes. Las razones de momios salen de `coeficientes_regresion.csv` (columna `razon_momios`, mejor modelo de defunción). Los riesgos relativos sin ajustar son los de `evidencias/correlaciones/exploracion_banderas.csv`, y la edad promedio sale de `edad_por_antecedente.csv`.

| Antecedente | Edad promedio de quien lo tiene | Riesgo relativo de defunción sin ajustar | Razón de momios con lo demás igual |
|---|---|---|---|
| EPOC | 65.3 | 13.95 | 2.61 |
| Enfermedad cardiovascular | 57.6 | 9.79 | 1.76 |
| Diabetes | 56.3 | 9.27 | 2.88 |
| Hipertensión | 56.3 | 9.02 | 1.53 |
| Enfermedad renal crónica | 54.9 | 19.60 | 14.37 |
| Inmunosupresión | 47.0 | 9.36 | 12.54 |
| Otra comorbilidad | 45.0 | 5.93 | 7.09 |
| Obesidad | 43.1 | 1.89 | 1.57 |
| Asma | 37.1 | 0.88 | 0.88 |
| Hombre | | 2.00 | 2.09 |

Tabla 3. Efecto de cada antecedente sobre la defunción, antes y después de ajustar por lo demás. La edad promedio de todos los confirmados completos es de 38.4 años. Con una defunción de 1.1 %, la razón de momios y el riesgo relativo se pueden comparar.

**Lo observado.** Al ajustar, el efecto de las comorbilidades de gente mayor se encoge mucho. La EPOC (edad promedio de 65.3 años) baja de 13.95 a 2.61 y la hipertensión de 9.02 a 1.53. Las de gente más joven casi no cambian o suben: la inmunosupresión (47.0 años) pasa de 9.36 a 12.54 y otra comorbilidad de 5.93 a 7.09. La enfermedad renal crónica sigue siendo la de mayor efecto (14.37).

**Hipótesis.** Es la «edad como tercera variable» que encontró la exploración (`interpretacion_revisada.md`, sección 4). Una parte del riesgo sin ajustar de la EPOC o la hipertensión es en realidad el riesgo de la edad de quien las tiene. Cuando el modelo compara a personas de la misma edad, queda solo el efecto propio de la comorbilidad. La inmunosupresión ocurre en personas más jóvenes, así que su riesgo sin ajustar estaba diluido por la edad baja y al ajustar crece.

**La entidad con lo demás igual.** Con la misma edad, sexo, comorbilidades y mes, los momios de defunción de Michoacán son 5.9 veces los de la Ciudad de México, los de Baja California 5.7 y los de Coahuila 5.3. Chiapas queda en 0.84 (exponencial de la diferencia entre el `coef_original` de cada entidad y el de la Ciudad de México, en `coeficientes_regresion.csv`). Sin ajustar, la letalidad de Michoacán (3.42 %) es 7.4 veces la de la Ciudad de México (0.46 %). Se observó entonces que la mayor parte de la diferencia entre entidades no se explica por la edad ni por las comorbilidades de sus casos. Es compatible con la hipótesis de la P4 y de la exploración: en la Ciudad de México se confirmaron muchos casos leves que en otras entidades no llegaron a registrarse. No la prueba. El dato externo que la confirmaría es el número de pruebas por entidad y su positividad.

**El mes con lo demás igual.** Comparados con enero de 2022, los momios de defunción de febrero a abril de 2022 son de 2.1 a 2.3 veces, los de junio de 0.27 y los de enero de 2023 de 0.79 (la misma cuenta con los coeficientes de cada mes). En hospitalización, de febrero a abril son de 3.0 a 4.4 veces. Coincide con lo que la P4 vio en el cubo de tipo de paciente por semana: los hospitalizados pesan más después de la ola. Una posible explicación es que después del pico se hicieron menos pruebas a casos leves, y entre los confirmados quedaron más casos graves. El dato externo sería el número de pruebas por mes.

## 5. El Accuracy engaña (tercera hipótesis del README)

**Se cumple.** «Siempre negativo» tiene el mejor Accuracy de todos: 0.989 en defunción y 0.967 en hospitalización. Pero su Recall es 0: no encuentra ninguna defunción ni ninguna hospitalización. La tasa del cubo D3 tiene más Accuracy (0.925) que el mejor modelo (0.895) y deja pasar más de la mitad de las defunciones.

El mejor modelo de defunción marca al 11.3 % de los casos de prueba y ahí encuentra al 88.2 % de las defunciones (1,772 de 2,008). Su Precision es de 0.089: uno de cada 11 casos marcados fallece. Es poco en términos absolutos, pero es 7.8 veces la tasa base de 1.142 %. Por eso el AUC PR (0.238) se compara contra 0.011, que es lo que daría un modelo al azar.

Que se marquen tantos casos es una decisión y no un error. Con los pesos balanceados, el umbral de 0.5 equivale a marcar a todo caso cuyo riesgo estimado pase la tasa base del entrenamiento (1.1 % en defunción y 3.3 % en hospitalización). Un umbral más alto marcaría a menos casos, con más Precision y menos Recall. La curva ROC (`curvas_roc.csv`) da todas las combinaciones posibles.

## 6. El riesgo estimado no siempre es una probabilidad

Que un modelo **ordene** bien a los casos (AUC alto) no quiere decir que **atine al nivel** del riesgo. Los dos se revisaron por separado.

**Lo observado.**

- **En promedio** (`metricas.csv`, columnas `riesgo_promedio_pct` y `tasa_observada_pct`), los árboles atinan: estiman de 1.13 % a 1.14 % de defunción, y en la prueba falleció el 1.142 %. La regresión logística con D2 y D3 estima 1.43 % y 1.42 %, cerca de un 25 % de más. El random forest estima de 0.70 % a 0.85 %, de menos.
- **Por deciles** (`calibracion.csv`), la regresión logística con D3 sigue a la tasa observada en los nueve primeros. En el decil más alto estima 12.56 % y falleció el 9.87 %. El random forest con D3 estima 3.36 % en ese decil, cuando falleció el 9.39 %.
- **En los de 70 años o más**, falleció el 15.6 % de los casos de prueba. Con D3, la regresión logística estima 20.0 %, el árbol 12.6 % y el random forest 4.3 % (`riesgo_70_y_mas.csv`).
- **En los perfiles extremos** (`perfiles.csv`), el perfil P4 (hombre de 80 años con diabetes, hipertensión y enfermedad renal crónica) recibe un riesgo de defunción de 90.8 %. De los 13 casos de prueba con ese mismo perfil falleció el 38.5 %. De los 56 confirmados completos con ese perfil, entre entrenamiento y prueba, falleció el 42.9 % (`perfil_p4.csv`).

**Hipótesis.** Una posible explicación del exceso de la regresión logística es que supone que cada comorbilidad multiplica los momios por lo mismo a cualquier edad. La exploración encontró que no es así: el riesgo relativo de la diabetes baja de 9.3 a nivel nacional a 2.0 entre los de 60 años y más (`interpretacion_revisada.md`, sección 4). Al sumar varias comorbilidades en una persona mayor, el modelo cuenta de más. Un modelo con interacciones entre edad y comorbilidades lo confirmaría o lo descartaría.

Para el random forest hay una explicación matemática. La corrección de los pesos balanceados se aplica al promedio de las probabilidades de los 50 árboles. Como la corrección es una función convexa, aplicarla al promedio da menos que promediar las probabilidades ya corregidas (desigualdad de Jensen). En un árbol solo, la corrección se aplica a la proporción de cada hoja y es exacta. Por eso los árboles atinan en promedio.

**Consecuencia.** Para ordenar a los casos (a quién revisar primero) sirven los tres modelos. Para decir «este paciente tiene X % de riesgo», el más confiable es la regresión logística con D3, salvo en perfiles extremos. El riesgo del random forest no se debe leer como probabilidad. El dashboard muestra la comparación en la tarjeta M5. Recalibrar las probabilidades con una parte de los datos (Platt o isotónica) quedaría como siguiente paso.

## 7. Lo que se ve en las reglas de los árboles

**Lo observado.** El árbol de D4 empieza por `edad_anios <= 54.50` y en los menores de 55 años pregunta por la enfermedad renal crónica, la diabetes, otra comorbilidad y la inmunosupresión (`arboles/defuncion_d4_caso.txt`). Son las cuatro comorbilidades con mayor razón de momios de la tabla 3. El árbol de D1 corta por grupos de edad uno por uno: 80 a 89, 70 a 79, 60 a 69 y 90 a 99 (`arboles/defuncion_d1_edad_sexo.txt`). Nunca separa al grupo de 100 años o más, que termina con el riesgo de los jóvenes. Estima 0.3 % y en la prueba falleció el 7.7 % de sus 39 casos (`riesgo_por_edad_y_modelo.csv`).

**Hipótesis.** El grupo de edad entra como categoría (one-hot), así que el árbol no sabe que 100+ va después de 90-99 y cada grupo necesita su propio corte. Con profundidad 5, el árbol gasta sus cortes en los grupos grandes. Al de 100 años o más, con 164 casos de entrenamiento (`casos_por_grupo_de_edad.csv`), ya no le toca. Con la edad como número, un solo corte como «edad mayor a 59.5» habría incluido a los de 100 años. Es la misma razón por la que los árboles mejoran con la edad exacta de D4. Para un árbol, convendría codificar el grupo de edad como número ordinal y no como one-hot.

## 8. Cómo se usaría el modelo en un sistema de vigilancia epidemiológica

Son propuestas, no cosas que se hayan probado con usuarios.

- **Priorizar el seguimiento de los casos confirmados.** Con lo que se sabe cuando el paciente llega, el mejor modelo marca a un 11 % de los casos y ahí están casi 9 de cada 10 defunciones. A esos casos se les daría seguimiento telefónico o una cita de revisión. No sustituye la valoración médica ni es un diagnóstico.
- **Comparar lo observado contra lo esperado por entidad y por mes.** Un modelo que no ve la entidad (D2) dice cuántas defunciones se esperarían con la edad y las comorbilidades de los casos de cada entidad. En la prueba, la regresión logística con D2 espera 2,508 defunciones en todo el país y hubo 2,008 (razón de 0.80). La Ciudad de México tuvo 202 contra 535 esperadas (0.38) y Michoacán 79 contra 49 (1.60) (`observado_esperado_entidad.csv`). Una entidad muy por encima de la razón nacional es una alerta para revisar su atención o su registro.
- **Vigilar el modelo mismo.** Los datos son de 2022 y enero de 2023. Con nuevas variantes o con vacunación, el riesgo cambia. El modelo se tendría que reentrenar y volver a revisar su calibración con datos recientes.
- **Cuidar la equidad.** El efecto de la entidad puede venir de cómo se registra y no del riesgo real. Si se usa para repartir recursos, una entidad que registra menos casos leves recibiría más atención de la que le toca.
- **Conectarlo a un LLM, con cuidado.** Se probó con tres modelos libres en `llm/` (evaluación en `llm/evaluacion.md`). Los tres eligieron mal el mejor modelo, y dos de los tres leyeron un riesgo de 0.02 % como 2 %. Si se conectara, lo más seguro sería que Spark calcule el riesgo y la tasa observada de los casos parecidos, que una plantilla fija ponga esas cifras, y que el LLM solo redacte la explicación alrededor.

## 9. Limitaciones

- **Muestras de origen desconocido.** Los dos extractos los entregó el profesor y no se sabe cómo se eligieron los registros. El modelo describe a estos casos, no a todo el país.
- **Siete meses de datos.** De enero a junio de 2022 y casi solo enero de 2023. El efecto del mes (sección 4) no se puede extrapolar a otros periodos.
- **Sin población de referencia, sin vacunación y sin motivo de ingreso.** Son casos confirmados, no habitantes. La vacunación seguramente explica parte de las diferencias entre meses y entidades, y no está en el registro.
- **Casos incompletos.** El 0.64 % de los confirmados se excluyó por datos faltantes y tenía más letalidad (2.0 % contra 1.12 %). Si se parecen a los casos completos con el mismo perfil, el efecto es pequeño, pero no se comprobó.
- **Un solo conjunto de prueba.** Las diferencias de AUC menores a unos 0.007 (dos errores estándar, `error_estandar_auc.csv`) no se distinguen del azar.
- **Hiperparámetros fijos.** Se usaron los mismos para los cuatro datasets, para que la comparación entre cubos fuera justa. No se buscaron los mejores. Un random forest más profundo o un GBT quizá mejorarían algo.
- **Calibración.** El riesgo estimado de la regresión logística es alto en perfiles extremos y el del random forest es bajo en general (sección 6).
- **Lo que se asocia no es lo que causa.** Las razones de momios son efectos «con lo demás igual» dentro de estos datos. No dicen qué pasaría si una persona dejara de tener una comorbilidad.
