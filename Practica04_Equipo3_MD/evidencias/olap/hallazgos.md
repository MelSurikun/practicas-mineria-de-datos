# Exploración OLAP: hallazgos e hipótesis (pasos 5, 6 y 10)

Persona 2. Un apartado por cubo explorado, en el orden de la lattice. Cada cifra sale de un CSV de esta carpeta, que lleva el nombre de su consulta (`o01` a `o28` en `sql/olap/0D` a `3D` y `h01` a `h08` en `sql/olap/hipotesis.sql`). Las gráficas se generan con `scripts/graficar_p4.py` en `graficas/`, que no se sube.

En cada cubo se separa lo observado de lo supuesto. Lo observado es lo que dicen los datos. Una hipótesis es una explicación posible que no se ha comprobado. Algunas hipótesis se pudieron contrastar con atributos del modelo de la P3 que no están en la lattice. Ese contraste dice si los datos son compatibles con la hipótesis o la contradicen. No prueba la causa.

Dos limitaciones valen para todos los cubos. La primera es que los extractos son muestras entregadas por el profesor y no se sabe cómo se eligieron los registros. La segunda es que no hay población de referencia. Por eso todas las cifras son conteos o proporciones dentro de la muestra, no tasas por habitante.

## Resumen

| Nivel | Cubo | Operación | Hallazgo principal | Consultas | Gráfica |
|---|---|---|---|---|---|
| 0D | Total | Agregación total | 2,099,997 casos, 42.0 % confirmados, 4.84 % hospitalizados, letalidad de 1.126 % | o01 a o04 | p4_01 (esquema de las operaciones) |
| 1D | Tipo de paciente | Slice en HOSPITALIZADO | Los hospitalizados son 4.84 % de los casos y concentran el 99.87 % de las defunciones | o05 a o07 | p4_02 |
| 1D | Mes | Roll-up mes → trimestre → año | El 34 % de los casos inició síntomas en enero de 2022. El roll-up a año compara 6 meses contra 1 | o08 a o10 | p4_03 |
| 2D | Municipio × tipo de paciente | Dice, roll-up y drill-down | La Ciudad de México tiene el 31.9 % de los casos y solo 1.78 % de hospitalización | o11 a o16 | p4_04, p4_08 |
| 2D | Tipo de paciente × tiempo | Drill-down y slice | Por mes, el pico de hospitalizados parece un mes tarde. Por semana coincide con el de ambulatorios | o17 a o22 | p4_05, p4_06, p4_09 |
| 3D | Tipo de paciente × municipio × mes | Dice, roll-up y drill-down | En 23 de los 30 municipios con más casos, los ambulatorios tocan su máximo en enero y los hospitalizados en febrero | o23 a o28 | p4_07 |

## Cubo 0D: total

**Por qué se eligió.** Es la cima de la lattice. Da la referencia contra la que se leen los demás cubos, porque cualquier cubo debe sumar lo mismo.

**Operación.** Agregación total, sin dimensiones (o01 y o02).

**Lo observado.** Hay 2,099,997 casos. De ellos, 882,022 se confirmaron (42.0 %), 1,140,287 salieron negativos y 77,688 quedaron sin resultado. La positividad es de 43.61 %. Hubo 101,630 hospitalizados (4.84 %), 3,830 ingresos a terapia intensiva y 4,551 intubados. La letalidad entre confirmados es de 1.126 %, igual que en la P3. Con la fórmula equivocada, sum(defunciones) / sum(confirmados), saldría 1.991 %, porque contaría 7,627 defunciones de casos que no se confirmaron. La edad promedio es de 37.56 años y la mediana de 36. Solo 255 casos (0.012 %) inician síntomas fuera de los meses que cubren los extractos (o03). El 1.30 % de los casos lleva una bandera de calidad de nivel ERROR (o04).

**Hipótesis.** No aplica. El cubo 0D no muestra un patrón, solo fija la escala.

## Cubo 1D de tema: tipo de paciente

**Por qué se eligió y qué se esperaba.** El tipo de paciente es la única dimensión de tema de la lattice. Se esperaba que la mayoría de los casos fueran ambulatorios y que los hospitalizados tuvieran más edad y más letalidad (README, sección 4).

