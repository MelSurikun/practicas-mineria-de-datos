"""
Práctica 04, Equipo 3 (Persona 1). Pasos 2, 4 y 7: la lattice de cubos.

Recibe una lista de dimensiones y genera, con una función recursiva, todos sus subconjuntos.
Cada subconjunto es un cubo lógico: una consulta GROUP BY sobre la vista olap.v_hechos. Con n
dimensiones salen 2^n cubos. Ningún cubo se guarda como tabla: el script escribe el SQL de
cada uno en sql/cubos/ y, si se pide, lo registra como VISTA en el esquema olap.

Sin opciones no necesita la base. --vistas y --ejecutar usan psql, como exportar_consultas.py
de la P3: la contraseña se toma de PGPASSWORD o de pgpass, y ninguna credencial va en el
código. Si psql está en otra ruta, define PSQL_PATH con la ruta completa.

Uso, parado en Practica04_Equipo3_MD/:
    python scripts/lattice.py                        # n = 3 en el nivel más fino de cada jerarquía
    python scripts/lattice.py --n5                   # n = 5 (agrega grupo de edad y clasificación)
    python scripts/lattice.py --nivel tiempo=mes     # otro nivel de jerarquía (aquí, mes en lugar de día)
    python scripts/lattice.py --jerarquias           # los cuboides contando cada nivel de jerarquía
    python scripts/lattice.py --traza                # imprime las decisiones de la recursión
    python scripts/lattice.py --nivel tiempo=mes --vistas --ejecutar   # vistas olap.cubo_* y filas por cubo
"""
import argparse
import csv
import math
import os
import subprocess
import sys

PSQL = os.environ.get("PSQL_PATH", "C:/Program Files/PostgreSQL/17/bin/psql.exe")
DB = "covid20a23sedi"
USER = "postgres"
HOST = "localhost"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = "olap.v_hechos"

# Cada dimensión trae su jerarquía como lista de (nivel, columnas), del nivel más fino al más
# general. El nivel municipio agrupa también por entidad porque hay municipios con el mismo
# nombre en entidades distintas.
DIMENSIONES_N3 = [
    {"nombre": "tema", "descripcion": "Tipo de paciente",
     "jerarquia": [("tipo_paciente", ["tipo_paciente_desc"])]},
    {"nombre": "espacio", "descripcion": "Municipio de residencia",
     "jerarquia": [("municipio", ["nombre_entidad", "nombre_municipio"]),
                   ("entidad", ["nombre_entidad"]),
                   ("pais", ["pais"])]},
    {"nombre": "tiempo", "descripcion": "Fecha de inicio de síntomas",
     "jerarquia": [("dia", ["fecha"]),
                   ("mes", ["anio_mes"]),
                   ("trimestre", ["anio", "trimestre"]),
                   ("anio", ["anio"])]},
]
DIMENSIONES_EXTRA_N5 = [
    {"nombre": "edad", "descripcion": "Grupo de edad",
     "jerarquia": [("grupo_edad", ["orden_grupo_etario", "grupo_etario"])]},
    {"nombre": "diagnostico", "descripcion": "Grupo de clasificación final",
     "jerarquia": [("clasificacion", ["grupo_clasificacion"])]},
]

# (alias, expresión). Las medidas no aditivas se calculan desde los hechos en cada cubo.
MEDIDAS = [
    ("casos", "count(*)"),
    ("confirmados", "sum(confirmados)"),
    ("hospitalizados", "sum(hospitalizados)"),
    ("defunciones", "sum(defunciones)"),
    ("letalidad_pct", "round(100.0 * sum(defunciones_confirmados) / nullif(sum(confirmados), 0), 3)"),
    ("edad_prom", "round(avg(edad_anios), 2)"),
    ("edad_min", "min(edad_anios)"),
    ("edad_max", "max(edad_anios)"),
    ("edad_desv", "round(stddev_samp(edad_anios), 2)"),
    ("dias_ingreso_prom", "round(avg(dias_sintomas_a_ingreso), 2)"),
    ("dias_ingreso_min", "min(dias_sintomas_a_ingreso)"),
    ("dias_ingreso_max", "max(dias_sintomas_a_ingreso)"),
    ("dias_ingreso_desv", "round(stddev_samp(dias_sintomas_a_ingreso), 2)"),
]


