# Práctica 5 · Repartición de tareas (Equipo 3)

**Práctica:** Machine Learning sobre cubos de datos
**Base de trabajo:** `covid20a23sedi` (PostgreSQL), modelo estrella `dw` de la P3 y esquema `olap` de la P4 (`olap.v_hechos`, 2,099,997 casos)
**Caso de estudio:** predecir la **defunción** (objetivo principal) y la **hospitalización** (objetivo secundario) de los 882,022 casos confirmados, a partir de datasets construidos con cubos de la lattice.
**Clúster:** Apache Spark 3.5 en Docker Compose (1 master y 2 workers), conectado a PostgreSQL por JDBC.

El contexto completo, las decisiones de diseño y lo que se espera responder están en el [README](README.md).

---

## 1. Resumen

La práctica se divide en dos partes, en el orden del enunciado. La primera prepara los datos, monta Spark y calcula las correlaciones. La segunda transforma los datos, entrena los modelos, los evalúa y los lleva al dashboard y al LLM.

| Persona | Parte | Pasos del enunciado | Peso en la rúbrica |
|---|---|---|---|
| **Persona 1** | Datos, Spark y correlaciones | 0 (clúster), 1, 2, 3 y arquitectura | 10% + 15% + 15% = **40%** |
| **Persona 2** | Modelo, evaluación, dashboard y LLM | 4, 5, 6 y 7 | 15% + 15% + 10% + 10% + 5% = **55%** |
| **Las dos** | Redacción, evidencias, orden y anexos | Documento | **5%** |

Persona 1 tiene menos peso en la rúbrica, pero carga la infraestructura de la que depende todo lo demás: el clúster, la conexión Spark-PostgreSQL, el esquema `ml` y los datasets. También hace el diagrama de arquitectura y la integración del documento.

---

## 2. Reglas generales para las dos

- [ ] No se modifican los esquemas `dw` (P3) ni `olap` (P4). Todo lo nuevo va en el esquema `ml`.
- [ ] En `ml` los datasets son **vistas**. Solo se guardan como tablas los resultados que lee Metabase: correlaciones, métricas de los modelos y riesgo por celda.
- [ ] La partición entrenamiento/prueba se hace **una sola vez**, a nivel caso, por `id_registro` y con semilla 42. Se hace **antes** de agregar cualquier cubo. Todos los modelos se prueban contra el mismo conjunto de prueba.
- [ ] Las claves 97 (no aplica), 98 (se ignora) y 99 (no especificado) nunca se tratan como números. Se pasan a nulo o a su propia categoría, y se dice cuál en el reporte.
- [ ] No se usan como variables las que son consecuencia del desenlace: UCI e intubado en los dos objetivos, y tipo de paciente en el de defunción. Sí entran en las correlaciones, marcadas como tales.
- [ ] Semilla 42 en todo lo aleatorio. Cada tiempo de Spark se reporta junto con el número de workers, de núcleos y de particiones con que se midió.
- [ ] La letalidad se calcula como `sum(defunciones_confirmados) / sum(confirmados)`, igual que en la P4.
- [ ] Al hablar de «años» se recuerda que 2022 es enero a junio de 2022 y 2023 es casi solo enero de 2023.
- [ ] Las contraseñas no van en el código. En el clúster se usa `docker/p5.env` (copia de `p5.env.ejemplo`), que ya ignora el `.gitignore`. En Windows, `PGPASSWORD` o `pgpass`.
- [ ] El encabezado de cada script y de cada SQL dice solo la práctica, el equipo y el paso: `Práctica 05, Equipo 3. Paso N: …`. **No se escribe «Persona 1» ni «Persona 2» en el código.**
- [ ] Cada consulta exploratoria va en un bloque `-- @consulta <nombre>` para exportarla con una copia de `exportar_consultas.py` de la P4.
- [ ] Cada error se anota en `evidencias/bitacora_errores_p5.md` con el formato de siempre: evidencia, causa probable, solución y verificación.
- [ ] Cada captura lleva fecha y un pie que explique qué demuestra.
- [ ] **Nadie corre comandos de git ni de GitHub** (add, commit, push, pull, merge, ramas). Tampoco Claude. Melanie corre todos esos comandos.

### Reglas de redacción del reporte

El reporte solo vive en Drive. Los borradores se pueden preparar en `temp/reporte/`, que no se sube.

