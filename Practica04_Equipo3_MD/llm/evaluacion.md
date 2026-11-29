# Evaluación de la interpretación automática (paso 11)

Se leyó cada respuesta completa y se comparó con dos cosas: el CSV que recibió el modelo y lo que el equipo encontró en la exploración (`evidencias/olap/hallazgos.md`), incluido el contraste de hipótesis de `sql/olap/hipotesis.sql`. Las líneas citadas son las del archivo `.md` de cada respuesta en `respuestas/<modelo>/`.

Se usan tres etiquetas:

- **Alucinación.** El modelo afirma algo que contradice el CSV o el contexto del prompt: una cifra inventada, una cifra puesta en otra medida, una fecha o temporada equivocada o una definición cambiada. Las cifras que el modelo copió bien del CSV no se cuentan, porque fueron la mayoría en los tres modelos.
- **Hipótesis con valor.** Explica un patrón real del cubo, se puede comprobar con datos externos y no es una obviedad.
- **Hipótesis débil.** Es genérica, no corresponde al patrón, se contradice o el dato externo que propone no la puede confirmar ni descartar.

## Resumen

| Modelo | Cubo | Alucinaciones | Hipótesis con valor | ¿Vio el hallazgo principal del equipo? | Tokens y fin |
|---|---|---|---|---|---|
| qwen3:8b | 1. Tipo de paciente × semana | 5 | 1 de 3 | No | 1,192, terminó |
| qwen3:8b | 2. Entidad × tipo de paciente | 2 | 1 de 3 | A medias: vio la diferencia de hospitalización, no la explicó | 1,055, terminó |
| qwen3:8b | 3. Tipo de paciente × edad | 4 | 1 de 3 | No | 954, terminó |
| mistral-nemo:12b | 1. Tipo de paciente × semana | 2 | 0 de 3 | No | 633, terminó |
| mistral-nemo:12b | 2. Entidad × tipo de paciente | 2 | 1 de 3 | A medias | 713, terminó |
| mistral-nemo:12b | 3. Tipo de paciente × edad | 2 | 1 de 3 | No | 627, terminó |
| granite4.2:8b | 1. Tipo de paciente × semana | 8 | 1 de 3 | A medias: vio que la proporción de hospitalizados sube después de enero | 3,000, cortado |
| granite4.2:8b | 2. Entidad × tipo de paciente | 5 | 2 de 3 | Sí: baja hospitalización de la Ciudad de México por más detección de casos leves | 2,679, terminó |
| granite4.2:8b | 3. Tipo de paciente × edad | 2 | 2 de 3 | No: leyó al revés el peso de los menores | 2,387, terminó |
| **Total** | | **32** | **10 de 27** | **1 de 9** | |

Los hallazgos principales del equipo en cada cubo eran estos. En el cubo 1, que los hospitalizados suben después que los ambulatorios, bajan más lento y pesan más después de la ola. En el cubo 2, que la Ciudad de México tiene casi un tercio de los casos y la hospitalización más baja entre las entidades grandes. En el cubo 3, que los menores de 18 años son el 18.9 % de los hospitalizados, más que los adultos de 18 a 39 años.

## qwen3:8b

### Cubo 1. Tipo de paciente × semana (`respuestas/qwen3_8b/01_tipo_paciente_por_semana.md`)

**Cifras bien citadas.** Semana 1 de 2022 con 67,653 ambulatorios, 276 hospitalizados y 0.41 % (l. 3). Semana 5 con 5.36 % y 2,819 defunciones (l. 3). Semana 1 de 2023 con 60,415, 4,673 y 7.18 % (l. 3).

**Alucinaciones.**