# ---------------------------------------------------------------------------------------
# La recursión
# ---------------------------------------------------------------------------------------
def subconjuntos(dims, i=0, actual=(), traza=None):
    """Todos los subconjuntos de dims, de forma recursiva.

    Caso base: si ya se decidió sobre todas las dimensiones (i == len(dims)), el camino
    recorrido es un subconjunto y se regresa.
    Paso recursivo: para la dimensión i se abren dos ramas, una que la incluye y otra que no.
    Cada rama decide sobre las dimensiones que faltan. Con n dimensiones hay 2^n caminos.
    """
    if i == len(dims):
        if traza is not None:
            traza.append("    " * i + f"-> cubo {nombre_cubo(actual)}")
        return [actual]
    if traza is not None:
        traza.append("    " * i + f"{dims[i]['nombre']}: incluir")
    con = subconjuntos(dims, i + 1, actual + (dims[i],), traza)
    if traza is not None:
        traza.append("    " * i + f"{dims[i]['nombre']}: no incluir")
    sin = subconjuntos(dims, i + 1, actual, traza)
    return con + sin


def cuboides(dims, i=0, actual=()):
    """La misma recursión, pero en cada dimensión elige uno de sus niveles o ninguno (todos).

    Regresa tuplas de (dimensión, nivel). Con jerarquías de L1, L2, ... niveles hay
    (L1 + 1) x (L2 + 1) x ... cuboides.
    """
    if i == len(dims):
        return [actual]
    resultado = cuboides(dims, i + 1, actual)  # la dimensión no participa (nivel «todos»)
    for nivel, _ in dims[i]["jerarquia"]:
        resultado += cuboides(dims, i + 1, actual + ((dims[i], nivel),))
    return resultado


# ---------------------------------------------------------------------------------------
# Nombres y SQL
# ---------------------------------------------------------------------------------------
def columnas_de(dim, nivel):
    return dict(dim["jerarquia"])[nivel]


def nombre_cubo(cubo, niveles=None):
    """cubo es una tupla de dimensiones; niveles, un dict dimensión -> nivel."""
    if not cubo:
        return "cubo_0d_total"
    niveles = niveles or {}
    partes = [niveles.get(d["nombre"], d["jerarquia"][0][0]) for d in cubo]
    return f"cubo_{len(cubo)}d_" + "_".join(partes)


def sql_cubo(cubo, niveles, ordenar=True):
    """SELECT de un cubo. El cubo de nivel 0 no lleva GROUP BY."""
    cols = []
    for d in cubo:
        cols += columnas_de(d, niveles[d["nombre"]])
    medidas = ",\n       ".join(f"{expr} AS {alias}" for alias, expr in MEDIDAS)
    if not cols:
        return f"SELECT {medidas}\nFROM {FUENTE}"
    lista = ", ".join(cols)
    sql = f"SELECT {lista},\n       {medidas}\nFROM {FUENTE}\nGROUP BY {lista}"
    if ordenar:
        sql += f"\nORDER BY {lista}"
    return sql


def encabezado(cubo, niveles, n):
    dims = ", ".join(f"{d['nombre']} ({niveles[d['nombre']]})" for d in cubo) or "ninguna"
    return (f"-- Práctica 04, Equipo 3. Generado por scripts/lattice.py: no editar a mano.\n"
            f"-- {nombre_cubo(cubo, niveles)}: cubo de nivel {len(cubo)} en una lattice de n = {n} "
            f"(2^{n} = {2 ** n} cubos).\n"
            f"-- Dimensiones (nivel de jerarquía): {dims}.\n"
            f"-- Cubo lógico: se calcula al consultarlo, no se guarda como tabla.\n")


# ---------------------------------------------------------------------------------------
# psql (mismo patrón que exportar_consultas.py de la P3)
# ---------------------------------------------------------------------------------------
def psql(sql, csv_salida=False):
    """Corre sql en una sola sesión de psql y regresa lo que imprime."""
    args = [PSQL, "-w", "-q", "-U", USER, "-h", HOST, "-d", DB, "-v", "ON_ERROR_STOP=1", "-f", "-"]
    if csv_salida:
        args.insert(1, "--csv")
    r = subprocess.run(args, input=sql.encode("utf-8"), capture_output=True,
                       env={**os.environ, "PGCLIENTENCODING": "UTF8"})
    if r.returncode != 0:
        sys.exit("psql fallo:\n" + r.stderr.decode("utf-8", "replace"))
    return r.stdout.decode("utf-8")


def literal(texto):
    """Cadena con dollar quoting, para pasar el SQL de un cubo como texto."""
    return f"$cubo${texto}$cubo$"


