# Minería de Datos

Repositorio correspondiente a las prácticas realizadas durante el semestre en la **Unidad de Aprendizaje de Minería de Datos**.

``TODOS LOS CAMBIOS SE REALIZAN EN LA RAMA MAIN``

> **Repositorio cerrado.** La Práctica 05 fue la última del semestre. El recorrido completo y lo que aprendimos del dataset de COVID-19 están en las secciones [Recorrido completo](#recorrido-completo) y [Lo que aprendimos del dataset de COVID-19](#lo-que-aprendimos-del-dataset-de-covid-19).

## Información general

| Información               | Detalle                     |
| ------------------------- | --------------------------- |
| **Carrera**               | Ciencia de Datos            |
| **Unidad de Aprendizaje** | Minería de Datos            |
| **Grupo**                 | 5AV1                        |
| **Profesor**              | Roberto Eswart Zagal Flores |
| **Periodo**               | 2026                        |

---

## Integrantes y roles

| Integrante   | Rol                | Responsabilidades                                     |
| ------------ | ------------------ | ----------------------------------------------------- |
| **Juan**     | Coordinador        | Planeación y organización del trabajo                 |
| **Melanie**  | Ingeniera de Datos | Ingesta, preparación y gestión de los datos           |
| **Juan**     | Analista de Datos  | Análisis e interpretación de los datos                |
| **Melanie** | Visualizador       | Visualización y presentación de resultados            |
| **Santiago** | Machine Learning   | Desarrollo y evaluación de modelos                    |
| **Santiago** | Arquitecto         | Revisión de requisitos y estructura de las soluciones |

---

## Sobre el repositorio

Este repositorio reúne las **prácticas de la Unidad de Aprendizaje de Minería de Datos** que desarrollamos a lo largo del semestre.

Cada práctica abordó una etapa del proceso de minería de datos, desde la comprensión y preparación de la información hasta su análisis, visualización y, al final, la aplicación de técnicas de modelado.

Las prácticas 02 a 05 trabajaron sobre el mismo dataset de COVID-19 y cada una partió de lo que dejó la anterior. Cada carpeta tiene su propio README con el detalle, la forma de correrla y sus evidencias. Los reportes se entregaron en Drive y no se suben al repositorio.

---

## Prácticas

### Práctica 01 — Definición del Proyecto Semestral

Primera práctica enfocada en la definición y planteamiento del trabajo que se desarrollará durante el semestre.

**Ubicación:** Carpeta compartida de Google Drive.

---

### Práctica 02 — Comprensión de datos, ingesta, limpieza y análisis exploratorio

**Tema:** COVID-19

En esta práctica se trabajan las primeras etapas del proceso de minería de datos utilizando información relacionada con COVID-19.

Los principales procesos abordados son:

* Comprensión de los datos.
* Ingesta de información.
* Limpieza y preparación de los datos.
* Análisis exploratorio de datos.
* Identificación de características y patrones relevantes.
* Visualización de la información.
* Interpretación de los resultados.

---

### Práctica 03 — Modelo multidimensional, proceso ETL y exploración analítica

**Tema:** COVID-19 (continúa con la tabla `covid_historica` de la Práctica 02)

En esta práctica se diseña un modelo multidimensional a partir de la tabla histórica de ingesta, se migran los datos con un proceso ETL y se explora el modelo con preguntas de una, dos y tres dimensiones.

Los principales procesos abordados son:

* Justificación y diseño del modelo multidimensional (hechos, dimensiones, medidas y jerarquías).
* Comparación del diseño con modelos de lenguaje (LLM) de software libre.
* Diagrama del modelo.
* Diseño e implementación del proceso ETL.
* Exploración analítica de una, dos y tres dimensiones.
* Calidad de los datos después de la migración.

---

### Práctica 04 — Lattice de cubos de datos y exploración OLAP

**Tema:** COVID-19 (continúa con el modelo estrella `dw` de la Práctica 03)

En esta práctica se construye una lattice de cubos a partir del modelo multidimensional, sin materializar los cubos como tablas, y se explora con operaciones OLAP.

Los principales procesos abordados son:

* Script recursivo que genera los 2ⁿ cubos de la lattice como consultas o vistas.
* Diagrama de la lattice y conteo de cubos por nivel.
* Exploración OLAP de un cubo por nivel (drill-down, roll-up, slice y dice).
* Dashboard en Metabase.
* Interpretación de hallazgos, hipótesis y comparación con un LLM.

---

### Práctica 05 — Machine Learning sobre cubos de datos

**Tema:** COVID-19 (continúa con la lattice de cubos de la Práctica 04)

En esta práctica se usan los cubos de la lattice como datasets de entrenamiento para predecir la defunción y la hospitalización de los casos confirmados. Los cálculos corren en un clúster de Apache Spark.

Los principales procesos abordados son:

* Caso de estudio y selección de cubos de la lattice como datasets analíticos.
* Clúster de Apache Spark en Docker conectado a PostgreSQL por JDBC.
* Correlaciones de Pearson y Spearman en Spark, con tiempos de ejecución e interpretación semiautomática.
* Transformación para Machine Learning (StringIndexer, One-Hot Encoding, VectorAssembler y escalamiento).
* Entrenamiento de regresión logística, árbol de decisión y random forest (24 modelos).
* Evaluación con Accuracy, Precision, Recall, F1 y AUC sobre el mismo conjunto de prueba.
* Dashboard en Metabase, interpretación con LLM y diagrama de arquitectura del sistema.

---

## Recorrido completo

Las cuatro prácticas de COVID-19 forman un solo flujo de minería de datos. Cada una tomó como entrada el resultado de la anterior.

| Práctica | Entrada | Lo que construimos | Lo que dejó para la siguiente |
| --- | --- | --- | --- |
| **02** | Dos extractos CSV de la Secretaría de Salud | Ingesta, reparación de formato y tipado. Separamos 1,999,998 duplicados en una tabla de auditoría y marcamos los registros dudosos con banderas de calidad | La tabla `covid_historica` con 2,099,997 casos |
| **03** | `covid_historica` | Modelo estrella con una tabla de hechos y 12 dimensiones, y su ETL validado | El esquema `dw` |
| **04** | El esquema `dw` | Lattice de 2ⁿ cubos como vistas, exploración OLAP y dashboard | El esquema `olap` y la idea de la lattice como fábrica de variables |
| **05** | Los cubos de `olap` | Datasets a partir de cubos, correlaciones y 24 modelos en Spark, dashboard y LLM | El esquema `ml` y un pipeline de ML reutilizable para el proyecto semestral |

Todo vive en la misma base de PostgreSQL (`covid20a23sedi`), en esquemas separados. Ninguna práctica modificó el trabajo de la anterior.

---

## Lo que aprendimos del dataset de COVID-19

**Los datos cubren menos de lo que parece.** El archivo «2022» va de enero a junio de 2022 y el «2023» es casi solo enero de 2023. Son siete meses, no dos años. Comparar por año compara periodos distintos, así que conviene usar el mes o la semana epidemiológica. Además, son muestras entregadas por el profesor, no sabemos cómo se eligieron los registros y no hay población de referencia. Por eso todas nuestras cifras son proporciones dentro de la muestra y no tasas por habitante.

**La calidad se documenta, no se borra.** El archivo de 2022 traía cada caso dos veces: 1,999,998 copias exactas, que se movieron a una tabla de auditoría en lugar de borrarse. Quedaron 2,099,997 casos. Los registros dudosos (edades extremas, fechas en desorden, entidades inconsistentes) se marcaron con banderas en la P2 y se conservaron en el modelo de la P3. Así cada análisis decide si los excluye.

**Menos de la mitad son casos confirmados.** Se confirmaron 882,022 casos (42.0 %). La letalidad entre confirmados es de 1.126 %. Las medidas no aditivas se recalculan desde los hechos: con la fórmula equivocada la letalidad sale de 1.991 %.

**La gravedad se concentra en los hospitalizados.** Son el 4.84 % de los casos y tienen el 99.87 % de las defunciones. No hay ninguna defunción de un caso confirmado ambulatorio. La categoría «hospitalizado» también incluye a muchas personas sin COVID confirmado, así que los modelos de la P5 usaron solo los confirmados.

**Hubo una ola en enero de 2022.** El 34 % de los casos inició síntomas ese mes. La positividad pasó de 64.6 % en enero a 10.4 % en abril.

**La Ciudad de México registra distinto.** Tiene el 31.9 % de los casos del país, pero solo el 1.78 % se hospitalizó. En la P5, un modelo que no ve la entidad esperaba 535 defunciones de prueba en la Ciudad de México y hubo 202. Una posible explicación es la forma de hacer pruebas y de registrar, más que una menor gravedad. No lo comprobamos.

**La edad es la variable que más pesa.** Es la variable conocida al ingreso con mayor correlación con la defunción (r = 0.20 nacional y 0.26 en 60 años y más) y la dimensión de más peso en los modelos. Las comorbilidades tienen correlaciones bajas pero riesgos altos: la enfermedad renal crónica tiene r = 0.15 y quien la tiene fallece 19.6 veces más.

**Correlación no es causalidad.** El riesgo asociado a la diabetes baja de 9.3 a 2.0 veces al comparar solo a personas de 60 años y más. Buena parte de su asociación con la defunción viene de la edad. Por eso en todos los reportes escribimos «se asocia con» y nunca «provoca».

**Un cubo sirve para entrenar un modelo, pero no para predecir solo.** La regresión logística con el cubo de edad, sexo, comorbilidades, entidad y mes fue el mejor modelo de los dos objetivos (AUC ROC de 0.949 en defunción y 0.886 en hospitalización), a la par de los casos individuales. La tasa de cada celda de ese mismo cubo, leída sola, fue la peor predicción (0.792), porque muchas celdas tienen muy pocos casos.

**El Accuracy engaña con clases desbalanceadas.** Un modelo que dice «nadie fallece» acierta el 98.9 % y no encuentra ninguna defunción. El mejor modelo marca al 11.3 % de los confirmados y ahí están casi 9 de cada 10 defunciones.

**Los LLM sirven para redactar, no para las cifras.** En la P3, la P4 y la P5 comparamos las respuestas de modelos de lenguaje locales contra los datos. En la P5 los tres eligieron mal el mejor modelo y dos leyeron un riesgo de 0.02 % como 2 %. Cada cifra que escriben tiene que revisarse contra las tablas.

**Más infraestructura no siempre es más rápido.** Con 2 millones de registros y una sola laptop, Spark con dos workers tardó lo mismo que con uno, y pandas calculó las correlaciones más rápido. El clúster se justifica cuando los datos ya no caben en un solo proceso.

### Para el proyecto semestral

El proyecto semestral trabaja con los reportes de agua de SACMEX y las solicitudes 0311 de Locatel. De este semestre nos llevamos un flujo que ya probamos de punta a punta: limpiar sin borrar, modelar en estrella, agregar en cubos y entrenar modelos que se puedan explicar. Con datos dispersos, la lección principal es agregar por zona y tiempo y dejar que un modelo combine las celdas, en lugar de leer la tasa de cada celda sola.

---

## Herramientas

Estas son las herramientas que usamos a lo largo de las prácticas:

* **Bases de datos:** PostgreSQL, con DBeaver y pgAdmin como clientes.
* **Python:** pandas, NumPy, Matplotlib y openpyxl para scripts de carga, exportación y gráficas.
* **Procesamiento distribuido:** Apache Spark 3.5 (PySpark y MLlib) en un clúster con Docker Compose.
* **Visualización:** Metabase para los dashboards y draw.io para el diagrama de arquitectura.
* **Modelos de lenguaje locales:** Ollama, con Qwen3, Mistral Nemo y Granite.
* **Control de versiones:** Git y GitHub.

---

## Organización del repositorio

```text
practicas-mineria-de-datos/
│
├── Practica02_Equipo3_MD/   ingesta, limpieza y EDA
├── Practica03_Equipo3_MD/   modelo estrella y ETL
├── Practica04_Equipo3_MD/   lattice de cubos y OLAP
├── Practica05_Equipo3_MD/   Machine Learning sobre cubos con Spark
│
└── README.md
```

Cada carpeta corresponde a una práctica y contiene los archivos necesarios para su desarrollo y documentación. Su README explica cómo correrla desde cero. Los datos crudos, los reportes y las carpetas de entregables para el profesor no se suben (ver `.gitignore`).

---

## Objetivo

Mantener organizadas las prácticas realizadas durante el semestre, documentando el proceso de trabajo y los resultados obtenidos en cada una de las actividades de la Unidad de Aprendizaje de Minería de Datos. Con la Práctica 05 el objetivo se cumplió y el repositorio queda cerrado.

---

**Ciencia de Datos — 5AV1**
**Minería de Datos — 2026**