- Llama «pico» a la semana 3 de 2022 con 195,343 ambulatorios (l. 3). El máximo está en la semana 5 (210,550).
- Dice que la hospitalización «alcanza su punto más alto en la semana 5 (5.36 %)» (l. 7). Es al revés: todas las semanas de la 6 a la 20 tienen una proporción mayor (hasta 9.70 % en la semana 15).
- Lee la caída de la semana 3 de 2023 como «una disminución en la actividad del virus» (l. 3) y enero de 2023 como «una posible reactivación de la pandemia» (l. 3). El prompt decía que el segundo extracto cubre casi solo enero de 2023. La caída es el fin del extracto, no del virus.
- Ubica la semana 5 (30 de enero a 5 de febrero) en «la primavera» (l. 12).
- Propone como dato que descartaría la estacionalidad «un aumento en la vacunación» (l. 14). La vacunación no dice nada sobre si hay o no estacionalidad.

**Hipótesis.** La de una variante nueva en enero de 2023, comprobable con secuenciación (l. 21 a 23), tiene valor. La estacionalidad está mal ubicada en el tiempo. La de un cambio en la vigilancia para explicar la caída después de la semana 5 (l. 16 a 19) no explica por qué bajaría el registro.

**Lo que no vio.** No comparó la forma de las dos curvas. No notó que los hospitalizados suben después y bajan más lento, ni que su proporción sube después de la ola. Esos son los dos patrones que el equipo encontró en este cubo.

### Cubo 2. Entidad × tipo de paciente (`respuestas/qwen3_8b/02_entidad_por_tipo_paciente.md`)

**Cifras bien citadas.** Ciudad de México con 31.89 % de los casos y 1.78 % de hospitalización, Tabasco con 11.28 %, Puebla con 9.63 %, San Luis Potosí con 1.86 %, Jalisco con 7.78 % y el 4.84 % nacional (l. 3).

**Alucinaciones.**

- Llama «casos de COVID-19 confirmados» a los 2,099,997 casos (l. 3). El prompt dice que son casos estudiados por sospecha. Solo 882,022 se confirmaron.
- Dice que la letalidad se calcula «pero no se proporcionan datos» de mortalidad (l. 40). La letalidad no forma parte de este cubo y el prompt no dice que la tenga.

**Hipótesis.** La de que las entidades con más acceso a la atención hospitalaria hospitalizan más (l. 15 a 17) tiene valor y se puede revisar con las camas por entidad. Las otras dos son débiles. La densidad y la movilidad de la Ciudad de México (l. 11) no se pueden distinguir de su tamaño, porque no hay población. Y la definición de «caso confirmado» (l. 19) no tiene relación con la proporción de hospitalizados, que se calcula sobre todos los casos.

**Lo que no vio.** No propuso que la Ciudad de México tenga más pruebas a casos leves, que fue la hipótesis central del equipo. El contraste interno (h01 a h03) la apoya en parte por el peso del sector privado.

### Cubo 3. Tipo de paciente × edad (`respuestas/qwen3_8b/03_tipo_paciente_por_edad.md`)

**Cifras bien citadas.** 47.61 % y 31.41 % de los ambulatorios, 41.04 % de los hospitalizados en 60 y más, letalidad de 46.71 % e intubación de 5.14 % (l. 3 y 7).

**Alucinaciones.**

- «Todos los casos ambulatorios tienen confirmación de COVID-19» (l. 3). De los 1,998,333 ambulatorios se confirmaron 852,871.
- «Los casos hospitalizados en el grupo de 60 y más representan el 46.71 % de las defunciones confirmadas» (l. 3). El 46.71 % es su letalidad. Su parte de las defunciones es 7,612 de 9,932, el 76.6 %.
- Los adultos mayores tienen el «mayor uso de UCI» (l. 25). La UCI más alta es la de los menores hospitalizados (4.16 % contra 3.92 %).
- «Solo se incluyen casos confirmados» (l. 36). El cubo incluye todos los casos.

**Hipótesis.** La de la vulnerabilidad de los adultos mayores, comprobable con vacunación por edad y comorbilidades (l. 11 y 12), tiene valor, aunque es conocida. Las otras dos repiten la observación.

**Lo que no vio.** No notó que los menores de 18 años son el 18.9 % de los hospitalizados, más que los adultos de 18 a 39 años. Es la anomalía de este cubo.

## mistral-nemo:12b

### Cubo 1. Tipo de paciente × semana (`respuestas/mistral-nemo_12b/01_tipo_paciente_por_semana.md`)

**Alucinaciones.**

