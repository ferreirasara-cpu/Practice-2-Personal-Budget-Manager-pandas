<div align="center">

# 💶 Personal Budget Manager

**Release 2 · Practice 2 · Python I**

![Python](https://img.shields.io/badge/Python-3.12%2B-004481?style=for-the-badge&logo=python&logoColor=white)
![uv](https://img.shields.io/badge/run_with-uv-1464A5?style=for-the-badge)
![Tests](https://img.shields.io/badge/tests-79_passing-2DCCCD?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/dependencies-pandas-072146?style=for-the-badge)

Practice 2: the personal budget manager, now analyzing a CSV file of
transactions with pandas.

</div>

> [!TIP]
> **Try it in one minute:** `uv sync` → `uv run budget analyze data/sample_valid.csv`
> Tests: `uv run pytest`

## Setup

Requirements: Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/ferreirasara-cpu/Practice-2-Personal-Budget-Manager-pandas
cd Practice-2-Personal-Budget-Manager-pandas
uv sync
```

`uv sync` installs pandas and pytest from `pyproject.toml`.

## The data

The input is a CSV file whose first line has these six columns, separated by
commas:

```
id,date,kind,category,amount,currency
```

All six are required; if any is missing the file is refused with one message
that lists every missing column. A `subcategory` column is optional and
ignored by the analysis, so Practice 1 files still load.

Every value is read as text, then checked row by row with the same rules as
`validation.py` in Practice 1. Spaces around a value are removed, and `kind`
and `category` are written in lower case, `id` and `currency` in upper case,
because those changes have only one possible meaning. Anything else that is
wrong is never fixed: the row is excluded and reported with its row number
and the reason.

| Column | Rule | Example |
|---|---|---|
| id | `T` and 3 digits (0 to 9); a repeated id keeps the first valid row | `T001` |
| date | `YYYY-MM-DD`, and the date must exist (`2026-02-30` is rejected) | `2026-09-04` |
| kind | `expense` or `income` | `expense` |
| category | one of the categories of that kind: expense `food`, `transport`, `home`, `leisure`, `health`, `shopping`; income `salary`, `other_income` | `food` |
| amount | a plain number with a dot for decimals, greater than 0, at most 1,000,000, at most 2 decimals | `18.50` |
| currency | `EUR`, `USD` or `GBP` | `EUR` |

## Commands

```bash
uv run budget analyze FILE
uv run budget filter FILE [--month YYYY-MM] [--category NAME] [--currency CODE]
uv run budget export FILE [--out-dir DIR]
uv run budget
```

`uv run budget` with no command opens the Practice 1 menu, as before
(`uv run budget menu` does the same). Every command returns exit code 0 when
it works and 1 on an error, and an error is one line starting with `error:`,
never a Python traceback.

**Analyze:** an overview per currency, a monthly summary and the ranking of
expense categories.

```
$ uv run budget analyze data/sample_valid.csv

  Overview per currency
  ─────────────────────
currency  transactions  income  expenses  balance
     EUR            20 3720.00   1894.29  1825.71
     USD             2  700.00      0.00   700.00

  Monthly summary
  ───────────────
currency year_month  income  expenses  balance
     EUR    2026-09 1800.00    913.90   886.10
     EUR    2026-10 1920.00    980.39   939.61
     USD    2026-09  200.00      0.00   200.00
     USD    2026-10  500.00      0.00   500.00

  Category ranking
  ────────────────
Share of total expenses in the same currency
currency  category  total_expenses  share_of_currency_expenses_pct
     EUR      home         1300.00                           68.63
     EUR      food          327.50                           17.29
     EUR  shopping           89.99                            4.75
     EUR   leisure           77.00                            4.06
     EUR transport           55.50                            2.93
     EUR    health           44.30                            2.34
USD: no expenses, shares N/A
```

**Filter:** the transactions that match every filter given, then their
overview. The filters can be combined; a wrong value (for example month
`2026-5` or category `pets`) is an error, while a correct filter with no
matches just says so.

```
$ uv run budget filter data/sample_valid.csv --month 2026-09 --category food

  Matching transactions (4)
  ─────────────────────────
  id       date    kind category  amount currency
T003 2026-09-04 expense     food   45.50      EUR
T005 2026-09-10 expense     food   62.30      EUR
T008 2026-09-22 expense     food   54.20      EUR
T009 2026-09-30 expense     food   28.00      EUR

  Overview per currency
  ─────────────────────
currency  transactions  income  expenses  balance
     EUR             4    0.00    190.00  -190.00
```

```
$ uv run budget filter data/sample_valid.csv --currency usd

  Matching transactions (2)
  ─────────────────────────
  id       date   kind     category  amount currency
T020 2026-09-15 income other_income  200.00      USD
T021 2026-10-15 income       salary  500.00      USD

  Overview per currency
  ─────────────────────
currency  transactions  income  expenses  balance
     USD             2  700.00      0.00   700.00
```

**Export:** writes the two reports as CSV files (the folder is `exports` unless
`--out-dir` says otherwise).

```
$ uv run budget export data/sample_valid.csv
  ✔ Monthly summary written to exports/monthly_summary.csv
  ✔ Category ranking written to exports/category_ranking.csv
```

**Invalid rows** are listed first, and the analysis continues with the valid
ones:

```
$ uv run budget analyze data/sample_invalid.csv
7 rows were invalid and excluded:
  row 4: duplicate id T001 (first seen on row 2)
  row 5: date must be a real date as YYYY-MM-DD, got '2026-02-30'
  row 6: amount must be > 0, got -20.00
  row 7: amount must be a number like 18.50, got 'abc'
  row 8: category 'pets' is not valid for expense
  row 9: currency must be one of EUR, GBP, USD, got 'JPY'
  row 10: category is required
```

## Exports

| File | Columns | One row per |
|---|---|---|
| `monthly_summary.csv` | currency, year_month, income, expenses, balance | currency and month |
| `category_ranking.csv` | currency, category, total_expenses, share_of_currency_expenses_pct | currency and expense category, biggest first |

Money and shares are written with 2 decimals (`1800.00`, not `1800.0`). A
currency with no expenses gets one ranking row with category
`(no expenses)`, total `0.00` and share `N/A`: nothing is divided by zero,
and inside the program the shares stay numbers, so `N/A` is only written in
the file a person reads.

The input is never overwritten: if an output file is the input file, the
export stops with an error before writing anything. Each file is written to a
temporary file first and then swapped in, so a crash halfway never leaves a
broken report.

[`examples/exports/`](examples/exports/) has the two reports made from
`data/sample_valid.csv`, so they can be read without running anything.

## How it works

Each file has one job. `loading.py`, `analysis.py` and `exporting.py` never
print and never ask for input: they return DataFrames or raise errors. Only
`cli.py` talks to the user, so every function can be tested with an assert.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "arial", "lineColor": "#1464A5", "primaryTextColor": "#072146"}}}%%
flowchart LR
    CSV[("input CSV<br/>data/sample_valid.csv")] -->|read as text| LOAD["loading.py<br/>load_raw, validate_rows"]
    LOAD -->|valid rows| ANA["analysis.py<br/>overview, monthly_summary,<br/>category_ranking, filter"]
    ANA -->|summary tables| EXP["exporting.py<br/>export_reports"]
    EXP -->|writes| OUT[("exports/<br/>monthly_summary.csv<br/>category_ranking.csv")]
    U([User]) -->|analyze, filter, export| CLI["cli.py<br/>the only file that prints"]
    CLI -.->|calls| LOAD
    CLI -.->|calls| ANA
    CLI -.->|calls| EXP
    CLI -->|tables, invalid rows, errors| U

    classDef user fill:#2DCCCD,stroke:#072146,color:#072146
    classDef cli fill:#072146,stroke:#072146,color:#FFFFFF
    classDef logic fill:#004481,stroke:#072146,color:#FFFFFF
    classDef storage fill:#1973B8,stroke:#072146,color:#FFFFFF
    classDef data fill:#D4EDFC,stroke:#1464A5,color:#072146
    class U user
    class CLI cli
    class LOAD,ANA logic
    class EXP storage
    class CSV,OUT data
```

The reasons behind these choices are in [DESIGN.md](DESIGN.md).

## Tests

```bash
uv run pytest
```

| File | What it checks |
|---|---|
| `tests/test_core.py` | the 27 Practice 1 tests: validation, saving, import, reports, limits, undo |
| `tests/test_loading.py` | 13 tests: missing, empty and header only files, missing columns, every invalid row with its reason, cleaning, real types |
| `tests/test_analysis.py` | 27 tests: overview, monthly summary, ranking and shares, ties, filters, month boundaries |
| `tests/test_exporting.py` | 6 tests: both reports read back, N/A row, input never overwritten, no temporary files left |
| `tests/test_cli.py` | 6 tests: the commands called like a user would, exit codes and error messages |

The expected values come from [tests/EXPECTED.md](tests/EXPECTED.md),
calculated by hand from the sample rows, not with the program under test.

## Sample files

| File | What it contains | Why |
|---|---|---|
| `data/sample_valid.csv` | 22 valid rows over September and October 2026: 20 in EUR, 2 in USD | the boundary rows T009 (2026-09-30) and T010 (2026-10-01) test the month split; USD has income only, so its shares must be N/A without dividing by zero |
| `data/sample_invalid.csv` | 2 valid rows and 7 invalid ones | one row per problem: a repeated id, a date that does not exist, a negative amount, a text amount, an unknown category, an unknown currency and an empty category |
| `data/sample_transactions.csv` | the Practice 1 sample, 7 valid and 11 invalid rows | still used by `tests/test_core.py` and by the menu's import option |

## One pandas operation explained

In `category_ranking`, the share of each category is its total divided by
the total expenses of its own currency:

```python
currency_total = ranking.groupby("currency")["total_expenses"].transform("sum")
```

`.sum()` would give one row per currency (EUR 1894.29). `.transform("sum")`
gives the same currency total back on every row instead, so it lines up with
`total_expenses` and the two columns can be divided row by row. For the sample:

```
currency  category  total_expenses  currency_total
     EUR      food          327.50         1894.29
     EUR    health           44.30         1894.29
     EUR      home         1300.00         1894.29
     EUR   leisure           77.00         1894.29
     EUR  shopping           89.99         1894.29
     EUR transport           55.50         1894.29
```

So home is 1300.00 / 1894.29 × 100 = 68.63. USD has no rows here because it
has no expenses. Grouping by currency is what keeps EUR and USD apart: a
single total of every expense would add euros and dollars together.

## One test explained

`test_ranking_currencies_are_separate` in `tests/test_analysis.py` writes a
small file with two expenses:

```
T001,2026-09-01,expense,food,30.00,EUR
T002,2026-09-02,expense,food,10.00,USD
```

It expects the share column to be `[100.0, 100.0]`: each expense is all of
its own currency's spending. If the program divided by the total of every
expense (40), the result would be 75 and 25, which would mean euros and
dollars were mixed. Replacing the `transform` line with that single total
makes this test fail, which shows the test really guards the rule.

## Known limitations

- Amounts are floats, so sums can carry tiny errors; every result is rounded
  to 2 decimals.
- Only EUR, USD and GBP are accepted.
- Currencies are never converted, so EUR and USD totals and shares cannot be
  compared with each other.
- Categories are fixed in `validation.py`; adding one means editing the code.
- One user and one CSV file; there is no database and no sharing between
  users.
- In the Practice 1 menu, the row numbers in the quarantine file
  (`transactions.rejected.csv`) refer to the file as it was when it was
  loaded; after the file is saved again, the rows move.

## More documents

- [DESIGN.md](DESIGN.md): the design decisions and the alternatives I rejected.
- [INTERPRETATION.md](INTERPRETATION.md): two findings from the reports and one limitation.
- [AI_DISCLOSURE.md](AI_DISCLOSURE.md): how AI was used.

## Reviewed version

Last code commit `XXXXXXX`, final version tagged `practice-2-submission`.
