# Práctica 05, Minería de Datos, Equipo 3
## Machine Learning sobre cubos de datos

Esta carpeta guarda el trabajo de la Práctica 5. La repartición entre las dos personas está en [reparticion.md](reparticion.md). El reporte no se sube al repositorio. Solo se pone en Drive, igual que en la P2, la P3 y la P4.

Versión del 6 de diciembre de 2026. **La práctica está terminada.** Persona 1 hizo el clúster de Spark, el esquema `ml`, los datasets a partir de cubos, la exploración, las correlaciones con sus tiempos y el diagrama de arquitectura. Persona 2 hizo la transformación, el entrenamiento de 24 modelos, la evaluación, el dashboard «P5 ML COVID» y la interpretación con LLM. El reporte está en Drive con fecha del 6 de diciembre de 2026, y los anexos para el profesor están reunidos en `entregables_profesor/` (sección 7). El avance de cada casilla está en [reparticion.md](reparticion.md).

Para instalar todo y prender el clúster desde cero: [guias/guia_instalacion.md](guias/guia_instalacion.md).

## 1. De qué se trata

En la P4 construimos una lattice de cubos sobre el modelo de la P3 y la exploramos con operaciones OLAP. Cada cubo resume los casos de COVID desde un conjunto de dimensiones. En la P5 usamos esos cubos como **fuente de datos para Machine Learning**.

La idea central es que un cubo ya es un dataset. Cada celda es una combinación de valores de las dimensiones (por ejemplo, hombre de 60 a 69 años con diabetes en Jalisco). Sus medidas dicen cuántos casos hubo y cuántos murieron o se hospitalizaron. Con eso se puede entrenar un modelo que estime la probabilidad de un desenlace a partir de las dimensiones. Elegir el cubo es elegir qué variables ve el modelo y con qué detalle.

El enunciado exige que los cálculos pesados corran en un **clúster de Apache Spark** y que se reporten sus tiempos. Spark reparte el trabajo entre varios procesos, así que el mismo código sirve para la muestra de 2 millones de casos y para la base nacional completa.

La práctica pide siete cosas:

1. **Seleccionar y justificar** un conjunto de datos a partir de los cubos de la P4, con un caso de estudio como el de la P1.
2. **Calcular correlaciones** en el clúster de Spark, reportar los tiempos e interpretarlas de forma semiautomática.
3. **Transformar** los datos para el entrenamiento con StringIndexer, One-Hot Encoding, VectorAssembler y escalamiento.
4. **Entrenar** uno o más modelos, de preferencia en Python o en Spark.
5. **Probar** los modelos y reportar Accuracy, Precision, Recall y F1.
6. **Incorporar** los resultados al dashboard y conectar el modelo con un LLM.
7. **Diseñar** el diagrama de arquitectura de todo el ecosistema usado hasta ahora.

## 2. De dónde venimos

### Práctica 1: el proyecto semestral

Definimos el proyecto semestral, que trabaja con otros datos: los Reportes de agua de SACMEX y las Solicitudes *0311 de Locatel. Busca medir si las fallas secundarias de la vía pública aumentan cerca de un encharcamiento y poco después de él. Ahí planteamos usar métodos de aprendizaje automático que se puedan explicar, como árboles de decisión. La P5 es la primera práctica donde entrenamos un modelo, así que sirve de ensayo para el proyecto. El caso de estudio se plantea con el mismo formato que en la P1. El documento está en la carpeta compartida de Drive.

### Práctica 2: ingesta, limpieza y exploración

Cargamos los dos archivos de la Secretaría de Salud en PostgreSQL, en la base `covid20a23sedi`. Después de reparar un defecto de formato, convertir los tipos y quitar 1,999,998 registros duplicados, quedó la tabla `covid_historica` con **2,099,997 casos**. Los registros dudosos se marcaron con banderas de calidad y no se borraron. Todo está en [../Practica02_Equipo3_MD/](../Practica02_Equipo3_MD/README.md).