- [ ] Registro formal y en **prosa**, con párrafos. Sin viñetas en el cuerpo del texto. Las tablas de resultados sí se permiten.
- [ ] **Frases cortas.** Una idea por oración.
- [ ] **Sin guiones largos ni medios** como puntuación (— o –) y **sin punto y coma**. Se usan el punto, la coma y los paréntesis. Los nombres técnicos conservan su guion (One-Hot, drill-down).
- [ ] Que no suene a texto generado. Nada de frases de relleno como «cabe destacar», «es importante mencionar» o «juega un papel crucial». Sin adjetivos exagerados. Sin repetir la misma idea con otras palabras.
- [ ] Cada afirmación lleva su dato, su tabla o su figura.
- [ ] Se separa siempre lo observado («se observó que…») de lo supuesto («una posible explicación es…»). Ninguna hipótesis se presenta como conclusión.
- [ ] Una correlación nunca se redacta como causa. Se escribe «se asocia con», no «provoca» ni «aumenta el riesgo de».
- [ ] Figuras y tablas numeradas, con pie que explique qué demuestran.

Antes de pegar una sección en el Google Doc, se busca en el texto `—`, `–`, ` - ` y `;`. Deben salir cero.

---

## 3. Persona 1 · Datos, Spark y correlaciones

### Paso 0. Clúster de Spark en Docker
- [x] `docker/docker-compose.yml` con la imagen oficial `apache/spark` 3.5 (Java 17 y Python 3): un `spark-master` y dos `spark-worker`. Los scripts del repositorio se montan como volumen para correrlos con `spark-submit` dentro del contenedor.
- [x] El driver JDBC de PostgreSQL disponible en el clúster. Se agrega en `docker/Dockerfile`, junto con numpy y pandas, que `pyspark.ml` necesita.
- [x] `guias/guia_spark_docker.md`, con el mismo estilo de [guia_metabase.md](../Practica04_Equipo3_MD/guias/guia_metabase.md): instalar y levantar el clúster, cuánta memoria darle a Docker Desktop, abrir PostgreSQL a la red de Docker (`listen_addresses` y una línea en `pg_hba.conf`), conectarse a `host.docker.internal` y apagar todo al terminar.
- [x] `scripts/comun.py`: crea la `SparkSession` y lee de PostgreSQL por JDBC en paralelo (`partitionColumn`, `lowerBound`, `upperBound` y `numPartitions`). La contraseña sale de `docker/p5.env`, que no se sube.
- [x] Prueba de conexión Spark-PostgreSQL: `scripts/prueba_conexion.py` cuenta `olap.v_hechos` desde Spark y debe dar 2,099,997. Corrido el 3 de diciembre de 2026: las tres comprobaciones en OK con 2 executors (`evidencias/spark/prueba_conexion.txt`).
- [x] Capturas con fecha de la Spark UI (`localhost:8080` con los dos workers vivos y `localhost:4040` con el trabajo de la prueba).
- [x] **Avisar a Persona 2 en cuanto el clúster funcione.** Es lo que la desbloquea. *Avisado el 3 de diciembre de 2026: el clúster funciona (prueba de conexión en OK con 2 workers). Los avisos técnicos están al inicio de la sección 4.*

### Paso 1. Caso de estudio y selección de cubos (10%)
- [x] `sql/00_verificar_p4.sql`: el modelo `dw` y la vista `olap.v_hechos` existen y dan los conteos de la P4. Reutiliza [00_verificar_modelo.sql](../Practica04_Equipo3_MD/sql/00_verificar_modelo.sql) con `\ir`, sin copiarlo.
- [x] `sql/01_vistas_ml.sql`: crear el esquema `ml` y la vista `ml.v_casos`. Une `olap.v_hechos` con `dw.dim_comorbilidad` (las 10 banderas) y `dw.dim_paciente` (sexo), y deja solo los casos confirmados. `olap.v_hechos` no trae esas columnas, así que la vista vuelve a `dw.fact_casos_covid` por `id_registro`. También crea `ml.v_entrenamiento`, `ml.v_prueba` y las vistas de los tres cubos.
- [x] `correr_p5.sql`: corre los dos scripts anteriores en orden, se detiene en el primer error y hace 12 comprobaciones. Salida en `evidencias/verificacion/correr_p5.txt` (todas en OK el 3 de diciembre de 2026).
- [x] Justificación del caso de estudio, como en la P1: el problema, por qué los dos objetivos, por qué solo confirmados (conclusión de la P4) y para quién serviría el modelo. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Tabla de variables: cuáles entran, de qué dimensión salen, su tipo y las que se excluyen por ser consecuencia del desenlace. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Datasets analíticos a partir de cubos de la lattice (README, sección 5). Cada uno como vista `ml.ds_<cubo>`. `scripts/datasets.py` los arma otra vez en Spark, los compara con las vistas y los guarda en `datos/` en parquet, también en formato largo con `etiqueta` y `peso`. Corrido el 3 de diciembre de 2026: 0 diferencias entre Spark y SQL (`evidencias/datasets/datasets.txt`).
- [x] La partición entrenamiento/prueba compartida, por hash de `id_registro` con semilla 42, guardada en `datos/particion/`. Conteo de casos y de positivos de cada objetivo en cada parte (`evidencias/datasets/particion.csv` y `conteos.csv`).
- [x] Resultados y conteos en `evidencias/datasets/`. Las consultas de `sql/02_consultas_ml.sql` se exportan con `scripts/exportar_consultas.py`. Los demás archivos salen de `datasets.py`.

