# Evidencias de la exploración y las correlaciones (pasos 2 y 3)

Todo se calculó en el clúster de Spark (1 master y 2 workers) sobre los 876,377 confirmados completos, en tres poblaciones: nacional, Ciudad de México (205,182) y 60 años y más (88,324).

## Archivos

| Archivo | Qué contiene | Lo genera |
|---|---|---|
| `exploracion.txt` | Resumen legible de la exploración | `scripts/exploracion.py` |
| `exploracion_edad.csv` | Media, desviación y cuartiles de la edad por población y desenlace | `scripts/exploracion.py` |
| `exploracion_banderas.csv` | Prevalencia de cada variable binaria, letalidad y hospitalización con y sin ella, y riesgo relativo | `scripts/exploracion.py` |
| `exploracion_comorbilidades.csv` | Letalidad y hospitalización por número de comorbilidades | `scripts/exploracion.py` |
| `exploracion_entidades.csv` | Casos, letalidad y hospitalización por entidad | `scripts/exploracion.py` |
| `correlaciones.csv` | 918 coeficientes: 153 pares × 2 métodos × 3 poblaciones. También en la tabla `ml.resultados_correlacion` | `scripts/correlaciones.py` |
| `interpretacion_automatica.md` | Una frase por par relevante, redactada con reglas fijas de magnitud y signo | `scripts/correlaciones.py` |
| `interpretacion_revisada.md` | La interpretación revisada a mano, cruzada con la exploración. Base del reporte | a mano |
| `tiempos_crudos.csv` | Cada etapa de cada corrida del experimento de tiempos | `scripts/medir_tiempos.ps1` |
| `tiempos.csv` y `tiempos.txt` | Mediana, mínimo y máximo por motor, workers y particiones | `scripts/resumir_tiempos.py` |
| `validacion_pandas.txt` | Diferencia máxima entre los coeficientes de Spark y los de pandas | `scripts/correlaciones_pandas.py` |
| `validacion_sql.csv` | Tres coeficientes de Spark comparados con `corr()` de PostgreSQL | `sql/03_consultas_correlacion.sql` |
| `tiempos_corrida_completa.csv` | Tiempos de las corridas completas (tres poblaciones, fuera del experimento) | `scripts/correlaciones.py` |
| `tiempos_exploracion.csv` | Tiempos de `exploracion.py` | `scripts/exploracion.py` |

## Reglas de la interpretación automática

|r| menor a 0.1 es despreciable, menor a 0.3 débil, menor a 0.5 moderada y desde 0.5 fuerte. El signo dice si las variables se mueven a la par o en sentido contrario. Además, el script agrega notas cuando las dos variables son binarias (r es phi), cuando Spearman y Pearson difieren en 0.05 o más, cuando una comorbilidad tiene un riesgo relativo alto pese a un coeficiente bajo, y cuando una variable es de la atención.

## Figuras

Las genera `scripts/graficar_p5.py` en `graficas/` (no se sube): `correlacion_nacional.png`, `correlacion_cdmx.png`, `correlacion_60_y_mas.png`, `correlacion_con_defuncion.png` y `tiempos_spark.png`.
