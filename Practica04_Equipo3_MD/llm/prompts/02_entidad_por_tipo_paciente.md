Eres analista de datos de salud pública. Te paso el resultado de un cubo de datos (una consulta agregada) construido con el registro de casos de COVID-19 de la Secretaría de Salud de México.

Contexto de los datos:
- Cada registro es una persona estudiada por sospecha de COVID-19 en una unidad de salud. Hay 2,099,997 registros en total.
- Son dos extractos que entregó el profesor. Uno cubre casos con inicio de síntomas de enero a junio de 2022 y el otro casi solo enero de 2023. No sabemos cómo se eligieron los registros de cada extracto.
- El tipo de paciente es AMBULATORIO (se atendió y se fue a su casa) u HOSPITALIZADO.
- La fecha es la de inicio de síntomas.
- Un caso confirmado tiene clasificación final de COVID-19 confirmado (por laboratorio, antígeno, asociación clínica o dictaminación).
- La letalidad es defunciones de casos confirmados entre casos confirmados.
- No hay población de referencia: son conteos de casos, no tasas por habitante.

Cubo de nivel 2 tipo de paciente x municipio, con roll-up de municipio a entidad y a país.

Columnas:
- nivel: entidad o país (la última fila es el total nacional).
- ambito: entidad federativa de residencia del paciente.
- casos: casos con residencia en esa entidad. pct_casos_nacional: su porcentaje del total nacional.
- ambulatorios, hospitalizados: casos de cada tipo de paciente.
- hospitalizacion_pct: hospitalizados entre casos, en porcentaje.

Datos (CSV):
```csv
nivel,ambito,casos,pct_casos_nacional,ambulatorios,hospitalizados,hospitalizacion_pct
entidad,CIUDAD DE MÉXICO,669728,31.89,657826,11902,1.78
entidad,MÉXICO,180121,8.58,162776,17345,9.63
entidad,SAN LUIS POTOSÍ,110904,5.28,108846,2058,1.86
entidad,NUEVO LEÓN,106621,5.08,94953,11668,10.94
entidad,SINALOA,86803,4.13,84767,2036,2.35
entidad,GUANAJUATO,86025,4.10,82671,3354,3.90
entidad,JALISCO,71890,3.42,66296,5594,7.78
entidad,PUEBLA,55582,2.65,50230,5352,9.63
entidad,VERACRUZ DE IGNACIO DE LA LLAVE,52275,2.49,48201,4074,7.79
entidad,CHIAPAS,49025,2.33,48232,793,1.62
entidad,TAMAULIPAS,40974,1.95,37826,3148,7.68
entidad,BAJA CALIFORNIA SUR,39343,1.87,38247,1096,2.79
entidad,AGUASCALIENTES,38999,1.86,36918,2081,5.34
entidad,MORELOS,38874,1.85,37711,1163,2.99
entidad,BAJA CALIFORNIA,38627,1.84,36375,2252,5.83
entidad,CHIHUAHUA,37494,1.79,35232,2262,6.03
entidad,SONORA,37194,1.77,35449,1745,4.69
entidad,QUERÉTARO,36452,1.74,34213,2239,6.14
entidad,TABASCO,35741,1.70,31708,4033,11.28
entidad,OAXACA,35532,1.69,33353,2179,6.13
entidad,COAHUILA DE ZARAGOZA,35366,1.68,32829,2537,7.17
entidad,HIDALGO,34126,1.63,32508,1618,4.74
entidad,YUCATÁN,29167,1.39,27785,1382,4.74
entidad,GUERRERO,23190,1.10,21481,1709,7.37
entidad,MICHOACÁN DE OCAMPO,20469,0.97,18736,1733,8.47
entidad,ZACATECAS,17641,0.84,16704,937,5.31
entidad,NAYARIT,17539,0.84,16707,832,4.74
entidad,COLIMA,16645,0.79,16150,495,2.97
entidad,QUINTANA ROO,16111,0.77,15225,886,5.50
entidad,TLAXCALA,15350,0.73,14081,1269,8.27
entidad,DURANGO,14987,0.71,13563,1424,9.50
entidad,CAMPECHE,11202,0.53,10768,434,3.87
país,TOTAL NACIONAL,2099997,100.00,1998367,101630,4.84
```

Tareas:
1. Describe en 5 a 8 oraciones qué historia cuentan estos datos. Cita los números del CSV que uses.
2. Di cuál es el hallazgo principal: una tendencia, un pico, una concentración, variabilidad o una anomalía.
3. Propón al menos tres hipótesis que expliquen los patrones. Para cada una, di qué dato externo la confirmaría o la descartaría.
4. Separa con claridad lo que se observa en los datos de lo que es una hipótesis.
5. Señala qué limitaciones de estos datos podrían producir un patrón engañoso.

Responde en español. No inventes cifras que no estén en el CSV.