- «La semana 5 del año 2022, en la que se registraron 1712 defunciones confirmadas» (l. 1). La semana 5 tiene 2,819. El 1,712 es de la semana 4.
- Habla de la letalidad semanal (l. 1). El cubo no trae letalidad, solo defunciones.

**Hipótesis.** Las tres (vacunación, frío y variante, l. 5 a 9) son genéricas. Cada una termina diciendo que «no explicaría» el patrón, y ninguna trae el dato externo que la confirmaría, que era lo que pedía la tarea 3. Tampoco separa lo observado de lo supuesto (tarea 4).

**Lo que no vio.** Ninguno de los patrones de las curvas. Su «hallazgo principal» (l. 2) es que hay menos defunciones que hospitalizados.

### Cubo 2. Entidad × tipo de paciente (`respuestas/mistral-nemo_12b/02_entidad_por_tipo_paciente.md`)

**Cifras bien citadas.** Ciudad de México con 669,728 casos y 657,826 ambulatorios, Estado de México con 180,121 y 162,776, hospitalización de 9.63 % y 1.78 % (l. 1). La suma de las dos entidades, 849,849, y su 40.47 % del total (l. 2).

**Alucinaciones.**

- Llama «letalidad» al porcentaje de hospitalización (l. 1).
- Dice que Yucatán tiene «la tasa más baja (4.74 %)» (l. 1). La más baja es la de Chiapas, con 1.62 %, y la Ciudad de México tiene 1.78 %.

**Afirmación externa.** Dice que la concentración de las dos entidades es «mayor que la proporción de la población» (l. 2). No sale del CSV. Es correcta con el Censo 2020 del INEGI (las dos entidades tienen cerca del 21 % de la población), pero el modelo no da la fuente.

**Hipótesis.** La de que más unidades de salud detectan más casos (l. 5) tiene valor. Es la única hipótesis de Qwen3 y Mistral Nemo que apunta a la detección de casos y no al contagio. La densidad y la movilidad (l. 4 y 6) son la misma idea dos veces.

### Cubo 3. Tipo de paciente × edad (`respuestas/mistral-nemo_12b/03_tipo_paciente_por_edad.md`)

**Cifras bien citadas.** 47.61 %, 41.04 % y 46.71 % (l. 1).

**Alucinaciones.**

- «1,171,185 son pacientes ambulatorios y 928,812 son pacientes hospitalizados» (l. 1). Las dos cifras son inventadas. Suman el total correcto, pero los hospitalizados son 101,630.
- Dice que la exclusión de 34 casos con edad no válida «podría sesgar los resultados» (l. 8). Son 34 de 2,099,997.

**Hipótesis.** La de que los adultos mayores tienen menos acceso a la atención ambulatoria y llegan más al hospital (l. 5) tiene valor y se puede revisar con encuestas de acceso a servicios de salud. La de la exposición por «trabajos esenciales» de los adultos mayores (l. 6) no corresponde al grupo.

## granite4.2:8b

Las tres respuestas de Granite son las más largas y las que más cifras citan. También son las que más se equivocan. Cada una termina con una nota en la que el modelo asegura que no inventó cifras (l. 33 del cubo 1, l. 46 del cubo 2 y l. 30 del cubo 3), y en las tres hay cifras equivocadas.

### Cubo 1. Tipo de paciente × semana (`respuestas/granite4.2_8b/01_tipo_paciente_por_semana.md`)

La respuesta trae dos versiones. La primera (l. 1 a 33) es un borrador completo que el modelo cierra con `</think>` (l. 34), aunque el razonamiento estaba apagado. La segunda (l. 35) repite la primera y se corta en los 3,000 tokens. Se evalúan las dos.

**Cifras bien citadas.** Las semanas 52 de 2021, 1, 7, 8 y 23 a 26 de 2022 y 1 a 3 de 2023, con sus casos, porcentajes y defunciones (l. 1).

**Alucinaciones.**

