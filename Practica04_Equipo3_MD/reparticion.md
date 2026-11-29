# Práctica 4 · Repartición de tareas (Equipo 3)

**Práctica:** Lattice de cubos de datos y exploración OLAP
**Base de trabajo:** `covid20a23sedi` (PostgreSQL), modelo estrella `dw` de la P3 (`dw.fact_casos_covid` y 12 dimensiones, 2,099,997 casos)
**Lattice:** n = 3 dimensiones (tema = tipo de paciente, espacio = municipio → entidad → país, tiempo = fecha de síntomas), 2³ = 8 cubos. También se corre con n = 5 (32 cubos).

El contexto completo, las decisiones de diseño y lo que se espera responder están en el [README](README.md).

---

## 1. Resumen

La práctica se divide en dos partes, en el orden del enunciado. La primera construye la lattice. La segunda la explora y la interpreta.

| Persona | Parte | Pasos del enunciado | Peso en la rúbrica |
|---|---|---|---|
| **Persona 1** | Construcción de la lattice | 1, 2, 3, 4, 7 y 9 | 10% + 20% + 15% = **45%** |
| **Persona 2** | Exploración, dashboard e interpretación | 5, 6, 8, 10 y 11 | 20% + 15% + 15% = **50%** |
| **Las dos** | Redacción, evidencias, orden y anexos | Documento | **5%** |

---

## 2. Reglas generales para las dos

- [ ] No se modifica el esquema `dw` de la P3. Todo lo nuevo va en el esquema `olap` como **vistas**, nunca como tablas.
- [ ] Ningún cubo se materializa como tabla física. Se generan como SQL o como vistas.
- [ ] Las medidas no aditivas (promedios, desviación y letalidad) se recalculan desde los hechos. Nunca se suman.
- [ ] La letalidad se calcula como `sum(defunciones * confirmados) / sum(confirmados)`, igual que en la P3.
- [ ] Al hablar de «años» se recuerda que 2022 es enero a junio de 2022 y 2023 es casi solo enero de 2023.
- [ ] Las contraseñas no van en el código. Se usa `PGPASSWORD` o `pgpass`.
- [ ] Cada consulta exploratoria va en un bloque `-- @consulta <nombre>` para exportarla con `scripts/exportar_consultas.py` (copia del de la P3, bitácora, error 3).
- [ ] Cada error se anota en `evidencias/bitacora_errores_p4.md` con el formato de siempre: evidencia, causa probable, solución y verificación.
- [ ] Cada captura lleva fecha y un pie que explique qué demuestra.
- [ ] Nadie sube cambios al repositorio por su cuenta. Melanie corre todos los comandos de git.

### Reglas de redacción del reporte

El reporte solo vive en Drive. Los borradores se pueden preparar en `temp/reporte/`, que no se sube.

- [ ] Registro formal y en **prosa**, con párrafos. Sin viñetas en el cuerpo del texto. Las tablas de resultados sí se permiten.
- [ ] **Frases cortas.** Una idea por oración.
- [ ] **Sin guiones largos ni medios** como puntuación (— o –) y **sin punto y coma**. Se usan el punto, la coma y los paréntesis. Los nombres técnicos conservan su guion (drill-down, roll-up).
- [ ] Que no suene a texto generado. Nada de frases de relleno como «cabe destacar», «es importante mencionar» o «juega un papel crucial». Sin adjetivos exagerados. Sin repetir la misma idea con otras palabras.
- [ ] Cada afirmación lleva su dato, su tabla o su figura.
- [ ] Se separa siempre lo observado («se observó que…») de lo supuesto («una posible explicación es…»). Ninguna hipótesis se presenta como conclusión.
- [ ] Figuras y tablas numeradas, con pie que explique qué demuestran.

Antes de pegar una sección en el Google Doc, se busca en el texto `—`, `–`, ` - ` y `;`. Deben salir cero.

---

## 3. Persona 1 · Construcción de la lattice

### Paso 1. Verificar que el modelo de la P3 está cargado (10%)
- [x] `sql/00_verificar_modelo.sql`: conteo de hechos (2,099,997), cero llaves huérfanas y filas de cada dimensión. Se pueden reutilizar las consultas de [08_validacion.sql](../Practica03_Equipo3_MD/sql/08_validacion.sql).
- [x] `sql/01_vista_olap.sql`: crear el esquema `olap` y la vista `olap.v_hechos`. Une `dw.fact_casos_covid` con `dim_tiempo` (rol de fecha de síntomas), `dim_ubicacion`, `dim_atencion`, `dim_edad`, `dim_diagnostico` y `dim_calidad`. Expone los atributos de las jerarquías, las medidas y las medidas derivadas `negativos` y `defunciones_confirmados`.
- [x] `correr_p4.sql`: corre los dos scripts anteriores en orden y se detiene en el primer error.
- [ ] Captura de la verificación. (La salida en texto ya está en `evidencias/verificacion/correr_p4.txt`. Falta la captura de pantalla para el reporte.)
- [ ] **Avisar a Persona 2 en cuanto `olap.v_hechos` exista.** Es lo que la desbloquea.