### Práctica 3: modelo multidimensional y ETL

Diseñamos un esquema estrella en el esquema `dw`. La tabla de hechos `dw.fact_casos_covid` tiene una fila por caso y se une con 12 dimensiones. Para la P5 importan sobre todo `dim_comorbilidad` (diabetes, EPOC, asma, inmunosupresión, hipertensión, otra, cardiovascular, obesidad, renal crónica y tabaquismo), `dim_paciente` (sexo y embarazo), `dim_edad`, `dim_ubicacion` y `dim_atencion`. Todo está en [../Practica03_Equipo3_MD/](../Practica03_Equipo3_MD/README.md).

### Práctica 4: lattice de cubos y exploración OLAP

Creamos el esquema `olap` con la vista `olap.v_hechos` y un script recursivo que genera los 2ⁿ cubos de la lattice (8 con n = 3 y 32 con n = 5). Exploramos un cubo por nivel, armamos un dashboard en Metabase y comparamos nuestras hipótesis con las de tres LLM locales. Todo está en [../Practica04_Equipo3_MD/](../Practica04_Equipo3_MD/README.md).

Tres resultados de la P4 guían la P5:

- De los 2,099,997 casos, **882,022 se confirmaron** y la **letalidad entre confirmados es de 1.126 %**.
- La categoría «hospitalizado» incluye a personas sin COVID confirmado. Después de la ola, el 90 % de los hospitalizados no lo tenía. Por eso, un modelo sobre hospitalización tiene que usar solo los casos confirmados.
- La conclusión de la P4 decía que la lattice es una «fábrica de variables» y que el cubo tipo de paciente por edad da las tasas base de un modelo de riesgo. La P5 pone a prueba esa idea.

## 3. Qué nos da la Práctica 5

En la P4 los cubos servían para mirar. En la P5 sirven para predecir. El camino completo queda así: datos crudos (P2), modelo estrella (P3), cubos (P4), dataset de entrenamiento, modelo y dashboard (P5).

La P5 también deja tres cosas útiles para el proyecto semestral:

- Un **clúster de Spark** que cualquiera del equipo levanta con un comando.
- Un **pipeline de ML** (preparación, entrenamiento y evaluación) que se puede reutilizar con los datos de SACMEX y Locatel.
- Una forma de **comparar cubos** como fuentes de un modelo. Sirve para decidir con qué nivel de detalle conviene trabajar.

## 4. Qué esperamos encontrar

Lo que sigue son ideas para guiar el trabajo. Son hipótesis y no conclusiones. Cada una se confirma o se descarta con los datos.

- **La edad será la variable con mayor correlación** con la defunción y con la hospitalización. En la P4, la letalidad de los hospitalizados pasó de 4.1 % entre los menores de 18 años a 46.7 % entre los de 60 y más.
- **Las comorbilidades tendrán correlaciones bajas, pero sí ayudarán al modelo.** Una variable binaria poco frecuente da un coeficiente de Pearson pequeño aunque el riesgo de quien la tiene sea mucho mayor.
- **El Accuracy va a engañar.** Un modelo que diga «no muere» para todos acierta cerca del 98.9 % en defunción. Por eso importan más el Recall, la Precision y el F1.
- **La entidad pesará más para la hospitalización que para la defunción.** En la P4, la Ciudad de México tuvo muchos casos y poca hospitalización. Eso parece venir de cómo se atiende y se registra, no de la gravedad.
- **Los cubos agregados darán modelos casi tan buenos como los casos individuales.** Si las variables son pocas y categóricas, la celda del cubo guarda toda la información que el modelo necesita.

### Lo que se encontró

Con la exploración y las correlaciones ([interpretacion_revisada.md](evidencias/correlaciones/interpretacion_revisada.md)) y con los modelos ([hallazgos.md](evidencias/modelos/hallazgos.md)):

