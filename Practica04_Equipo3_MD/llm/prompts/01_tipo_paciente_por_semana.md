Eres analista de datos de salud pública. Te paso el resultado de un cubo de datos (una consulta agregada) construido con el registro de casos de COVID-19 de la Secretaría de Salud de México.

Contexto de los datos:
- Cada registro es una persona estudiada por sospecha de COVID-19 en una unidad de salud. Hay 2,099,997 registros en total.
- Son dos extractos que entregó el profesor. Uno cubre casos con inicio de síntomas de enero a junio de 2022 y el otro casi solo enero de 2023. No sabemos cómo se eligieron los registros de cada extracto.
- El tipo de paciente es AMBULATORIO (se atendió y se fue a su casa) u HOSPITALIZADO.
- La fecha es la de inicio de síntomas.
- Un caso confirmado tiene clasificación final de COVID-19 confirmado (por laboratorio, antígeno, asociación clínica o dictaminación).
- La letalidad es defunciones de casos confirmados entre casos confirmados.
- No hay población de referencia: son conteos de casos, no tasas por habitante.

Cubo de nivel 2: tipo de paciente x semana epidemiológica de inicio de síntomas.

Columnas:
- anio_epi, semana_epi: año y semana epidemiológica (de domingo a sábado).
- inicio_semana: domingo con que empieza la semana.
- ambulatorios, hospitalizados: casos de cada tipo de paciente con inicio de síntomas en esa semana.
- hospitalizacion_pct: hospitalizados entre el total de casos de la semana, en porcentaje.
- defunciones_confirmados: defunciones de casos confirmados con inicio de síntomas en esa semana.
Solo se incluyen las semanas que cubren los extractos.

Datos (CSV):
```csv
anio_epi,semana_epi,inicio_semana,ambulatorios,hospitalizados,hospitalizacion_pct,defunciones_confirmados
2021,52,2021-12-26,4228,26,0.61,10
2022,1,2022-01-02,67653,276,0.41,79
2022,2,2022-01-09,162777,624,0.38,168
2022,3,2022-01-16,195343,1670,0.85,561
2022,4,2022-01-23,199185,5604,2.74,1712
2022,5,2022-01-30,210550,11914,5.36,2819
2022,6,2022-02-06,136512,8686,5.98,1603
2022,7,2022-02-13,114463,7177,5.90,868
2022,8,2022-02-20,84724,5806,6.41,481
2022,9,2022-02-27,70935,5615,7.34,328
2022,10,2022-03-06,56561,5012,8.14,196
2022,11,2022-03-13,50192,4554,8.32,130
2022,12,2022-03-20,49846,4169,7.72,81
2022,13,2022-03-27,48500,4136,7.86,73
2022,14,2022-04-03,43100,3583,7.68,51
2022,15,2022-04-10,28587,3070,9.70,45
2022,16,2022-04-17,35899,3066,7.87,36
2022,17,2022-04-24,32795,2798,7.86,37
2022,18,2022-05-01,33304,2607,7.26,28
2022,19,2022-05-08,34908,2666,7.10,26
2022,20,2022-05-15,43816,2887,6.18,38
2022,21,2022-05-22,49822,2656,5.06,35
2022,22,2022-05-29,65063,2800,4.13,56
2022,23,2022-06-05,74820,2853,3.67,53
2022,24,2022-06-12,11403,567,4.74,16
2022,25,2022-06-19,13,2,13.33,0
2022,26,2022-06-26,9,1,10.00,0
2023,1,2023-01-01,60415,4673,7.18,281
2023,2,2023-01-08,32648,2119,6.09,121
2023,3,2023-01-15,45,1,2.17,0
2023,4,2023-01-22,6,0,0.00,0
2023,5,2023-01-29,2,0,0.00,0
```

Tareas:
1. Describe en 5 a 8 oraciones qué historia cuentan estos datos. Cita los números del CSV que uses.
2. Di cuál es el hallazgo principal: una tendencia, un pico, una concentración, variabilidad o una anomalía.
3. Propón al menos tres hipótesis que expliquen los patrones. Para cada una, di qué dato externo la confirmaría o la descartaría.
4. Separa con claridad lo que se observa en los datos de lo que es una hipótesis.
5. Señala qué limitaciones de estos datos podrían producir un patrón engañoso.

Responde en español. No inventes cifras que no estén en el CSV.
