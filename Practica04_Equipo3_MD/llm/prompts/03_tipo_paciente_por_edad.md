Eres analista de datos de salud pública. Te paso el resultado de un cubo de datos (una consulta agregada) construido con el registro de casos de COVID-19 de la Secretaría de Salud de México.

Contexto de los datos:
- Cada registro es una persona estudiada por sospecha de COVID-19 en una unidad de salud. Hay 2,099,997 registros en total.
- Son dos extractos que entregó el profesor. Uno cubre casos con inicio de síntomas de enero a junio de 2022 y el otro casi solo enero de 2023. No sabemos cómo se eligieron los registros de cada extracto.
- El tipo de paciente es AMBULATORIO (se atendió y se fue a su casa) u HOSPITALIZADO.
- La fecha es la de inicio de síntomas.
- Un caso confirmado tiene clasificación final de COVID-19 confirmado (por laboratorio, antígeno, asociación clínica o dictaminación).
- La letalidad es defunciones de casos confirmados entre casos confirmados.
- No hay población de referencia: son conteos de casos, no tasas por habitante.

Cubo de nivel 2 tipo de paciente x grupo de edad (slice en cada tipo de paciente).

Columnas:
- tipo_paciente_desc: AMBULATORIO u HOSPITALIZADO.
- grupo_etario: grupo de edad en años.
- casos: casos del tipo y grupo. pct_del_tipo: porcentaje que representa el grupo dentro de su tipo de paciente.
- confirmados, defunciones_confirmados: casos confirmados y defunciones entre ellos.
- letalidad_pct: defunciones_confirmados entre confirmados, en porcentaje.
- uci_pct, intubados_pct: porcentaje de los casos que ingresó a terapia intensiva o fue intubado.
Se excluyen 34 casos con edad no válida.

Datos (CSV):
```csv
tipo_paciente_desc,grupo_etario,casos,pct_del_tipo,confirmados,defunciones_confirmados,letalidad_pct,uci_pct,intubados_pct
AMBULATORIO,0-17 (MENORES DE EDAD),219147,10.97,64446,0,0.000,0.00,0.00
AMBULATORIO,18-39,951318,47.61,424992,0,0.000,0.00,0.00
AMBULATORIO,40-59,627658,31.41,290615,0,0.000,0.00,0.00
AMBULATORIO,60 Y MÁS (PERSONAS ADULTAS MAYORES),200210,10.02,72818,0,0.000,0.00,0.00
HOSPITALIZADO,0-17 (MENORES DE EDAD),19170,18.86,2606,106,4.068,4.16,3.46
HOSPITALIZADO,18-39,18686,18.39,3979,454,11.410,3.24,3.57
HOSPITALIZADO,40-59,22062,21.71,6242,1760,28.196,3.60,4.87
HOSPITALIZADO,60 Y MÁS (PERSONAS ADULTAS MAYORES),41712,41.04,16296,7612,46.711,3.92,5.14
```

Tareas:
1. Describe en 5 a 8 oraciones qué historia cuentan estos datos. Cita los números del CSV que uses.
2. Di cuál es el hallazgo principal: una tendencia, un pico, una concentración, variabilidad o una anomalía.
3. Propón al menos tres hipótesis que expliquen los patrones. Para cada una, di qué dato externo la confirmaría o la descartaría.
4. Separa con claridad lo que se observa en los datos de lo que es una hipótesis.
5. Señala qué limitaciones de estos datos podrían producir un patrón engañoso.

Responde en español. No inventes cifras que no estén en el CSV.
