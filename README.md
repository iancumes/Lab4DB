# Lab4DB - Integracion SQL + NoSQL

Este repositorio implementa el laboratorio completo de integracion de datos entre PostgreSQL y MongoDB Atlas, con dos enfoques:

- Ejercicio 1: ETL orquestado con Apache Airflow.
- Ejercicio 2: ETL ejecutado con Python.

El flujo queda reproducible y sin pasos manuales en UIs. Solo hace falta:

1. Completar credenciales reales en `.env`.
2. Ejecutar `make bootstrap`.

## Objetivo

Integrar datos de turismo, poblacion, envejecimiento y precios Big Mac provenientes de:

- PostgreSQL como fuente relacional.
- MongoDB Atlas como fuente no relacional.

Luego cargar el resultado en un data warehouse PostgreSQL separado (`dw_turismo`) con:

- `dw.stg_pais_integrado`
- `dw.dim_pais`
- `dw.fact_indicadores_pais`
- `dw.vw_resumen_pais`

## Tecnologias elegidas

- PostgreSQL: fuente relacional y data warehouse.
- MongoDB Atlas: fuente NoSQL externa.
- Apache Airflow: herramienta ETL/orquestacion para el ejercicio 1.
- Python + pandas + SQLAlchemy + PyMongo: implementacion del ejercicio 2 y modulos compartidos.
- Docker Compose: infraestructura local reproducible.

## Arquitectura general

1. Los datasets originales se descubren automaticamente en cualquier carpeta del repo.
2. Se copian a una estructura canonica interna:
   - `data/relational/`
   - `data/mongo/`
3. PostgreSQL crea automaticamente:
   - `src_relacional`
   - `dw_turismo`
   - `airflow`
4. Se cargan los CSV en `src_relacional`.
5. Se cargan los JSON en MongoDB Atlas si la coleccion esta vacia, o se recargan si se solicita.
6. El pipeline normaliza nombres de pais usando:
   - trim
   - colapso de espacios
   - casefold
   - normalizacion Unicode
7. Se integran los datos en memoria con reglas de prioridad definidas.
8. Se carga staging y luego se refrescan dimension y hechos en el DW.
9. Airflow deja el DAG programado cada 12 horas.

## Limpieza y reglas de integracion

Hallazgo relevante del dataset:

- `pais_envejecimiento.csv` trae 101 filas con faltantes en `capital`, `continente`, `region` y `poblacion`.

Reglas implementadas:

- `capital`: primero Mongo costos, luego `pais_envejecimiento`.
- `continente`: primero Mongo costos, luego `pais_poblacion`, luego `pais_envejecimiento`.
- `region`: primero Mongo costos, luego `pais_envejecimiento`.
- `poblacion`: primero `pais_poblacion`, luego Mongo costos, luego `pais_envejecimiento`.
- `tasa_de_envejecimiento`: `pais_envejecimiento`.
- `precio_big_mac_usd`: `paises_mundo_big_mac`.

Columnas derivadas:

- `costo_total_bajo_usd`
- `costo_total_promedio_usd`
- `costo_total_alto_usd`

Cada una se calcula como suma de hospedaje + comida + transporte + entretenimiento en el nivel correspondiente.

## Mapeo de campos al DW

- `pais`: preferencia Mongo costos, luego `pais_poblacion`, luego `pais_envejecimiento`, luego Big Mac.
- `capital`: `costos_turisticos_*.json.capital`, fallback `pais_envejecimiento.capital`.
- `continente`: `costos_turisticos_*.json.continente`, fallback `pais_poblacion.continente`, fallback `pais_envejecimiento.continente`.
- `region`: `costos_turisticos_*.json.región`, fallback `pais_envejecimiento.region`.
- `poblacion`: `pais_poblacion.poblacion`, fallback `costos_turisticos_*.json.población`, fallback `pais_envejecimiento.poblacion`.
- `tasa_de_envejecimiento`: `pais_envejecimiento.tasa_de_envejecimiento`.
- `precio_big_mac_usd`: `paises_mundo_big_mac.json.precio_big_mac_usd`.
- `hospedaje_*`, `comida_*`, `transporte_*`, `entretenimiento_*`: `costos_turisticos_*.json.costos_diarios_estimados_en_dólares`.

## Estructura del proyecto

```text
.
├── airflow/
│   └── dags/
│       └── lab_turismo_etl.py
├── data/
│   ├── mongo/
│   └── relational/
├── docker/
│   ├── airflow/Dockerfile
│   └── postgres-init/01_create_databases.sh
├── scripts/
│   ├── bootstrap_all.sh
│   ├── bootstrap_all.ps1
│   ├── init_postgres.py
│   ├── seed_relational.py
│   ├── seed_mongo_atlas.py
│   ├── run_python_etl.py
│   └── verify_pipeline.py
├── sql/
│   ├── create_source.sql
│   ├── create_dw.sql
│   ├── load_source.sql
│   ├── refresh_dw.sql
│   └── insights.sql
├── src/
│   ├── config.py
│   ├── pipeline.py
│   ├── etl_programacion.py
│   ├── db/
│   ├── extract/
│   ├── transform/
│   ├── load/
│   └── utils/
├── docker-compose.yml
├── Makefile
├── requirements.txt
└── .env.example
```

## Arranque desde cero

### macOS / Linux

```bash
cp .env.example .env
make bootstrap
```

### Windows PowerShell

```powershell
Copy-Item .env.example .env
powershell -ExecutionPolicy Bypass -File scripts/bootstrap_all.ps1
```

## Variables de entorno que debes llenar manualmente

Obligatorias:

- `MONGO_URI`: URI real de MongoDB Atlas.

Segun tu entorno:

