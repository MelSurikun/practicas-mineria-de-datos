Eres analista de datos de salud pública. Te paso los resultados de un proyecto de Machine Learning construido con el registro de casos de COVID-19 de la Secretaría de Salud de México.

Contexto de los datos:
- Se usan los 876,377 casos confirmados de COVID-19 con datos completos. Vienen de dos extractos que entregó el profesor: uno cubre casos con inicio de síntomas de enero a junio de 2022 y el otro casi solo enero de 2023. No sabemos cómo se eligieron los registros de cada extracto.
- Hay dos objetivos. Defunción: el caso confirmado falleció (1.12 % de los casos). Hospitalización: el tipo de paciente es HOSPITALIZADO y no AMBULATORIO (3.29 % de los casos).
- Los casos se dividieron al azar en entrenamiento (700,537) y prueba (175,840). Todos los modelos se evaluaron con los mismos casos de prueba.
- Los modelos solo usan lo que se sabe cuando el paciente llega a la unidad de salud: edad, sexo, diez comorbilidades (diabetes, EPOC, asma, inmunosupresión, hipertensión, otra comorbilidad, enfermedad cardiovascular, obesidad, enfermedad renal crónica y tabaquismo), entidad de residencia y mes de inicio de síntomas. La neumonía, la UCI, la intubación y el tipo de paciente pasan durante la atención y no entran.
- Los modelos se entrenaron con cuatro datasets:
  D1: cubo de grupo de edad (decenal) x sexo.
  D2: D1 más las diez comorbilidades.
  D3: D2 más la entidad y el mes. Es un cubo muy disperso: el 77 % de sus 39,212 celdas tiene menos de 5 casos.
  D4: los casos uno por uno, con la edad exacta en años.
  En los cubos, cada celda entra con su número de casos como peso, así que los cuatro datasets representan los mismos 700,537 casos de entrenamiento.
- Modelos: regresión logística, árbol de decisión (profundidad 5) y random forest (50 árboles). Como hay muy pocos positivos, se entrenaron con pesos balanceados por clase. Por eso marcan como positivos a muchos casos que no lo son.
- Hay dos líneas base. «Siempre negativo» dice que nadie fallece o se hospitaliza. «Tasa del cubo» usa como probabilidad la tasa de la celda del cubo en el entrenamiento, sin ningún modelo.
- No hay población de referencia (son casos, no tasas por habitante), ni vacunación, ni motivo de ingreso.

Tabla 1. Correlación de cada variable con la defunción y con la hospitalización, en los 876,377 casos.

Columnas:
- variable: la variable. edad es en años. hombre vale 1 si es hombre. Las comorbilidades valen 1 si la persona la tiene. número de comorbilidades cuenta las diez.
- se conoce: «al llegar» si se sabe cuando el paciente llega a la unidad de salud, «durante la atención» si pasa después, «desenlace» si es uno de los objetivos.
- r_*: coeficiente de Pearson. rho_*: coeficiente de Spearman (usa rangos). Entre dos variables 0/1, r es el coeficiente phi. Vacío: la variable es el propio objetivo.

```csv
variable,se conoce,r_defuncion,rho_defuncion,r_hospitalizacion,rho_hospitalizacion
edad,al llegar,0.204,0.149,0.220,0.163
hombre,al llegar,0.037,0.037,0.041,0.041
diabetes,al llegar,0.140,0.140,0.186,0.186
EPOC,al llegar,0.088,0.088,0.120,0.120
asma,al llegar,-0.002,-0.002,0.002,0.002
inmunosupresión,al llegar,0.058,0.058,0.096,0.096
hipertensión,al llegar,0.142,0.142,0.182,0.182
otra comorbilidad,al llegar,0.058,0.058,0.085,0.085
enfermedad cardiovascular,al llegar,0.075,0.075,0.120,0.120
obesidad,al llegar,0.022,0.022,0.029,0.029
enfermedad renal crónica,al llegar,0.146,0.146,0.202,0.202
tabaquismo,al llegar,0.018,0.018,0.021,0.021
número de comorbilidades,al llegar,0.178,0.146,0.243,0.198
neumonía,durante la atención,0.463,0.463,0.569,0.569
hospitalizado,durante la atención,0.577,0.577,,
ingreso a UCI,durante la atención,0.200,0.200,0.235,0.235
intubado,durante la atención,0.352,0.352,0.263,0.263
defunción,desenlace,,,0.577,0.577
```

Tabla 2. Riesgo de quien tiene cada antecedente contra quien no lo tiene, en los 876,377 casos.

Columnas:
- casos_con, prevalencia_pct: cuántos casos tienen el antecedente y qué porcentaje del total son.
- letalidad_con_pct, letalidad_sin_pct: porcentaje de defunciones entre quienes lo tienen y entre quienes no.
- rr_letalidad: riesgo relativo, letalidad_con entre letalidad_sin.
- hospitalizacion_con_pct, hospitalizacion_sin_pct, rr_hospitalizacion: lo mismo con la hospitalización.

