$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $RootDir

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Se creo .env desde .env.example. Complete al menos MONGO_URI y vuelva a ejecutar este script."
    exit 1
}

Get-Content ".env" | ForEach-Object {
    if ($_ -match '^\s*#' -or $_ -match '^\s*$') {
        return
    }
    $name, $value = $_ -split '=', 2
    [System.Environment]::SetEnvironmentVariable($name, $value)
}

docker compose up -d --build postgres

Write-Host "Esperando a PostgreSQL..."
while ($true) {
    try {
        docker compose exec -T postgres pg_isready -U $env:POSTGRES_USER -d $env:POSTGRES_ADMIN_DB | Out-Null
        break
    } catch {
        Start-Sleep -Seconds 3
    }
}

docker compose up --build airflow-init
docker compose up -d airflow-webserver airflow-scheduler

Write-Host "Esperando a Airflow..."
while ($true) {
    try {
        docker compose exec -T airflow-webserver airflow db check | Out-Null
        break
    } catch {
        Start-Sleep -Seconds 5
    }
}

docker compose exec -T airflow-webserver python scripts/init_postgres.py
docker compose exec -T airflow-webserver python scripts/seed_relational.py

if ([string]::IsNullOrWhiteSpace($env:MONGO_URI)) {
    Write-Host "MONGO_URI esta vacio. PostgreSQL y Airflow quedaron listos, pero falta completar la credencial de Mongo Atlas."
    exit 1
}

docker compose exec -T airflow-webserver python scripts/seed_mongo_atlas.py
docker compose exec -T airflow-webserver python scripts/run_python_etl.py --skip-seed-relational
docker compose exec -T airflow-webserver python scripts/verify_pipeline.py

try {
    docker compose exec -T airflow-webserver airflow dags unpause lab_turismo_etl | Out-Null
} catch {
}

Write-Host "Bootstrap completado."