# Función temporal (pg_temp): desaparece al cerrar la sesión y no deja nada en la base.
FUNCION_MEDIR = """
CREATE FUNCTION pg_temp.medir(q text, OUT filas bigint, OUT suma_casos bigint, OUT milisegundos numeric)
LANGUAGE plpgsql AS $f$
DECLARE t0 timestamptz;
BEGIN
    t0 := clock_timestamp();
    EXECUTE 'SELECT count(*), sum(casos) FROM (' || q || ') c' INTO filas, suma_casos;
    milisegundos := round(extract(epoch FROM clock_timestamp() - t0)::numeric * 1000, 1);
END $f$;
"""


# ---------------------------------------------------------------------------------------
# Programa
# ---------------------------------------------------------------------------------------
def leer_niveles(texto, dims):
    niveles = {d["nombre"]: d["jerarquia"][0][0] for d in dims}
    if texto:
        for par in texto.split(","):
            dim, nivel = (x.strip() for x in par.split("="))
            d = next((d for d in dims if d["nombre"] == dim), None)
            if d is None:
                sys.exit(f"No existe la dimensión {dim}. Opciones: {', '.join(niveles)}")
            if nivel not in dict(d["jerarquia"]):
                sys.exit(f"{dim} no tiene el nivel {nivel}. Opciones: {', '.join(dict(d['jerarquia']))}")
            niveles[dim] = nivel
    return niveles