### Pasos 2 y 3. Correlaciones en Spark (15% + 15%)
- [x] `scripts/exploracion.py`: exploración previa en Spark (edad por desenlace, prevalencia y riesgo relativo de cada bandera, letalidad por número de comorbilidades y por entidad).
- [x] `scripts/correlaciones.py`: Pearson y Spearman con `pyspark.ml.stat.Correlation` sobre un vector con edad, sexo, las 10 comorbilidades, el número de comorbilidades, neumonía, tipo de paciente, UCI, intubado y defunción (18 variables, 153 pares). Entre dos variables binarias, Pearson es el coeficiente phi, y así se explica en el reporte.
- [x] Al menos los pares del enunciado: edad ↔ defunción, edad ↔ neumonía, obesidad ↔ defunción, diabetes ↔ defunción y edad ↔ tipo de paciente.
- [x] Tres poblaciones, como permite el enunciado: nacional, Ciudad de México y 60 años y más.
- [x] Tabla de tiempos de ejecución: lectura por JDBC, ensamblado del vector y cálculo de la correlación. Se mide con 1 y con 2 workers y con 2, 4 y 8 particiones. Cada corrida se repite tres veces y se reporta la mediana (`scripts/medir_tiempos.ps1`, 50 minutos). Incluye la línea base con pandas en un solo proceso. Resultado: con estos datos, 2 workers no son más rápidos que 1, y pandas es más rápido que Spark.
- [x] Interpretación semiautomática: el script redacta una frase por par con reglas de magnitud (despreciable, débil, moderada o fuerte) y de signo. Después se revisa a mano. El borrador automático y la versión revisada se guardan los dos.
- [x] Mapas de calor de las tres poblaciones, correlación con la defunción y tiempos en `graficas/` (`scripts/graficar_p5.py`).
- [x] Resultados en `evidencias/correlaciones/` y en la tabla `ml.resultados_correlacion` para el dashboard. Validados contra pandas (306 coeficientes, diferencia máxima 0.00005) y contra `corr()` de PostgreSQL (`sql/03_consultas_correlacion.sql`).

### Arquitectura del sistema de Data Mining
- [x] `diagramas/arquitectura.png` con todo el ecosistema usado hasta ahora: los CSV de la Secretaría de Salud, PostgreSQL con sus esquemas (`public`, `dw`, `olap` y `ml`), DBeaver, los scripts de Python, el clúster de Spark en Docker con MLlib, Metabase, Ollama, Drive y GitHub.
- [x] Una flecha por flujo de datos, con lo que viaja por ella (JDBC, parquet, API de Metabase, prompt).
- [x] Guion del diagrama con las cajas, las 16 flechas y el pie de figura: [diagramas/arquitectura_guion.md](diagramas/arquitectura_guion.md). Dibujado como diagrama de despliegue UML con `scripts/diagrama_arquitectura.py`, que genera `arquitectura.png` y `arquitectura.drawio` (editable). Ya está en el Word.

### Redacción de Persona 1
- [x] Portada: nombre de la práctica, autores, grupo 5AV1, fecha, profesor y nombre del proyecto. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Introducción: objetivo de la práctica, relación con las Prácticas 1 a 4, problema de minería de datos del proyecto semestral y justificación del uso de Machine Learning. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Descripción del conjunto de datos: la vista `ml.v_casos`, los datasets de cada cubo y la partición. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Exploración estadística y análisis de correlación, con la tabla de tiempos de Spark. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Arquitectura del sistema de Data Mining. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Anexos: scripts completos, SQL, salidas de Spark y evidencias de ejecución. *En `temp/Reporte_Practica05_Equipo3.docx`.*
- [x] Integración del documento en Drive. *El reporte completo está en Drive con fecha del 6 de diciembre de 2026, con las secciones de las dos personas y los anexos A a G.*