- **Primera hipótesis: se cumple en parte.** La edad es el antecedente más asociado con la defunción (r = 0.20 nacional y 0.26 en 60 y más). Para la hospitalización, el número de comorbilidades (r = 0.24) queda un poco arriba de la edad (r = 0.22). En los modelos, la edad es la dimensión de más peso en los dos objetivos.
- **Segunda hipótesis: se cumple.** La enfermedad renal crónica tiene r = 0.15 con la defunción, pero quien la tiene fallece 19.6 veces más. Al pasar de D1 a D2, las comorbilidades suben el AUC ROC de la regresión logística de 0.912 a 0.938 en defunción y de 0.813 a 0.851 en hospitalización ([comparacion_cubos.csv](evidencias/modelos/comparacion_cubos.csv)).
- **Tercera hipótesis: se cumple.** «Siempre negativo» tiene el mejor Accuracy en defunción (0.989) y Recall de 0. El mejor modelo tiene Accuracy de 0.895 y Recall de 0.882.
- **Cuarta hipótesis: se cumple.** Al pasar de D2 a D3, la entidad y el mes suben el AUC ROC de la regresión logística de 0.851 a 0.886 en hospitalización y solo de 0.938 a 0.949 en defunción.
- **Quinta hipótesis: se cumple, con una condición.** La regresión logística con el cubo D3 es el mejor modelo de los dos objetivos (AUC ROC de 0.949 en defunción y 0.886 en hospitalización). Empata con los casos individuales de D4 en defunción (0.946) y los supera en hospitalización. La condición es usar un modelo: la tasa de la celda de D3, leída sola, fue la peor predicción (0.792), porque el 46.9 % de las defunciones de prueba cae en celdas con menos de 5 casos de entrenamiento o que no existen en él.
- **Spark no fue más rápido que un solo proceso.** Con estos datos y en una sola laptop, dos workers tardaron lo mismo que uno, y pandas calculó las correlaciones mucho más rápido. La sección 6 ya anticipaba esa posibilidad.

## 5. Caso de estudio y decisiones

### Población y objetivos

Se usan solo los **casos confirmados** (882,022). Se entrenan modelos para dos objetivos con el mismo pipeline.

| Objetivo | Pregunta | Positivos | Para qué serviría |
|---|---|---|---|
| Defunción (principal) | ¿El caso confirmado fallece? | 1.126 % (letalidad de la P4) | Identificar perfiles de alto riesgo para seguimiento prioritario |
| Hospitalización (secundario) | ¿El caso confirmado se hospitaliza? | 3.3 % (3.278 % en entrenamiento y 3.322 % en prueba) | Anticipar la carga hospitalaria a partir de quién se contagia |

El enunciado permite filtrar por edad o por ciudad para no trabajar con todos los registros. Las correlaciones se calculan para el país, para la Ciudad de México y para los de 60 años y más.

### Variables

Solo entran variables que se conocen cuando el caso llega a la unidad médica.

| Variable | De dónde sale | Tipo | Uso |
|---|---|---|---|
| Edad en años y grupo de edad | `olap.v_hechos` (`dim_edad`) | numérica y categórica | modelo y correlación |
| Sexo | `dw.dim_paciente` | categórica | modelo y correlación |
| Diabetes, EPOC, asma, inmunosupresión, hipertensión, otra, cardiovascular, obesidad, renal crónica y tabaquismo | `dw.dim_comorbilidad` | binarias (98 = se ignora) | modelo y correlación |
| Número de comorbilidades | `dw.dim_comorbilidad` | numérica | modelo |
| Entidad de residencia | `olap.v_hechos` (`dim_ubicacion`) | categórica | modelo |
| Mes de inicio de síntomas | `olap.v_hechos` (`dim_tiempo`) | categórica | modelo |
| Neumonía | `olap.v_hechos` (`dim_atencion`) | binaria | correlación. En el modelo solo como variante, porque se diagnostica en la atención |
| Tipo de paciente | `olap.v_hechos` (`dim_atencion`) | binaria | correlación y objetivo secundario. No entra al modelo de defunción |
| UCI e intubado | `olap.v_hechos` (`dim_atencion`) | binarias | solo correlación. Son consecuencia de la gravedad y filtrarían la respuesta al modelo |

