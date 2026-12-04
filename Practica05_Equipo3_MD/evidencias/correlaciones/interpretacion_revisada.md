# Interpretación revisada de las correlaciones

Versión revisada de `interpretacion_automatica.md`. La automática redacta una frase por par con reglas fijas. Esta versión junta las frases, las cruza con la exploración (`exploracion_*.csv`) y separa lo observado de lo supuesto. Es la base de la sección «Exploración estadística y análisis de correlación» del reporte.

*Revisada el 3 de diciembre de 2026.*

Todos los coeficientes salen de Spark (`correlaciones.csv`) sobre los 876,377 confirmados completos. r es el coeficiente de Pearson y ρ el de Spearman. Entre dos variables binarias, r es el coeficiente phi.

## 1. Los pares del enunciado

| Par | Nacional r (ρ) | CDMX r (ρ) | 60 y más r (ρ) |
|---|---|---|---|
| Edad y defunción | 0.20 (0.15) | 0.13 (0.10) | 0.26 (0.23) |
| Edad y neumonía | 0.17 (0.13) | 0.09 (0.07) | 0.25 (0.23) |
| Obesidad y defunción | 0.02 (0.02) | 0.01 (0.01) | 0.03 (0.03) |
| Diabetes y defunción | 0.14 (0.14) | 0.08 (0.08) | 0.11 (0.11) |
| Edad y tipo de paciente | 0.22 (0.16) | 0.14 (0.11) | 0.33 (0.30) |

Tabla 1. Correlación de los cinco pares que propone el enunciado, en las tres poblaciones. Fuente: `correlaciones.csv`.

Se observó que los cinco pares tienen una asociación positiva y que ninguno pasa de moderada. El único par que llega a moderada es edad y tipo de paciente entre las personas de 60 años y más (r = 0.33).

## 2. Qué variables tuvieron mayor correlación

Entre las variables que se conocen al llegar a la unidad médica, la edad es la más asociada con la defunción en las tres poblaciones (r = 0.20 nacional y 0.26 en 60 y más). Le siguen el número de comorbilidades (0.18), la enfermedad renal crónica (0.15), la hipertensión (0.14) y la diabetes (0.14). Esto coincide con la primera hipótesis del README para la defunción.

Para la hospitalización el orden cambia. A nivel nacional, el número de comorbilidades (r = 0.24) queda un poco arriba de la edad (r = 0.22). La primera hipótesis se cumple solo en parte.

Las correlaciones más altas de toda la matriz son las de las variables de la atención con la defunción: tipo de paciente (r = 0.58), neumonía (0.46) e intubación (0.35). No se usan para predecir. Ocurren durante la atención y son consecuencia de la gravedad. Por eso se reportan aparte (figura de `correlacion_con_defuncion.png`).

## 3. Una correlación baja no significa que la variable no sirva

Se observó que las comorbilidades tienen coeficientes bajos con la defunción, aunque quien las tiene fallece mucho más. A nivel nacional, la letalidad con enfermedad renal crónica es de 19.43 % contra 0.99 % sin ella (19.6 veces). Su coeficiente phi es de solo 0.15. Con diabetes es de 6.95 % contra 0.75 % (9.3 veces), con r = 0.14.

La explicación es aritmética. El coeficiente phi depende de cuántos casos tienen la condición. Solo el 0.7 % de los confirmados tiene enfermedad renal crónica y el 6.0 % tiene diabetes. Una condición rara no puede moverse a la par de la defunción en la mayoría de los casos, aunque el riesgo de quien la tiene sea muy alto. Esto coincide con la segunda hipótesis del README. Para el modelo importa más el riesgo relativo que el coeficiente.

## 4. La edad como tercera variable

