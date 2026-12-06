import logging
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def audit(log_dir: Path, message: str) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    with open(log_dir / "etl_audit.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now(timezone.utc).isoformat()} | {message}\n")


def load(df: pd.DataFrame, out_dir: Path, log_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "clean_data.csv"
    df.to_csv(path, index=False)
    audit(log_dir, f"Loaded {len(df)} rows | Status: SUCCESS")
    logger.info("Data loaded to %s", path)
    return path
