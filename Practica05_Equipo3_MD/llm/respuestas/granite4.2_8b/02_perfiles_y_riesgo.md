**1. Para cada perfil, párrafo en lenguaje simple para personal de salud (3–5 oraciones):**

- **P1 (34 años, mujer, ninguna comorbilidad, Ciudad de México, enero 2022):**  
  El modelo estima un riesgo del 2 % de morir por COVID y un riesgo del 18 % de necesitar hospitalización. Como el riesgo es bajo (menos del 5 %), el modelo no lo marca como “positivo” para ninguno de los dos objetivos. En la práctica, este paciente probablemente no necesita atención especializada ni ingreso; se puede seguir con seguimiento ambulatorio normal.

- **P2 (58 años, hombre, diabetes y obesidad, Nuevo León, febrero 2022):**  
  El modelo estima un riesgo del 4.8 % de morir y un riesgo del 12.5 % de necesitar hospitalización. Como el riesgo supera el umbral del entrenamiento (1.1 % para muerte, 3.3 % para hospitalización), el modelo lo marca como “positivo” para ambas variables. En la práctica, se debe vigilar de cerca, ofrecer controles de glucosa y presión, y estar atento a signos de empeoramiento (fiebre alta, dificultad para respirar).

- **P3 (71 años, mujer, hipertensión, México, enero 2022):**  
  El modelo estima un riesgo del 4.8 % de morir y un riesgo del 13.6 % de necesitar hospitalización. Como supera el umbral, marca como “positivo”. En la práctica, se recomienda seguimiento regular de presión arterial, evitar fármacos que aumenten presión, y estar preparado para ingreso si aparecen síntomas graves.

- **P4 (80 años, hombre, diabetes, hipertensión, enfermedad renal crónica, Jalisco, enero 2023):**  
  El modelo estima un riesgo del 90.8 % de morir y un riesgo del 97.1 % de necesitar hospitalización. Como supera el umbral, marca como “positivo”. En la práctica, este paciente debe recibir atención temprana en unidad de salud, monitorización frecuente (presión, glucosa, función renal) y considerar ingreso hospitalario si presenta cualquier señal de deterioro (fiebre, falta de aire).

- **P5 (6 años, hombre, asma, Puebla, enero 2022):**  
  El modelo estima un riesgo del 0.22 % de morir y un riesgo del 5.2 % de necesitar hospitalización. Aunque el riesgo de muerte es muy bajo, el riesgo de hospitalización (5.2 %) supera el umbral de 3.3 %, por lo que marca como “positivo” solo para hospitalización. En la práctica, se debe vigilar los síntomas del asma (tos, dificultad para respirar), mantener inhaladores disponibles y avisar rápido si el niño empeora.

---

**2. Comparación riesgo estimado vs. tasa observada en casos parecidos (simple y sin estadística):**

- **P1:** riesgo estimado de muerte 2 %, tasa observada en casos parecidos 0.04 % (0 de 20153). El riesgo es mucho mayor que lo que realmente ocurrió (ningún fallecimiento entre esos casos). Esto pasa porque el modelo, entrenado con pesos balanceados, tiende a subir probabilidades en grupos pequeños; además, el grupo de edad 30‑39 años con ninguna comorbilidad tiene pocos casos de muerte en el entrenamiento. Confío más en la tasa observada (0.04 %), porque se basa en lo que realmente pasó con los casos reales de prueba.

- **P2:** riesgo estimado de muerte 4.8 %, tasa observada 2.1 % (1 de 47); riesgo hospitalización 12.5 %, tasa observada 8.5 % (4 de 47). El riesgo estimado es mayor que la tasa observada para ambos objetivos. Esto ocurre porque el modelo, al usar pesos balanceados, tiende a predecir probabilidades ligeramente más altas en grupos pequeños; también el grupo tiene pocos casos de hospitalización en el entrenamiento. Confío más en la tasa observada (8.5 % para hospitalización, 2.1 % para muerte), porque refleja lo que realmente ocurrió con los casos de prueba.

- **P3:** riesgo estimado de muerte 4.8 %, tasa observada 5.5 % (19 de 347); riesgo hospitalización 13.6 %, tasa observada 14.7 % (51 de 347). Aquí los riesgos y tasas coinciden bastante (muerte ~4.8 % vs 5.5 %; hospitalización ~13.6 % vs 14.7 %). La pequeña diferencia se debe al tamaño del grupo (347 casos) y al efecto de pesos balanceados, pero en general los números se acercan. Confío más en la tasa observada porque corresponde a lo que realmente sucedió con esos casos de prueba.

- **P4:** riesgo estimado de muerte 90.8 %, tasa observada 38.5 % (5 de 13); riesgo hospitalización 97.1 %, tasa observada 61.5 % (8 de 13). El riesgo estimado es mucho mayor que la tasa observada (90 % vs ~40 % para muerte; 97 % vs ~62 % para hospitalización). Esto ocurre porque el grupo de edad 80‑89 años con esas comorbididades es muy pequeño en el entrenamiento (solo 13 casos), y el modelo con pesos balanceados tiende a predecir probabilidades altas cuando hay pocos positivos. Confío más en la tasa observada (38.5 % y 61.5 %), porque refleja lo que realmente ocurrió con los pocos casos de prueba.

