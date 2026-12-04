# Capturas del dashboard de Metabase (paso 7)

Capturas del dashboard «P5 ML COVID» tomadas el 3 de diciembre de 2026 con Metabase 0.65.6 (versión Open Source, JAR con Java 21), conectado a `covid20a23sedi` con el usuario de solo lectura `metabase_lector`. Si el dashboard falla en la revisión en el servidor, estas capturas son el respaldo.

El dashboard se arma con `scripts/metabase_dashboard.py`, que adapta el de la P4. Todas las tarjetas son preguntas SQL guardadas en `sql/metabase/`, con variables de texto conectadas a los filtros. Así no dependen de que Metabase sincronice el esquema `ml` y el dashboard se reconstruye igual en cualquier máquina. El script usa la conexión de Metabase «COVID P5» si existe. Si no, la crea con `PG_CONTRASENA`, o usa la conexión «COVID P4» de la práctica anterior, que fue lo que pasó aquí.

Hay cinco filtros. **Objetivo** (defunción u hospitalización) cambia todo el tablero. **Modelo** y **Dataset** eligen el modelo de las tarjetas M2 a M5 y R1. Si se dejan vacíos, se muestra el de mejor AUC ROC del objetivo. **Entidad** filtra los indicadores K1 a K3 y las tarjetas de riesgo M5 y R1. **Población de las correlaciones** (nacional, CDMX o 60 años y más) solo cambia C1 a C3. Las métricas de M1 a M4 se calculan sobre los 175,840 casos de prueba de todo el país, así que no cambian con la entidad.

## Componentes

| Tarjeta | Qué muestra | Propósito | Lee |
|---|---|---|---|
| K1 a K3 | Casos, confirmados y letalidad entre confirmados | Indicadores generales del proyecto, los mismos de la P4 | `olap.v_hechos` |
| K4 | El modelo que muestran M2 a M5 y R1, con su dataset y su AUC ROC | Que siempre se sepa qué modelo se está viendo | `ml.metricas_modelo` |
| C1 | Pearson y Spearman de cada variable con el objetivo (barras horizontales) | Resultados de correlación: qué variables se mueven junto con la defunción o la hospitalización | `ml.resultados_correlacion` |
| C2 | Matriz de Pearson de las 18 variables. Cada columna lleva el número de su renglón | La matriz de correlación completa, con color de −1 (azul) a 1 (naranja) | `ml.resultados_correlacion` |
| C3 | Los cinco pares que pide revisar el enunciado, con los dos métodos y su magnitud | Responder directo lo que pide el enunciado | `ml.resultados_correlacion` |
| M1 | Accuracy, Precision, Recall, F1, AUC ROC, AUC PR, porcentaje marcado y segundos de entrenamiento de cada modelo y de las dos líneas base | Comparar los 24 modelos contra «siempre negativo» y contra la tasa de la celda del cubo | `ml.metricas_modelo` |
| M2 | Matriz de confusión del modelo mostrado | Ver cuántos casos acierta y en qué se equivoca | `ml.metricas_modelo` |
| M3 | Recall, Precision, F1, Accuracy y AUC ROC del modelo mostrado | Las métricas de M2 sin buscarlas en M1 | `ml.metricas_modelo` |
| M4 | Importancia de cada dimensión: edad, sexo, comorbilidades, entidad y mes (barras) | Qué dimensión de la lattice usa más el modelo | `ml.metricas_modelo` |
| M5 | Riesgo estimado promedio contra tasa observada, por grupo de edad (líneas) | Revisar si el modelo atina al nivel del riesgo y no solo al orden | `ml.riesgo_por_celda` |
| R1 | Riesgo estimado por grupo de edad y número de comorbilidades (líneas, escala logarítmica) | El resultado del modelo en términos de grupos de la población | `ml.riesgo_por_celda` |

M5 y R1 solo muestran los grupos con 30 casos de prueba o más. Con menos, la tasa observada no dice nada y el riesgo estimado es una extrapolación del modelo.

Cada pregunta redondea en SQL a los mismos decimales que muestra su tarjeta. Si redondea a más, Metabase vuelve a redondear el valor ya redondeado y puede cambiarlo: la importancia del sexo (0.0445) quedaba en 0.045 y la tarjeta mostraba 0.05.

## Capturas