**Operación.** Slice en HOSPITALIZADO (o07), abierto por grupo de edad con el cubo tipo de paciente × grupo de edad de la lattice de n = 5 (o06).

**Lo observado.** Se confirmó lo esperado y con más fuerza de la prevista. Los hospitalizados son el 4.84 % de los casos pero tienen 17,537 de las 17,559 defunciones (99.87 %). Entre los ambulatorios no hay ninguna defunción de un caso confirmado (o05). La letalidad de los hospitalizados confirmados es de 34.1 %. Su edad promedio es de 47.9 años contra 37.0 de los ambulatorios. Dentro de la rebanada, la letalidad sube con la edad: 4.1 % de 0 a 17 años, 11.4 % de 18 a 39, 28.2 % de 40 a 59 y 46.7 % de 60 y más (o06). Apareció algo que no se esperaba. Los menores de 18 años son el 18.9 % de los hospitalizados, más que los adultos de 18 a 39 (18.4 %). Entre los ambulatorios son solo el 11.0 %.

**Hipótesis.** Una posible explicación del peso de los menores es que a los niños pequeños se les hace la prueba al ingresar al hospital por cualquier causa respiratoria o neonatal. Si fuera así, pocos de esos hospitalizados tendrían COVID confirmado. El contraste interno (h07) es compatible con la hipótesis. La hospitalización es de 49.6 % a los 0 años y de 23.9 % a 1 año, pero solo el 6.8 % y el 16.8 % de esos hospitalizados se confirmó. Para validarla haría falta el motivo de ingreso, que no está en el registro.

**Datos externos.** Egresos hospitalarios por diagnóstico de la Secretaría de Salud (motivo de ingreso de los menores).

## Cubo 1D de tiempo: mes

**Por qué se eligió y qué se esperaba.** Responde cuándo ocurrieron los casos. Se esperaba una ola fuerte al inicio de 2022 y que el roll-up a año fuera engañoso, porque los extractos no cubren lo mismo (README, sección 4).

**Operación.** Roll-up mes → trimestre → año → total con GROUP BY ROLLUP (o09). Además, el mismo roll-up sumando las filas del cubo de mes (o10).

**Lo observado.** Enero de 2022 tiene 713,875 casos, el 34.0 % del total. Le siguen febrero (25.2 %) y marzo (12.4 %). Hay un repunte en mayo y junio. La positividad pasa de 64.6 % en enero a 10.4 % en abril y vuelve a 39.5 % en junio (o08). Al subir a trimestre, el primero de 2022 junta 1,503,225 casos. Al subir a año, 2022 tiene 1,999,998 casos y 2023 tiene 99,999. Parece que 2022 tuvo veinte veces más casos, pero 2022 junta seis meses con extracto y 2023 uno solo (o09). El roll-up desde el cubo (o10) da los mismos casos y confirmados que el cálculo desde los hechos, porque son medidas aditivas. No pasa lo mismo con las no aditivas. El promedio de las letalidades mensuales de 2022 da 0.612 % y la letalidad correcta es 1.138 %. El promedio de las edades mensuales da 38.41 años y la edad promedio real es 37.41. Los meses fuera del extracto, con 5 a 69 casos, pesan lo mismo que enero en un promedio simple.

