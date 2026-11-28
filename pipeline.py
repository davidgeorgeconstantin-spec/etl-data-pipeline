import pandas as pd
import numpy as np
from datetime import datetime
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)
os.makedirs("logs", exist_ok=True)

def extract():
    logger.info("Extract stage started")
    n = 10000
    df = pd.DataFrame({
        "id": range(1, n+1),
        "amount": np.random.uniform(10, 1000, n),
        "category": np.random.choice(["A", "B", "C", None], n),
        "date": pd.date_range("2024-01-01", periods=n, freq="h")[:n],
        "status": np.random.choice(["ok", "pending", "error"], n, p=[0.85, 0.1, 0.05])
    })
    # Introduce some dirty data
    df.loc[df.sample(frac=0.02).index, "amount"] = np.nan
    df.to_csv("data/raw/source_data.csv", index=False)
    logger.info(f"Extracted {len(df)} rows")
    return df

def transform(df):
    logger.info("Transform stage started")
    df = df.copy()
    df["amount"] = df["amount"].fillna(df["amount"].median())
    df["category"] = df["category"].fillna("Unknown")
    df["date"] = pd.to_datetime(df["date"])
    df["year_month"] = df["date"].dt.to_period("M").astype(str)
    df = df.drop_duplicates(subset=["id"])
    logger.info(f"Transformed dataset shape: {df.shape}")
    return df

def validate(df):
    logger.info("Validation stage started")
    issues = []
    if df["amount"].isnull().any():
        issues.append("Null amounts remain")
    if (df["amount"] < 0).any():
        issues.append("Negative amounts found")
    if len(df) == 0:
        issues.append("Empty dataset")
    
    if issues:
        logger.warning(f"Validation issues: {issues}")
        return False
    logger.info("Validation passed")
    return True

def load(df):
    logger.info("Load stage started")
    output_path = "data/processed/clean_data.csv"
    df.to_csv(output_path, index=False)
    with open("logs/etl_audit.log", "a") as f:
        f.write(f"{datetime.now()} | Loaded {len(df)} rows | Status: SUCCESS\n")
    logger.info(f"Data loaded to {output_path}")

def run_etl():
    raw = extract()
    transformed = transform(raw)
    if validate(transformed):
        load(transformed)
        print("ETL pipeline completed successfully.")
    else:
        print("ETL pipeline failed validation.")

if __name__ == "__main__":
    run_etl()