Se observó que la diabetes y la hipertensión se asocian con la edad (r = 0.28 y 0.34 a nivel nacional). Al quedarse solo con las personas de 60 años y más, esa asociación casi desaparece (r = 0.05 y 0.13). Lo mismo pasa con su riesgo relativo de defunción: la diabetes baja de 9.3 veces a nivel nacional a 2.0 veces entre los de 60 y más. La hipertensión baja de 9.0 a 2.0 veces.

Una posible explicación es que gran parte de la asociación nacional entre diabetes y defunción viene de la edad. Las personas con diabetes son, en promedio, mayores, y la edad se asocia con la defunción. Dentro de un mismo grupo de edad, la diabetes sigue asociándose con la defunción, pero mucho menos. Es el ejemplo más claro de por qué una correlación no prueba una causa.

## 5. Spearman frente a Pearson

Se observó que para la edad, Spearman da valores más bajos que Pearson (ρ = 0.15 contra r = 0.20 con la defunción, a nivel nacional). Spearman usa rangos y Pearson usa los valores. Una posible explicación es que la asociación se concentra en las edades más altas: la mediana de edad de los fallecidos es de 72 años y la de los sobrevivientes de 37 (`exploracion_edad.csv`). Pearson pesa más esos valores extremos. Entre dos variables binarias, los dos coeficientes son iguales, como se espera.

## 6. Ciudad de México

Se observó que en la Ciudad de México todos los coeficientes con la defunción son más bajos que a nivel nacional. Su letalidad es de 0.46 %, contra 1.12 % nacional, y su hospitalización de 1.72 %, contra 3.29 % (`exploracion_entidades.csv`). Al mismo tiempo, el riesgo relativo de las comorbilidades se mantiene o sube (enfermedad renal crónica, 26.3 veces).

Una posible explicación, ya planteada en la P4, es que en la Ciudad de México se confirmaron muchos casos leves que en otras entidades no se habrían registrado. Con más casos leves, la defunción es más rara y los coeficientes bajan, aunque el riesgo de los grupos vulnerables siga igual.

## 7. Variables asociadas entre sí

El número de comorbilidades se asocia fuertemente con la hipertensión (r = 0.72), la diabetes (0.65) y la obesidad (0.55). Es lógico, porque se calcula a partir de ellas. La diabetes y la hipertensión también se asocian entre sí (r = 0.39).

Para el modelo, esto quiere decir que el número de comorbilidades y las banderas cuentan casi lo mismo. Si entran juntas a una regresión logística, el modelo reparte el efecto entre ellas y sus coeficientes se vuelven difíciles de leer. Se recomienda a Persona 2 usar uno de los dos enfoques, o los dos en modelos separados.

## 8. La defunción y la hospitalización

Se observó que ningún confirmado ambulatorio falleció. La letalidad de los confirmados no hospitalizados es de 0.0 %, en las tres poblaciones (`exploracion_banderas.csv`). Todas las 9,819 defunciones de confirmados completos son de personas hospitalizadas. Esto confirma lo que ya había encontrado la P4 en la rebanada de hospitalizados: entre los ambulatorios no hay ninguna defunción de un caso confirmado.

Una posible explicación es la forma en que se registran los datos. Una persona que fallece suele haber pasado por un hospital, o se reclasifica como hospitalizada al registrar la defunción. Esto no se puede comprobar con estos datos.

Para el modelo tiene una consecuencia directa. El tipo de paciente predice la defunción casi a la perfección, pero solo porque ya contiene parte de la respuesta. Por eso no entra al modelo de defunción, como ya se había decidido.

## 9. Correlación no es causalidad

Ninguna de estas asociaciones prueba una causa. Hay tres razones concretas en estos datos. La edad se asocia a la vez con las comorbilidades y con la defunción (sección 4). Las variables de la atención se asocian con la defunción porque son consecuencia de la gravedad, no su origen (sección 8). Y la forma de registrar los casos cambia entre entidades (sección 6). En el reporte se escribe «se asocia con», nunca «provoca» ni «aumenta el riesgo de».