---

## 4. Persona 2 · Modelo, evaluación, dashboard y LLM

### Lo que ya dejó listo Persona 1 (3 de diciembre de 2026)

Antes de empezar, Persona 2 lee estos avisos. Salen de los pasos 1 a 3 y cambian decisiones del modelo.

- **El clúster funciona** (prueba de conexión en OK el 3 de diciembre de 2026, con 2 workers). Para instalar y prenderlo: [guias/guia_instalacion.md](guias/guia_instalacion.md). Cada quien crea su propio `docker/p5.env` con su contraseña (copia de `p5.env.ejemplo`). La contraseña no se pasa por el repositorio.
- **Los datasets están en `datos/`**, en parquet: `particion/`, `d4_caso/` (entrenamiento a nivel caso), `prueba/` (el mismo conjunto para todos los modelos) y los cubos `d1_edad_sexo`, `d2_edad_sexo_comorb` y `d3_edad_sexo_comorb_entidad_mes`. Cada cubo trae `celdas/` y `largo/<objetivo>/` con `etiqueta` y `peso`, listo para `weightCol`. Detalle en [evidencias/datasets/README.md](evidencias/datasets/README.md). Como `datos/` no se sube, se regenera con `datasets.py`.
- **D3 está muy disperso.** El 77 % de sus 39,212 celdas tiene menos de 5 casos (`evidencias/datasets/celdas_por_dataset.csv`). Puede generalizar peor que D2.
- **La tabla `ml.resultados_correlacion` ya existe**, con 918 filas (153 pares × 2 métodos × 3 poblaciones). Es la tarjeta de resultados de correlación del dashboard.
- **No meter juntos el número de comorbilidades y las banderas en la regresión logística.** Se asocian mucho entre sí (r = 0.72 con hipertensión, 0.65 con diabetes y 0.55 con obesidad). El modelo reparte el efecto entre ellas y los coeficientes dejan de leerse bien. Usar uno de los dos enfoques, o los dos en modelos separados.
- **Todas las defunciones de confirmados son de hospitalizados.** La letalidad de los ambulatorios es 0.0 % en las tres poblaciones (`evidencias/correlaciones/exploracion_banderas.csv`). Es otra razón para que el tipo de paciente no entre al modelo de defunción.
- **Las comorbilidades tienen correlación baja pero riesgo alto.** Por ejemplo, la enfermedad renal crónica tiene r = 0.15 con la defunción, pero quien la tiene fallece 19.6 veces más. Sirve para la discusión de la importancia de variables.
- **Los casos incompletos (0.64 %) se excluyeron y tenían más letalidad** (2.0 % contra 1.12 %). Va en las limitaciones.

### Mientras Persona 1 monta el clúster
- [x] Instalar Docker Desktop y levantar el mismo `docker-compose.yml` en cuanto exista. *Los modelos se entrenaron en ese clúster, con 2 workers.*
- [x] Revisar que Metabase de la P4 sigue conectado a `covid20a23sedi`. *El dashboard de la P5 usa la conexión «COVID P4» con el usuario `metabase_lector`.*
- [ ] Escribir el pipeline contra una muestra chica (por ejemplo, 50,000 confirmados exportados a CSV desde DBeaver). Cuando estén los parquet de `datos/`, solo cambia la ruta. *Ya no aplica: el pipeline final corre sobre los parquet de `datos/`.*

### Paso 4. Transformación para Machine Learning (15%)
- [x] `scripts/preparacion.py`: un `Pipeline` de Spark con `StringIndexer` (grupo de edad, entidad y mes), `OneHotEncoder`, `VectorAssembler` y `StandardScaler`. *El sexo ya viene como bandera 0/1, así que entra directo al VectorAssembler.*
- [x] El pipeline se ajusta **solo** con el conjunto de entrenamiento (700,537 casos) y después se aplica a prueba.
- [x] Explicar para qué sirve cada etapa y mostrar cómo queda una fila antes y después. *En `evidencias/modelos/preparacion.txt`.*
- [x] Explicar qué modelos necesitan escalamiento (regresión logística) y cuáles no (árboles). *En `evidencias/modelos/preparacion.txt` y en el reporte.*

