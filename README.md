# Minería de Datos

Repositorio correspondiente a las prácticas realizadas durante el semestre en la **Unidad de Aprendizaje de Minería de Datos**.

``TODOS LOS CAMBIOS SE REALIZAN EN LA RAMA MAIN``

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

Este repositorio reúne las diferentes **prácticas de la Unidad de Aprendizaje de Minería de Datos** que se desarrollarán a lo largo del semestre.

Cada práctica aborda diferentes etapas y conceptos relacionados con la minería de datos, desde la comprensión y preparación de información hasta su análisis, visualización y, posteriormente, la aplicación de técnicas de modelado.

El repositorio busca mantener un registro organizado del trabajo realizado por el equipo y facilitar el seguimiento de las actividades durante el semestre.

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

## Herramientas

Durante las diferentes prácticas se podrán utilizar distintas herramientas y tecnologías de acuerdo con los requerimientos de cada actividad.

Entre ellas:

* Python
* Pandas
* NumPy
* Matplotlib
* Seaborn
* Jupyter Notebook
* Git
* GitHub
* Bases de datos
* PostgreSQL
* Metabase

---

## Organización del repositorio

La estructura del repositorio se irá actualizando conforme se incorporen nuevas prácticas.

```text
practicas-mineria-de-datos/
│
├── Practica02_Equipo3_MD/
│   └── ...
│
├── Practica03_Equipo3_MD/
│   └── ...
│
├── Practica04_Equipo3_MD/
│   └── ...
│
└── README.md
```

Cada carpeta corresponde a una práctica y contiene los archivos necesarios para su desarrollo y documentación.

---

## Objetivo

Mantener organizadas las prácticas realizadas durante el semestre, documentando el proceso de trabajo y los resultados obtenidos en cada una de las actividades de la Unidad de Aprendizaje de Minería de Datos.

---

**Ciencia de Datos — 5AV1**
**Minería de Datos — 2026**
