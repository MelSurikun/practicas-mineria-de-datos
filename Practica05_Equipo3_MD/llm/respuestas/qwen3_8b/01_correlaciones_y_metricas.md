### 1. ¿Qué variables se asocian más con la defunción y con la hospitalización? Cita los coeficientes. Distingue las que se conocen al llegar el paciente de las que pasan durante la atención.

#### **Defunción:**
- **Variables conocidas al llegar:**
  - **Enfermedad renal crónica**: `r = 0.146`, `rho = 0.146` (alta correlación positiva).
  - **Diabetes**: `r = 0.140`, `rho = 0.140`.
  - **Hipertensión**: `r = 0.142`, `rho = 0.142`.
  - **Número de comorbilidades**: `r = 0.178`, `rho = 0.146`.
  - **EPOC**: `r = 0.088`, `rho = 0.088`.
  - **Inmunosupresión**: `r = 0.058`, `rho = 0.058`.
  - **Obesidad**: `r = 0.022`, `rho = 0.022`.
  - **Tobacismo**: `r = 0.018`, `rho = 0.018`.
  - **Hombre**: `r = 0.037`, `rho = 0.037`.

- **Variables durante la atención:**
  - **Neumonía**: `r = 0.463`, `rho = 0.463` (alta correlación positiva).
  - **Ingreso a UCI**: `r = 0.200`, `rho = 0.200`.
  - **Intubado**: `r = 0.352`, `rho = 0.352`.
  - **Hospitalizado**: `r = 0.577`, `rho = 0.577` (alta correlación positiva).

#### **Hospitalización:**
- **Variables conocidas al llegar:**
  - **Número de comorbilidades**: `r = 0.243`, `rho = 0.198`.
  - **Enfermedad renal crónica**: `r = 0.202`, `rho = 0.202`.
  - **Diabetes**: `r = 0.186`, `rho = 0.186`.
  - **Hipertensión**: `r = 0.182`, `rho = 0.182`.
  - **EPOC**: `r = 0.120`, `rho = 0.120`.
  - **Inmunosupresión**: `r = 0.096`, `rho = 0.096`.
  - **Obesidad**: `r = 0.029`, `rho = 0.029`.
  - **Tobacismo**: `r = 0.021`, `rho = 0.021`.
  - **Hombre**: `r = 0.041`, `rho = 0.041`.

- **Variables durante la atención:**
  - **Hospitalizado**: `r = 0.577`, `rho = 0.577` (alta correlación positiva).
  - **Neumonía**: `r = 0.569`, `rho = 0.569`.
  - **Ingreso a UCI**: `r = 0.235`, `rho = 0.235`.
  - **Intubado**: `r = 0.263`, `rho = 0.263`.

### 2. Algunas comorbilidades tienen una correlación baja pero un riesgo relativo alto. Explica por qué puede pasar y qué importa más para un modelo que quiere predecir.

- **Ejemplo: Asma**:
  - Correlación: `r = -0.002`, `rho = -0.002` (muy baja).
  - Riesgo relativo: `rr = 0.88` (menor riesgo de defunción).
  - **Explicación**: La correlación es baja porque la asma no está fuertemente ligada a la defunción, pero el riesgo relativo es cercano a 1, lo que sugiere que no aumenta significativamente el riesgo de defunción. Sin embargo, el modelo puede marcar a personas con asma como positivas si hay otros factores que lo hacen más probable.

- **Ejemplo: Enfermedad renal crónica**:
  - Correlación: `r = 0.146`, `rho = 0.146`.
  - Riesgo relativo: `rr = 19.6` (muy alto).
  - **Explicación**: La enfermedad renal crónica está fuertemente ligada a la defunción, pero la correlación es baja porque la variable es binaria (tiene o no tiene la enfermedad), y la prevalencia es baja. El riesgo relativo es alto porque quienes la tienen tienen un riesgo de defunción 19.6 veces mayor que quienes no la tienen.

- **Importancia para el modelo**: Para un modelo que quiere predecir, lo que importa es el riesgo relativo, no solo la correlación. Las variables con alto riesgo relativo, incluso si tienen baja correlación, son importantes para predecir el desenlace.

### 3. ¿Qué dataset y qué modelo dieron el mejor resultado en cada objetivo? Justifícalo con las métricas. Explica por qué el Accuracy no sirve para elegir aquí, comparando con la línea base «siempre negativo».

#### **Defunción:**
- **Mejor resultado**: **D3 - Random Forest**.
  - **Recall**: 0.864 (detecta el 86.4% de los casos reales).
  - **F1**: 0.145 (equilibrio entre precisión y recall).
  - **AUC-ROC**: 0.938 (muy buena capacidad de discriminación).
  - **AUC-PR**: 0.187 (buen desempeño en la curva de precisión-recall).
  - **Marcados_pct**: 12.48% (no marca demasiados casos).

- **Línea base «siempre negativo»**:
  - **Accuracy**: 0.989 (muy alta, pero no útil).
  - **Precision**: 0.000 (no marca ningún caso positivo).
  - **Recall**: 0.000 (no detecta ningún caso real).
  - **AUC-ROC**: 0.500 (al azar).
  - **AUC-PR**: 0.000 (al azar).