### Paso 5. Entrenamiento (15%)
- [x] `scripts/entrenar.py`: regresión logística, árbol de decisión (el método que propusimos en la P1) y random forest con 50 árboles. No se probó GBT.
- [x] Los dos objetivos y cada dataset de cubo: 3 modelos × 2 objetivos × 4 datasets = 24 modelos. Los datasets agregados entrenan con el conteo de la celda como peso (`weightCol`).
- [x] Manejo del desbalance con pesos por clase. En defunción, un positivo pesa 44.84 y un negativo 0.506 (`evidencias/modelos/parametros.csv`).
- [x] Tiempo de entrenamiento de cada modelo en el clúster (`evidencias/modelos/tiempos_entrenamiento.csv`).
- [x] Modelos guardados en `datos/modelos/` (no se suben) y sus parámetros en `evidencias/modelos/`. Las reglas de cada árbol están en `evidencias/modelos/arboles/`.

### Paso 6. Testing y métricas (10%)
- [x] `scripts/evaluar.py`: Accuracy, Precision, Recall, F1, especificidad, AUC ROC y AUC PR de cada modelo sobre los **mismos** 175,840 casos de prueba.
- [x] Matriz de confusión de cada modelo (`evidencias/modelos/matrices_confusion.csv`).
- [x] Línea base «siempre negativo», para mostrar por qué el Accuracy engaña con clases desbalanceadas. *Tiene el mejor Accuracy en defunción (0.989) y Recall de 0. Se agregó otra línea base: la tasa de la celda del cubo, sin modelo.*
- [x] Importancia de variables (árboles) y coeficientes (regresión logística), sumados por dimensión: edad, comorbilidad, espacio, tiempo y sexo.
- [x] Resultados en `evidencias/modelos/` y en las tablas `ml.metricas_modelo` y `ml.riesgo_por_celda` para el dashboard. Validados con PostgreSQL en `sql/04_consultas_modelos.sql` (100 comprobaciones en OK).

### Interpretación y discusión (10%)
- [x] `evidencias/modelos/hallazgos.md`: qué cubo dio el mejor modelo, qué dimensión fue más útil y qué apareció que no se veía en la lattice. *El mejor es la regresión logística con D3 en los dos objetivos (AUC ROC de 0.949 y 0.886). La dimensión más útil es la edad.*
- [x] Separar lo observado de la hipótesis, igual que en los hallazgos de la P4.
- [x] Limitaciones: muestras de origen desconocido, siete meses de datos, sin población de referencia, sin vacunación y sin motivo de ingreso.

### Paso 7. Dashboard e integración con LLM (5%)
- [x] Dashboard «P5 ML COVID» en Metabase, adaptando [metabase_dashboard.py](../Practica04_Equipo3_MD/scripts/metabase_dashboard.py) de la P4.
- [x] Tarjetas: indicadores generales (casos, confirmados, letalidad), matriz de correlación, métricas de los modelos, matriz de confusión, importancia por dimensión y riesgo estimado por grupo de edad y comorbilidad. *13 tarjetas con las 11 preguntas de `sql/metabase/`.*
- [x] Filtros: objetivo, modelo, dataset y entidad. *Y un quinto: la población de las correlaciones.*
- [x] Capturas con fecha en `evidencias/metabase/` y una explicación breve del propósito de cada tarjeta. *14 capturas del 3 de diciembre de 2026.*
- [x] `scripts/llm_modelo.py`, con Ollama y los mismos modelos y opciones que [llm_cubos.py](../Practica04_Equipo3_MD/scripts/llm_cubos.py) de la P4: el LLM recibe la tabla de correlaciones y las métricas y propone una interpretación. En un segundo caso recibe un perfil y la probabilidad que dio el modelo, y la explica en lenguaje simple. *Con qwen3:8b, mistral-nemo:12b y granite4.2:8b.*
- [x] Prompts en `llm/prompts/`, respuestas completas en `llm/respuestas/` y `llm/evaluacion.md` con lo que inventó y lo que sí sirve.

### Redacción de Persona 2
- [x] Construcción del modelo y preparación de datos para Machine Learning.
- [x] Reporte de resultados y evaluación del modelo.
- [x] Dashboard e integración con LLM.
- [x] Conclusiones, con aportes de Persona 1 en las preguntas sobre correlaciones y arquitectura.

---

## 5. Secciones del reporte y responsables

El orden es el del «Formato del documento de entrega» del enunciado.