**Hipótesis.** Una posible explicación de la ola de enero es la variante Ómicron. Según el coordinador del Consorcio Mexicano de Vigilancia Genómica (CoViGen-Mex), Ómicron desplazó a Delta como variante dominante en México hacia el 10 de enero de 2022, con datos que él mismo describe como indicativos y no representativos ([Expansión, 17 de enero de 2022](https://expansion.mx/opinion/2022/01/17/omicron-no-es-nuevo-virus-seria-serotipo-diferente)). El repunte de mayo y junio podría deberse a otra subvariante. Ninguna de las dos explicaciones se puede comprobar con este registro, que no trae la variante.

**Datos externos.** Vigilancia genómica (CoViGen-Mex o GISAID) y el calendario de la autoridad sanitaria.

## Cubo 2D: municipio × tipo de paciente

**Por qué se eligió y qué se esperaba.** Cruza el espacio con el tema. Se esperaba que pocos municipios urbanos concentraran muchos casos.

**Operaciones.** Vista del cubo con los 20 municipios con más casos (o11). Dice en HOSPITALIZADO, Iztapalapa y Gustavo A. Madero (o12). Roll-up municipio → entidad → país (o13 y o14). Drill-down de la Ciudad de México a sus alcaldías (o15). Concentración por tipo de paciente (o16).

**Lo observado.** La concentración se confirmó. La mitad de los ambulatorios vive en 26 municipios, el 1.1 % de los que tienen casos. Los hospitalizados están más repartidos. Su mitad ocupa 40 municipios y su 95 % ocupa 798, contra 409 de los ambulatorios (o16). En el roll-up a entidad, la Ciudad de México tiene el 31.9 % de los casos del país, pero solo el 1.78 % de sus casos se hospitalizó. El Estado de México (9.63 %), Nuevo León (10.94 %) y Tabasco (11.28 %) la multiplican por más de cinco. El promedio nacional es de 4.84 % (o13). Al bajar a las alcaldías, la hospitalización va de 0.81 % en Milpa Alta a 2.52 % en Gustavo A. Madero, todas por debajo del promedio nacional (o15). En el dice, Iztapalapa tiene 1,983 hospitalizados y Gustavo A. Madero 1,966. Su letalidad entre confirmados (30.4 % y 26.9 %) y su edad promedio (44 y 45 años) son menores que las del país (34.1 % y 47.9 años) (o12).

**Hipótesis.** Una posible explicación es que en la Ciudad de México se hicieron muchas más pruebas a casos leves, y eso infla los ambulatorios. Se contrastaron tres variantes de esta idea (h01 a h03). La prueba de antígeno no la explica. La Ciudad de México usó antígeno en el 90.1 % de sus casos y el Estado de México en el 90.6 %, con hospitalizaciones de 1.78 % y 9.63 %. La correlación entre entidades es de r = −0.13. La mezcla de instituciones sí la acompaña. En la Ciudad de México, el 27.4 % de los casos se atendió en unidades privadas, con 0.26 % de hospitalización, contra 15.1 % en el país. La correlación entre entidades del porcentaje privado con la hospitalización es de r = −0.43. Es una señal moderada con 32 entidades y no prueba la causa.

**Datos externos.** Pruebas realizadas por entidad y población del INEGI, para pasar de conteos a pruebas por habitante. También la ubicación de los módulos de prueba rápida de la Ciudad de México.

## Cubo 2D: tipo de paciente × tiempo

**Por qué se eligió y qué se esperaba.** Responde si los hospitalizados siguen la misma curva que los ambulatorios. Se esperaba que la hospitalización llegara después de los contagios.

**Operaciones.** Drill-down año → mes → semana epidemiológica → día (o17 a o21). Slice en HOSPITALIZADO por semana (o22).

**Lo observado.** El drill-down cambia la lectura en cada nivel. Por año, la proporción de hospitalizados es de 4.74 % en 2022 y 6.80 % en 2023 (o17). Por mes, el máximo de ambulatorios está en enero de 2022 (702,064) y el de hospitalizados en febrero (31,632). Parece que los hospitalizados llegan un mes después (o18). Por semana, los dos máximos caen en la misma semana, la 5 (30 de enero a 5 de febrero de 2022). La diferencia está en la forma de las curvas. En la semana 2 los ambulatorios ya están al 77 % de su máximo y los hospitalizados al 5 %. Después de la semana 5, los hospitalizados bajan más lento. En la semana 9 siguen al 47 % y los ambulatorios al 34 % (o19). El máximo mensual de febrero se explica por el calendario. Cinco de los siete días de la semana 5 caen en febrero, y los hospitalizados siguen altos las tres semanas siguientes. Por día aparece un ciclo semanal que no se ve en los otros niveles. El lunes concentra el 17.8 % de los inicios de síntomas de los ambulatorios y el sábado el 12.3 %. Si los casos se repartieran igual, cada día tendría 14.3 % (o21). En el slice HOSPITALIZADO, los confirmados bajan de 69.9 % de los hospitalizados en la semana 4 a 6.2 % en la semana 18. Entre la semana 3 y la 18, la letalidad baja de 49.3 % a 17.3 % y la edad promedio de 59.2 a 40.9 años (o22).

**Hipótesis.**

- *Curva de hospitalizados.* Una posible explicación es que la ola empezó en adultos jóvenes con cuadros leves y llegó después a personas mayores. Otra es que en las primeras semanas de enero todavía circulaba la variante Delta, que Ómicron desplazó hacia el 10 de enero (ver el cubo de mes). El contraste interno (h08) muestra que el perfil sí cambió. Los hospitalizados de las semanas 3 y 4 tenían 59 años en promedio y una letalidad de 44 % a 49 %. Los de la semana 13 tenían 44 años y 19.5 %. Los datos no dicen qué variante tenía cada caso.
- *Hospitalizados sin COVID.* Una posible explicación de por qué sube la proporción de hospitalizados después de la ola es que se sigue probando a quien ingresa al hospital por cualquier causa, mientras bajan las pruebas a casos leves. El contraste interno (h06) es compatible. En abril de 2022, el 90.5 % de los hospitalizados salió negativo y solo el 7.0 % se confirmó. En enero se había confirmado el 66.8 %.
- *Ciclo semanal.* Una posible explicación es que la fecha de síntomas se registra en la consulta y las consultas se cargan hacia el inicio de la semana. El contraste interno (h04 y h05) es compatible. Los ingresos caen a 7.9 % el sábado y 6.2 % el domingo, y el 51.6 % de los casos consulta el mismo día o el siguiente al inicio de síntomas. Sería un efecto del registro, no de la enfermedad.

**Datos externos.** Vigilancia genómica para la variante. Ocupación hospitalaria de la Red IRAG para comparar con la curva de hospitalizados. El motivo de ingreso hospitalario para los negativos.

## Cubo 3D: tipo de paciente × municipio × mes

**Por qué se eligió y qué se esperaba.** Es la base de la lattice con el tiempo a nivel mes. Permite ver si el desfase entre ambulatorios y hospitalizados se repite en cada municipio o es un efecto del agregado nacional.

**Operaciones.** Dice en Iztapalapa y Gustavo A. Madero, de enero a marzo de 2022 (o23 y o24). Drill-down de mes a semana dentro del dice (o25). Roll-up de municipio a entidad conservando tema y tiempo (o26). Matriz de los 15 municipios con más casos (o27). Mes de máximo por municipio (o28).

**Lo observado.** El patrón se repite en cada municipio. En 23 de los 30 municipios con más casos, los ambulatorios tocan su máximo en enero y los hospitalizados en febrero. En los otros 7, los dos llegan en febrero, salvo Mazatlán, cuyos ambulatorios llegan en marzo (o28). En el dice, la hospitalización de Iztapalapa sube de 0.99 % en enero a 3.44 % en marzo y la de Gustavo A. Madero de 0.79 % a 5.11 %. Las otras 14 alcaldías pasan de 0.72 % a 2.35 % (o24). Al bajar a semana, Gustavo A. Madero tiene su máximo de ambulatorios en la semana 3 (10,819) y su máximo de hospitalizados en la semana 5 (226). Iztapalapa tiene los dos en la semana 5 (o25). El roll-up a entidad (o26) muestra el mismo desfase. En 22 de las 32 entidades, los ambulatorios tocan su máximo en enero y los hospitalizados en febrero. En otras 7, los dos llegan en febrero.

**Hipótesis.** Que el patrón se repita en municipios con perfiles distintos apunta a una causa común y no local, como la variante o la forma de registrar. Esto no es una conclusión. Lo que separa a los municipios es el nivel de hospitalización, no el momento de la ola.

**Datos externos.** Los mismos de los cubos de tiempo y espacio. Para comparar municipios con justicia hace falta la población del INEGI de cada uno.

## Qué cubos fueron más útiles

El nivel 2 dio los hallazgos más útiles. El nivel 1 muestra tendencias que ya se esperaban. El nivel 3 confirmó que lo visto en el nivel 2 se repite en cada municipio, pero no agregó un patrón nuevo. Las dos sorpresas del trabajo salieron de cruces de dos dimensiones: la baja hospitalización de la Ciudad de México (espacio × tema) y los hospitalizados sin COVID confirmado (tema × tiempo).

La jerarquía más informativa fue la del tiempo. Un mismo dato cuenta tres historias según el nivel. Por mes, los hospitalizados llegan tarde. Por semana, llegan juntos y bajan lento. Por día, aparece un ciclo que viene del registro.