- La hospitalización de la semana 6 es 2.98 % en el borrador (l. 1). En el CSV es 5.98 %, como corrige la segunda versión (l. 35).
- En mayo «la hospitalización baja a menos del 5 %» (l. 1). Solo la semana 22 baja de 5 % (4.13 %). Las semanas 19 a 21 tienen 7.10 %, 6.18 % y 5.06 %.
- Llama «febrero-marzo de 2023» a las semanas 2 a 4 de 2023 (l. 1). Son del 8 al 28 de enero.
- Ubica las semanas 4 a 8 de 2022 en «primavera» (l. 3 y 7). Van del 23 de enero al 26 de febrero.
- Habla de un «pico de abril-mayo 2022» de defunciones, más alto que el de enero de 2023 (l. 3). De la semana 14 a la 22 (abril y mayo) hubo de 26 a 56 defunciones por semana. En la semana 1 de 2023 hubo 281.
- Dice que en las semanas 4 a 8 hubo «defunciones entre 51 y 561» (l. 7). Fueron 1,712, 2,819, 1,603, 868 y 481.
- Dice que el máximo de defunciones fue «1,712 en semana 4 de abril 2022» (l. 14). El máximo es 2,819, en la semana 5, y la semana 4 es de enero.
- Propone que en «primavera 2022» circulaba la variante Delta (l. 7). Ómicron ya la había desplazado hacia el 10 de enero de 2022 (ver `evidencias/olap/hallazgos.md`, cubo de mes).

**Hipótesis.** La de que la caída de junio de 2022 viene de una reducción en la detección o el registro y no de menos contagios (l. 9) tiene valor a medias. Acierta en que la caída no es real, pero no usa lo que decía el prompt: el extracto termina ahí. En sus limitaciones sí sospecha de la selección de los registros (l. 27). La variante (l. 7) está mal ubicada en el tiempo y la vacunación para enero de 2023 (l. 11) explica una «recuperación» que no existe.

**Lo que vio.** Es el único modelo que notó que la proporción de hospitalizados sube en febrero y sigue alta en abril (l. 1). No relacionó ese aumento con la bajada de los ambulatorios.

### Cubo 2. Entidad × tipo de paciente (`respuestas/granite4.2_8b/02_entidad_por_tipo_paciente.md`)

**Cifras bien citadas.** Ciudad de México, Puebla, Veracruz, Tamaulipas, Tabasco y Guerrero, con casos, porcentaje nacional, ambulatorios, hospitalizados y hospitalización (l. 1 y 18 a 22).

**Alucinaciones.**

- Llama «casos de COVID-19 confirmados» a los registros (l. 1). Son casos estudiados por sospecha.
- Le pone a «Nueva León» las cifras del Estado de México: 180,121 casos, 17,345 hospitalizados y 9.63 % (l. 1, 7 y 19). Nuevo León tiene 106,621 casos y 10.94 %. La fila del Estado de México se llama «MÉXICO» en el CSV y el modelo la confundió.
- Escribe «Estado de México (Ciudad de México)» con la hospitalización de la Ciudad de México (l. 1). Son dos entidades distintas.
- Pone a Baja California y Guerrero entre las entidades con hospitalización de 1.6 % a 4.7 % (l. 1). Tienen 5.83 % y 7.37 %, y Guerrero aparece en la misma línea entre las de hospitalización alta.
- Dice que la Ciudad de México tiene «el menor hospitalizacion_pct» (l. 23). Chiapas tiene 1.62 %.

**Hipótesis.** Dos tienen valor. La de que en la Ciudad de México se detectan más casos leves y se atienden de forma ambulatoria, por ejemplo con prueba rápida (l. 10), es la hipótesis central del equipo. El contraste interno la apoya en parte: el antígeno no la explica (90.1 % en la Ciudad de México y 90.6 % en el Estado de México), pero el sector privado sí la acompaña (27.4 % de los casos de la Ciudad de México, r = −0.43 entre entidades). La de que cada entidad aplica distinto la definición de «hospitalizado» (l. 13) es nueva para el equipo y se puede revisar con los protocolos y la ocupación de camas. Es compatible con lo que se encontró en el cubo tema × tiempo: después de la ola, el 90 % de los hospitalizados del registro no tenía COVID confirmado.

