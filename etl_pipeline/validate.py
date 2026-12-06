import logging

import pandas as pd

logger = logging.getLogger(__name__)

ALLOWED_STATUS = {"ok", "pending", "error"}


def validate(df: pd.DataFrame, max_null_ratio: float = 0.05) -> list[str]:
    """Return a list of issues. An empty list means the data is valid."""
    issues: list[str] = []
    if len(df) == 0:
        return ["Empty dataset"]
    if df["id"].duplicated().any():
        issues.append("Duplicate ids found")
    if df["amount"].isnull().any():
        issues.append("Null amounts remain")
    if (df["amount"] < 0).any():
        issues.append("Negative amounts found")
    if df["date"].isnull().mean() > max_null_ratio:
        issues.append(f"Unparseable dates exceed {max_null_ratio:.0%}")
    bad_status = set(df["status"].dropna().unique()) - ALLOWED_STATUS
    if bad_status:
        issues.append(f"Unexpected status values: {sorted(bad_status)}")
    if issues:
        logger.warning("Validation issues: %s", issues)
    else:
        logger.info("Validation passed")
    return issues