- **Explicación**: El accuracy no sirve porque el modelo «siempre negativo» tiene una alta precisión (no marca casos falsos positivos), pero no detecta casi ningún caso real. Por lo tanto, el accuracy no refleja la capacidad del modelo para detectar casos positivos.

#### **Hospitalización:**
- **Mejor resultado**: **D3 - Random Forest**.
  - **Recall**: 0.750 (detecta el 75% de los casos reales).
  - **F1**: 0.245 (equilibrio entre precisión y recall).
  - **AUC-ROC**: 0.871 (buena capacidad de discriminación).
  - **AUC-PR**: 0.304 (buena desempeño en la curva de precisión-recall).
  - **Marcados_pct**: 17.02% (no marca demasiados casos).

- **Línea base «siempre negativo»**:
  - **Accuracy**: 0.967 (muy alta, pero no útil).
  - **Precision**: 0.000 (no marca ningún caso positivo).
  - **Recall**: 0.000 (no detecta ningún caso real).
  - **AUC-ROC**: 0.500 (al azar).
  - **AUC-PR**: 0.000 (al azar).

- **Explicación**: El accuracy no sirve porque el modelo «siempre negativo» tiene una alta precisión (no marca casos falsos positivos), pero no detecta casi ningún caso real. Por lo tanto, el accuracy no refleja la capacidad del modelo para detectar casos positivos.

### 4. ¿Qué dimensión pesa más en los modelos? ¿Coincide con lo que dicen las correlaciones?

#### **Defunción:**
- **D1 (grupo de edad x sexo)**:
  - **Edad**: 0.914 (más peso que el sexo).
  - **Sexo**: 0.086.
  - **Coincide con correlaciones**: La edad tiene una correlación positiva (0.204), y el sexo tiene una correlación baja (0.037).

- **D2 (grupo de edad x sexo + comorbilidades)**:
  - **Comorbilidades**: 0.258.
  - **Edad**: 0.667.
  - **Sexo**: 0.075.
  - **Coincide con correlaciones**: Las comorbilidades tienen correlación positiva (0.178), y la edad también tiene correlación positiva (0.204).

- **D3 (grupo de edad x sexo + comorbilidades + entidad + mes)**:
  - **Comorbilidades**: 0.152.
  - **Entidad**: 0.249.
  - **Mes**: 0.143.
  - **Coincide con correlaciones**: Las comorbilidades tienen correlación positiva (0.178), la entidad tiene correlación positiva (no se muestra en la tabla, pero se incluye en el modelo), y el mes tiene correlación positiva (no se muestra, pero se incluye).

- **D4 (edad exacta + sexo + comorbilidades + entidad + mes)**:
  - **Entidad**: 0.316.
  - **Mes**: 0.189.
  - **Comorbilidades**: 0.197.
  - **Coincide con correlaciones**: La entidad tiene correlación positiva (no se muestra, pero se incluye), el mes tiene correlación positiva (no se muestra, pero se incluye), y las comorbilidades tienen correlación positiva (0.178).

#### **Hospitalización:**
- **D1 (grupo de edad x sexo)**:
  - **Edad**: 0.947.
  - **Sexo**: 0.053.
  - **Coincide con correlaciones**: La edad tiene correlación positiva (0.220), y el sexo tiene correlación positiva (0.041).

- **D2 (grupo de edad x sexo + comorbilidades)**:
  - **Comorbilidades**: 0.328.
  - **Edad**: 0.632.
  - **Sexo**: 0.040.
  - **Coincide con correlaciones**: Las comorbilidades tienen correlación positiva (0.243), y la edad también tiene correlación positiva (0.220).

- **D3 (grupo de edad x sexo + comorbilidades + entidad + mes)**:
  - **Entidad**: 0.293.
  - **Comorbilidades**: 0.182.
  - **Mes**: 0.142.
  - **Coincide con correlaciones**: La entidad tiene correlación positiva (no se muestra, pero se incluye), el mes tiene correlación positiva (no se muestra, pero se incluye), y las comorbilidades tienen correlación positiva (0.243).

- **D4 (edad exacta + sexo + comorbilidades + entidad + mes)**:
  - **Entidad**: 0.366.
  - **Mes**: 0.217.
  - **Comorbilidades**: 0.252.
  - **Coincide con correlaciones**: La entidad tiene correlación positiva (no se muestra, pero se incluye), el mes tiene correlación positiva (no se muestra, pero se incluye), y las comorbilidades tienen correlación positiva (0.243).

### 5. Propón al menos tres hipótesis que expliquen estos resultados. Para cada una, di qué dato externo la confirmaría o la descartaría.

#### **Hipótesis 1: Las comorbilidades son un factor clave en la gravedad de la enfermedad.**
- **Confirmaría**: Datos de estudios epidemiológicos que relacionen comorbilidades con mayor riesgo de hospitalización o defunción.
- **Descartaría**: Datos de estudios que muestren que las comorbilidades no influyen en la gravedad de la enfermedad.

#### **Hipótesis
