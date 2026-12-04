**Respuesta en español, basada *únicamente* en los datos proporcionados (sin inventar cifras).**

---

### 1. ¿Qué variables se asocian más con la defunción y con la hospitalización? Cita los coeficientes. Distingue las que se conocen al llegar el paciente de las que pasan durante la atención.

- **Variables que se conocen al llegar el paciente** (columna *“al llegar”* en Tabla 1) y sus correlaciones con los desenlaces:

  - Defunción:  
    - `edad`: *r* = 0.204, *rho* = 0.149  
    - `diabetes`: *r* = 0.140, *rho* = 0.140  
    - `hipertensión`: *r* = 0.142, *rho* = 0.142  
    - `enfermedad renal crónica`: *r* = 0.146, *rho* = 0.146  
    - `inmunosupresión`: *r* = 0.058, *rho* = 0.058  
    - `número de comorbilidades`: *r* = 0.178, *rho* = 0.146  

  - Hospitalización:  
    - `edad`: *r* = 0.220, *rho* = 0.163  
    - `diabetes`: *r* = 0.186, *rho* = 0.186  
    - `hipertensión`: *r* = 0.182, *rho* = 0.182  
    - `enfermedad renal crónica`: *r* = 0.202, *rho* = 0.163  
    - `inmunosupresión`: *r* = 0.096, *rho* = 0.096  
    - `número de comorbilidades`: *r* = 0.243, *rho* = 0.198  

  - (Nota: `hombre`, `EPOC`, `asma`, `otra comorbilidad`, `enfermedad cardiovascular`, `obesidad`, `tabaquismo` también tienen valores, pero son menores que los anteriores; por ejemplo, `diabetes` y `hipertensión` son los más altos entre las comorbilidades para ambos desenlaces.)

  - Variables que **pasan durante la atención** (columna *“durante la atención”* en Tabla 1):  
    - `neumonía`, `hospitalizado`, `ingreso a UCI`, `intubado`. Sus correlaciones con los desenlaces son:  
      - Defunción: `neumonía` *r* = 0.463, *rho* = 0.463 (la mayor entre todas); `hospitalizado` *r* = 0.577, *rho* = 0.577.  
      - Hospitalización: `neumonía` *r* = 0.569, *rho* = 0.569; `hospitalizado` *r* = 0.577, *rho* = 0.577; `ingreso a UCI` *r* = 0.235, *rho* = 0.235; `intubado` *r* = 0.352, *rho* = 0.352.

  > **Resumen rápido (solo con los valores de la tabla):**  
  > - Para *defunción*, entre las variables “al llegar”, las correlaciones más altas son `edad` (0.204), `diabetes` (0.140), `hipertensión` (0.142), `enfermedad renal crónica` (0.146) y `número de comorbilidades` (0.178). Entre “durante la atención”, `neumonía` (0.463) y `hospitalizado` (0.577) son las mayores.  
  > - Para *hospitalización*, entre “al llegar”, las correlaciones más altas son `edad` (0.220), `diabetes` (0.186), `hipertensión` (0.182), `enfermedad renal crónica` (0.202) y `número de comorbilidades` (0.243). Entre “durante la atención”, `neumonía` (0.569) y `hospitalizado` (0.577) son las mayores.

---

### 2. Algunas comorbilidades tienen una correlación baja pero un riesgo relativo alto. Explica por qué puede pasar y qué importa más para un modelo que quiere predecir.

- En Tabla 2 se observa que, por ejemplo, `asma` tiene una correlación baja con la defunción (no se muestra en Tabla 1 para “asma” en defunción, pero en la tabla de riesgo relativo `rr_letalidad` para `asma` es 0.88 < 1, mientras que `diabetes` tiene correlación 0.140 y `rr_letalidad` 9.27 > 1). Del mismo modo, `obesidad` tiene correlación 0.022 (defunción) y 0.029 (hospitalización), pero `rr_letalidad` = 1.89 (defunción) y `rr_hospitalizacion` = 1.67 (hospitalización), mientras que `tabaquismo` tiene correlación 0.018/0.021 y `rr_letalidad` = 1.85.

- **Por qué puede pasar:**  
  - La correlación de Pearson (o Spearman) mide la relación lineal (o monotónica) entre dos variables continuas o binarias en el conjunto completo. Cuando una comorbilidad es relativamente frecuente pero su efecto en el desenlace es concentrado en un subconjunto de pacientes (por ejemplo, pacientes con alta gravedad que terminan en UCI o fallecen), la correlación global puede ser modesta porque muchos pacientes con la comorbilidad no presentan el desenlace. Sin embargo, el riesgo relativo (`rr`) calculado como “letalidad_con / letalidad_sin” refleja la proporción de casos que fallecen o se hospitalizan entre quienes tienen la comorbilidad frente a quienes no, y puede ser alto si la prevalencia de la comorbilidad es baja y la letalidad entre quienes la tienen es alta.

  - Además, el conjunto de datos incluye casos con y sin gravedad; la mayoría de los pacientes con la comorbilidad pueden estar ambulatorios (por lo que no presentan el desenlace), lo que suaviza la correlación global pero eleva el riesgo relativo entre los que sí presentan el desenlace.

