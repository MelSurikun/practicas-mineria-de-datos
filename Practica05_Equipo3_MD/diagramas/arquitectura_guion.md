# Guion del diagrama de arquitectura

Qué cajas, grupos y flechas lleva `diagramas/arquitectura.png`, el diagrama de todo el ecosistema que usamos de la P2 a la P5. Se dibuja a mano en draw.io (app.diagrams.net) y se guardan dos archivos:

- `diagramas/arquitectura.drawio`, el editable.
- `diagramas/arquitectura.png`, exportado con **Archivo → Exportar como → PNG**, zoom 200 % y fondo blanco.

## 1. Acomodo general

El diagrama se lee de izquierda a derecha, en cuatro columnas. Cada columna es un rectángulo grande con título arriba.

```
┌ Fuentes ┐   ┌──── Almacenamiento ────┐   ┌──── Procesamiento ────┐   ┌──── Consumo ────┐
│  CSV    │ → │ PostgreSQL 17           │ ⇄ │ psql y Python         │ → │ DBeaver         │
│  SSA    │   │  public → dw → olap → ml│   │ Clúster Spark (Docker)│   │ Metabase        │
└─────────┘   └─────────────────────────┘   │ datos/ (parquet)      │   │ Ollama (LLM)    │
                                            └───────────────────────┘   │ Drive y GitHub  │
                                                                        └─────────────────┘
```

Todo lo que corre en la laptop va dentro de un rectángulo punteado grande, con la etiqueta **«Laptop con Windows 11 (4 núcleos lógicos, 12 GB de RAM)»**. Drive y GitHub quedan fuera de ese rectángulo, porque están en internet.

Cada caja lleva en una esquina la práctica donde apareció: **P2**, **P3**, **P4** o **P5**. Sugerencia de colores de relleno suaves, uno por práctica (P2 gris, P3 azul claro, P4 verde claro y P5 naranja claro), con una leyenda pequeña abajo a la derecha.

## 2. Cajas

### Fuentes

| Caja | Texto dentro | Práctica |
|---|---|---|
| CSV | «Datos abiertos COVID-19, Secretaría de Salud. 2 archivos CSV (muestras 2022 y 2023)» | P2 |

### Almacenamiento: PostgreSQL 17, base `covid20a23sedi`

Un rectángulo con el título «PostgreSQL 17 · covid20a23sedi» y cuatro cajas adentro, apiladas de arriba a abajo y unidas por flechas:

| Caja | Texto dentro | Práctica |
|---|---|---|
| `public` | «covid_historica: 2,099,997 casos. Catálogos y banderas de calidad» | P2 |
| `dw` | «Modelo estrella: fact_casos_covid y 12 dimensiones» | P3 |
| `olap` | «Vista olap.v_hechos. Lattice de 2ⁿ cubos (solo consultas)» | P4 |
| `ml` | «Vistas v_casos, v_entrenamiento, v_prueba y ds_d1 a ds_d3. Tablas de resultados para Metabase» | P5 |

### Procesamiento

| Caja | Texto dentro | Práctica |
|---|---|---|
| psql | «Scripts SQL: \copy, ETL, verificación (correr_*.sql)» | P2 a P5 |
| Python en Windows | «Scripts de Python: exportar consultas, lattice, figuras» | P2 a P5 |
| Clúster Spark | Ver abajo | P5 |
| `datos/` | «Parquet: partición, D1 a D4 y prueba» | P5 |

La caja del clúster es un rectángulo con el título **«Docker Desktop · Apache Spark 3.5.3»** y tres cajas adentro:

- `spark-master`: «Master y driver. Interfaz en :8080 y :4040»
- `spark-worker-1`: «Worker. 1 núcleo, 2 GB»
- `spark-worker-2`: «Worker. 1 núcleo, 2 GB»

Debajo de las tres, una barra que diga **«MLlib: VectorAssembler, Correlation, Pipeline, modelos de clasificación»**.

### Consumo

| Caja | Texto dentro | Práctica |
|---|---|---|
| DBeaver | «Consultas exploratorias» | P3 |
| Metabase | «Dashboards P4 y P5. Usuario de solo lectura» | P4 y P5 |
| Ollama | «LLM locales: qwen3:8b, mistral-nemo:12b, granite4.2:8b» | P3 a P5 |
| Drive | «Reportes de cada práctica» | P2 a P5 |
| GitHub | «Código, SQL y evidencias» | P2 a P5 |

## 3. Flechas

Cada flecha lleva una etiqueta corta con **lo que viaja** por ella. Las de la P5 van más gruesas o en naranja, para que se vea qué agregó esta práctica.

| # | De | A | Etiqueta | Práctica |
|---|---|---|---|---|
| 1 | CSV | `public` | «psql \copy» | P2 |
| 2 | `public` | `dw` | «ETL en SQL» | P3 |
| 3 | `dw` | `olap` | «vista olap.v_hechos» | P4 |
| 4 | `olap` y `dw` | `ml` | «vistas: confirmados, partición 80/20, cubos» | P5 |
| 5 | `ml` | `spark-master` | «JDBC, lectura en paralelo por id_caso» | P5 |
| 6 | `spark-master` | `spark-worker-1` y `spark-worker-2` | «tareas» | P5 |
| 7 | Clúster Spark | `datos/` | «parquet» | P5 |
| 8 | `datos/` | Clúster Spark | «entrenamiento y prueba» | P5 |
| 9 | Clúster Spark | `ml` | «JDBC: resultados_correlacion, métricas, riesgo por celda» | P5 |
| 10 | `olap` y `ml` | Metabase | «consultas SQL (solo lectura)» | P4 y P5 |
| 11 | Python en Windows | Metabase | «API de Metabase: arma el dashboard» | P4 y P5 |
| 12 | Python en Windows | Ollama | «prompt con tablas de resultados (API HTTP :11434)» | P3 a P5 |
| 13 | psql | PostgreSQL | «crea esquemas y vistas, verifica» | P2 a P5 |
| 14 | DBeaver | PostgreSQL | «consultas» | P3 |
| 15 | Laptop | GitHub | «git (código y evidencias)» | P2 a P5 |
| 16 | Laptop | Drive | «reportes» | P2 a P5 |

La flecha 5 cruza el borde del rectángulo de Docker. Junto a ella va una nota pequeña: «host.docker.internal:5432».

## 4. Pie de figura para el reporte

> Figura N. Arquitectura del sistema de Data Mining del equipo, de la P2 a la P5. Los datos entran como CSV, se transforman en PostgreSQL de un esquema a otro (public, dw, olap y ml) y el clúster de Spark los lee por JDBC para calcular correlaciones y entrenar modelos. Los resultados vuelven a PostgreSQL para Metabase y se interpretan con LLM locales. Todo corre en una sola laptop. En naranja, lo que agregó la P5.

## 5. Revisión antes de exportar

- [ ] Están las cuatro columnas y el rectángulo de la laptop.
- [ ] Están los cuatro esquemas de PostgreSQL, en orden.
- [ ] El clúster muestra master, dos workers y la barra de MLlib.
- [ ] Las 16 flechas tienen etiqueta.
- [ ] Cada caja dice en qué práctica apareció, y hay leyenda de colores.
- [ ] Se exportaron el `.drawio` y el `.png`.
