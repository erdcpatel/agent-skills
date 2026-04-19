---
name: data-pipeline
description: >
  Build and run data pipelines that ingest, transform, validate, and serve data.
  Use when the user wants to create an ETL workflow, process data from files into
  an API, build a data pipeline, or connect data processing with API serving.
  Combines Polars for transformation with FastAPI for serving results.
compatibility: Requires Python 3.11+, uv (or pip), and access to shell commands.
metadata:
  author: agent-skills-demo
  version: "1.0"
---

# Data Pipeline Orchestrator

Build end-to-end data pipelines: ingest → transform → validate → serve.

## When to Use

Use this skill when:
- The user wants to load data, process it, and serve it through an API
- The user describes an ETL or data pipeline workflow
- The user wants to combine data analysis with API serving
- The task involves multiple connected data processing steps

## Pipeline Steps

### Step 1: Ingest Data

Load data from the source file:

```bash
python3 scripts/ingest.py <source_file> --output ingested_data.csv
```

The ingest script:
- Auto-detects file format (CSV, JSON, TSV)
- Validates the file is readable
- Outputs a normalized CSV for downstream processing

### Step 2: Transform Data

Clean and transform the ingested data using Polars:

```bash
python3 scripts/transform.py ingested_data.csv --config pipeline_config.yaml --output transformed_data.csv
```

The config file specifies transformations. Generate it from `assets/config_template.yaml`
adapted to the user's needs.

Supported transforms:
- `drop_nulls` — Remove rows with null values in specified columns
- `rename` — Rename columns
- `filter` — Filter rows by condition
- `add_column` — Add computed columns
- `aggregate` — Group and aggregate data
- `sort` — Sort by columns

### Step 3: Validate Output

Validate the transformed data:

```bash
python3 scripts/validate.py transformed_data.csv --checks row_count,no_nulls,schema
```

If validation fails:
1. Read the error message
2. Adjust the transform config
3. Re-run transform
4. Re-validate
5. **Only proceed when validation passes**

### Step 4: Serve via FastAPI

Start a FastAPI server to serve the processed data:

```bash
python3 scripts/serve.py transformed_data.csv --port 8000
```

This creates endpoints:
- `GET /` — API info
- `GET /data` — All records (with pagination)
- `GET /data/{id}` — Single record
- `GET /stats` — Summary statistics
- `GET /health` — Health check

## Pipeline Configuration

Generate a `pipeline_config.yaml` from `assets/config_template.yaml`:

```yaml
pipeline:
  name: "my-pipeline"
  source: "data.csv"
  
transforms:
  - type: drop_nulls
    columns: ["email"]
  - type: add_column
    name: "profit"
    expression: "revenue - cost"
  - type: sort
    by: "profit"
    descending: true
```

## Gotchas

- Always validate before serving. Bad data in a live API is worse than no API.
- The serve script runs in the foreground by default. The user needs to stop it
  with Ctrl+C or run it in the background.
- For large datasets, the serve script loads data into memory. For files >500MB,
  suggest the user use a proper database instead.
- The ingest script doesn't handle Excel files (.xlsx). Suggest converting to
  CSV first or using the polars-analyzer skill.

## Dry Run

All scripts support `--dry-run` to preview what they'll do without modifying files:

```bash
python3 scripts/transform.py data.csv --config config.yaml --dry-run
```
