# ETL Data Pipeline

Modular Extract-Transform-Load pipeline designed for reliability and observability.

## Stages
1. **Extract** — Load raw data from CSV / generate synthetic source
2. **Transform** — Cleaning, type conversion, feature creation, deduplication
3. **Validate** — Schema checks, null thresholds, range validation
4. **Load** — Write clean dataset + audit log

## Skills Demonstrated
- Pipeline design and modularity
- Data quality checks
- Logging and error handling
- Reusable components

## Run
```bash
pip install -r requirements.txt
python pipeline.py
```