| Sección | Responsable |
|---|---|
| Portada | Persona 1 |
| Introducción | Persona 1 |
| Desarrollo · Descripción del conjunto de datos | Persona 1 |
| Desarrollo · Exploración estadística y análisis de correlación | Persona 1 |
| Desarrollo · Construcción del modelo | Persona 2 |
| Desarrollo · Preparación de datos para Machine Learning | Persona 2 |
| Reporte de resultados | Persona 2 |
| Evaluación del modelo | Persona 2 |
| Arquitectura del sistema de Data Mining | Persona 1 |
| Conclusiones | Persona 2, con aportes de Persona 1 |
| Anexos e integración | Persona 1 |

### Preguntas guía de las conclusiones
- [x] ¿Qué cubo produjo el mejor modelo? (Persona 2)
- [x] ¿Qué dimensión fue más útil? (Persona 2)
- [x] ¿Qué variables tuvieron mayor correlación? (Persona 1)
- [x] ¿Las correlaciones implican causalidad? (Persona 1)
- [x] ¿Qué descubrimiento no era visible en la lattice? (Las dos)
- [x] ¿Cómo utilizaría este modelo dentro de un sistema de vigilancia epidemiológica? (Persona 2)
- [x] ¿Cómo se conectaría este modelo a una LLM? (Persona 2)

---

## 6. Orden de trabajo

```
FASE 1  ─────────────────────────────────────────────────────────
  Persona 1   Clúster en Docker, guía y prueba Spark-PostgreSQL  ──►  avisa a Persona 2
  Persona 2   Docker y Metabase listos. Pipeline sobre una muestra chica

FASE 2  ─────────────────────────────────────────────────────────
  Persona 1   ml.v_casos, datasets de cubos y partición  ──►  avisa a Persona 2
  Persona 2   Transformaciones (StringIndexer, One-Hot, VectorAssembler, escalamiento)

FASE 3  ─────────────────────────────────────────────────────────
  Persona 1   Correlaciones y tiempos en Spark, diagrama de arquitectura, redacción
  Persona 2   Entrenamiento, métricas, interpretación

FASE 4  ─────────────────────────────────────────────────────────
  Persona 2   Dashboard y LLM
  Las dos     Conclusiones, integración en Drive, ensayo de la revisión en el servidor
```

**Dependencias críticas:**
1. Persona 2 no puede correr nada en el clúster hasta que Persona 1 lo levante. Es el primer entregable de Persona 1.
2. El entrenamiento usa los parquet y la partición de Persona 1. Mientras tanto, Persona 2 trabaja con la muestra chica.
3. El dashboard lee `ml.resultados_correlacion` (Persona 1) y `ml.metricas_modelo` y `ml.riesgo_por_celda` (Persona 2).
4. Las preguntas de causalidad y de variables más correlacionadas usan el análisis de Persona 1.

---

## 7. Revisión en el servidor

El enunciado pide demostrar cinco cosas en clase.

- [ ] Conexión Spark-PostgreSQL: levantar el clúster y correr la prueba de conexión. (Persona 1)
- [ ] Cálculo de correlaciones: correr `correlaciones.py` o mostrar su salida guardada y la Spark UI. (Persona 1)
- [ ] Entrenamiento del modelo: correr `entrenar.py` con un dataset chico o mostrar su salida guardada. (Persona 2)
- [ ] Dashboard funcionando o, si falla, capturas recientes con fecha. (Persona 2)
- [ ] Integración con LLM: correr un prompt en vivo o mostrar las respuestas guardadas. (Persona 2)
- [x] Tener a la mano la ruta del repositorio y de las evidencias, y una copia en `entregables_profesor/`. (Las dos) *Copia armada el 6 de diciembre de 2026, con su propio README.*

---

## 8. Checklist final contra la rúbrica

| Criterio | Peso | Responsable | Listo |
|---|---|---|---|
| Selección y justificación del cubo | 10% | Persona 1 | [x] |
| Uso de Spark y exploración avanzada | 15% | Persona 1 | [x] |
| Correlaciones y análisis estadístico | 15% | Persona 1 | [x] |
| Transformación para Machine Learning | 15% | Persona 2 | [x] |
| Entrenamiento del modelo | 15% | Persona 2 | [x] |
| Evaluación mediante métricas | 10% | Persona 2 | [x] |
| Interpretación y discusión | 10% | Persona 2 | [x] |
| Dashboard e integración con LLM | 5% | Persona 2 | [x] |
| Redacción y evidencias | 5% | Las dos | [x] |
| **Total** | **100%** | | |
