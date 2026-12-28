import sys
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipelines"))
from validation import FileError, read_rows, validate  # noqa: E402

SAMPLES = ROOT / "data" / "samples"
PRICES = {3: 36000, 7: 37000, 12: 47000, 18: 36000, 25: 63500, 31: 62000}
CUSTOMERS = set(range(1, 209))
TODAY = date(2026, 12, 28)


def run(name):
    return validate(read_rows(SAMPLES / name), PRICES, CUSTOMERS, TODAY)


def test_clean_file_has_no_rejects():
    valid, rejected = run("sales_2026-12-25.csv")
    assert (len(valid), len(rejected)) == (5, 0)


def test_mixed_file_rejects_bad_rows():
    valid, rejected = run("sales_2026-12-26.csv")
    assert len(valid) == 2
    assert Counter(reason for _, reason in rejected) == {
        "non_positive_quantity": 1,
        "unknown_product": 1,
        "unknown_customer": 1,
        "inconsistent_total": 1,
        "future_date": 1,
        "invalid_format": 2,
        "duplicate_in_file": 2,
    }


def test_missing_column_fails_the_file():
    with pytest.raises(FileError):
        run("sales_2026-12-27.csv")