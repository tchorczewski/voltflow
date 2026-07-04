# Voltflow

Voltflow is a Python project for collecting day-ahead electricity price data, loading it into PostgreSQL, and producing analysis reports as JSON output.

## Project overview

The application follows a straightforward ETL-style flow:

1. Download price data from the configured source.
2. Persist the returned JSON payloads under [src/data/input](src/data/input).
3. Deduplicate and reshape the data into a predictable schema.
4. Insert the prepared rows into PostgreSQL.
5. Generate reports and write them to JSON files under [src/data/output](src/data/output).

## Repository layout

- [main.py](main.py) - application entry point.
- [src/ingest/client.py](src/ingest/client.py) - download helpers and file persistence logic.
- [src/transform/dedupe.py](src/transform/dedupe.py) - deduplication and column renaming logic.
- [src/utils/pipeline.py](src/utils/pipeline.py) - orchestration for ingestion, transformation, and loading.
- [src/utils/loader.py](src/utils/loader.py) - writes transformed dataframes into PostgreSQL.
- [src/db/connection.py](src/db/connection.py) - PostgreSQL connection helper.
- [src/db/init.sql](src/db/init.sql) - database table initialization.
- [src/reporting/reports.py](src/reporting/reports.py) - report implementations.
- [src/utils/writer.py](src/utils/writer.py) - serializes report dataframes to JSON.
- [src/transform/spark_session.py](src/transform/spark_session.py) - SparkSession setup, including the PostgreSQL JDBC dependency.
- [src/data/input](src/data/input) - input JSON files.
- [src/data/output](src/data/output) - generated report JSON files.

## Runtime requirements

The project is Python-based and declares its dependencies in [requirements.txt](requirements.txt). The container image is defined in [dockerfile](dockerfile), and the orchestration stack is defined in [docker-compose.yml](docker-compose.yml).

## Environment configuration

The application expects a `.env` file at the repository root. Create it before running locally or with Docker Compose. The code reads the following variables:

- `DB_HOST`
- `DB_DATABASE`
- `DB_USER`
- `DB_PASSWORD`
- `DB_PORT`

Example `.env` content:

```env
DB_HOST=database
DB_DATABASE=voltflow
DB_USER=voltflow
DB_PASSWORD=voltflow
DB_PORT=5432
```

For local execution outside Docker, set `DB_HOST=localhost` or the host where PostgreSQL is running.

## Local build and run

1. Create and activate a virtual environment.
2. Install dependencies from [requirements.txt](requirements.txt).
3. Create a `.env` file with the database settings above.
4. Run the application:

```bash
python main.py
```

## Docker build and run

Build the image from [dockerfile](dockerfile):

```bash
docker build -t voltflow .
```

Run the stack from [docker-compose.yml](docker-compose.yml):

```bash
docker compose up --build
```

The Compose file defines two services:

- `database` using PostgreSQL
- `app` built from the repository Dockerfile

The database service mounts [src/db/init.sql](src/db/init.sql) into the PostgreSQL initialization directory, so the table structure is created automatically when the database starts.

## Data structure

### Input data

Raw input files are stored in [src/data/input](src/data/input) as JSON files named like `dayaheadprices_YYYY-MM-DD.json`.

These files are written by the ingestion layer from the API response payload.

### Output data

Generated reports are written to [src/data/output](src/data/output) as JSON files named like `report_YYYY-MM-DD.json`.

Each output file contains a top-level JSON object keyed by report name. Each report value is an array of objects representing the rows returned by that report.

## Missing data handling

The ingestion logic includes a gap-filling step in [src/ingest/client.py](src/ingest/client.py). It scans the available files in [src/data/input](src/data/input), extracts dates from the filenames, and compares consecutive dates.

If the gap between two consecutive input files is greater than one day, the pipeline treats that as missing data and calls the download logic for each missing day in between. This is implemented by the gap-detection routine that builds tuples of `(start_date, end_date, gap_size)` and then fills the missing dates incrementally.

## Database schema

The schema is initialized from [src/db/init.sql](src/db/init.sql). The table created there is `dayaheadprices` with the following columns:

- `time_utc`
- `time_dk`
- `price_area`
- `day_ahead_price_dkk`
- `day_ahead_price_eur`

The table uses a composite primary key on `(time_utc, price_area)`.

## Spark configuration

The Spark session is created in [src/transform/spark_session.py](src/transform/spark_session.py). When the application runs in local mode, it initializes a local Spark session and adds the PostgreSQL JDBC dependency required for database writes.

## Why these technical choices

PySpark is used for the transformation step because it provides a distributed-compute API that is a realistic fit for larger datasets and gives practical experience with the same style of processing used in data engineering workflows. PostgreSQL is used as the persistence layer instead of a flat file store because it provides structured querying, transactional integrity, and a durable place to keep the data for downstream reporting. The project uses two layers of deduplication: Spark-level deduplication during transformation and database-level `ON CONFLICT` handling during inserts, which creates a robust guard against duplicate records arriving from repeated runs.

## Scheduling

Designed to run as a daily cron job; [main.py](main.py) is a self-contained entry point suitable for scheduling via host cron or a container-native scheduler.

## Reports

The reporting layer in [src/reporting/reports.py](src/reporting/reports.py) generates the following report names:

- `basic_analysis`
- `area_comparison`
- `extreme_daily_values`
- `day_over_trend`
- `hour_over_trend`
- `daily_volatility`
- `weekday_vs_weekend`
- `highest_lowest_avg_day`
- `three_day_rolling_avg`
- `areas_correlation`

These reports are collected by `run_reports()` and written to the JSON output file by [src/utils/writer.py](src/utils/writer.py).

## Reference

For a reference to PostgreSQL sample database setup patterns, see the Pagila project on GitHub: https://github.com/devrimgunduz/pagila
