import logging

import pandas as pd

logger = logging.getLogger(__name__)


def transform(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.drop_duplicates(subset=["id"], keep="first")
    df["amount"] = df["amount"].fillna(df["amount"].median())
    df["category"] = df["category"].fillna("Unknown")
    df["year_month"] = df["date"].dt.to_period("M").astype(str)
    logger.info("Transformed dataset shape: %s", df.shape)
    return df