| Archivo | Filtros | Qué demuestra |
|---|---|---|
| `2026-12-03_dashboard_completo.png` | Objetivo = defunción, población = nacional | El dashboard completo. Los indicadores dan 2,099,997 casos, 882,022 confirmados y 1.126 % de letalidad, igual que en la P4. El modelo mostrado es la regresión logística con D3 (AUC 0.949) |
| `2026-12-03_c1_correlacion_objetivo.png` | Los mismos | C1 sola. Las tres variables más correlacionadas con la defunción son de la atención: hospitalizado (0.58), neumonía (0.46) e intubado (0.35). De las que entran al modelo, la edad es la más alta: 0.20 con Pearson y 0.15 con Spearman |
| `2026-12-03_c2_matriz_correlacion.png` | Los mismos | C2 sola. El número de comorbilidades se correlaciona con la hipertensión (0.72), la diabetes (0.65) y la obesidad (0.55). Por eso no entra a los modelos junto con las banderas |
| `2026-12-03_m1_metricas.png` | Los mismos | M1 sola, con los 12 modelos de defunción y las líneas base. «Siempre negativo» tiene el mejor Accuracy (0.989) y Recall de 0 |
| `2026-12-03_m2_matriz_confusion.png` | Los mismos | M2 sola. De 2,008 defunciones de prueba, el modelo marca 1,772 y deja pasar 236. También marca 18,145 casos que no fallecieron |
| `2026-12-03_m3_metricas_modelo_mostrado.png` | Los mismos | M3 sola: Recall 0.882, Precision 0.089, F1 0.162, Accuracy 0.895 y AUC ROC 0.949 |
| `2026-12-03_m4_importancia_dimension.png` | Los mismos | M4 sola. En la regresión logística con D3 pesan la edad (0.41), la entidad (0.25), las comorbilidades (0.15), el mes (0.14) y el sexo (0.04) |
| `2026-12-03_m5_riesgo_contra_tasa_observada.png` | Los mismos | M5 sola. El riesgo estimado sigue a la tasa observada, pero queda por encima desde los 50 años y la diferencia crece con la edad: de 70 a 79 años estima 13.8 % y falleció el 10.7 % |
| `2026-12-03_r1_riesgo_edad_comorbilidades.png` | Los mismos | R1 sola. El riesgo sube con la edad y con el número de comorbilidades. Las líneas con varias comorbilidades empiezan más tarde porque en las edades bajas hay menos de 30 casos |
| `2026-12-03_dashboard_hospitalizacion.png` | Objetivo = hospitalización | Todo el tablero cambia de objetivo. El mejor modelo vuelve a ser la regresión logística con D3, con AUC 0.886. Marca 4,495 de 5,841 hospitalizados (Recall 0.770, Precision 0.154). En C1, lo más correlacionado con la hospitalización es la defunción (0.58) y la neumonía (0.57) |
| `2026-12-03_dashboard_random_forest_d4.png` | Modelo = random_forest, dataset = d4_caso | Se elige otro modelo. AUC 0.939 y Recall 0.893. En M4 la edad (0.49) y las comorbilidades (0.39) se llevan casi toda la importancia. En M5 se ve que el random forest **subestima** el riesgo en edades altas: estima 4.9 % entre los 80 y 99 años, cuando falleció el 23.4 % (80 a 89) y el 30.4 % (90 a 99) |
| `2026-12-03_dashboard_arbol_d1.png` | Modelo = arbol_decision, dataset = d1_edad_sexo | El modelo más simple. Su AUC (0.859) queda debajo de la línea base de la tasa del cubo D1 (0.912). En M4 toda la importancia es de la edad (1.00). En R1 se ve una sola línea: D1 no tiene comorbilidades, así que las cuatro curvas son iguales y se tapan. En M5, el grupo de 100 años o más recibe el riesgo de los jóvenes (0.3 %, cuando falleció el 7.7 % de sus 39 casos): el grupo de edad entra como categoría y el árbol no sabe que 100+ va después de 90-99 |
| `2026-12-03_dashboard_cdmx.png` | Entidad = Ciudad de México, población = CDMX | Los indicadores bajan a la Ciudad de México: 669,728 casos, 208,048 confirmados y 0.460 % de letalidad. C1 a C3 usan las correlaciones de la CDMX. M5 y R1 muestran solo los casos de prueba de la CDMX, donde el riesgo estimado queda cerca de lo observado (12.7 % contra 12.0 % en 80 a 89 años) |
| `2026-12-03_c1_correlacion_60_y_mas.png` | Población = 60 años y más | C1 con la población de 60 años y más. La correlación de la defunción con la hospitalización sube a 0.65 y con la edad a 0.26 |

Las cifras de las capturas se comprobaron contra SQL directo. Cada pregunta de `sql/metabase/` se corrió en psql con el usuario `metabase_lector` y tres combinaciones de filtros (sin filtros, todos llenos y una mezcla), y dio lo mismo que la tarjeta, renglón por renglón, en las 13 tarjetas. Las matrices de confusión y las métricas de `ml.metricas_modelo` se recalcularon en `sql/04_consultas_modelos.sql` (todas en OK en `evidencias/modelos/validacion_metricas.csv`). Los indicadores coinciden con los de la P4.

## Cómo volver a armarlo

Con Metabase encendido (guía de Metabase de la P4, secciones 1 y 2) y después de `evaluar.py`, parados en `Practica05_Equipo3_MD/` (PowerShell):

```powershell
$env:MB_USUARIO = "su correo de Metabase"
$env:MB_CONTRASENA = "su contraseña de Metabase"
python scripts/metabase_dashboard.py
```

Si ya existe la colección «P5 ML COVID», el script manda a la papelera lo que tiene y lo vuelve a crear. Se puede correr las veces que haga falta. Al final imprime la dirección del dashboard.
