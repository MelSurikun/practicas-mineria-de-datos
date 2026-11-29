# Bitácora de errores, Práctica 04

Mismo formato que en la P2 y la P3: evidencia, causa probable, solución y verificación. Cada entrada corresponde a un error real que apareció al construir la lattice.

## Error 1. La función de medición se ejecutaba tres veces por cubo

**Parte:** Persona 1, `scripts/costo_lattice.py` (paso 9) y `scripts/lattice.py --ejecutar` (paso 4).

**Evidencia.** El cálculo de costo llevaba más de 8 minutos sin terminar. En `pg_stat_activity` aparecían dos sentencias `CREATE TEMP TABLE cubo_prueba AS SELECT tipo_paciente_desc, pais, anio_mes, ...` en ejecución al mismo tiempo, más la consulta principal `SELECT nombre, (pg_temp.costo(q)).* FROM (VALUES ...)`.

**Causa probable.** Cuando una función que regresa varias columnas se escribe como `(funcion(x)).*` en la lista del SELECT, PostgreSQL la expande a `(funcion(x)).filas, (funcion(x)).bytes, (funcion(x)).milisegundos` y la evalúa una vez por cada columna. La función de costo crea una tabla temporal con el cubo, así que cada cubo se calculaba tres veces y el tiempo total se triplicaba. En `lattice.py --ejecutar` pasaba lo mismo. Ahí los resultados eran correctos (cada llamada mide su propio tiempo), pero la corrida tardaba el triple.

**Solución.** La función se llama con `LATERAL`, que la evalúa una sola vez por fila:

```sql
SELECT v.nombre, c.*
FROM (VALUES ...) AS v(orden, nombre, q),
     LATERAL pg_temp.costo(v.q) AS c;
```

El mismo cambio se hizo en `lattice.py`. La corrida interrumpida no dejó nada en la base: las tablas temporales se borran al cerrar la sesión.

**Verificación.** Se volvieron a correr `lattice.py --ejecutar` y `costo_lattice.py` con la base sin otras consultas activas. Los resultados están en `evidencias/lattice/` y `evidencias/costo/`.
