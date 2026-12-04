# Evidencias de los datasets (paso 1)

Cómo se pasó de los cubos de la lattice a datasets de entrenamiento, y con qué casos.

## Decisiones

- **Población.** Los 882,022 casos confirmados de `olap.v_hechos`.
- **Casos incompletos.** Se excluyen 5,645 confirmados (0.64 %) con alguna comorbilidad en 97, 98 o 99, edad no válida o mes de síntomas fuera de los periodos del extracto. Como son menos del 2 %, se eliminan en vez de crear una categoría «se ignora». La razón está en `calidad_confirmados.csv`. La diferencia con los completos está en `incompletos_vs_completos.csv`.
- **Partición.** 80 % entrenamiento y 20 % prueba, a nivel caso, con un hash de `id_registro` y semilla 42 (`sql/01_vistas_ml.sql`). Se hace antes de agregar. Los cubos se arman solo con entrenamiento y todos los modelos se prueban contra los mismos casos.
- **Pesos.** Cada celda de un cubo representa a varios casos. En formato largo, cada celda da una fila positiva y otra negativa, y su conteo va como peso (`weightCol`).

## Archivos

| Archivo | Qué contiene | Lo genera |
|---|---|---|
| `calidad_confirmados.csv` | Confirmados con datos faltantes, por motivo | `sql/02_consultas_ml.sql` |
| `comorbilidad_sin_dato.csv` | Qué banderas de comorbilidad traen 97, 98 o 99 | `sql/02_consultas_ml.sql` |
| `incompletos_vs_completos.csv` | Letalidad, hospitalización y edad de los excluidos frente a los incluidos | `sql/02_consultas_ml.sql` |
| `particion.csv` | Casos y proporción de positivos en entrenamiento y prueba | `sql/02_consultas_ml.sql` |
| `celdas_por_dataset.csv` | Celdas de D1, D2 y D3, y cuántas tienen menos de 5 casos | `sql/02_consultas_ml.sql` |
| `datasets.txt` | Resumen de la corrida de Spark: celdas, comparación con SQL, conteos y tiempos | `scripts/datasets.py` |
| `conteos.csv` | Filas, casos y positivos de cada dataset y objetivo | `scripts/datasets.py` |
| `celdas.csv` | Celdas de cada cubo armado en Spark contra las de la vista de PostgreSQL | `scripts/datasets.py` |
| `d1_tasas.csv` | Letalidad y hospitalización por grupo de edad y sexo (cubo D1) | `scripts/datasets.py` |
| `tiempos.csv` | Segundos de cada etapa de `datasets.py`, con executors y particiones | `scripts/datasets.py` |

## Dónde quedan los datos

En `datos/` (no se sube). Persona 2 los lee desde el clúster en `/opt/p5/datos/`.

| Carpeta | Contenido |
|---|---|
| `datos/particion/` | `id_caso`, `id_registro`, `conjunto` y `completo` de los 882,022 confirmados |
| `datos/d4_caso/` | D4: casos completos de entrenamiento, una fila por caso, todas las columnas de `ml.v_casos` |
| `datos/prueba/` | Casos completos de prueba, con las mismas columnas |
| `datos/<cubo>/celdas/` | El cubo: dimensiones, `n_casos`, `n_defunciones` y `n_hospitalizados` |
| `datos/<cubo>/largo/defuncion/` y `.../hospitalizacion/` | Dimensiones, `etiqueta` (0 o 1) y `peso` |

Los cubos son `d1_edad_sexo`, `d2_edad_sexo_comorb` y `d3_edad_sexo_comorb_entidad_mes`.
