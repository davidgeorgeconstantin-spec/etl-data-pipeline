import argparse
import logging
import sys
from pathlib import Path

from etl_pipeline.extract import extract
from etl_pipeline.load import audit, load
from etl_pipeline.transform import transform
from etl_pipeline.validate import validate

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    pass


def run_etl(source: Path | None = None, base_dir: Path = Path("."), max_null_ratio: float = 0.05) -> Path:
    """Run extract -> transform -> validate -> load. Failures are written to the audit log."""
    data_dir = base_dir / "data"
    log_dir = base_dir / "logs"
    try:
        raw = extract(source, data_dir / "raw")
        clean = transform(raw)
        issues = validate(clean, max_null_ratio)
        if issues:
            raise ValidationError("; ".join(issues))
        return load(clean, data_dir / "processed", log_dir)
    except Exception as exc:
        audit(log_dir, f"Status: FAILED | {type(exc).__name__}: {exc}")
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the ETL pipeline")
    parser.add_argument("--source", type=Path, help="input CSV (default: synthetic sample)")
    parser.add_argument("--base-dir", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    try:
        path = run_etl(args.source, args.base_dir)
    except Exception as exc:
        logger.error("ETL failed: %s", exc)
        return 1
    print(f"ETL pipeline completed successfully: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
