"""
test_loading.py - Tests for budget_manager/loading.py (pandas version).

Each test checks one behavior of load_raw(path) or validate_rows(raw),
following Think -> Predict -> Test: the expected value is written in the
assert BEFORE the function exists.

load_raw(path) must:
- raise BudgetDataError with a clear message when the file is missing,
  empty, has only the header, or lacks some of the six REQUIRED_COLUMNS;
- otherwise return a DataFrame where every value is text, plus a
  row_number column (the first data row is row 2, the header is row 1).

validate_rows(raw) takes the DataFrame from load_raw and returns
(valid, invalid):
- valid: the rows with no problem, amount as a float, date as a real date;
- invalid: the original text of each bad row, its row_number and a
  reason column. Expected values come from tests/EXPECTED.md.

How to run (from the project folder):
    uv run pytest -q

Tools used:
- assert with exact expected values (manual 10.8).
- pytest.raises to check that an error is raised (asked for in this task).
- pathlib: .write_text(), .exists(), .unlink() (manual 7.2, same as test_core.py).
- len(df), df.iloc[0][...] to read the first row by position (manual 2.3).
- df["column"].tolist() to compare a whole column with a list.
- df.loc[condition, "column"] to pick the row with a given row_number.
- pathlib: .read_bytes() to compare a file before and after.
- .year and .month of a date.
"""

from pathlib import Path

import pandas as pd
import pytest

from budget_manager.loading import BudgetDataError, load_raw, validate_rows

VALID_SAMPLE = Path("data/sample_valid.csv")
INVALID_SAMPLE = Path("data/sample_invalid.csv")

# Temporary files only for these tests. Their names start with tmp_test_,
# so .gitignore already keeps them out of Git.
TMP_EMPTY = Path("tests/tmp_test_empty.csv")
TMP_HEADER_ONLY = Path("tests/tmp_test_header_only.csv")
TMP_MISSING_COLUMNS = Path("tests/tmp_test_missing_columns.csv")
TMP_ALL_BAD = Path("tests/tmp_test_all_bad.csv")
TMP_NEEDS_CLEANING = Path("tests/tmp_test_needs_cleaning.csv")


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


def reason_of(invalid: pd.DataFrame, row_number: int) -> str:
    """The reason of the invalid row with this row_number, in lowercase."""
    # .iloc[0]: the filter gives a column with one value; take that value.
    return invalid.loc[invalid["row_number"] == row_number, "reason"].iloc[0].lower()


def test_valid_sample_has_no_invalid_rows() -> None:
    # From tests/EXPECTED.md: 22 valid rows, 0 invalid rows.
    valid, invalid = validate_rows(load_raw(VALID_SAMPLE))
    assert len(valid) == 22
    assert len(invalid) == 0


def test_invalid_sample_is_split() -> None:
    # From tests/EXPECTED.md: T001 (row 2) and T002 (row 3) are valid,
    # rows 4 to 10 are invalid.
    valid, invalid = validate_rows(load_raw(INVALID_SAMPLE))
    assert valid["id"].tolist() == ["T001", "T002"]
    assert len(invalid) == 7
    assert invalid["row_number"].tolist() == [4, 5, 6, 7, 8, 9, 10]


def test_each_invalid_row_has_its_reason() -> None:
    # The "reason should mention" column of tests/EXPECTED.md.
    _, invalid = validate_rows(load_raw(INVALID_SAMPLE))
    # Row 4 repeats id T001, first seen on row 2.
    assert "duplicate" in reason_of(invalid, 4)
    assert "row 2" in reason_of(invalid, 4)
    # Row 5: 2026-02-30 does not exist.
    assert "date" in reason_of(invalid, 5)
    # Row 6 is negative, row 7 is "abc".
    assert "amount" in reason_of(invalid, 6)
    assert "amount" in reason_of(invalid, 7)
    # Row 8 is "pets", row 10 is empty.
    assert "category" in reason_of(invalid, 8)
    assert "category" in reason_of(invalid, 10)
    # Row 9 is JPY.
    assert "currency" in reason_of(invalid, 9)


def test_invalid_row_keeps_original_text() -> None:
    # Row 7 has amount "abc": invalid keeps the text exactly as in the file.
    _, invalid = validate_rows(load_raw(INVALID_SAMPLE))
    assert invalid.loc[invalid["row_number"] == 7, "amount"].iloc[0] == "abc"


def test_valid_rows_have_real_types() -> None:
    # Valid rows are converted: amount is a number, date is a real date.
    valid, _ = validate_rows(load_raw(VALID_SAMPLE))
    assert valid.loc[valid["id"] == "T001", "amount"].iloc[0] == 1800.0
    # T009 is 2026-09-30: month 9 of 2026.
    t009_date = valid.loc[valid["id"] == "T009", "date"].iloc[0]
    assert t009_date.year == 2026
    assert t009_date.month == 9


def test_input_file_is_not_changed() -> None:
    # Loading and validating only read the file, they never write it.
    before = INVALID_SAMPLE.read_bytes()
    validate_rows(load_raw(INVALID_SAMPLE))
    after = INVALID_SAMPLE.read_bytes()
    assert before == after


def test_file_with_only_bad_rows() -> None:
    # A negative amount and an unknown currency: nothing is valid.
    delete_if_exists(TMP_ALL_BAD)
    TMP_ALL_BAD.write_text(
        "id,date,kind,category,amount,currency\n"
        "T001,2026-09-01,expense,food,-10.00,EUR\n"
        "T002,2026-09-02,expense,food,10.00,JPY\n",
        encoding="utf-8",
    )
    valid, invalid = validate_rows(load_raw(TMP_ALL_BAD))
    assert len(valid) == 0
    assert len(invalid) == 2


def test_unambiguous_values_are_cleaned() -> None:
    # Lower case id, spaces around the category, lower case currency:
    # each can only mean one thing, so the row is cleaned and stays valid.
    delete_if_exists(TMP_NEEDS_CLEANING)
    TMP_NEEDS_CLEANING.write_text(
        "id,date,kind,category,amount,currency\n"
        "t001,2026-09-01,expense, Food ,10.00,eur\n",
        encoding="utf-8",
    )
    valid, _ = validate_rows(load_raw(TMP_NEEDS_CLEANING))
    assert len(valid) == 1
    assert valid.iloc[0]["id"] == "T001"
    assert valid.iloc[0]["category"] == "food"
    assert valid.iloc[0]["currency"] == "EUR"
