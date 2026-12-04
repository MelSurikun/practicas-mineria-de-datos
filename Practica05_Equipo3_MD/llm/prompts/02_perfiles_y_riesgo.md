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

El mejor modelo de cada objetivo es el de mayor AUC ROC sobre los casos de prueba. Para defunción es regresión logística con D3 (AUC ROC 0.949, recall 0.882, precision 0.089). Para hospitalización es regresión logística con D3 (AUC ROC 0.886, recall 0.770, precision 0.154).

Tabla 1. Cinco perfiles de paciente con su riesgo estimado y lo que pasó con los casos parecidos.

Columnas:
- perfil, edad, sexo, comorbilidades, entidad (de residencia), mes_inicio_sintomas: el paciente. Son perfiles inventados para la prueba, no personas reales.
- casos_parecidos: casos de prueba con el mismo grupo de edad de diez años, el mismo sexo y exactamente las mismas comorbilidades, de cualquier entidad y mes.
- riesgo_defuncion_pct, riesgo_hospitalizacion_pct: probabilidad que da el modelo, corregida para quitar el efecto de los pesos balanceados. Es comparable con una tasa observada.
- marcado_*: si el modelo lo marca como positivo. Lo marca cuando su riesgo estimado pasa la tasa del entrenamiento (1.1 % en defunción y 3.3 % en hospitalización).
- defunciones_parecidos, tasa_defuncion_parecidos_pct: cuántos de los casos parecidos fallecieron y qué porcentaje son. hospitalizados_parecidos, tasa_hospitalizacion_parecidos_pct: lo mismo con la hospitalización.

```csv
perfil,edad,sexo,comorbilidades,entidad,mes_inicio_sintomas,casos_parecidos,riesgo_defuncion_pct,marcado_defuncion,defunciones_parecidos,tasa_defuncion_parecidos_pct,riesgo_hospitalizacion_pct,marcado_hospitalizacion,hospitalizados_parecidos,tasa_hospitalizacion_parecidos_pct
P1,34,mujer,ninguna,CIUDAD DE MÉXICO,2022-01,20153,0.02,no,8,0.04,0.18,no,167,0.83
P2,58,hombre,"diabetes, obesidad",NUEVO LEÓN,2022-02,47,4.79,sí,1,2.13,12.46,sí,4,8.51
P3,71,mujer,hipertensión,MÉXICO,2022-01,347,4.81,sí,19,5.48,13.61,sí,51,14.70
P4,80,hombre,"diabetes, hipertensión, enfermedad renal crónica",JALISCO,2023-01,13,90.78,sí,5,38.46,97.15,sí,8,61.54
P5,6,hombre,asma,PUEBLA,2022-01,45,0.22,no,0,0.00,5.19,sí,4,8.89
```

Tabla 2. Razón de momios de cada comorbilidad y del sexo en el mejor modelo de cada objetivo.

Columnas:
- razon_momios_*: cuántas veces se multiplican los momios del desenlace cuando la persona tiene esa característica, con lo demás igual. Mayor que 1 sube el riesgo y menor que 1 lo baja.

```csv
variable,razon_momios_defuncion,razon_momios_hospitalizacion
hombre,2.09,1.35
diabetes,2.88,2.78
EPOC,2.61,2.90
asma,0.88,1.18
inmunosupresión,12.54,9.73
hipertensión,1.53,1.48
otra comorbilidad,7.09,4.52
enfermedad cardiovascular,1.76,2.83
obesidad,1.57,1.31
enfermedad renal crónica,14.37,14.50
tabaquismo,1.06,1.15
```

Tabla 3. Riesgo estimado promedio y tasa observada por grupo de edad, en los 175,840 casos de prueba, con el mejor modelo de cada objetivo.

Columnas:
- grupo_edad: grupo de diez años. casos_prueba: casos de prueba del grupo.
- riesgo_*_pct: promedio del riesgo estimado de los casos del grupo. tasa_*_pct: porcentaje que de verdad falleció o se hospitalizó.

```csv
grupo_edad,casos_prueba,riesgo_defuncion_pct,tasa_defuncion_pct,riesgo_hospitalizacion_pct,tasa_hospitalizacion_pct
00-09,5228,0.33,0.21,6.91,6.68
10-19,11012,0.08,0.07,1.61,1.78
20-29,40029,0.07,0.07,0.80,0.86
30-39,42641,0.14,0.15,0.97,1.02
40-49,34941,0.30,0.27,1.39,1.37
50-59,23909,1.12,0.96,3.15,3.05
60-69,10761,5.02,3.97,11.04,9.64
70-79,4671,13.77,10.66,25.38,23.23
80-89,2145,29.56,23.40,46.68,43.87
90-99,464,39.35,30.39,58.28,52.16
100+,39,12.43,7.69,25.13,12.82
```

Tareas:
1. Para cada perfil, escribe un párrafo de 3 a 5 oraciones, en lenguaje simple, para el personal de una unidad de salud que no sabe estadística. Di qué tan alto es su riesgo estimado de defunción y de hospitalización y qué quiere decir en la práctica.
2. Para cada perfil, compara el riesgo estimado con la tasa observada en los casos parecidos de la prueba. Di si coinciden. Si no coinciden, explica por qué podría pasar y cuál de los dos números confiarías más.
3. Con las tablas 2 y 3, di qué características del perfil suben o bajan su riesgo.
4. Explica qué NO dicen estos números: lo que el modelo no sabe del paciente y por qué no son un diagnóstico.
5. Propón cómo usaría una unidad de salud o un sistema de vigilancia epidemiológica este modelo, y qué cuidados tendría que tener.

Responde en español. No inventes cifras que no estén en las tablas.