def etiqueta_de(n, niveles, dims):
    """n3, o n3_mes si se cambió algún nivel, para no pisar la salida de otra corrida."""
    cambios = [niveles[d["nombre"]] for d in dims if niveles[d["nombre"]] != d["jerarquia"][0][0]]
    return f"n{n}" + ("_" + "_".join(cambios) if cambios else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--n5", action="store_true", help="usar 5 dimensiones en lugar de 3")
    p.add_argument("--nivel", help="niveles de jerarquía, por ejemplo tiempo=mes,espacio=entidad")
    p.add_argument("--jerarquias", action="store_true", help="listar los cuboides con cada nivel de jerarquía")
    p.add_argument("--traza", action="store_true", help="imprimir las decisiones de la recursión")
    p.add_argument("--vistas", action="store_true", help="crear cada cubo como vista olap.cubo_* (necesita la base)")
    p.add_argument("--ejecutar", action="store_true", help="contar filas y medir el tiempo de cada cubo (necesita la base)")
    a = p.parse_args()

    dims = DIMENSIONES_N3 + (DIMENSIONES_EXTRA_N5 if a.n5 else [])
    n = len(dims)
    niveles = leer_niveles(a.nivel, dims)
    etiqueta = etiqueta_de(n, niveles, dims)
    carpeta_sql = os.path.join(RAIZ, "sql", "cubos", f"n{n}")
    carpeta_ev = os.path.join(RAIZ, "evidencias", "lattice")
    os.makedirs(carpeta_sql, exist_ok=True)
    os.makedirs(carpeta_ev, exist_ok=True)

    traza = [] if a.traza else None
    cubos = sorted(subconjuntos(dims, traza=traza), key=len)  # sorted es estable: conserva el orden de la recursión

    salida = [f"Lattice de cubos con n = {n} dimensiones: " + ", ".join(d["nombre"] for d in dims),
              "Nivel de jerarquía de cada dimensión: "
              + ", ".join(f"{d['nombre']} = {niveles[d['nombre']]}" for d in dims),
              f"Fuente: {FUENTE}. Medidas: " + ", ".join(alias for alias, _ in MEDIDAS),
              f"Total esperado: 2^{n} = {2 ** n} cubos", ""]
    if traza is not None:
        salida += ["Decisiones de la recursión (incluir o no cada dimensión):"] + traza + [""]

    filas_csv = []
    for k in range(n + 1):
        del_nivel = [c for c in cubos if len(c) == k]
        esperado = math.comb(n, k)
        assert len(del_nivel) == esperado, f"nivel {k}: {len(del_nivel)} cubos, se esperaban {esperado}"
        salida.append(f"Nivel {k} ({k}D): C({n},{k}) = {esperado} cubo{'s' if esperado != 1 else ''}")
        for c in del_nivel:
            nombre = nombre_cubo(c, niveles)
            ruta = os.path.join(carpeta_sql, f"{nombre}.sql")
            with open(ruta, "w", encoding="utf-8", newline="\n") as f:
                f.write(encabezado(c, niveles, n) + "\n" + sql_cubo(c, niveles) + ";\n")
            dims_txt = " x ".join(d["nombre"] for d in c) or "(sin dimensiones)"
            relativa = os.path.relpath(ruta, RAIZ).replace(os.sep, "/")
            salida.append(f"    {nombre:<52} {dims_txt:<40} {relativa}")
            filas_csv.append({"nivel": k, "cubo": nombre, "dimensiones": " x ".join(d["nombre"] for d in c),
                              "niveles_jerarquia": " x ".join(niveles[d["nombre"]] for d in c),
                              "columnas_group_by": ", ".join(col for d in c for col in columnas_de(d, niveles[d["nombre"]])),
                              "archivo": relativa})
    assert len(cubos) == 2 ** n
    salida += ["", f"Comprobación: {len(cubos)} cubos generados = 2^{n}. Cada nivel tiene C({n},k) cubos. OK"]

    if a.jerarquias:
        todos = cuboides(dims)
        producto = math.prod(len(d["jerarquia"]) + 1 for d in dims)
        assert len(todos) == producto
        formula = " x ".join(f"({len(d['jerarquia'])} + 1)" for d in dims)
        salida += ["", f"Cuboides contando los niveles de jerarquía: {formula} = {producto}"]
        por_nivel = {}
        for c in todos:
            por_nivel[len(c)] = por_nivel.get(len(c), 0) + 1
        salida += [f"    {k}D: {v}" for k, v in sorted(por_nivel.items())]
        with open(os.path.join(carpeta_ev, f"cuboides_jerarquia_n{n}.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["nivel"] + [d["nombre"] for d in dims])
            for c in sorted(todos, key=len):
                elegido = {d["nombre"]: nivel for d, nivel in c}
                w.writerow([len(c)] + [elegido.get(d["nombre"], "todos") for d in dims])

    if a.vistas:
        bloques = ["SET client_encoding = 'UTF8';", "\\set ON_ERROR_STOP on", "BEGIN;"]
        for c in cubos:
            nombre = nombre_cubo(c, niveles)
            assert len(nombre) <= 63, f"{nombre} pasa de 63 caracteres"
            bloques.append(f"CREATE OR REPLACE VIEW olap.{nombre} AS\n{sql_cubo(c, niveles, ordenar=False)};")
            bloques.append(f"COMMENT ON VIEW olap.{nombre} IS 'Práctica 4: cubo lógico de nivel {len(c)} "
                           f"generado por scripts/lattice.py. Vista, no tabla.';")
        bloques.append("COMMIT;")
        ruta_vistas = os.path.join(RAIZ, "sql", "cubos", f"crear_vistas_{etiqueta}.sql")
        with open(ruta_vistas, "w", encoding="utf-8", newline="\n") as f:
            f.write("-- Práctica 04, Equipo 3. Generado por scripts/lattice.py --vistas: no editar a mano.\n"
                    "-- Registra cada cubo como VISTA en el esquema olap. Ninguna es tabla.\n\n"
                    + "\n\n".join(bloques) + "\n")
        psql(open(ruta_vistas, encoding="utf-8").read())
        salida += ["", f"Vistas creadas en olap: {len(cubos)} (archivo {os.path.relpath(ruta_vistas, RAIZ)})"]

    if a.ejecutar:
        valores = ",\n".join(f"({len(c)}, '{nombre_cubo(c, niveles)}', {literal(sql_cubo(c, niveles, ordenar=False))})"
                             for c in cubos)
        # LATERAL llama la función una vez por cubo. Con (pg_temp.medir(q)).* PostgreSQL la
        # llamaría una vez por cada columna de salida (bitácora, error 1).
        consulta = (FUNCION_MEDIR + "\nSELECT v.nivel, v.cubo, m.*\n"
                    f"FROM (VALUES\n{valores}\n) AS v(nivel, cubo, q),\n"
                    "     LATERAL pg_temp.medir(v.q) AS m\nORDER BY v.nivel, v.cubo;\n")
        texto = psql(consulta, csv_salida=True)
        ruta = os.path.join(carpeta_ev, f"filas_por_cubo_{etiqueta}.csv")
        with open(ruta, "w", encoding="utf-8", newline="") as f:
            f.write(texto)
        salida += ["", "Filas, suma de casos y tiempo de cada cubo:"]
        for fila in csv.DictReader(texto.splitlines()):
            assert int(fila["suma_casos"]) == 2099997, f"{fila['cubo']} no suma los 2,099,997 casos"
            salida.append(f"    {fila['cubo']:<52} {int(fila['filas']):>10,} filas {float(fila['milisegundos']):>10,.1f} ms")
        salida.append("Comprobación: todos los cubos suman 2,099,997 casos. OK")

    texto = "\n".join(salida) + "\n"
    print(texto, end="")
    with open(os.path.join(carpeta_ev, f"lattice_{etiqueta}.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    with open(os.path.join(carpeta_ev, f"lattice_{etiqueta}.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas_csv[0]))
        w.writeheader()
        w.writerows(filas_csv)


if __name__ == "__main__":
    main()
