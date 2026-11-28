# Para arrancar la P4: del modelo estrella al cubo OLAP

El modelo de la P3 (`dw.fact_casos_covid` + 12 dimensiones) ya es la base del cubo. En la P3 no se cambió nada, y esta hoja resume cómo se traduce y qué conviene ajustar antes de construirlo.

## 1. Cómo se mapea la estrella al cubo

| Elemento del cubo | Sale de | Notas |
|---|---|---|
| **Hechos** | `fact_casos_covid` (un caso por fila) | El grano más fino. Cualquier agregado se calcula desde aquí. |
| **Dimensiones y jerarquías** | Las 12 dimensiones (Figura 2 del reporte) | Tiempo: día → mes → trimestre → semestre → año, **y** día → semana epi → año epi (no se anidan). Ubicación: municipio → entidad. Edad: edad → quinquenio → grupo decenal, y edad → grupo etario. Unidad médica: CLUES → sector → tipo de institución. Comorbilidad: combinación → número → grupo → tiene alguna. Atención: combinación → nivel de gravedad → tipo de paciente. Diagnóstico: clasificación → grupo → confirmado. |
| **Dimensiones con rol** | `dim_tiempo` ×4 (síntomas, ingreso, resultado, defunción); `dim_pais` ×2 | En el cubo son 4 dimensiones de tiempo distintas que comparten la misma tabla. |
| **Medidas aditivas** (SUM) | `casos`, `confirmados`, `hospitalizados`, `ingresos_uci`, `intubados`, `con_neumonia`, `defunciones` | Se suman en cualquier nivel y en cualquier dimensión. |
| **Medidas no aditivas** (AVG, mediana) | `edad_anios`, `dias_*` | Nunca SUM. La mediana no se puede agregar a partir de subtotales. |
| **Medidas calculadas** | Fórmulas sobre sumas | Letalidad = Σ(defunciones·confirmados) / Σconfirmados. Positividad = Σconfirmados / Σ(confirmados + negativos). Hospitalización = Σhospitalizados / Σcasos. |
| **Filtro de calidad** | `dim_calidad.nivel_maximo` | Un slice sobre `SIN BANDERAS` deja fuera a los casos dudosos. |

## 2. Operaciones OLAP que ya se pueden demostrar

- **Roll-up / drill-down:** ya están las consultas `x24_rollup_tiempo` (mes → trimestre → año) y `x25_rollup_espacio` (municipio → entidad → país).
- **Slice:** fijar un valor de una dimensión, por ejemplo solo enero de 2022 o solo los confirmados.
- **Dice:** fijar varias, por ejemplo CDMX + 60 años o más + con diabetes.
- **Pivot:** rotar ejes, por ejemplo mes × entidad ↔ entidad × mes (`x11` y la Figura 18).
- **Las 6 preguntas de la Tabla 3 del reporte** son las vistas del cubo que conviene mostrar primero.

## 3. Ajustes recomendados antes de construir el cubo

Todos obligan a recargar el modelo (`correr_etl.sql`) y a regenerar diagramas, mapeo y diccionario (scripts de Santiago).

1. **Medida `negativos`** (1 si CLASIFICACION_FINAL = 7). Así la positividad sale solo de sumas, sin JOIN a `dim_diagnostico`.
2. **Medida `defunciones_confirmados`** (defunciones × confirmados). Así la letalidad correcta es un cociente de dos sumas y es más difícil que alguien calcule la incorrecta (1.991% en vez de 1.126%).
3. **Medida `positivo_prueba`** (laboratorio o antígeno positivo). Fue el aporte de Granite en la comparación con los LLM.
4. **Columna `pais` en `dim_ubicacion`** («MÉXICO»), para que el nivel superior de la jerarquía exista como atributo y no solo como «Todos».
5. **Columna de orden para `grupo_etario`** (1 a 4). Sin ella, las herramientas ordenan alfabéticamente y «18-39» queda antes de «0-17 (MENORES…)».
6. **ENTIDAD_NAC de extranjeros.** Cambiar la bandera de los 27,181 extranjeros con 99 de ERROR a POR REVISAR. Hoy, si se filtran los errores, desaparecen todos los extranjeros.
7. **Edades de 110 años o más → POR REVISAR.** Son 63 casos (Figura 31) que la regla actual, que solo marca 122, deja pasar.

## 4. ¿Estrella o constelación en la P4?

Sigue siendo estrella mientras haya un solo proceso (el registro del caso). Se vuelve constelación solo si se agrega otra tabla de hechos que comparta `dim_tiempo` y `dim_ubicacion`, por ejemplo:

- población del INEGI por municipio y año, para pasar de conteos a tasas;
- vacunación;
- ocupación hospitalaria.

Una tabla agregada (por ejemplo, casos por día × municipio) no es una constelación: es una vista materializada del mismo hecho, útil para que el cubo responda más rápido.
