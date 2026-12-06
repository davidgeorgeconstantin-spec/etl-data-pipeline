import logging
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["id", "amount", "category", "date", "status"]


def generate_sample(n: int = 10_000, seed: int = 42) -> pd.DataFrame:
    """Synthetic source with deliberate dirty data (nulls, missing amounts)."""
    rng = np.random.default_rng(seed)
    df = pd.DataFrame(
        {
            "id": range(1, n + 1),
            "amount": rng.uniform(10, 1000, n),
            "category": rng.choice(["A", "B", "C", None], n),
            "date": pd.date_range("2024-01-01", periods=n, freq="h"),
            "status": rng.choice(["ok", "pending", "error"], n, p=[0.85, 0.1, 0.05]),
        }
    )
    dirty = rng.choice(n, size=int(n * 0.02), replace=False)
    df.loc[dirty, "amount"] = np.nan
    return df


def extract(source: Path | None = None, raw_dir: Path | None = None) -> pd.DataFrame:
    """Read a CSV if `source` is given, otherwise generate the synthetic sample."""
    if source is not None:
        logger.info("Reading source file %s", source)
        df = pd.read_csv(source)
    else:
        logger.info("No source given, generating synthetic sample")
        df = generate_sample()
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Source is missing required columns: {missing}")
    if raw_dir is not None:
        raw_dir.mkdir(parents=True, exist_ok=True)
        df.to_csv(raw_dir / "source_data.csv", index=False)
    logger.info("Extracted %d rows", len(df))
    return df
