# ETL Data Pipeline

Modular Extract-Transform-Load pipeline with validation, audit logging and tests.

## Stages
1. **Extract** (`etl_pipeline/extract.py`): reads a CSV (`--source`) or generates a seeded synthetic sample; checks required columns.
2. **Transform** (`transform.py`): type coercion, deduplication by `id`, median fill for amounts, `Unknown` category, `year_month` feature.
3. **Validate** (`validate.py`): empty data, duplicate ids, null/negative amounts, unparseable-date ratio, allowed status values. Returns a list of issues.
4. **Load** (`load.py`): writes `data/processed/clean_data.csv` and appends to `logs/etl_audit.log`.

Both success and failure are written to the audit log; the CLI exits non-zero on failure.

## Run
```bash
pip install -r requirements.txt
python -m etl_pipeline.pipeline                 # synthetic sample
python -m etl_pipeline.pipeline --source my.csv # your own CSV (columns: id, amount, category, date, status)
```

## Tests
```bash
pip install -r requirements-dev.txt
pytest
```