## 10. Tiempos en el clúster

El experimento (`scripts/medir_tiempos.ps1`) midió la población nacional con 2 workers y con 1 worker, con 2, 4 y 8 particiones de lectura, tres veces cada combinación. Antes de cada bloque hubo una corrida de calentamiento que no se cuenta. Cada worker tiene 1 núcleo y 1.5 GB para su executor. Todo corre en la misma computadora (4 núcleos lógicos y 12 GB de RAM), junto con PostgreSQL.

| Etapa | 2 workers, 2 part. | 2 workers, 4 part. | 2 workers, 8 part. | 1 worker, 2 part. | 1 worker, 4 part. | 1 worker, 8 part. |
|---|---|---|---|---|---|---|
| Lectura JDBC | 42.9 | 45.6 | 73.7 | 52.2 | 51.4 | 50.6 |
| Ensamblado | 10.2 | 11.2 | 14.8 | 10.4 | 8.2 | 9.3 |
| Pearson | 9.1 | 7.6 | 9.9 | 8.0 | 6.4 | 7.9 |
| Spearman | | 170.3 | | | 161.6 | |

Tabla 2. Mediana en segundos de cada etapa, población nacional (876,377 casos). Spearman solo se midió con 4 particiones. Fuente: `tiempos.txt`.

| Motor | Pearson | Spearman |
|---|---|---|
| Spark, 2 workers, 4 particiones | 7.6 | 170.3 |
| pandas, un solo proceso | 0.9 | 2.2 |

Tabla 3. Mediana en segundos del cálculo, con los mismos datos. Los coeficientes de los dos motores coinciden con una diferencia máxima de 0.00005 (`validacion_pandas.txt`).

Se observó lo siguiente:

- La lectura por JDBC es la etapa más larga del cálculo de Pearson. Tarda entre 43 y 74 segundos. El cálculo de Pearson tarda menos de 10.
- Dos workers no fueron más rápidos que uno. Con 2 particiones la lectura bajó de 52.2 a 42.9 segundos, pero con 8 particiones subió de 50.6 a 73.7. Pearson y Spearman tardaron casi lo mismo con 1 y con 2 workers.
- Más particiones no ayudaron. Con 2 workers, la lectura más lenta fue la de 8 particiones.
- Spearman tardó unas 22 veces más que Pearson en Spark (170.3 contra 7.6 segundos).
- pandas, en un solo proceso, calculó Pearson unas 9 veces más rápido que Spark y Spearman unas 77 veces más rápido.

Una posible explicación es que el clúster no agrega hardware. Los dos workers, el driver, Docker y PostgreSQL comparten los mismos 4 núcleos, la misma memoria y el mismo disco. Un segundo worker reparte el trabajo, pero no hay más recursos para hacerlo.

En la lectura, el límite parece estar en PostgreSQL y no en Spark. Cada partición es una consulta aparte, y cada una vuelve a resolver la vista `ml.v_casos` con sus uniones. Con 8 particiones, PostgreSQL atiende 8 consultas pesadas al mismo tiempo en 4 núcleos.

Spearman es más caro porque convierte cada columna en rangos, y para eso Spark ordena los 876,377 valores de cada una de las 18 columnas. Ordenar obliga a mover datos entre procesos (shuffle).

pandas gana porque los datos son chicos para Spark. La matriz de 876,377 casos por 18 variables ocupa unos 126 MB y cabe completa en la memoria de un solo proceso. Spark paga el costo de repartir las tareas, mover datos entre contenedores y coordinarlos, y ese costo pesa más que el cálculo.

Esto no quiere decir que Spark no sirva. Su ventaja aparece cuando los datos no caben en una sola máquina o cuando cada worker es una computadora distinta. Con la base nacional completa (decenas de millones de casos) y un clúster real, el resultado podría ser otro. No se probó en esta práctica. El mismo código serviría sin cambios, solo con otra dirección del master.
