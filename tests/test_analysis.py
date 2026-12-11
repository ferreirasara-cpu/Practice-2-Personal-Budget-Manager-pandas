"""
test_analysis.py - Tests for budget_manager/analysis.py (pandas version).

Each test checks one behavior of overview, monthly_summary,
category_ranking or currencies_without_expenses, following
Think -> Predict -> Test: the expected value is written in the assert
before running the code. Expected values come from tests/EXPECTED.md.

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
- abs() and .sum() to check that the shares add up to 100.
"""

from pathlib import Path

import pandas as pd

from budget_manager.analysis import (
    category_ranking,
    currencies_without_expenses,
    monthly_summary,
    overview,
)
from budget_manager.loading import load_raw, validate_rows

VALID_SAMPLE = Path("data/sample_valid.csv")

# Temporary files only for these tests. Their names start with tmp_test_,
# so .gitignore already keeps them out of Git.
TMP_MONTH_BOUNDARY = Path("tests/tmp_test_month_boundary.csv")
TMP_INCOME_ONLY = Path("tests/tmp_test_income_only.csv")
TMP_RANKING_TIE = Path("tests/tmp_test_ranking_tie.csv")
TMP_TWO_CURRENCIES = Path("tests/tmp_test_two_currencies.csv")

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


def eur_ranking() -> pd.DataFrame:
    """The EUR rows of the category ranking of sample_valid.csv."""
    ranking = category_ranking(load_valid(VALID_SAMPLE))
    return ranking.loc[ranking["currency"] == "EUR"]


def test_ranking_eur_order() -> None:
    # From tests/EXPECTED.md: biggest expense first.
    assert eur_ranking()["category"].tolist() == [
        "home", "food", "shopping", "leisure", "transport", "health",
    ]


def test_ranking_eur_totals() -> None:
    # From tests/EXPECTED.md, in the same order as the categories.
    assert eur_ranking()["total_expenses"].tolist() == [
        1300.00, 327.50, 89.99, 77.00, 55.50, 44.30,
    ]


def test_ranking_eur_shares() -> None:
    # From tests/EXPECTED.md: share of the EUR expenses (1894.29).
    assert eur_ranking()["share_of_currency_expenses_pct"].tolist() == [
        68.63, 17.29, 4.75, 4.06, 2.93, 2.34,
    ]


def test_ranking_eur_shares_add_up_to_100() -> None:
    # Each share is rounded, so the sum can be a little off 100.
    total = eur_ranking()["share_of_currency_expenses_pct"].sum()
    assert abs(total - 100) <= 0.05


def test_currency_without_expenses() -> None:
    # USD has income only: no ranking rows, no division by zero.
    valid = load_valid(VALID_SAMPLE)
    ranking = category_ranking(valid)
    assert len(ranking.loc[ranking["currency"] == "USD"]) == 0
    assert currencies_without_expenses(valid) == ["USD"]


def test_ranking_tie_with_floats() -> None:
    # food is 0.10 + 0.20 and leisure is 0.30: both total 0.30, so the tie
    # is broken by category A to Z and food comes first.
    delete_if_exists(TMP_RANKING_TIE)
    TMP_RANKING_TIE.write_text(
        HEADER
        + "T001,2026-09-01,expense,leisure,0.30,EUR\n"
        + "T002,2026-09-02,expense,food,0.10,EUR\n"
        + "T003,2026-09-03,expense,food,0.20,EUR\n",
        encoding="utf-8",
    )
    ranking = category_ranking(load_valid(TMP_RANKING_TIE))
    assert ranking["category"].tolist() == ["food", "leisure"]
    assert ranking["total_expenses"].tolist() == [0.30, 0.30]


def test_ranking_currencies_are_separate() -> None:
    # One expense in each currency: each one is 100% of its OWN currency,
    # never 75% and 25% of a mixed total.
    delete_if_exists(TMP_TWO_CURRENCIES)
    TMP_TWO_CURRENCIES.write_text(
        HEADER
        + "T001,2026-09-01,expense,food,30.00,EUR\n"
        + "T002,2026-09-02,expense,food,10.00,USD\n",
        encoding="utf-8",
    )
    ranking = category_ranking(load_valid(TMP_TWO_CURRENCIES))
    assert ranking["share_of_currency_expenses_pct"].tolist() == [100.0, 100.0]


def test_ranking_input_is_not_changed() -> None:
    # category_ranking filters and groups, it never adds columns to valid.
    valid = load_valid(VALID_SAMPLE)
    columns_before = valid.columns.tolist()
    category_ranking(valid)
    currencies_without_expenses(valid)
    assert valid.columns.tolist() == columns_before
