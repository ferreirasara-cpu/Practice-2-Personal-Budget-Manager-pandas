"""
test_loading.py - Tests for budget_manager/loading.py (pandas version).

Each test checks one behavior of load_raw(path), following
Think -> Predict -> Test: the expected value is written in the assert
BEFORE the module exists.

load_raw(path) must:
- raise BudgetDataError with a clear message when the file is missing,
  empty, has only the header, or lacks some of the six REQUIRED_COLUMNS;
- otherwise return a DataFrame where every value is text, plus a
  row_number column (the first data row is row 2, the header is row 1).

How to run (from the project folder):
    uv run pytest -q

Tools used:
- assert with exact expected values (manual 10.8).
- pytest.raises to check that an error is raised (asked for in this task).
- pathlib: .write_text(), .exists(), .unlink() (manual 7.2, same as test_core.py).
- len(df), df.iloc[0][...] to read the first row by position (manual 2.3).
"""

from pathlib import Path

import pytest

from budget_manager.loading import BudgetDataError, load_raw

VALID_SAMPLE = Path("data/sample_valid.csv")

# Temporary files only for these tests. Their names start with tmp_test_,
# so .gitignore already keeps them out of Git.
TMP_EMPTY = Path("tests/tmp_test_empty.csv")
TMP_HEADER_ONLY = Path("tests/tmp_test_header_only.csv")
TMP_MISSING_COLUMNS = Path("tests/tmp_test_missing_columns.csv")


def delete_if_exists(path: Path) -> None:
    """Delete a temporary file, so a leftover file never makes a test pass."""
    if path.exists():
        path.unlink()


def test_missing_file_is_reported() -> None:
    # A file that does not exist: the message must name it.
    with pytest.raises(BudgetDataError) as error:
        load_raw("tests/does_not_exist.csv")
    assert "does_not_exist.csv" in str(error.value)


def test_empty_file_is_reported() -> None:
    # A 0 byte file: not even a header line.
    delete_if_exists(TMP_EMPTY)
    TMP_EMPTY.write_text("", encoding="utf-8")
    with pytest.raises(BudgetDataError) as error:
        load_raw(TMP_EMPTY)
    assert "empty" in str(error.value)


def test_header_only_file_is_reported() -> None:
    # Only the header line: the columns are fine but there are no rows.
    delete_if_exists(TMP_HEADER_ONLY)
    TMP_HEADER_ONLY.write_text(
        "id,date,kind,category,amount,currency\n", encoding="utf-8"
    )
    with pytest.raises(BudgetDataError) as error:
        load_raw(TMP_HEADER_ONLY)
    assert "no transactions" in str(error.value)


def test_missing_columns_are_all_listed() -> None:
    # amount and currency are missing: BOTH must be named, not only the first.
    delete_if_exists(TMP_MISSING_COLUMNS)
    TMP_MISSING_COLUMNS.write_text(
        "id,date,kind,category\nT001,2026-09-01,income,salary\n", encoding="utf-8"
    )
    with pytest.raises(BudgetDataError) as error:
        load_raw(TMP_MISSING_COLUMNS)
    message = str(error.value)
    assert "amount" in message
    assert "currency" in message


def test_valid_sample_loads() -> None:
    # 22 rows, from tests/EXPECTED.md.
    df = load_raw(VALID_SAMPLE)
    assert len(df) == 22
    # Every value stays text: "1800.00", not the number 1800.0.
    assert df.iloc[0]["amount"] == "1800.00"
    # The header is row 1, so the first data row is row 2.
    assert df.iloc[0]["row_number"] == 2