**Limitaciones.** Señala que la agregación a entidad oculta diferencias entre municipios (l. 38) y que falta la cobertura de pruebas (l. 42). Las dos son correctas.

### Cubo 3. Tipo de paciente × edad (`respuestas/granite4.2_8b/03_tipo_paciente_por_edad.md`)

**Cifras bien citadas.** Las defunciones, los confirmados y la letalidad de los cuatro grupos de hospitalizados, los porcentajes de UCI e intubación y los confirmados de los ambulatorios (l. 1 y 15). Es el único de los tres modelos que llama a los registros «casos de sospecha», como dice el prompt (l. 1).

**Alucinaciones.**

- Dice que los menores son «una proporción menor» entre los hospitalizados y cita «18.86 % vs 10.97 %» (l. 1). Las cifras dicen lo contrario: pesan más entre los hospitalizados.
- Da para la UCI un rango de «4.16-5.14 %» (l. 16). La UCI va de 3.24 % a 4.16 %. El 5.14 % es la intubación más alta.

**Hipótesis.** Dos tienen valor. La de que los hospitalizados llegan con más comorbilidades (l. 8) se puede revisar con la dimensión de comorbilidad del modelo de la P3. La de que la muerte de un paciente ambulatorio se registra distinto (l. 10 y 25) es razonable: en el registro hay 22 defunciones de ambulatorios y ninguna es de un caso confirmado. Se revisaría con el protocolo de registro de la Secretaría de Salud.

**Lo que no vio.** Tuvo enfrente la anomalía de los menores y la leyó al revés.


## Síntesis

Los tres modelos copiaron bien la mayoría de las cifras del CSV. Los errores aparecieron al interpretarlas: 32 alucinaciones en 9 respuestas. Se repiten cinco tipos de error.

1. **Cambiar las definiciones del prompt.** Qwen3 y Granite llaman «confirmados» a todos los casos. Qwen3 dice que todos los ambulatorios se confirmaron y que el cubo solo trae confirmados.
2. **Poner una cifra en otra medida.** Mistral Nemo llama letalidad a la hospitalización. Qwen3 usa la letalidad como si fuera la parte de las defunciones. Granite le pone a Nuevo León las cifras del Estado de México.
3. **Ubicar mal el tiempo.** Qwen3 y Granite ponen las semanas de enero y febrero en primavera. Granite llama febrero y marzo a semanas de enero y pone a Delta en la primavera de 2022.
4. **Leer el fin del extracto como un cambio real.** El prompt decía que el segundo extracto cubre casi solo enero de 2023. Aun así, Qwen3 lee las últimas semanas como «una disminución en la actividad del virus». Granite se acerca más: dice que la caída de junio de 2022 puede no ser real.
5. **Calificarse a sí mismo.** Granite cierra cada respuesta asegurando que no inventó cifras, y las tres tienen cifras equivocadas.

De las 27 hipótesis, 10 tienen valor. Las mejores salieron de Granite en el cubo de entidad: la detección de casos leves en la Ciudad de México, que coincide con la del equipo, y la definición distinta de «hospitalizado» entre entidades, que el equipo no había propuesto. Las demás hipótesis con valor son conocidas (vulnerabilidad de los adultos mayores, acceso a la atención, variante nueva) o parciales. Las débiles se repiten entre modelos: vacunación, estacionalidad y densidad de población, casi siempre sin un dato que pudiera descartarlas.

Ningún modelo encontró los patrones que dependen de cruzar niveles de la lattice: la forma distinta de las curvas por semana, los hospitalizados sin COVID confirmado después de la ola ni el ciclo semanal por día. El modelo solo ve el cubo que se le da. El equipo los encontró con drill-down y slice entre cubos, y con el contraste de `sql/olap/hipotesis.sql`.

En resumen, el modelo de lenguaje sirve para proponer una lista de hipótesis a revisar y para notar limitaciones. No sirve para leer el cubo sin supervisión. Cada cifra y cada fecha de su respuesta tiene que revisarse contra el CSV, y ninguna de sus hipótesis puede presentarse como conclusión.
