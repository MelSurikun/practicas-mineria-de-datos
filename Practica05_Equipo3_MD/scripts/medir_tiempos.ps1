# Practica 05, Equipo 3. Paso 2: experimento de tiempos de las correlaciones en Spark.
#
# Mide la poblacion nacional con 2 workers y con 1 worker, con 2, 4 y 8 particiones de lectura,
# tres veces cada combinacion. Spearman tarda unas 22 veces mas que Pearson, asi que solo se mide
# con 4 particiones. Al final corre la linea base con pandas y resume las medianas.
#
# Antes de cada bloque hace una corrida de calentamiento (repeticion 0) que no se cuenta: la primera
# lectura de PostgreSQL es mas lenta porque los datos todavia no estan en su cache.
#
# Uso, con el cluster arriba y parados en Practica05_Equipo3_MD (tarda alrededor de una hora):
#   powershell -ExecutionPolicy Bypass -File scripts/medir_tiempos.ps1
#
# Resultados: evidencias/correlaciones/tiempos_crudos.csv, tiempos.csv y tiempos.txt.
# Este archivo va sin acentos a proposito: PowerShell 5.1 lee mal los .ps1 en UTF-8 sin BOM.

param(
    [int]$Repeticiones = 3,
    [int[]]$Particiones = @(2, 4, 8),
    [int]$ParticionesSpearman = 4
)

# Spark escribe sus registros en stderr. Con "Stop", PowerShell 5.1 los trataria como errores,
# asi que se usa "Continue" y se revisa $LASTEXITCODE de cada corrida.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path -Parent $PSScriptRoot)
$compose = @("compose", "-f", "docker/docker-compose.yml")
$crudos = "evidencias/correlaciones/tiempos_crudos.csv"

function Invoke-Spark([string[]]$Argumentos) {
    Write-Host ("  spark-submit correlaciones.py " + ($Argumentos -join " "))
    docker exec spark-master spark-submit /opt/p5/scripts/correlaciones.py @Argumentos 2>&1 |
        Where-Object { "$_" -match "^\s+(lectura|ensamblado|pearson|spearman)" } |
        ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) { throw "La corrida fallo: $($Argumentos -join ' ')" }
}

if (Test-Path $crudos) {
    $respaldo = $crudos -replace "\.csv$", ("_" + (Get-Date -Format "yyyyMMdd_HHmm") + ".csv")
    Move-Item $crudos $respaldo
    Write-Host "Ya habia tiempos. Se movieron a $respaldo"
}

$inicio = Get-Date
foreach ($workers in @(2, 1)) {
    if ($workers -eq 1) {
        docker @compose stop spark-worker-2 | Out-Null
    } else {
        docker @compose start spark-worker-2 | Out-Null
    }
    Start-Sleep -Seconds 15
    Write-Host ""
    Write-Host "== $workers worker(s)"

    Invoke-Spark @("--solo-tiempos", "--sin-spearman", "--particiones", "4", "--repeticion", "0",
                   "--workers", "$workers")
    foreach ($p in $Particiones) {
        for ($r = 1; $r -le $Repeticiones; $r++) {
            $argumentos = @("--solo-tiempos", "--particiones", "$p", "--repeticion", "$r", "--workers", "$workers")
            if ($p -ne $ParticionesSpearman) { $argumentos += "--sin-spearman" }
            Invoke-Spark $argumentos
        }
    }
}

docker @compose start spark-worker-2 | Out-Null
Write-Host ""
Write-Host "== pandas (un solo proceso)"
for ($r = 0; $r -le $Repeticiones; $r++) {
    docker exec spark-master spark-submit /opt/p5/scripts/correlaciones_pandas.py --repeticion $r 2>&1 |
        Where-Object { "$_" -match "^\s+(lectura|pearson|spearman)|Diferencia|Resultado" } |
        ForEach-Object { Write-Host "    $_" }
}

Write-Host ""
python scripts/resumir_tiempos.py
Write-Host ("Duracion total: {0:N0} minutos" -f ((Get-Date) - $inicio).TotalMinutes)