```csv
variable,casos_con,prevalencia_pct,letalidad_con_pct,letalidad_sin_pct,rr_letalidad,hospitalizacion_con_pct,hospitalizacion_sin_pct,rr_hospitalizacion
hombre,383707,43.783,1.559,0.779,2.0,4.105,2.65,1.55
diabetes,52470,5.987,6.945,0.749,9.27,16.428,2.45,6.71
EPOC,4005,0.457,14.757,1.058,13.95,35.006,3.141,11.14
asma,15956,1.821,0.99,1.123,0.88,3.535,3.282,1.08
inmunosupresión,4050,0.462,10.099,1.079,9.36,28.321,3.171,8.93
hipertensión,77405,8.832,5.917,0.656,9.02,13.723,2.276,6.03
otra comorbilidad,12399,1.415,6.21,1.047,5.93,15.896,3.106,5.12
enfermedad cardiovascular,6483,0.74,10.304,1.052,9.79,28.12,3.102,9.07
obesidad,57410,6.551,2.0,1.059,1.89,5.266,3.148,1.67
enfermedad renal crónica,6124,0.699,19.432,0.992,19.6,46.212,2.985,15.48
tabaquismo,36862,4.206,2.002,1.082,1.85,5.111,3.207,1.59
```

Tabla 3. Métricas de los 24 modelos y de las líneas base sobre los 175,840 casos de prueba (2,008 defunciones y 5,841 hospitalizados).

Columnas:
- objetivo: defuncion u hospitalizacion. dataset: D1 a D4 (ver el contexto). «ninguno» en la línea base siempre negativo.
- modelo: regresion_logistica, arbol_decision, random_forest, tasa_del_cubo (línea base) o siempre_negativo (línea base).
- accuracy: aciertos entre todos los casos. precision: de los que el modelo marca como positivos, cuántos lo son.
- recall: de los positivos reales, cuántos marca el modelo. f1: media armónica de precision y recall.
- auc_roc: qué tan bien ordena a los positivos por encima de los negativos (0.5 es al azar, 1 es perfecto).
- auc_pr: área bajo la curva precision contra recall. Al azar vale lo mismo que la proporción de positivos (0.011 en defunción y 0.033 en hospitalización).
- marcados_pct: porcentaje de los casos de prueba que el modelo marca como positivos.

```csv
objetivo,dataset,modelo,accuracy,precision,recall,f1,auc_roc,auc_pr,marcados_pct
defuncion,ninguno,siempre_negativo,0.989,,0.000,0.000,0.500,,0.00
defuncion,D1,tasa_del_cubo,0.850,0.061,0.847,0.114,0.912,0.189,15.84
defuncion,D2,tasa_del_cubo,0.889,0.076,0.786,0.139,0.886,0.181,11.76
defuncion,D3,tasa_del_cubo,0.925,0.069,0.450,0.120,0.792,0.122,7.41
defuncion,D1,regresion_logistica,0.850,0.061,0.847,0.114,0.912,0.189,15.84
defuncion,D1,arbol_decision,0.904,0.087,0.781,0.156,0.859,0.177,10.26
defuncion,D1,random_forest,0.904,0.087,0.782,0.156,0.904,0.155,10.28
defuncion,D2,regresion_logistica,0.879,0.078,0.878,0.143,0.938,0.210,12.93
defuncion,D2,arbol_decision,0.893,0.083,0.836,0.151,0.888,0.157,11.50
defuncion,D2,random_forest,0.859,0.067,0.881,0.125,0.932,0.183,15.01
defuncion,D3,regresion_logistica,0.895,0.089,0.882,0.162,0.949,0.238,11.33
defuncion,D3,arbol_decision,0.907,0.093,0.824,0.168,0.888,0.158,10.07
defuncion,D3,random_forest,0.884,0.079,0.864,0.145,0.938,0.187,12.48
defuncion,D4,regresion_logistica,0.887,0.084,0.887,0.153,0.946,0.235,12.13
defuncion,D4,arbol_decision,0.885,0.080,0.870,0.147,0.911,0.103,12.36
defuncion,D4,random_forest,0.873,0.075,0.893,0.138,0.939,0.182,13.62
hospitalizacion,ninguno,siempre_negativo,0.967,,0.000,0.000,0.500,,0.00
hospitalizacion,D1,tasa_del_cubo,0.825,0.123,0.695,0.208,0.816,0.260,18.81
hospitalizacion,D2,tasa_del_cubo,0.838,0.136,0.722,0.229,0.839,0.320,17.66
hospitalizacion,D3,tasa_del_cubo,0.869,0.120,0.464,0.191,0.777,0.211,12.86
hospitalizacion,D1,regresion_logistica,0.825,0.123,0.695,0.208,0.813,0.260,18.81
hospitalizacion,D1,arbol_decision,0.876,0.157,0.626,0.251,0.771,0.261,13.23
hospitalizacion,D1,random_forest,0.876,0.157,0.626,0.251,0.797,0.238,13.26
hospitalizacion,D2,regresion_logistica,0.844,0.144,0.747,0.241,0.851,0.339,17.24
hospitalizacion,D2,arbol_decision,0.862,0.149,0.664,0.243,0.790,0.234,14.85
hospitalizacion,D2,random_forest,0.818,0.128,0.770,0.219,0.846,0.302,20.02
hospitalizacion,D3,regresion_logistica,0.852,0.154,0.770,0.256,0.886,0.375,16.63
hospitalizacion,D3,arbol_decision,0.887,0.168,0.607,0.263,0.816,0.234,12.00
hospitalizacion,D3,random_forest,0.846,0.146,0.750,0.245,0.871,0.304,17.02
hospitalizacion,D4,regresion_logistica,0.816,0.122,0.738,0.210,0.850,0.321,20.03
hospitalizacion,D4,arbol_decision,0.850,0.147,0.729,0.244,0.848,0.217,16.50
hospitalizacion,D4,random_forest,0.856,0.153,0.739,0.254,0.875,0.320,15.99
```

