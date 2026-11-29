"""
Práctica 04, Equipo 3 (Persona 1). Paso 9: ¿cuánto cuesta generar todos los cubos?

Mide, para cada cubo, lo que costaría materializarlo: filas, bytes y tiempo de cálculo. Para
medir crea el cubo como TABLA TEMPORAL dentro de una función de pg_temp, toma su tamaño con
pg_total_relation_size y la borra en el acto. Al cerrar la sesión no queda nada en la base.

Mide cuatro cosas:
    A. Los 8 cubos de n = 3 en el nivel más fino (día y municipio), uno por uno.
    B. Los 40 cuboides que resultan de contar cada nivel de jerarquía, uno por uno.
    C. Los mismos 8 cubos de A en una sola consulta con GROUP BY CUBE.
    D. Los mismos 40 cuboides de B en una sola consulta con GROUPING SETS (CUBE x ROLLUP x ROLLUP).
También calcula el máximo teórico de celdas de cada cubo (producto de cardinalidades) y lo
compara con las filas reales.

Escribe en evidencias/costo/: costo_n3.csv, costo_cuboides.csv, cube_vs_separado.csv y resumen.md.
Usa psql como lattice.py: la contraseña sale de PGPASSWORD o de pgpass.

Uso, parado en Practica04_Equipo3_MD/ (tarda unos minutos):
    python scripts/costo_lattice.py
"""
import csv
import math
import os

from lattice import DIMENSIONES_N3, MEDIDAS, cuboides, literal, nombre_cubo, psql, sql_cubo, subconjuntos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "evidencias", "costo")

FUNCION_COSTO = """
CREATE FUNCTION pg_temp.costo(q text, OUT filas bigint, OUT bytes bigint, OUT milisegundos numeric)
LANGUAGE plpgsql AS $f$
DECLARE t0 timestamptz;
BEGIN
    t0 := clock_timestamp();
    EXECUTE 'CREATE TEMP TABLE cubo_prueba AS ' || q;
    GET DIAGNOSTICS filas = ROW_COUNT;
    milisegundos := round(extract(epoch FROM clock_timestamp() - t0)::numeric * 1000, 1);
    bytes := pg_total_relation_size('pg_temp.cubo_prueba');
    EXECUTE 'DROP TABLE pg_temp.cubo_prueba';
END $f$;
"""


def leer_csv(texto):
    return list(csv.DictReader(texto.splitlines()))


def medir(etiquetas_y_consultas):
    """[(nombre, sql), ...] -> dict nombre -> fila con filas, bytes y milisegundos."""
    valores = ",\n".join(f"({i}, '{nombre}', {literal(q)})" for i, (nombre, q) in enumerate(etiquetas_y_consultas))
    # LATERAL llama la función una vez por cubo. Con (pg_temp.costo(q)).* PostgreSQL la llamaría
    # una vez por cada columna de salida (bitácora, error 1).
    consulta = (FUNCION_COSTO + "\nSELECT v.nombre, c.*\n"
                f"FROM (VALUES\n{valores}\n) AS v(orden, nombre, q),\n"
                "     LATERAL pg_temp.costo(v.q) AS c\nORDER BY v.orden;\n")
    return {r["nombre"]: r for r in leer_csv(psql(consulta, csv_salida=True))}


def cardinalidades(dims):
    """Valores distintos de cada nivel de cada jerarquía, para el máximo teórico."""
    partes = []
    for d in dims:
        for nivel, cols in d["jerarquia"]:
            expr = cols[0] if len(cols) == 1 else "(" + ", ".join(cols) + ")"
            partes.append(f"count(DISTINCT {expr}) AS \"{nivel}\"")
    fila = leer_csv(psql("SELECT " + ",\n       ".join(partes) + "\nFROM olap.v_hechos;", csv_salida=True))[0]
    return {k: int(v) for k, v in fila.items()}


def mb(b):
    return f"{int(b) / 1024 / 1024:,.2f} MB"