- `MONGO_DB`: nombre de la base en Atlas. Default: `lab_nosql_source`.
- `POSTGRES_PASSWORD`: si quieres cambiar la credencial local.
- `AIRFLOW_ADMIN_PASSWORD`: si quieres cambiar el usuario admin de Airflow.

Notas:

- `POSTGRES_HOST=postgres` esta pensado para los scripts ejecutados dentro del contenedor Airflow.
- Si quieres correr `python -m src.etl_programacion` directamente desde tu host, usa `POSTGRES_HOST=localhost`.
- En MongoDB Atlas puede ser necesario autorizar tu IP cliente.

## Que hace `make bootstrap`

1. Levanta PostgreSQL y Airflow con Docker Compose.
2. Espera a que PostgreSQL y Airflow esten listos.
3. Crea las bases `src_relacional`, `dw_turismo` y `airflow`.
4. Crea tablas y vista del source y del DW.
5. Descubre y copia datasets a `data/relational` y `data/mongo`.
6. Carga los CSV a PostgreSQL fuente.
7. Carga los JSON a MongoDB Atlas.
8. Ejecuta el ETL del ejercicio 2 para poblar el DW.
9. Ejecuta verificaciones automaticas.
10. Deja el DAG `lab_turismo_etl` despausado en Airflow.

## Ejercicio 1 - Airflow

El DAG es:

- `lab_turismo_etl`

Programacion:

- cada 12 horas (`0 */12 * * *`)

Ejecucion manual por terminal:

```bash
make run-airflow-etl
```

El DAG realiza:

1. Verificacion de PostgreSQL.
2. Verificacion de MongoDB Atlas.
3. Creacion de bases/tablas si no existen.
4. Carga de CSV relacionales.
5. Seed de Mongo Atlas si esta vacio o si se pide recarga.
6. Extraccion relacional.
7. Extraccion Mongo.
8. Limpieza, normalizacion e integracion.
9. Carga a staging.
10. Refresco de dimension y hechos.
11. Validacion final.

Recarga total de Mongo por DAG:

- dispara el DAG con `mongo_force_reload=true` en `dag_run.conf`.

## Ejercicio 2 - Python

Entrypoints disponibles:

```bash
make run-python-etl
```

o directamente:

```bash
python -m src.etl_programacion
python scripts/run_python_etl.py
```

Opciones utiles:

```bash
python -m src.etl_programacion --seed-mongo
python -m src.etl_programacion --seed-mongo --mongo-force-reload
python -m src.etl_programacion --skip-seed-relational
```

## Verificacion y QA

Chequeo completo:

```bash
make verify
```

Valida automaticamente:

- tablas fuente en PostgreSQL
- colecciones y documentos en MongoDB Atlas
- datos en `dw.stg_pais_integrado`
- datos en `dw.dim_pais`
- datos en `dw.fact_indicadores_pais`
- consistencia de conteos entre staging, dimension y hechos
- ausencia de duplicados por pais en staging
- ausencia de hechos huerfanos
- recomputacion de la integracion para verificar reproducibilidad
- control de paises no emparejados

Reportes generados:

- `logs/lab_pipeline.log`
- `logs/last_python_etl_summary.json`
- `logs/verification_report.json`

## Consultas analiticas

El archivo `sql/insights.sql` incluye:

- top 10 paises mas baratos
- top 10 paises mas caros
- promedio de envejecimiento por continente
- promedio de costo turistico por continente
- relacion Big Mac vs comida promedio
- paises con alto envejecimiento y bajo costo relativo
- conteos por continente
- ranking de paises
- consulta sobre `dw.vw_resumen_pais`
- deteccion simple de outliers

## Targets principales de Make

```bash
make up
make down
make bootstrap
make seed-sql
make seed-mongo
make run-python-etl
make run-airflow-etl
make verify
make logs
```

## Problemas comunes

- `MONGO_URI` vacio: el bootstrap dejara PostgreSQL y Airflow listos, pero no podra sembrar Mongo ni poblar el DW.
- Atlas bloquea la conexion: autoriza tu IP en MongoDB Atlas.
- Si corres Python desde tu host y no desde Docker, cambia `POSTGRES_HOST` a `localhost`.
- Si `docker compose build` falla, revisa conectividad a Internet para descargar la imagen de Airflow e instalar dependencias.

## Limitaciones actuales

- El fact se refresca en modo snapshot completo; no guarda historico por corrida.
- La recarga de Mongo es por coleccion completa cuando se solicita `force_reload`.
- La resolucion de paises usa normalizacion automatica y no introduce catalogos manuales salvo que hicieran falta.

## Mejoras futuras

- historizar snapshots del fact por corrida
- agregar pruebas unitarias y de integracion en CI
- agregar metricas persistidas en tabla de auditoria
- exponer dashboards o notebooks de analisis encima del DW

## Como probar el Ejercicio 1

- Trigger manual del DAG: make run-airflow-etl
- DAG implementado: airflow/dags/lab_turismo_etl.py
- Schedule configurado: cada 12 horas

## Como probar el Ejercicio 2

- Ejecuta el ETL en Python: make run-python-etl
- Entrypoint directo: python -m src.etl_programacion
- Script alterno: python scripts/run_python_etl.py

## Como verificar que el DW quedo bien

- Verificacion automatica: make verify
- Consultas analiticas listas: sql/insights.sql
- Reportes generados: logs/lab_pipeline.log, logs/last_python_etl_summary.json, logs/verification_report.json

## Validacion que si pude ejecutar aqui

- python3 -m compileall src scripts airflow/dags
- docker compose config
- Integracion real en memoria con los datasets del repo: 106 paises integrados, 0 duplicados, 0 huerfanos por pais, 0 faltantes finales en capital y region