### Paso 2. Calcular el total de cubos
- [x] Tabla con 2ⁿ y los cubos por nivel, C(n, k), para n = 3 y n = 5.
- [x] Conteo de cuboides con jerarquías: producto de (niveles + 1). Con tiempo (4), espacio (3) y tema (1) salen 5 × 4 × 2 = 40.

### Paso 4. Script recursivo (20%)
- [x] `scripts/lattice.py` recibe una lista de dimensiones (nombre, columna y nivel de jerarquía).
- [x] Función **recursiva** `subconjuntos(dims, i, actual)`. En cada paso decide si incluye o no la dimensión `i`. Al llegar al final regresa el subconjunto. Así genera los 2ⁿ cubos.
- [x] Por cada subconjunto genera el SQL del cubo: `SELECT <dimensiones>, COUNT(*), SUM(...), AVG/MIN/MAX/STDDEV(...) FROM olap.v_hechos GROUP BY <dimensiones>`. El cubo de nivel 0 no lleva `GROUP BY`.
- [x] Imprime los cubos agrupados por nivel (0D, 1D, 2D, 3D…).
- [x] Opciones: `--n5` (cinco dimensiones), `--vistas` (crea `olap.cubo_<dimensiones>` como vista) y `--ejecutar` (cuenta las filas de cada cubo con `psql --csv`).
- [x] Salida guardada en `evidencias/lattice/`.

### Paso 3. Diagrama de la lattice (15%)
- [x] `diagramas/lattice.png`, hecho con `scripts/diagrama_lattice.py` o a mano.
- [x] Muestra el nivel 0 arriba y el cubo 3D abajo, con las líneas entre cubos vecinos.
- [x] Indica cuántos cubos hay en cada nivel y el total.
- [x] Muestra algunos cubos de la versión con n = 5 y explica que no se dibujan todos.

### Paso 7. Exportar las consultas generadas
- [x] SQL de los cubos seleccionados en `sql/cubos/`, al menos los que explora Persona 2.
- [x] Poder abrirlos en la revisión en el servidor.

### Paso 9. Costo de generar todos los cubos
- [x] Filas reales de cada cubo (el `count(*)` de su `GROUP BY`).
- [x] Espacio de un cubo de prueba con una tabla temporal y `pg_total_relation_size`. Con eso se estima el espacio de todos.
- [x] Tiempo de cálculo de cada cubo y de `GROUP BY CUBE(...)`, que calcula los 2ⁿ de una sola vez.
- [x] Qué cubos conviene materializar (pequeños y muy consultados) y cuáles no (el 3D con día y municipio, por ejemplo).
- [x] Resultados en `evidencias/costo/`.

### Redacción de Persona 1
- [ ] Portada: nombre de la práctica, autores, grupo 5AV1, fecha, profesor y nombre del proyecto.
- [x] Introducción: problema de análisis, datos de COVID de la P2, modelo heredado de la P3 y para qué sirve la lattice. (Borrador en `temp/reporte/01_introduccion.md`.)
- [x] Descripción del modelo base: dimensiones, jerarquías, tabla de hechos, medidas y la vista `olap.v_hechos`. (Borrador en `temp/reporte/02_modelo_base.md`, falta pegarlo en Drive.)
- [x] Script recursivo: el algoritmo en prosa, el código, la salida y los cubos por nivel. (Borrador en `temp/reporte/03_script_recursivo.md`.)
- [x] Diagrama de la lattice con su conteo. (Borrador en `temp/reporte/04_diagrama_lattice.md`.)
- [x] Costo de generar todos los cubos. (Borrador en `temp/reporte/05_costo.md`.)
- [ ] Anexos: scripts completos, SQL de los cubos y evidencias de ejecución. (Lista de archivos en `temp/reporte/11_anexos.md`, falta pegarlos.)
- [ ] Integración del documento en Drive.

---

## 4. Persona 2 · Exploración, dashboard e interpretación

