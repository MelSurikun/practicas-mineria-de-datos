"""
Práctica 04, Equipo 3 (Persona 2). Copia de exportar_consultas.py de la P3 (Melanie).

Corre uno o varios .sql divididos en bloques "-- @consulta <nombre>" y guarda cada bloque como
CSV en evidencias/<carpeta>/<nombre>.csv. Separa los bloques y extrae con `psql --csv`, igual
que el de la P3. Se copió porque el de la P3 escribe en las evidencias de la P3: calcula su
carpeta raíz a partir de su propia ubicación.

Cambio respecto a la P3: el primer argumento puede ser una carpeta. En ese caso corre todos sus
.sql en orden alfabético, así no hace falta un comodín (PowerShell no expande *.sql para Python).

La contraseña se toma de PGPASSWORD o de pgpass; ninguna credencial va en el código.
Si psql está en otra ruta, define PSQL_PATH con la ruta completa.

Uso, parado en Practica04_Equipo3_MD/:
    python scripts/exportar_consultas.py sql/olap olap                  # los cinco archivos
    python scripts/exportar_consultas.py sql/olap/0D_total.sql olap     # uno solo
"""
import os
import re
import subprocess
import sys
import time

PSQL = os.environ.get("PSQL_PATH", "C:/Program Files/PostgreSQL/17/bin/psql.exe")
DB = "covid20a23sedi"
USER = "postgres"
HOST = "localhost"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def bloques(ruta_sql):
    """Regresa [(nombre, sql), ...]; lo que va antes de la primera consulta se ignora."""
    texto = open(ruta_sql, encoding="utf-8").read()
    trozos = re.split(r"^-- @consulta (\S+)\s*$", texto, flags=re.M)
    return list(zip(trozos[1::2], (s.strip() for s in trozos[2::2])))


def archivos(ruta):
    if os.path.isdir(ruta):
        return [os.path.join(ruta, f) for f in sorted(os.listdir(ruta)) if f.endswith(".sql")]
    return [ruta]


def main(ruta, carpeta):
    salida = os.path.join(RAIZ, "evidencias", carpeta)
    os.makedirs(salida, exist_ok=True)
    vistos = set()
    for ruta_sql in archivos(ruta):
        print(f"== {os.path.relpath(ruta_sql).replace(os.sep, '/')}")
        for nombre, sql in bloques(ruta_sql):
            if nombre in vistos:
                sys.exit(f"El nombre {nombre} se repite: cada bloque debe tener un nombre único.")
            vistos.add(nombre)
            t0 = time.time()
            subprocess.run(
                [PSQL, "-w", "-U", USER, "-h", HOST, "-d", DB, "-v", "ON_ERROR_STOP=1", "--csv",
                 "-f", "-", "-o", os.path.join(salida, f"{nombre}.csv")],
                input=sql.encode("utf-8"),
                check=True,
                env={**os.environ, "PGCLIENTENCODING": "UTF8"},
            )
            print(f"{nombre}: {time.time() - t0:.1f} s")
    print(f"{len(vistos)} consultas exportadas a evidencias/{carpeta}/")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
