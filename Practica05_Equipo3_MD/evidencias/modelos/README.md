# Evidencias de los modelos (pasos 4, 5 y 6)

Preparación, entrenamiento y evaluación de 24 modelos en el clúster de Spark (1 master y 2 workers): regresión logística, árbol de decisión y random forest, para dos objetivos (defunción y hospitalización) y cuatro datasets (los cubos D1, D2 y D3 y los casos de D4). La interpretación está en [hallazgos.md](hallazgos.md).

## Decisiones

- **Variables.** Solo lo que se sabe cuando el paciente llega: grupo de edad (D1 a D3) o edad en años (D4), sexo, las diez comorbilidades (D2 a D4), entidad y mes (D3 y D4). El número de comorbilidades no entra junto con las banderas, como recomendó la exploración. Neumonía, UCI, intubación y tipo de paciente no entran porque pasan durante la atención.
- **Preparación.** Un `Pipeline` de StringIndexer, OneHotEncoder, VectorAssembler y StandardScaler por dataset, ajustado **solo** con los 700,537 casos de entrenamiento (`preparacion.txt` explica cada etapa y muestra una fila antes y después). Cada modelo se guarda junto con su preparación, así que la prueba pasa por la misma transformación.
- **Pesos.** Cada fila entrena con el número de casos que representa (en los cubos, el conteo de la celda) por el peso balanceado de su clase. En defunción, un positivo pesa 44.84 y un negativo 0.506. En hospitalización, 15.25 y 0.517 (`parametros.csv`).
- **Umbral.** 0.5 sobre la probabilidad con pesos balanceados. Equivale a marcar a todo caso cuyo riesgo estimado pase la tasa base del entrenamiento (1.1 % en defunción y 3.3 % en hospitalización).
- **Riesgo estimado.** La probabilidad del modelo corregida para quitar el efecto de los pesos: p = q·w0 / (q·w0 + (1 − q)·w1). Es la que va a `ml.riesgo_por_celda` y al dashboard.
- **Hiperparámetros fijos** e iguales para los cuatro datasets, para que la comparación entre cubos sea justa (`entrenamiento.txt`).
- **Líneas base.** «Siempre negativo» y «tasa del cubo», que usa como probabilidad la tasa de la celda en el entrenamiento, sin modelo. Una celda que no está en el entrenamiento recibe la tasa base.
- **Prueba.** Los mismos 175,840 casos para todos los modelos (`datos/prueba`).

## Archivos

| Archivo | Qué contiene | Lo genera |
|---|---|---|
| `preparacion.txt` | Para qué sirve cada etapa, quién necesita escalamiento, categorías de cada variable y una fila antes y después de cada etapa | `scripts/preparacion.py` |
| `preparacion_columnas.csv` | Cada columna del vector de cada dataset, con su dimensión y su desviación en el entrenamiento | `scripts/preparacion.py` |
| `tiempos_preparacion.csv` | Segundos de cada etapa de la preparación | `scripts/preparacion.py` |
| `parametros.csv` | Hiperparámetros, pesos, filas, casos, columnas y segundos de cada modelo | `scripts/entrenar.py` |
| `entrenamiento.txt` | Resumen legible del entrenamiento | `scripts/entrenar.py` |
| `arboles/<objetivo>_<dataset>.txt` | Las reglas de cada árbol de decisión, con los nombres de las variables y los umbrales en unidades originales | `scripts/entrenar.py` |
| `tiempos_entrenamiento.csv` | Segundos de lectura, entrenamiento y guardado de cada modelo (se acumula entre corridas) | `scripts/entrenar.py` |
| `metricas.csv` | Accuracy, Precision, Recall, F1, especificidad, AUC ROC, AUC PR, matriz de confusión, porcentaje marcado, riesgo promedio e importancia por dimensión de cada modelo y línea base. También en `ml.metricas_modelo` | `scripts/evaluar.py` |
| `matrices_confusion.csv` | La matriz de confusión de cada modelo en formato largo | `scripts/evaluar.py` |
| `importancia_dimension.csv` | Importancia sumada por dimensión: edad, sexo, comorbilidad, espacio y tiempo | `scripts/evaluar.py` |
| `importancia_variables.csv` | Importancia de cada columna del vector | `scripts/evaluar.py` |
| `coeficientes_regresion.csv` | Coeficientes de cada regresión logística, escalados y en unidades originales, con su razón de momios | `scripts/evaluar.py` |
| `curvas_roc.csv` | Puntos de la curva ROC de cada modelo | `scripts/evaluar.py` |
| `calibracion.csv` | Riesgo estimado promedio y tasa observada por decil de riesgo | `scripts/evaluar.py` |
| `perfiles.csv` | Cinco perfiles de ejemplo con el riesgo del mejor modelo y la tasa de los casos parecidos | `scripts/evaluar.py` |
| `riesgo_por_celda.csv` | Riesgo estimado y tasa observada por grupo de edad, sexo, comorbilidades y entidad, de los dos mejores modelos. La tabla `ml.riesgo_por_celda` tiene los 24 | `scripts/evaluar.py` |
| `validacion_auc.csv` | AUC de Spark contra un AUC exacto por rangos calculado con numpy. La diferencia máxima es de 5e-05: Spark agrupa las probabilidades en bloques, y en los random forest de D4, que tienen más probabilidades distintas, su AUC puede moverse en la quinta cifra decimal de una corrida a otra | `scripts/evaluar.py` |
| `evaluacion.txt` | Resumen legible de la evaluación | `scripts/evaluar.py` |
| `tiempos_evaluacion.csv` | Segundos de cada etapa de la evaluación | `scripts/evaluar.py` |
| `validacion_metricas.csv` | La matriz de confusión de cada modelo suma la prueba y sus métricas se recalculan igual en SQL | `sql/04_consultas_modelos.sql` |
| `validacion_riesgo_por_celda.csv` | Cada modelo de `ml.riesgo_por_celda` reparte exactamente los casos y positivos de la prueba | `sql/04_consultas_modelos.sql` |
| `validacion_tasa_observada.csv` | La tasa observada por grupo de edad y sexo que guardó Spark, contra SQL directo | `sql/04_consultas_modelos.sql` |
| `comparacion_cubos.csv` | AUC ROC de cada modelo según el cubo con que se entrenó | `sql/04_consultas_modelos.sql` |
| `error_estandar_auc.csv` | Error estándar del AUC ROC de cada modelo (Hanley y McNeil), para saber qué diferencias se distinguen del azar | `sql/04_consultas_modelos.sql` |
| `celdas_d3_en_prueba.csv` | Casos y defunciones de prueba según cuántos casos de entrenamiento tiene su celda de D3 | `sql/04_consultas_modelos.sql` |
| `edad_por_antecedente.csv` | Edad promedio de quien tiene cada comorbilidad | `sql/04_consultas_modelos.sql` |
| `riesgo_por_edad_y_modelo.csv` | Riesgo estimado y tasa observada por grupo de edad, con cada uno de los 24 modelos | `sql/04_consultas_modelos.sql` |
| `riesgo_70_y_mas.csv` | Lo mismo para los casos de prueba de 70 años o más juntos | `sql/04_consultas_modelos.sql` |
| `observado_esperado_entidad.csv` | Defunciones observadas contra esperadas en cada entidad, con un modelo que no ve la entidad (regresión logística con D2) | `sql/04_consultas_modelos.sql` |
| `perfil_p4.csv` | Confirmados completos con el perfil P4 de `perfiles.csv` y cuántos fallecieron | `sql/04_consultas_modelos.sql` |
| `casos_por_grupo_de_edad.csv` | Casos de entrenamiento y de prueba de cada grupo de edad | `sql/04_consultas_modelos.sql` |
| `hallazgos.md` | Interpretación: qué cubo y qué dimensión sirvieron más, qué no se veía en la lattice y limitaciones | a mano |

