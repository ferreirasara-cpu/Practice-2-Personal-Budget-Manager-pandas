"""
analysis.py - Summaries of the valid transactions (pandas version).

This file turns the valid DataFrame from loading.validate_rows into small
summary tables: an overview per currency and a monthly summary. It never
prints and never asks for input: every function receives a DataFrame and
returns a NEW DataFrame, and cli.py decides how to show it. The DataFrame
received is never changed.

Golden rule: different currencies are never added together. 10 EUR plus
10 USD is not 20 of anything, so every total is grouped by currency first.

What is inside:
- totals_by_kind(df, keys): internal helper, income and expenses per group.
- overview(valid): one row per currency with transactions, income,
  expenses and balance.
- monthly_summary(valid): one row per currency and month with income,
  expenses and balance.

Tools used:
- groupby(...)["amount"].sum() and groupby(...).size().
- unstack(fill_value=0) to turn the kind values into columns.
- reindex(columns=..., fill_value=0) so both columns always exist.
- rename(columns=...), round(2), sort_values(), reset_index().
- .dt.strftime("%Y-%m") to get the month of a date.
"""

import pandas as pd

# The money columns, rounded at the end of each function.
MONEY_COLUMNS: list[str] = ["income", "expenses", "balance"]


def totals_by_kind(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Return income, expenses and balance for every group of keys (one row per group)."""
    # Sum of amount for every group AND kind, for example (EUR, income).
    sums = df.groupby(keys + ["kind"])["amount"].sum()

    # unstack moves kind from the rows to the columns: one row per group,
    # one column per kind. A group with no expenses gets 0 instead of NaN.
    totals = sums.unstack(fill_value=0)

    # unstack only creates the columns it has seen. If NO row in df is an
    # expense (or none is an income), for example a file with only income
    # rows or one month with only income, that column is missing and
    # totals["expense"] would crash with KeyError. reindex makes sure both
    # columns always exist, in a fixed order.
    totals = totals.reindex(columns=["income", "expense"], fill_value=0)

    # unstack leaves the name "kind" on the column labels; it is not a
    # column of the summary, so it is removed.
    totals.columns.name = None

    # "expenses" in the summary tables, like in tests/EXPECTED.md.
    totals = totals.rename(columns={"expense": "expenses"})
    totals["balance"] = totals["income"] - totals["expenses"]
    return totals


def overview(valid: pd.DataFrame) -> pd.DataFrame:
    """Return one row per currency: currency, transactions, income, expenses, balance."""
    totals = totals_by_kind(valid, ["currency"])

    # Number of rows per currency. Both have currency as index, so the
    # values line up with the right currency.
    totals["transactions"] = valid.groupby("currency").size()

    # Fixed column order, money rounded only at the end, so no rounding
    # error is carried through the subtraction.
    # .copy(): a new table, not a view of the old one, so rounding below
    # changes only this table.
    totals = totals[["transactions"] + MONEY_COLUMNS].copy()
    totals[MONEY_COLUMNS] = totals[MONEY_COLUMNS].round(2)

    # reset_index: currency becomes a normal column instead of the index.
    return totals.reset_index().sort_values("currency", ignore_index=True)


def monthly_summary(valid: pd.DataFrame) -> pd.DataFrame:
    """Return one row per currency and month: currency, year_month, income, expenses, balance."""
    # A copy, so the new column is never added to the caller's DataFrame.
    df = valid.copy()

    # "2026-09", not only the month number: September 2026 and September
    # 2027 are different months and must not be added together.
    df["year_month"] = df["date"].dt.strftime("%Y-%m")

    totals = totals_by_kind(df, ["currency", "year_month"])
    totals[MONEY_COLUMNS] = totals[MONEY_COLUMNS].round(2)

    return totals.reset_index().sort_values(["currency", "year_month"], ignore_index=True)