### Datasets a partir de cubos

Cada dataset sale de un cubo de la lattice, con más dimensiones conforme se baja de nivel. Los datasets agregados tienen una fila por celda y entrenan con el conteo de la celda como peso. Así, una tabla de unos miles de filas representa a los 882,022 casos.

| Dataset | Cubo de origen | Filas aproximadas | Qué prueba |
|---|---|---|---|
| D1 | grupo de edad decenal × sexo | decenas | Cuánto se predice solo con la edad y el sexo |
| D2 | D1 × comorbilidades | miles | Cuánto agregan las comorbilidades |
| D3 | D2 × entidad × mes | cientos de miles | Cuánto agregan el espacio y el tiempo |
| D4 | nivel caso, sin agregar | 882,022 | El techo: el modelo ve cada caso con su edad exacta |

Para que la comparación sea justa, la partición entrenamiento/prueba se hace a nivel caso **antes** de agregar. Los cubos se arman solo con los casos de entrenamiento. Todos los modelos se prueban contra los mismos casos de prueba. Con eso se responde «¿qué cubo produjo el mejor modelo?».

### Modelos y métricas

- **Regresión logística.** Es la línea base y sus coeficientes se pueden leer. Necesita escalamiento.
- **Árbol de decisión.** Es el método que propusimos en la P1 y sus reglas se pueden explicar.
- **Random forest** con 50 árboles. Para ver si un modelo más complejo mejora lo suficiente. No se probó GBT.
- Los hiperparámetros son fijos e iguales para los cuatro datasets, para que la comparación entre cubos sea justa.
- El desbalance se maneja con pesos por clase. Cada fila pesa los casos que representa por el peso balanceado de su clase.
- Se reportan Accuracy, Precision, Recall, F1, AUC y la matriz de confusión, siempre junto a la línea base «siempre negativo».

### Clúster de Spark

Apache Spark 3.5 en **Docker Compose**, con la imagen oficial `apache/spark`: un master y dos workers. Lo elegimos por tres razones. No hay que instalar Java en Windows, y así no choca con el Java 21 que usa Metabase. Es un clúster real, así que se pueden comparar tiempos con 1 y con 2 workers. Y las dos personas levantan exactamente lo mismo con un solo comando.

Spark lee PostgreSQL del equipo anfitrión por JDBC, en `host.docker.internal`. Los scripts del repositorio se montan en el contenedor y se corren con `spark-submit`.

### No tocamos el modelo de la P3 ni la lattice de la P4

Los esquemas `dw` y `olap` se usan tal como quedaron. Lo que la P5 necesita va en un esquema nuevo, `ml`:

- `ml.v_casos` es una **vista** con los casos confirmados, los atributos de `olap.v_hechos`, las comorbilidades y el sexo.
- `ml.ds_<cubo>` son **vistas** con cada dataset agregado.
- `ml.resultados_correlacion`, `ml.metricas_modelo` y `ml.riesgo_por_celda` son **tablas** con los resultados de Spark. Son las únicas tablas del esquema y existen para que Metabase las lea rápido.

## 6. Qué se espera que respondamos

Esta sección explica qué tenemos que poder contestar, tanto en el reporte como en la revisión en el servidor. En el reporte va la misma explicación, ya con nuestros resultados.

**El caso de estudio.** Qué problema resuelve el modelo, para quién y por qué con Machine Learning y no con una consulta. Por qué elegimos esos cubos y esas variables.