def main():
    os.makedirs(SALIDA, exist_ok=True)
    dims = DIMENSIONES_N3
    finos = {d["nombre"]: d["jerarquia"][0][0] for d in dims}
    card = cardinalidades(dims)
    print("Cardinalidades:", card)

    tam = leer_csv(psql("SELECT pg_relation_size('dw.fact_casos_covid') AS tabla, "
                        "pg_total_relation_size('dw.fact_casos_covid') AS con_indices;", csv_salida=True))[0]
    bytes_hechos, bytes_hechos_idx = int(tam["tabla"]), int(tam["con_indices"])

    # A. Los 8 cubos de n = 3, uno por uno.
    cubos = sorted(subconjuntos(dims), key=len)
    consultas_a = [(nombre_cubo(c, finos), sql_cubo(c, finos, ordenar=False)) for c in cubos]
    print("A. 8 cubos de n = 3 uno por uno...")
    res_a = medir(consultas_a)
    filas_a = []
    for c in cubos:
        nombre = nombre_cubo(c, finos)
        r = res_a[nombre]
        maximo = math.prod(card[finos[d["nombre"]]] for d in c)
        filas_a.append({"nivel": len(c), "cubo": nombre, "filas": int(r["filas"]), "max_teorico": maximo,
                        "densidad_pct": round(100 * int(r["filas"]) / maximo, 3),
                        "bytes": int(r["bytes"]), "milisegundos": float(r["milisegundos"])})

    # B. Los 40 cuboides con niveles de jerarquía, uno por uno.
    todos = sorted(cuboides(dims), key=len)
    consultas_b, filas_b = [], []
    for c in todos:
        cubo = tuple(d for d, _ in c)
        niveles = {d["nombre"]: nivel for d, nivel in c}
        consultas_b.append((nombre_cubo(cubo, niveles), sql_cubo(cubo, niveles, ordenar=False)))
    print(f"B. {len(todos)} cuboides uno por uno...")
    res_b = medir(consultas_b)
    for c, (nombre, _) in zip(todos, consultas_b):
        r = res_b[nombre]
        elegido = {d["nombre"]: nivel for d, nivel in c}
        maximo = math.prod(card[nivel] for _, nivel in c)
        filas_b.append({"nivel": len(c), "cuboide": nombre,
                        **{d["nombre"]: elegido.get(d["nombre"], "todos") for d in dims},
                        "filas": int(r["filas"]), "max_teorico": maximo,
                        "densidad_pct": round(100 * int(r["filas"]) / maximo, 3),
                        "bytes": int(r["bytes"]), "milisegundos": float(r["milisegundos"])})

    # C y D. Todo en una sola consulta.
    medidas = ",\n       ".join(f"{expr} AS {alias}" for alias, expr in MEDIDAS)
    q_cube = ("SELECT tipo_paciente_desc, nombre_entidad, nombre_municipio, fecha,\n"
              f"       {medidas}\nFROM olap.v_hechos\n"
              "GROUP BY CUBE (tipo_paciente_desc, (nombre_entidad, nombre_municipio), fecha)")
    q_sets = ("SELECT tipo_paciente_desc, pais, nombre_entidad, nombre_municipio, anio, trimestre, anio_mes, fecha,\n"
              f"       {medidas}\nFROM olap.v_hechos\n"
              "GROUP BY CUBE (tipo_paciente_desc),\n"
              "         ROLLUP (pais, nombre_entidad, nombre_municipio),\n"
              "         ROLLUP (anio, trimestre, anio_mes, fecha)")
    print("C y D. GROUP BY CUBE y GROUPING SETS...")
    res_cd = medir([("group_by_cube_8", q_cube), ("grouping_sets_40", q_sets)])
    with open(os.path.join(SALIDA, "consultas_cube.sql"), "w", encoding="utf-8", newline="\n") as f:
        f.write("-- Práctica 04, Equipo 3. Generado por scripts/costo_lattice.py: las dos consultas que\n"
                "-- calculan todos los cubos de una vez (solo se midieron, no se guardaron).\n\n"
                "-- C. Los 8 cubos de n = 3 (2^3 conjuntos de agrupación)\n" + q_cube + ";\n\n"
                "-- D. Los 40 cuboides con jerarquías: 2 x 4 x 5 conjuntos de agrupación\n" + q_sets + ";\n")

    comparacion = [
        {"metodo": "8 cubos de n = 3, uno por uno", "cubos": 8,
         "filas": sum(r["filas"] for r in filas_a), "bytes": sum(r["bytes"] for r in filas_a),
         "milisegundos": round(sum(r["milisegundos"] for r in filas_a), 1)},
        {"metodo": "8 cubos de n = 3, GROUP BY CUBE", "cubos": 8,
         "filas": int(res_cd["group_by_cube_8"]["filas"]), "bytes": int(res_cd["group_by_cube_8"]["bytes"]),
         "milisegundos": float(res_cd["group_by_cube_8"]["milisegundos"])},
        {"metodo": "40 cuboides con jerarquías, uno por uno", "cubos": len(todos),
         "filas": sum(r["filas"] for r in filas_b), "bytes": sum(r["bytes"] for r in filas_b),
         "milisegundos": round(sum(r["milisegundos"] for r in filas_b), 1)},
        {"metodo": "40 cuboides con jerarquías, GROUPING SETS", "cubos": len(todos),
         "filas": int(res_cd["grouping_sets_40"]["filas"]), "bytes": int(res_cd["grouping_sets_40"]["bytes"]),
         "milisegundos": float(res_cd["grouping_sets_40"]["milisegundos"])},
    ]

    for nombre, filas in (("costo_n3.csv", filas_a), ("costo_cuboides.csv", filas_b), ("cube_vs_separado.csv", comparacion)):
        with open(os.path.join(SALIDA, nombre), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)

    # Resumen en Markdown.
    total_b = comparacion[2]["bytes"]
    grandes = sorted(filas_b, key=lambda r: r["bytes"], reverse=True)
    umbral = 20000
    chicos = [r for r in filas_b if r["filas"] <= umbral]
    r = ["# Costo de generar todos los cubos (paso 9)", "",
         "Generado por `scripts/costo_lattice.py`. Cada cubo se creó como tabla temporal para medirlo y se "
         "borró en el acto. No queda ninguno guardado en la base.", "",
         f"Tabla de hechos de referencia: {mb(bytes_hechos)} sin índices y {mb(bytes_hechos_idx)} con índices "
         f"(2,099,997 filas).", "",
         "Cardinalidades usadas para el máximo teórico: "
         + ", ".join(f"{k} = {v:,}" for k, v in card.items()) + ".", "",
         "## A. Los 8 cubos de n = 3 (tiempo a nivel día y espacio a nivel municipio)", "",
         "| Nivel | Cubo | Filas | Máximo teórico | Densidad | Tamaño | Tiempo |", "|---|---|---|---|---|---|---|"]
    r += [f"| {x['nivel']}D | `{x['cubo']}` | {x['filas']:,} | {x['max_teorico']:,} | {x['densidad_pct']} % "
          f"| {mb(x['bytes'])} | {x['milisegundos'] / 1000:.1f} s |" for x in filas_a]
    r += ["", "## B. Los 40 cuboides con niveles de jerarquía", "",
          f"Total: {sum(x['filas'] for x in filas_b):,} filas y {mb(total_b)}, "
          f"{100 * total_b / bytes_hechos:.1f} % del tamaño de la tabla de hechos sin índices. "
          f"Calcularlos uno por uno tomó {comparacion[2]['milisegundos'] / 1000:.1f} s.", "",
          "Los cinco más grandes:", "", "| Cuboide | Filas | Tamaño | % del total de los 40 |", "|---|---|---|---|"]
    r += [f"| `{x['cuboide']}` | {x['filas']:,} | {mb(x['bytes'])} | {100 * x['bytes'] / total_b:.1f} % |"
          for x in grandes[:5]]
    r += ["", f"Cuboides con {umbral:,} filas o menos: {len(chicos)} de {len(filas_b)}. Juntos ocupan "
          f"{mb(sum(x['bytes'] for x in chicos))}.", "",
          "## C y D. Todo en una sola consulta", "",
          "| Método | Cubos | Filas | Tamaño | Tiempo |", "|---|---|---|---|---|"]
    r += [f"| {x['metodo']} | {x['cubos']} | {x['filas']:,} | {mb(x['bytes'])} | {x['milisegundos'] / 1000:.1f} s |"
          for x in comparacion]
    r += ["", "Las dos consultas están en `consultas_cube.sql`.", ""]
    with open(os.path.join(SALIDA, "resumen.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(r))
    print("\n".join(r))


if __name__ == "__main__":
    main()
