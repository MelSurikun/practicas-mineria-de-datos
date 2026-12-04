1. Las variables que se asocian más con la defunción y con la hospitalización son las siguientes:

Defunción:
- Edad: r\_defuncion = 0.204, rho\_defuncion = 0.149
- Diabetes: r\_defuncion = 0.140, rho\_defuncion = 0.140
- Enfermedad renal crónica: r\_defuncion = 0.146, rho\_defuncion = 0.146
- Neumonía: r\_defuncion = 0.463, rho\_defuncion = 0.463
- Ingreso a UCI: r\_defuncion = 0.200, rho\_defuncion = 0.200
- Intubado: r\_defuncion = 0.352, rho\_defuncion = 0.352

Hospitalización:
- Edad: r\_hospitalizacion = 0.220, rho\_hospitalizacion = 0.163
- Diabetes: r\_hospitalizacion = 0.186, rho\_hospitalizacion = 0.186
- Enfermedad renal crónica: r\_hospitalizacion = 0.202, rho\_hospitalizacion = 0.202
- Neumonía: r\_hospitalizacion = 0.569, rho\_hospitalizacion = 0.569
- Ingreso a UCI: r\_hospitalizacion = 0.235, rho\_hospitalizacion = 0.235
- Intubado: r\_hospitalizacion = 0.263, rho\_hospitalizacion = 0.263

Las variables que se conocen al llegar el paciente son edad, sexo y las diez comorbilidades. Las variables que pasan durante la atención son neumonía, ingreso a UCI e intubado.

1. Algunas comorbilidades tienen una correlación baja pero un riesgo relativo alto. Esto puede pasar porque el riesgo relativo se calcula como la letalidad entre quienes tienen la comorbilidad dividida por la letalidad entre quienes no la tienen. Si la prevalencia de la comorbilidad es baja, el número de casos con esa comorbilidad también será bajo, lo que puede llevar a una correlación baja. Sin embargo, si la letalidad entre quienes tienen la comorbilidad es mucho más alta que la letalidad entre quienes no la tienen, el riesgo relativo será alto. Para un modelo que quiera predecir, lo importante es el riesgo relativo, ya que indica cuánto más probable es que una persona con la comorbilidad tenga el desenlace negativo en comparación con una persona sin la comorbilidad.
2. El mejor resultado en cada objetivo fue el siguiente:

Defunción:
- Dataset: D3
- Modelo: Random Forest
- Métricas: Accuracy = 0.884, Precision = 0.079, Recall = 0.864, F1 = 0.145, AUC\_ROC = 0.938, AUC\_PR = 0.187, Marcados\_pct = 12.48

Hospitalización:
- Dataset: D3
- Modelo: Random Forest
- Métricas: Accuracy = 0.846, Precision = 0.146, Recall = 0.750, F1 = 0.245, AUC\_ROC = 0.871, AUC\_PR = 0.304, Marcados\_pct = 17.02

El Accuracy no sirve para elegir aquí porque la línea base "siempre negativo" tiene un Accuracy muy alto (0.989 para defunción y 0.967 para hospitalización), lo que indica que la mayoría de los casos son negativos. Sin embargo, esta línea base no tiene en cuenta las variables que se conocen al llegar el paciente, por lo que no es un modelo adecuado para predecir el desenlace negativo.
3. La dimensión que pesa más en los modelos es la edad, seguida por las comorbilidades y el sexo. En los árboles de decisión, la edad es la dimensión más importante en todos los modelos, mientras que en la regresión logística, la edad y las comorbilidades son las dimensiones más importantes. La entidad de residencia y el mes de inicio de síntomas pesan menos en los modelos.
4. Las tres hipótesis que explican estos resultados son las siguientes:

Hipótesis 1: La edad es un factor importante en la defunción y la hospitalización debido a que las personas mayores tienen un mayor riesgo de complicaciones por COVID-19.

Hipótesis 2: Las comorbilidades son un factor importante en la defunción y la hospitalización debido a que las personas con comorbilidades tienen un mayor riesgo de complicaciones por COVID-19.

Hipótesis 3: La neumonía es un factor importante en la defunción y la hospitalización debido a que la neumonía es una complicación común del COVID-19 y puede requerir atención hospitalaria.

Para confirmar o descartar estas hipótesis, se podrían analizar datos externos sobre la edad, las comorbilidades y la neumonía en pacientes con COVID-19.
5. Las correlaciones no implican causalidad, por lo que no se puede decir que una variable sea la causa de otra solo porque haya una correlación entre ellas. Es posible que haya una relación de causa-efecto entre dos variables, pero también es posible que haya una relación de correlación sin causa-efecto.
6. Las limitaciones de estos datos podrían producir una conclusión engañosa incluyen la falta de información sobre la vacunación y el motivo de ingreso, lo que podría afectar la precisión de los modelos. Además, los datos son casos y no tasas por habitante, lo que podría sesgar los resultados hacia áreas con una mayor incidencia de COVID-19.