Las tres validaciones de SQL (`validacion_metricas.csv`, `validacion_riesgo_por_celda.csv` y `validacion_tasa_observada.csv`) dan OK en sus 100 renglones. Las otras nueve consultas calculan cifras de `hallazgos.md` que no salen directo de `evaluar.py`. Las doce se exportan con `python scripts/exportar_consultas.py sql/04_consultas_modelos.sql modelos`.

## Figuras

Las genera `scripts/graficar_modelos.py` en `graficas/` (no se sube), con el mismo estilo que `graficar_p5.py`:

| Figura | Qué muestra |
|---|---|
| `modelos_auc_por_cubo.png` | AUC ROC de cada modelo según el cubo, contra la línea base de la tasa del cubo |
| `modelos_roc.png` | Curvas ROC de los tres modelos de D3 |
| `modelos_importancia_dimension.png` | Importancia de cada dimensión en los modelos de D3 |
| `modelos_confusion.png` | Matriz de confusión del mejor modelo de cada objetivo |
| `modelos_calibracion.png` | Riesgo estimado contra tasa observada por decil, del mejor modelo de cada objetivo |
| `modelos_riesgo_edad.png` | Riesgo estimado (líneas) y tasa observada (círculos) por grupo de edad y número de comorbilidades |

## Cómo se corre

Con el clúster arriba y después de `datasets.py`:

```
docker exec spark-master spark-submit /opt/p5/scripts/preparacion.py
docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py
docker exec spark-master spark-submit /opt/p5/scripts/evaluar.py
python scripts/graficar_modelos.py
```

En una Mac con 10 núcleos y 16 GB, con 2 workers, tardaron 23 s, 2 min y 1 min, contando el arranque de Spark. Los segundos de cada modelo cambian de una corrida a otra (`tiempos_entrenamiento.csv` guarda todas). Para la revisión en el servidor basta un dataset y un objetivo, que entrena en segundos:

```
docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py --datasets d1_edad_sexo --objetivos defuncion
docker exec spark-master spark-submit /opt/p5/scripts/evaluar.py
```

`entrenar.py` vuelve a entrenar solo lo que se le pide y conserva los demás modelos guardados. Si no están los 24 modelos (por ejemplo, en un equipo donde solo se corrió esa demostración), `evaluar.py` evalúa los que encuentre, avisa cuántos faltan y solo muestra el resumen en pantalla. No reescribe `evidencias/modelos/` ni las tablas de `ml`, así que el dashboard sigue mostrando la corrida completa. Con los 24 modelos, `--sin-tablas` hace la evaluación completa sin tocar `ml.metricas_modelo` ni `ml.riesgo_por_celda`.

## Dónde quedan los modelos

En `datos/modelos/<objetivo>/<dataset>/<modelo>/` (no se sube). Cada carpeta es un `PipelineModel` de Spark con la preparación y el modelo. La preparación sola queda en `datos/modelos/preparacion/<dataset>/`.
