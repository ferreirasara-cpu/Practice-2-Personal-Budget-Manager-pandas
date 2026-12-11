"""
test_analysis.py - Tests for budget_manager/analysis.py (pandas version).

Each test checks one behavior of overview(valid) or monthly_summary(valid),
following Think -> Predict -> Test: the expected value is written in the
assert before running the code. Expected values come from tests/EXPECTED.md.

The data comes from load_raw + validate_rows, the same path as the program.
Money is compared with == because the functions already round it to 2
decimals, so 1894.29 is exactly the float 1894.29.

How to run (from the project folder):
    uv run pytest -q

Tools used:
- assert with exact expected values (manual 10.8).
- pathlib: .write_text(), .exists(), .unlink() (manual 7.2, same as test_core.py).
- df["column"].tolist() to compare a whole column with a list.
- df.loc[condition].iloc[0] to pick one row of a summary.
"""

from pathlib import Path

import pandas as pd

from budget_manager.analysis import monthly_summary, overview
from budget_manager.loading import load_raw, validate_rows

VALID_SAMPLE = Path("data/sample_valid.csv")

# Temporary files only for these tests. Their names start with tmp_test_,
# so .gitignore already keeps them out of Git.
TMP_MONTH_BOUNDARY = Path("tests/tmp_test_month_boundary.csv")
TMP_INCOME_ONLY = Path("tests/tmp_test_income_only.csv")

HEADER = "id,date,kind,category,amount,currency\n"


def delete_if_exists(path: Path) -> None:
    """Delete a temporary file, so a leftover file never makes a test pass."""
    if path.exists():
        path.unlink()


def load_valid(path: Path) -> pd.DataFrame:
    """The valid rows of a CSV file, the same way the program gets them."""
    valid, _ = validate_rows(load_raw(path))
    return valid


def row_of(summary: pd.DataFrame, currency: str, year_month: str = "") -> pd.Series:
    """The row of a summary for one currency (and one month, if given)."""
    condition = summary["currency"] == currency
    if year_month != "":
        condition = condition & (summary["year_month"] == year_month)
    return summary.loc[condition].iloc[0]


def test_overview_eur() -> None:
    # From tests/EXPECTED.md, overview per currency.
    eur = row_of(overview(load_valid(VALID_SAMPLE)), "EUR")
    assert eur["transactions"] == 20
    assert eur["income"] == 3720.00
    assert eur["expenses"] == 1894.29
    assert eur["balance"] == 1825.71


def test_overview_usd() -> None:
    # USD has income only: expenses must be 0, not missing.
    usd = row_of(overview(load_valid(VALID_SAMPLE)), "USD")
    assert usd["transactions"] == 2
    assert usd["income"] == 700.00
    assert usd["expenses"] == 0.0
    assert usd["balance"] == 700.00


def test_monthly_summary_rows_and_order() -> None:
    # 4 rows, sorted by currency and then by month.
    summary = monthly_summary(load_valid(VALID_SAMPLE))
    assert len(summary) == 4
    assert summary["currency"].tolist() == ["EUR", "EUR", "USD", "USD"]
    assert summary["year_month"].tolist() == ["2026-09", "2026-10", "2026-09", "2026-10"]


def test_monthly_summary_eur() -> None:
    # From tests/EXPECTED.md, monthly summary.
    summary = monthly_summary(load_valid(VALID_SAMPLE))
    september = row_of(summary, "EUR", "2026-09")
    assert september["income"] == 1800.00
    assert september["expenses"] == 913.90
    assert september["balance"] == 886.10
    october = row_of(summary, "EUR", "2026-10")
    assert october["income"] == 1920.00
    assert october["expenses"] == 980.39
    assert october["balance"] == 939.61


def test_month_boundary() -> None:
    # The last day of September and the first day of October go to
    # different months.
    delete_if_exists(TMP_MONTH_BOUNDARY)
    TMP_MONTH_BOUNDARY.write_text(
        HEADER
        + "T001,2026-09-30,expense,food,10.00,EUR\n"
        + "T002,2026-10-01,expense,food,20.00,EUR\n",
        encoding="utf-8",
    )
    summary = monthly_summary(load_valid(TMP_MONTH_BOUNDARY))
    assert row_of(summary, "EUR", "2026-09")["expenses"] == 10.00
    assert row_of(summary, "EUR", "2026-10")["expenses"] == 20.00


def test_income_only_does_not_crash() -> None:
    # No expense at all: the expenses column must still exist, with 0.
    delete_if_exists(TMP_INCOME_ONLY)
    TMP_INCOME_ONLY.write_text(
        HEADER + "T001,2026-09-01,income,salary,50.00,EUR\n", encoding="utf-8"
    )
    eur = row_of(overview(load_valid(TMP_INCOME_ONLY)), "EUR")
    assert eur["expenses"] == 0.0
    assert eur["balance"] == 50.00


def test_input_is_not_changed() -> None:
    # monthly_summary adds year_month to a copy, never to valid itself.
    valid = load_valid(VALID_SAMPLE)
    columns_before = valid.columns.tolist()
    overview(valid)
    monthly_summary(valid)
    assert valid.columns.tolist() == columns_before