**Spark.** Qué es un master, un worker, un executor y una partición. Cómo lee Spark de PostgreSQL. Qué tiempos medimos y qué cambió al pasar de 1 a 2 workers. Con 2 millones de filas, puede que Spark no sea más rápido que pandas. Si pasa, hay que decirlo y explicar por qué (el costo de repartir el trabajo pesa más que el cálculo).

**Las correlaciones.** Pearson mide qué tan bien se ajusta una relación a una línea recta. Va de -1 a 1. Entre dos variables binarias es el coeficiente phi. Spearman usa rangos y no supone una relación lineal. Hay que decir qué pares tuvieron la correlación más alta y por qué una correlación baja no significa que la variable no sirva.

**Correlación no es causalidad.** Que dos variables se muevan juntas no prueba que una cause la otra. Puede haber una tercera variable detrás. La edad, por ejemplo, se asocia con la diabetes y con la defunción a la vez.

**Las transformaciones.** StringIndexer convierte una categoría de texto en un número. One-Hot Encoding convierte ese número en un vector de ceros y unos, para que el modelo no crea que «Jalisco = 14» es mayor que «Colima = 6». VectorAssembler junta todas las columnas en el vector que Spark necesita. El escalamiento pone las variables numéricas en la misma escala. Todo se ajusta solo con los datos de entrenamiento.

**Las métricas.** Accuracy es la proporción de aciertos. Precision dice, de los que el modelo marcó como positivos, cuántos lo eran. Recall dice, de los positivos reales, cuántos encontró. F1 combina las dos. Con clases desbalanceadas, Accuracy no basta. Hay que explicar qué error cuesta más en vigilancia epidemiológica: dejar ir a un paciente de alto riesgo (falso negativo) o dar seguimiento a uno que no lo necesitaba (falso positivo).

**El dashboard.** Qué muestra cada tarjeta y para quién sirve.

**El LLM.** Cómo se le pasan los resultados del modelo y qué hace bien o mal al interpretarlos. Igual que en la P4, cada cifra de su respuesta se revisa contra los datos.

**La arquitectura.** Todas las piezas usadas desde la P2 y cómo viajan los datos de una a otra.

**Las conclusiones.** Respondemos las preguntas guía del enunciado. ¿Qué cubo produjo el mejor modelo? ¿Qué dimensión fue más útil? ¿Qué variables tuvieron mayor correlación? ¿Las correlaciones implican causalidad? ¿Qué descubrimiento no era visible en la lattice? ¿Cómo usaríamos este modelo dentro de un sistema de vigilancia epidemiológica? ¿Cómo se conectaría este modelo a un LLM?

## 7. Estructura de la carpeta