### Mientras Persona 1 crea `olap.v_hechos`
- [x] Instalar Metabase y conectarlo a `covid20a23sedi` con la [guía](guias/guia_metabase.md). (Metabase 0.65.6 con Java 21, usuario `metabase_lector`.)
- [x] Revisar `x24_rollup_tiempo`, `x25_rollup_espacio` y `x26` en [10_exploracion.sql](../Practica03_Equipo3_MD/sql/10_exploracion.sql). Ya resuelven parte del roll-up. (Se retomaron en `o09`, `o13` y `o16`, ahora sobre las vistas de la lattice.)

### Pasos 5 y 6. Exploración OLAP de un cubo por nivel (20%)

Las consultas van en `sql/olap/`, un archivo por nivel. Los resultados se exportan a `evidencias/olap/`.

| Nivel | Cubo | Operaciones OLAP |
|---|---|---|
| 0D | Total de casos | Agregación total: COUNT, confirmados, defunciones, letalidad, AVG, MIN, MAX y STDDEV de edad |
| 1D | Tipo de paciente | Slice en HOSPITALIZADO |
| 1D | Mes | Roll-up mes → trimestre → año |
| 2D | Municipio × tipo de paciente | Dice en HOSPITALIZADO y alcaldías seleccionadas (Iztapalapa, Gustavo A. Madero). Roll-up municipio → entidad |
| 2D | Tipo de paciente × tiempo | Drill-down año → mes → día. Slice por tipo de paciente |
| 3D | Tipo de paciente × municipio × mes | Dice en municipios y meses (por ejemplo, enero a marzo de 2022). Drill-down y roll-up en espacio y tiempo |

- [x] `sql/olap/0D_total.sql`
- [x] `sql/olap/1D_tipo_paciente_y_mes.sql`
- [x] `sql/olap/2D_municipio_tipo_paciente.sql`
- [x] `sql/olap/2D_tipo_paciente_tiempo.sql`
- [x] `sql/olap/3D_tipo_paciente_municipio_mes.sql`
- [x] `sql/olap/hipotesis.sql`: contraste de las hipótesis con atributos del modelo de la P3 que no están en la lattice (sector, USMER, tipo de prueba, fecha de ingreso).
- [x] Una gráfica por cubo en `graficas/`. (`scripts/graficar_p4.py`, 9 figuras: el esquema de las cuatro operaciones y 8 de datos.)
- [x] Poder explicar de viva voz un drill-down, un roll-up, un slice y un dice. (Un ejemplo de cada uno, con sus cifras, en `evidencias/olap/hallazgos.md`.)

### Paso 8. Dashboard en Metabase (15%)
- [x] Gráfica 1: tendencia temporal (casos por semana epidemiológica o por mes).
- [x] Gráfica 2: casos por municipio.
- [x] Gráfica 3: tipo de paciente × tiempo, en barras agrupadas, línea o heatmap. (Línea, cada serie escalada a su máximo.)
- [x] Gráfica 4: el cubo 3D (tipo de paciente × municipio × mes) como tabla dinámica o heatmap. (Tabla dinámica.)
- [x] Filtros interactivos: rango de fechas, entidad, municipio y tipo de paciente. (Conectados a las ocho tarjetas. El de municipio depende del de entidad.)
- [x] Capturas con fecha en `evidencias/metabase/` y una explicación breve del propósito de cada gráfica. (`evidencias/metabase/README.md`. El dashboard se reconstruye con `scripts/metabase_dashboard.py`.)

### Paso 10. Interpretación e hipótesis (15%)
Para cada cubo explorado:
- [x] Por qué se eligió y qué patrón se esperaba (ver la sección 4 del README).
- [x] Hallazgo principal: tendencia, pico, concentración espacial, variabilidad o anomalía.
- [x] Al menos una hipótesis (estacionalidad, festivos, movilidad, acceso a hospitales o errores de captura).
- [x] Si se necesita validar con datos externos (calendario, movilidad, población del INEGI, DENUE).
- [x] Separar lo observado de la hipótesis. (Todo el paso 10 está en `evidencias/olap/hallazgos.md`.)

### Paso 11. Interpretación con LLM
- [x] Elegir de 2 a 3 cubos, los más interesantes, y exportarlos a CSV. (Tipo de paciente × semana, entidad × tipo de paciente y tipo de paciente × edad.)
- [x] Diseñar los prompts y guardarlos en `llm/prompts/`. Usar ChatGPT o Gemini, y opcionalmente los LLM locales de la P3. (Se usaron los tres LLM locales de la P3, con temperatura 0, para que la corrida se pueda repetir. Los prompts se pueden pegar tal cual en ChatGPT o Gemini.)
- [x] Guardar las respuestas completas en `llm/respuestas/`.
- [x] `llm/evaluacion.md`: tabla con lo que el modelo inventó y las hipótesis que sí tienen valor.