- **Qué importa más para un modelo que quiere predecir:**  
  - Para predecir el desenlace (defunción o hospitalización), lo más relevante es el **riesgo relativo** (es decir, la tasa de desenlace entre quienes tienen la comorbilidad vs quienes no), no necesariamente la correlación puntual en todo el conjunto. Un modelo entrenado con pesos balanceados por clase tiende a marcar como positivos muchos casos que no son realmente positivos porque la clase positiva es muy escasa (1.12 % para defunción, 3.29 % para hospitalización). Por eso, métricas como *recall* (capacidad de identificar los verdaderos positivos) y *auc_pr* (área bajo la curva PR) son más informativas que *accuracy* cuando la proporción de positivos es baja.

---

### 3. ¿Qué dataset y qué modelo dieron el mejor resultado en cada objetivo? Justifícalo con las métricas. Explica por qué el Accuracy no sirve para elegir aquí, comparando con la línea base «siempre negativo».

- **Defunción:**  
  - Entre los resultados de prueba (175 840 casos, 2 008 defunciones), la mejor métrica entre los modelos y líneas base se observa en los siguientes valores (solo se reportan precisión, recall, f1, auc_roc y auc_pr; no se reporta “accuracy” para la línea base siempre_negativo porque no tiene marcados):  
    - `tasa_del_cubo` en D1: accuracy 0.850, recall 0.847, auc_roc 0.912, auc_pr 0.189, marcados_pct 15.84  
    - `arbol_decision` en D1: accuracy 0.904, recall 0.781, auc_roc 0.859, auc_pr 0.177, marcados_pct 10.26  
    - `random_forest` en D1: accuracy 0.904, recall 0.782, auc_roc 0.904, auc_pr 0.155, marcados_pct 10.28  
    - `regresion_logistica` en D1 coincide con `tasa_del_cubo` (accuracy 0.850, recall 0.847).  
    - En D2, `random_forest` tiene recall 0.881 y auc_pr 0.183 (marcados 15.01); en D3, `random_forest` tiene recall 0.864 y auc_pr 0.187; en D4, `random_forest` tiene recall 0.893 y auc_pr 0.182.  

  - **Mejor recall y mejor auc_pr entre los modelos:** `random_forest` en D4 muestra recall 0.893 (el mayor recall entre los modelos de defunción) y auc_pr 0.182 (ligeramente mejor que los otros en D4). Sin embargo, la línea base `tasa_del_cubo` en D1 ya alcanza recall 0.847 con marcados 15.84, lo que indica que simplemente usar la tasa de la celda del cubo (pesada por número de casos) ya captura bastante bien los casos de defunción en D1.

  - **Conclusión para defunción:** El modelo que mejor identifica los casos de defunción en prueba, en términos de capacidad de recordar los positivos reales, es el `random_forest` en D4 (recall 0.893, auc_pr 0.182). La línea base `tasa_del_cubo` en D1 también tiene buen recall (0.847) pero marca el 15.84 % de casos, mientras que D4 marca el 13.62 % (menos marcados pero mayor recall). Por tanto, si el objetivo es maximizar el número de casos reales detectados (recall), `random_forest`‑D4 es la mejor opción entre los modelos entrenados; la línea base `tasa_del_cubo`‑D1 también es competitiva pero marca más casos.

- **Hospitalización:**  
  - Los valores:  
    - `tasa_del_cubo` en D1: accuracy 0.825, recall 0.695, auc_pr 0.260, marcados 18.81  
    - `arbol_decision` en D1: accuracy 0.876, recall 0.626, auc_pr 0.261, marcados 13.23  
    - `random_forest` en D1: accuracy 0.876, recall 0.626, auc_pr 0.238, marcados 13.26  
    - `tasa_del_cubo` en D2: accuracy 0.838, recall 0.722, auc_pr 0.320, marcados 17.66  
    - `random_forest` en D4: accuracy 0.856, recall 0.739, auc_pr 0.320, marcados 15.99  

  - El mejor recall entre los modelos de hospitalización es `random_forest` en D4 (recall 0.739) y `arbol_decision` en D1 (recall 0.626). La línea base `tasa_del_cubo`‑D2 tiene recall 0.722 y marcados 17.66, mientras que `random_forest`‑D4 marca 15.99 % y tiene recall 0.739. Por lo tanto, `random_forest`‑D4 también ofrece el mayor recall para hospitalización entre los modelos entrenados.

- **Por qué Accuracy no sirve para elegir aquí:**  
  - La clase positiva (defunción 1.12 % y hospitalización 3.29 %) es muy escasa. La línea base «siempre negativo» tiene accuracy 0.989 (porque nunca marca positivos) pero recall 0.000, es decir, no detecta ninguno de los casos reales. Por tanto, un alto accuracy solo refleja que el modelo evita marcar casos positivos; no indica capacidad de identificar los positivos reales. Además, todos los modelos están entrenados con pesos balanceados por clase, lo que obliga a marcar más casos como positivos (marcados_pct entre 7.41 % y 20.02