```
Practica05_Equipo3_MD/
├── README.md                este archivo
├── reparticion.md           quién hace qué, fases y checklist contra la rúbrica
├── correr_p5.sql            verifica el modelo de la P3 y la P4 y crea el esquema ml
├── docker/
│   ├── Dockerfile           imagen apache/spark 3.5.3 + driver JDBC de PostgreSQL + numpy y pandas
│   ├── docker-compose.yml   clúster de Spark: 1 master y 2 workers
│   ├── spark-defaults.conf  memoria y núcleos del driver y de los executors
│   └── p5.env.ejemplo       variables de conexión (la copia p5.env con la contraseña no se sube)
├── guias/
│   ├── guia_instalacion.md  qué tener instalado, cómo cargar y prender el clúster y el orden completo
│   └── guia_spark_docker.md referencia del clúster: contenedores, capturas y problemas de conexión
├── sql/
│   ├── 00_verificar_p4.sql       comprobaciones de dw y olap (no cambia nada)
│   ├── 01_vistas_ml.sql          esquema ml, vista ml.v_casos y vistas ml.ds_<cubo>
│   ├── 02_consultas_ml.sql       calidad de los confirmados, partición y celdas (evidencias)
│   ├── 03_consultas_correlacion.sql  comprobación de tres coeficientes de Spark con corr()
│   ├── 04_consultas_modelos.sql  100 comprobaciones de las tablas de los modelos y cifras de hallazgos.md
│   └── metabase/                 las 11 preguntas SQL del dashboard
├── scripts/
│   ├── comun.py                  SparkSession, lectura y escritura por JDBC y cronómetro
│   ├── prueba_conexion.py        Spark lee olap.v_hechos y compara con la P4
│   ├── datasets.py               cubos de la lattice a parquet y partición entrenamiento/prueba
│   ├── exploracion.py            exploración estadística en Spark (edad, banderas, entidades)
│   ├── correlaciones.py          Pearson y Spearman en Spark, tiempos e interpretación semiautomática
│   ├── correlaciones_pandas.py   línea base sin clúster y validación de los coeficientes
│   ├── medir_tiempos.ps1         experimento de tiempos con 1 y 2 workers
│   ├── resumir_tiempos.py        medianas del experimento
│   ├── graficar_p5.py            mapas de calor y gráfica de tiempos (con el estilo de la P4)
│   ├── diagrama_arquitectura.py  diagrama de despliegue (PNG y draw.io)
│   ├── preparacion.py            StringIndexer, OneHotEncoder, VectorAssembler y StandardScaler
│   ├── entrenar.py               regresión logística, árbol de decisión y random forest (24 modelos)
│   ├── evaluar.py                métricas, matrices de confusión, líneas base, importancia, ROC y calibración
│   ├── graficar_modelos.py       las seis figuras de los modelos
│   ├── exportar_consultas.py     copia del de la P4
│   ├── metabase_dashboard.py     arma el dashboard «P5 ML COVID»
│   └── llm_modelo.py             interpretación de correlaciones y predicciones con Ollama
├── diagramas/
│   ├── arquitectura_guion.md     cajas, flechas y pie del diagrama de arquitectura
│   └── arquitectura.png y .drawio  diagrama de despliegue UML (lo genera scripts/diagrama_arquitectura.py)
├── evidencias/
│   ├── verificacion/             salida de correr_p5.sql
│   ├── spark/                    prueba de conexión y capturas de la Spark UI
│   ├── datasets/                 conteos de cada dataset y de la partición
│   ├── correlaciones/            exploración, coeficientes, tiempos, validaciones e interpretación
│   ├── modelos/                  preparación, parámetros, métricas, matrices de confusión, validaciones y hallazgos.md
│   ├── metabase/                 14 capturas del dashboard con fecha y su README
│   └── bitacora_errores_p5.md
├── llm/                          prompts/, respuestas/ de tres modelos locales, evaluacion.md y README
├── datos/                        (no se sube) parquet de los datasets, partición y modelos
├── graficas/                     (no se sube)
├── entregables_profesor/         (no se sube) copia de los anexos para el profesor, con su propio README
└── temp/                         (no se sube) enunciado, prácticas anteriores y el reporte en Word
```

## 8. Cómo correrlo

Se necesita lo mismo que en la P4 (PostgreSQL 15 o posterior, la base `covid20a23sedi` con `dw` y `olap`, y psql) más Docker Desktop. Si `olap` no existe, primero se corre `correr_p4.sql` de la P4 (sección 8 de su [README](../Practica04_Equipo3_MD/README.md)).

Qué tener instalado y qué debe tener la base antes de empezar: [guias/guia_instalacion.md](guias/guia_instalacion.md). Los problemas comunes del clúster: [guias/guia_spark_docker.md](guias/guia_spark_docker.md). En Windows, con PowerShell, parados en `Practica05_Equipo3_MD`:

```powershell
Copy-Item docker\p5.env.ejemplo docker\p5.env                          # una sola vez, y escribir la contraseña
docker compose -f docker/docker-compose.yml build                       # una sola vez (o al cambiar el Dockerfile)
docker compose -f docker/docker-compose.yml up -d                       # Spark UI en localhost:8080
docker exec spark-master spark-submit /opt/p5/scripts/prueba_conexion.py
```

