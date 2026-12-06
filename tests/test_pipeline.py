import pandas as pd
import pytest

from etl_pipeline.extract import extract, generate_sample
from etl_pipeline.pipeline import ValidationError, main, run_etl
from etl_pipeline.transform import transform
from etl_pipeline.validate import validate


def test_sample_is_deterministic_and_dirty():
    a, b = generate_sample(1000), generate_sample(1000)
    assert a.equals(b)
    assert a["amount"].isnull().sum() == 20


def test_transform_cleans_nulls_and_duplicates():
    df = pd.DataFrame(
        {
            "id": [1, 1, 2, 3],
            "amount": [10.0, 10.0, None, 30.0],
            "category": ["A", "A", None, "B"],
            "date": ["2024-01-05", "2024-01-05", "2024-02-01", "2024-02-02"],
            "status": ["ok"] * 4,
        }
    )
    out = transform(df)
    assert list(out["id"]) == [1, 2, 3]
    assert out["amount"].notnull().all()
    assert out.loc[out["id"] == 2, "category"].iloc[0] == "Unknown"
    assert list(out["year_month"]) == ["2024-01", "2024-02", "2024-02"]


def test_validate_catches_problems():
    base = transform(generate_sample(100))
    assert validate(base) == []
    neg = base.copy()
    neg.loc[0, "amount"] = -5
    assert "Negative amounts found" in validate(neg)
    bad = base.copy()
    bad.loc[0, "status"] = "weird"
    assert any("Unexpected status" in i for i in validate(bad))
    assert validate(base.iloc[0:0]) == ["Empty dataset"]


def test_extract_rejects_missing_columns(tmp_path):
    f = tmp_path / "in.csv"
    pd.DataFrame({"id": [1]}).to_csv(f, index=False)
    with pytest.raises(ValueError, match="missing required columns"):
        extract(f)


def test_run_etl_end_to_end(tmp_path):
    out = run_etl(base_dir=tmp_path)
    assert out.exists()
    clean = pd.read_csv(out)
    assert len(clean) == 10_000 and clean["amount"].notnull().all()
    assert "SUCCESS" in (tmp_path / "logs" / "etl_audit.log").read_text()


def test_failure_is_audited(tmp_path):
    f = tmp_path / "bad.csv"
    pd.DataFrame(
        {"id": [1], "amount": [-1.0], "category": ["A"], "date": ["2024-01-01"], "status": ["ok"]}
    ).to_csv(f, index=False)
    with pytest.raises(ValidationError):
        run_etl(f, tmp_path)
    assert "FAILED" in (tmp_path / "logs" / "etl_audit.log").read_text()


def test_cli_returns_nonzero_on_failure(tmp_path):
    assert main(["--source", str(tmp_path / "nope.csv"), "--base-dir", str(tmp_path)]) == 1