### Redacción de Persona 2
- [ ] Exploración OLAP: cada cubo con su SQL, medidas, gráfica e interpretación, y la explicación de las cuatro operaciones.
- [ ] Dashboard en Metabase: capturas, filtros y propósito de cada componente.
- [ ] Reporte general de hallazgos, hipótesis y limitaciones.
- [ ] Interpretación con LLM.
- [ ] Conclusiones, con aportes de Persona 1 en las preguntas sobre materialización y costo.

---

## 5. Secciones del reporte y responsables

El orden es el del enunciado.

| Sección | Responsable |
|---|---|
| Portada | Persona 1 |
| Introducción | Persona 1 |
| Descripción del modelo base | Persona 1 |
| Script recursivo | Persona 1 |
| Diagrama de la lattice | Persona 1 |
| Costo de generar todos los cubos | Persona 1 |
| Exploración OLAP | Persona 2 |
| Dashboard en Metabase | Persona 2 |
| Reporte general de hallazgos, hipótesis y limitaciones | Persona 2 |
| Interpretación con LLM | Persona 2 |
| Conclusiones | Persona 2, con aportes de Persona 1 |
| Anexos e integración | Persona 1 |

### Preguntas guía de las conclusiones
- [ ] ¿Qué ventaja ofreció la lattice frente a consultar cubos aislados?
- [ ] ¿Qué nivel dio los hallazgos más útiles: 1D, 2D o 3D? ¿Por qué?
- [ ] ¿Qué jerarquía fue más informativa: tiempo, espacio o tema?
- [ ] ¿Qué patrones se observaron por mes y por municipio? (El enunciado dice PM10. Para nosotros son casos de COVID.)
- [ ] ¿Qué gráficas del dashboard servirían para monitoreo o toma de decisiones?
- [ ] ¿Qué cubos no conviene materializar y por qué? (Persona 1)
- [ ] ¿Cómo usaríamos el cubo para construir IA?
- [ ] ¿Sirve para predicción?

---

## 6. Orden de trabajo

```
FASE 1  ─────────────────────────────────────────────────────────
  Persona 1   Verificar el modelo y crear olap.v_hechos  ──►  avisa a Persona 2
  Persona 2   Instalar y conectar Metabase. Revisar x24, x25 y x26 de la P3

FASE 2  ─────────────────────────────────────────────────────────
  Persona 1   Script recursivo (n = 3 y n = 5) y diagrama de la lattice
  Persona 2   Exploración OLAP de un cubo por nivel y sus gráficas

FASE 3  ─────────────────────────────────────────────────────────
  Persona 1   Costo de los cubos y SQL exportado. Redacción de sus secciones
  Persona 2   Dashboard, hipótesis, LLM y redacción de sus secciones

FASE 4  ─────────────────────────────────────────────────────────
  Las dos     Conclusiones, integración en Drive, ensayo de la revisión en el servidor
```

**Dependencias críticas:**
1. Persona 2 no puede explorar los cubos sin `olap.v_hechos`. Es el primer entregable de Persona 1.
2. Las vistas `olap.cubo_*` que usa Metabase salen del script de Persona 1 (`--vistas`). Mientras tanto, Persona 2 puede trabajar directo sobre `olap.v_hechos`.
3. La pregunta de materialización de las conclusiones usa el cálculo de costo de Persona 1.

---

## 7. Revisión en el servidor

- [ ] Ejecutar `lattice.py` o mostrar su salida guardada. (Persona 1)
- [ ] Abrir los SQL de los cubos seleccionados. (Persona 1)
- [x] Mostrar el dashboard funcionando o, si falla, capturas recientes con fecha. (Persona 2)
- [ ] Explicar de viva voz un drill-down, un roll-up, un slice y un dice. (Las dos)
- [ ] Tener a la mano la ruta del repositorio y de las evidencias.

---

## 8. Checklist final contra la rúbrica

| Criterio | Peso | Responsable | Listo |
|---|---|---|---|
| Reutilización correcta del modelo multidimensional de la P3 | 10% | Persona 1 | [x] |
| Script recursivo para generar la lattice no materializada | 20% | Persona 1 | [x] |
| Diagrama general de la lattice y conteo de cubos por nivel | 15% | Persona 1 | [x] |
| Exploración OLAP de al menos un cubo por nivel | 20% | Persona 2 | [x] |
| Interpretación, hipótesis y reporte de hallazgos | 15% | Persona 2 | [x] |
| Dashboard en Metabase con medidas | 15% | Persona 2 | [x] |
| Redacción, evidencias, orden y anexos | 5% | Las dos | [ ] |
| **Total** | **100%** | | |
