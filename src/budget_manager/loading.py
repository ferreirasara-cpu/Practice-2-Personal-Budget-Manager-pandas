"""
loading.py - Reading the transactions CSV into a pandas DataFrame.

This is the first step of the pandas version: it only reads the file and
checks its SHAPE (the file exists, it is not empty, it has rows, and it
has the required columns). It does not check the values: that is the next
step's job.

It never prints and never asks for input: when something is wrong it raises
BudgetDataError with a message, and cli.py decides how to show it.

Every value is loaded as text, exactly as it is written in the file. pandas
does not turn "1800.00" into a number or an empty cell into NaN, so nothing
is corrected silently: the validation step sees the original value and can
report it.

What is inside:
- REQUIRED_COLUMNS: the six columns the file must have.
- BudgetDataError: the error for a problem with the input file.
- load_raw(path): reads the file and returns a DataFrame of text, plus a
  row_number column with the line number in the file.

Tools used:
- pathlib.Path and .exists().
- A custom exception class that inherits from Exception.
- raise and try / except with specific errors only.
- pd.read_csv with dtype=str and keep_default_na=False.
- A list comprehension to build REQUIRED_COLUMNS from FIELDS.
- set difference and sorted() to find the missing columns.
- Adding a column computed from df.index.
"""

from pathlib import Path

import pandas as pd

from budget_manager.models import FIELDS

# The six columns the file must have: the same names and order as
# models.FIELDS, without subcategory, which is optional in this version.
# Reusing FIELDS keeps the column names in ONE place.
REQUIRED_COLUMNS: list[str] = [field for field in FIELDS if field != "subcategory"]


class BudgetDataError(Exception):
    """A problem with the input file that the user can fix (missing, empty, wrong columns)."""


def load_raw(path: str | Path) -> pd.DataFrame:
    """Read the CSV at path as text and add row_number (raise BudgetDataError if it cannot be used)."""
    path = Path(path)

    # 1. The file must exist. Checking first gives a clearer message than
    #    the FileNotFoundError that pandas would raise.
    if not path.exists():
        raise BudgetDataError(
            f"File not found: {path.name}. Check the path, or create the file "
            f"with the header {','.join(REQUIRED_COLUMNS)}."
        )

    # 2. dtype=str: every column is read as text, so "1800.00" stays "1800.00"
    #    and "T001" or "2026-09-01" are never guessed as another type.
    #    keep_default_na=False: empty cells stay "" instead of becoming NaN,
    #    and words like "NA" or "null" stay as written. Validation decides.
    try:
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
    except pd.errors.EmptyDataError:
        # 3. A 0 byte file has not even a header line.
        raise BudgetDataError(
            f"The file {path.name} is empty. Its first line must be the header "
            f"{','.join(REQUIRED_COLUMNS)}."
        )

    # 4. A header but no rows below it.
    if len(df) == 0:
        raise BudgetDataError(
            f"The file {path.name} has no transactions: it only has the header line."
        )

    # 5. Every required column must be there. The set difference finds ALL
    #    the missing ones at once, so the user fixes the header in one go.
    #    Extra columns (like subcategory) are allowed.
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise BudgetDataError(
            f"The file {path.name} is missing these columns: "
            f"{', '.join(sorted(missing))}. The first line must be the six names "
            f"separated by commas: {','.join(REQUIRED_COLUMNS)}."
        )

    # 6. The line number in the file, for error messages. Row 1 is the header
    #    and df.index starts at 0, so the first data row is 0 + 2 = 2.
    df["row_number"] = df.index + 2

    # 7. The checked DataFrame, every value still as text.
    return df