- **P5:** riesgo estimado de muerte 0.22 %, tasa observada 0 % (0 de 45); riesgo hospitalización 5.2 %, tasa observada 8.9 % (4 de 45). El riesgo de muerte coincide bien (0.22 % vs 0 %), pero el riesgo de hospitalización (5.2 %) es menor que la tasa observada (8.9 %). Esto se debe a que el grupo de edad 0‑9 años con asma es pequeño y el modelo, al usar pesos balanceados, a veces subestima ligeramente la probabilidad de hospitalización. Confío más en la tasa observada para hospitalización (8.9 %), porque corresponde a lo que realmente ocurrió con los casos de prueba.

> **Resumen rápido:** en grupos pequeños (como P4 y P5) el modelo tiende a dar probabilidades más altas (por los pesos balanceados), por lo que a veces su “riesgo estimado” supera la tasa real observada en los casos de prueba. En grupos más numerosos (P2, P3) los números suelen acercarse. Por eso, cuando el grupo tiene pocos casos, confiar más en la tasa observada (qué realmente pasó en los casos de prueba) suele ser más seguro; cuando el grupo es grande, ambos números suelen estar cerca y se puede usar cualquiera, pero la tasa observada sigue reflejando lo que ocurrió.

---

**3. Qué características suben o bajan el riesgo (usando Tabla 2):**

- **Sube el riesgo (razón >1):** hombres (2.09 para muerte, 1.35 para hospitalización); diabetes (2.88/2.78); EPOC (2.61/2.90); hipertensión (1.53/1.48); otra comorbilidad (7.09/4.52); enfermedad cardiovascular (1.76/2.83); enfermedad renal crónica (14.37/14.50); inmunosupresión (12.54/9.73); obesidad (1.57/1.31); tabaquismo (1.06/1.15); asma baja el riesgo (0.88 para muerte, 1.18 para hospitalización).  
- **Baja el riesgo (razón <1):** asma (0.88 para muerte, 1.18 para hospitalización – es decir, ligeramente menor riesgo de muerte, pero riesgo de hospitalización apenas por encima del 1).  

En palabras simples: tener diabetes, hipertensión, enfermedad renal crónica, inmunosupresión o EPOC aumenta el riesgo de morir o de necesitar hospitalización; ser hombre también lo aumenta. Tener asma tiende a reducir ligeramente el riesgo de morir (pero no mucho el riesgo de hospitalización).

---

**4. Qué NO dicen estos números (explicación clara, sin diagnóstico):**

- Los números (riesgo estimado, tasa observada, razón de momios) solo indican, basados en los datos de casos que ya fueron confirmados y que incluyen solo edad, sexo, las diez comorbilidades, entidad y mes de inicio de síntomas. No incluyen la neumonía, la UCI, la intubación ni el motivo por el cual el paciente ingresó; tampoco incluyen información sobre vacunación, estado de salud actual (por ejemplo, si está mejorando o empeorando), ni datos de laboratorio en el momento de la visita.
- El modelo no “diagnostica” que el paciente morirá o será hospitalizado; solo predice, con una probabilidad, cuál es la tendencia histórica en grupos similares (por ejemplo, “en promedio, entre pacientes de su edad, sexo y comorbilidades, el 5 % de los casos parecidos tuvieron hospitalización”). No dice si este paciente en este momento ya tiene síntomas graves, si está estable o si necesita atención inmediata.
- Los pesos balanceados usados al entrenar hacen que el modelo tienda a dar probabilidades ligeramente más altas en grupos pequeños; por eso, en algunos perfiles (especialmente los con pocos casos de prueba) el riesgo estimado puede superar la tasa real observada. Eso no significa que el paciente esté seguro o que no necesite atención; simplemente refleja la forma en que el modelo aprendió con esos pesos.
- Los números no consideran factores que cambian rápidamente (por ejemplo, una nueva variante del virus, cambios en protocolos de ingreso, tratamiento farmacológico nuevo) ni situaciones fuera del rango de los datos (por ejemplo, un paciente pediátrico con COVID muy leve). Por lo tanto, no pueden usarse como una decisión definitiva de “no necesito ir al hospital” ni como una garantía de que el paciente no morirá.

---

**5. Propuesta de uso en una unidad de salud / vigilancia epidemiológica (con cuidados):**

- **Uso práctico:** usar el modelo solo como una herramienta de apoyo para el equipo clínico; no tomar la predicción como diagnóstico ni como indicación automática de ingreso. Por ejemplo, si el modelo marca a un paciente como “positivo” para hospitalización (es decir, su riesgo de hospitalización supera el umbral del 3.3 %), el equipo debe revisar los signos actuales del paciente (presión, frecuencia respiratoria, nivel de conciencia) y decidir, junto con el médico responsable, si el paciente necesita ser ingresado o seguir en ambulatorio con seguimiento más frecuente.
- **Cuidados al interpretar:**  
  1. Recordar que los perfiles inventados (P1‑P5) y los grupos pequeños (ej. edad 80‑89 años) tienden a recibir probabilidades más altas por los pesos balanceados; por eso, no confiar ciegamente en un “riesgo del 90 %” sin observar al paciente.  
  2. Comparar siempre el riesgo estimado con la tasa observada en los casos parecidos del conjunto de prueba (por ejemplo, para P4 la tasa real fue ~38 % de muerte y ~62 % de hospitalización, mientras el modelo dijo ~91 %/97 %). Usar la tasa observada como referencia cuando el grupo tiene pocos casos de prueba.  
  3