Después se crea el esquema `ml` y se arman los datasets (Fase 2). `correr_p5.sql` tarda unos dos minutos y `datasets.py` unos siete.

```powershell
$env:PGCLIENTENCODING = "UTF8"
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
& $psql -q -h localhost -U postgres -d covid20a23sedi -f correr_p5.sql 2>&1 | Out-File -Encoding utf8 evidencias/verificacion/correr_p5.txt
python scripts/exportar_consultas.py sql/02_consultas_ml.sql datasets    # calidad, partición y celdas
docker exec spark-master spark-submit /opt/p5/scripts/datasets.py         # parquet de los datasets y la partición
```

Exploración y correlaciones (Fase 3). El experimento de tiempos tarda unos 50 minutos y no conviene usar la base mientras corre.

```powershell
docker exec spark-master spark-submit /opt/p5/scripts/exploracion.py
docker exec spark-master spark-submit /opt/p5/scripts/correlaciones.py     # también escribe ml.resultados_correlacion
powershell -ExecutionPolicy Bypass -File scripts/medir_tiempos.ps1          # 1 y 2 workers, pandas y medianas
python scripts/exportar_consultas.py sql/03_consultas_correlacion.sql correlaciones
python scripts/graficar_p5.py                                              # figuras en graficas/
```

Transformación, entrenamiento y evaluación (pasos 4 a 6). Con 2 workers tardan unos 23 s, 2 min y 1 min. Detalle en [evidencias/modelos/README.md](evidencias/modelos/README.md).

```powershell
docker exec spark-master spark-submit /opt/p5/scripts/preparacion.py
docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py        # 24 modelos en datos/modelos/
docker exec spark-master spark-submit /opt/p5/scripts/evaluar.py         # también escribe ml.metricas_modelo y ml.riesgo_por_celda
python scripts/exportar_consultas.py sql/04_consultas_modelos.sql modelos
python scripts/graficar_modelos.py                                       # figuras en graficas/
```

Para la revisión en el servidor basta un dataset y un objetivo, que entrena en segundos. `evaluar.py` no reescribe las evidencias ni las tablas si faltan modelos.

```powershell
docker exec spark-master spark-submit /opt/p5/scripts/entrenar.py --datasets d1_edad_sexo --objetivos defuncion
docker exec spark-master spark-submit /opt/p5/scripts/evaluar.py
```

Dashboard y LLM (paso 7). Metabase tiene que estar encendido ([guia_metabase.md](../Practica04_Equipo3_MD/guias/guia_metabase.md) de la P4) y Ollama también (`ollama serve`). Detalle en [evidencias/metabase/README.md](evidencias/metabase/README.md) y [llm/README.md](llm/README.md).

```powershell
$env:MB_USUARIO = "su correo de Metabase"
$env:MB_CONTRASENA = "su contraseña de Metabase"
python scripts/metabase_dashboard.py                                     # dashboard «P5 ML COVID»
python scripts/llm_modelo.py preparar
python scripts/llm_modelo.py ejecutar qwen3:8b mistral-nemo:12b granite4.2:8b
docker compose -f docker/docker-compose.yml down                         # apaga el clúster
```

Las contraseñas no van en el código. En el clúster salen de `docker/p5.env`. En Windows, psql las toma de `PGPASSWORD` o de `pgpass`.

## 9. Qué no se sube

- El reporte y cualquier `.docx`. Van en Drive. El Word de trabajo está en `temp/Reporte_Practica05_Equipo3.docx`.
- `temp/`, `graficas/` y `entregables_profesor/`. Ya están en el `.gitignore` de la raíz.
- `datos/` (parquet y modelos entrenados). Ya está en el `.gitignore`.
- `docker/p5.env` y cualquier otro `.env` con contraseñas. Los cubre el patrón `*.env`. El ejemplo `p5.env.ejemplo` sí se sube, sin contraseña.