Tabla 4. Importancia de cada dimensión en los 24 modelos (cada fila suma 1).

Columnas:
- En los árboles es la importancia de las variables (featureImportances de Spark) sumada por dimensión. En la regresión logística es la suma del valor absoluto de los coeficientes de cada dimensión, con las variables escaladas, entre la suma de todos.
- edad: grupo de edad o edad exacta. sexo. comorbilidades: las diez banderas. entidad: entidad de residencia. mes: mes de inicio de síntomas.
- Vacío: el dataset no tiene esa dimensión.

```csv
objetivo,dataset,modelo,edad,sexo,comorbilidades,entidad,mes
defuncion,D1,regresion_logistica,0.914,0.086,,,
defuncion,D1,arbol_decision,1.000,0.000,,,
defuncion,D1,random_forest,0.901,0.099,,,
defuncion,D2,regresion_logistica,0.667,0.075,0.258,,
defuncion,D2,arbol_decision,0.628,0.000,0.372,,
defuncion,D2,random_forest,0.650,0.032,0.318,,
defuncion,D3,regresion_logistica,0.412,0.044,0.152,0.249,0.143
defuncion,D3,arbol_decision,0.623,0.000,0.368,0.008,0.000
defuncion,D3,random_forest,0.538,0.015,0.370,0.022,0.055
defuncion,D4,regresion_logistica,0.239,0.060,0.197,0.316,0.189
defuncion,D4,arbol_decision,0.836,0.000,0.146,0.005,0.013
defuncion,D4,random_forest,0.489,0.026,0.387,0.025,0.073
hospitalizacion,D1,regresion_logistica,0.947,0.053,,,
hospitalizacion,D1,arbol_decision,1.000,0.000,,,
hospitalizacion,D1,random_forest,0.904,0.096,,,
hospitalizacion,D2,regresion_logistica,0.632,0.040,0.328,,
hospitalizacion,D2,arbol_decision,0.577,0.000,0.423,,
hospitalizacion,D2,random_forest,0.609,0.050,0.341,,
hospitalizacion,D3,regresion_logistica,0.359,0.023,0.182,0.293,0.142
hospitalizacion,D3,arbol_decision,0.426,0.000,0.405,0.000,0.169
hospitalizacion,D3,random_forest,0.429,0.004,0.418,0.028,0.122
hospitalizacion,D4,regresion_logistica,0.120,0.045,0.252,0.366,0.217
hospitalizacion,D4,arbol_decision,0.753,0.000,0.133,0.006,0.108
hospitalizacion,D4,random_forest,0.426,0.010,0.389,0.032,0.144
```

Tareas:
1. ¿Qué variables se asocian más con la defunción y con la hospitalización? Cita los coeficientes. Distingue las que se conocen al llegar el paciente de las que pasan durante la atención.
2. Algunas comorbilidades tienen una correlación baja pero un riesgo relativo alto. Explica por qué puede pasar y qué importa más para un modelo que quiere predecir.
3. ¿Qué dataset y qué modelo dieron el mejor resultado en cada objetivo? Justifícalo con las métricas. Explica por qué el Accuracy no sirve para elegir aquí, comparando con la línea base «siempre negativo».
4. ¿Qué dimensión pesa más en los modelos? ¿Coincide con lo que dicen las correlaciones?
5. Propón al menos tres hipótesis que expliquen estos resultados. Para cada una, di qué dato externo la confirmaría o la descartaría.
6. Separa con claridad lo que se observa en las tablas de lo que es una hipótesis. ¿Estas correlaciones implican causalidad?
7. Señala qué limitaciones de estos datos podrían producir una conclusión engañosa.

Responde en español. No inventes cifras que no estén en las tablas.
