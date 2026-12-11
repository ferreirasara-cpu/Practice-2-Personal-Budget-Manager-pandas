# Expected values (answer key)

Calculated from the rows of the sample files with plain arithmetic, not with the program under test.

## data/sample_valid.csv

22 valid rows: 20 EUR, 2 USD. 0 invalid rows.

### Overview per currency

| currency | transactions | income | expenses | balance |
|---|---|---|---|---|
| EUR | 20 | 3720.00 | 1894.29 | 1825.71 |
| USD | 2 | 700.00 | 0.00 | 700.00 |

- EUR income = 1800.00 + 1800.00 + 120.00
- USD income = 200.00 + 500.00 (no USD expenses: shares are N/A)

### Monthly summary

| currency | year_month | income | expenses | balance |
|---|---|---|---|---|
| EUR | 2026-09 | 1800.00 | 913.90 | 886.10 |
| EUR | 2026-10 | 1920.00 | 980.39 | 939.61 |
| USD | 2026-09 | 200.00 | 0.00 | 200.00 |
| USD | 2026-10 | 500.00 | 0.00 | 500.00 |

- EUR 2026-09 expenses = 650.00 + 45.50 + 20.00 + 62.30 + 35.00 + 18.90 + 54.20 + 28.00
- EUR 2026-10 expenses = 31.50 + 650.00 + 20.00 + 48.75 + 89.99 + 57.25 + 42.00 + 15.50 + 25.40
- Boundary: T009 (2026-09-30, 28.00) is in 2026-09; T010 (2026-10-01, 31.50) is in 2026-10

### EUR expense ranking and share of total EUR expenses (denominator 1894.29)

| rank | category | total_expenses | share_pct |
|---|---|---|---|
| 1 | home | 1300.00 | 68.63 |
| 2 | food | 327.50 | 17.29 |
| 3 | shopping | 89.99 | 4.75 |
| 4 | leisure | 77.00 | 4.06 |
| 5 | transport | 55.50 | 2.93 |
| 6 | health | 44.30 | 2.34 |

- home = 650.00 + 650.00
- food = 45.50 + 62.30 + 54.20 + 28.00 + 31.50 + 48.75 + 57.25
- transport = 20.00 + 20.00 + 15.50
- leisure = 35.00 + 42.00; health = 18.90 + 25.40; shopping = 89.99
- Shares add up to 100.00

### Filters

- month 2026-09, category food: T003, T005, T008, T009 = 190.00
- month 2026-10, category food: T010, T014, T016 = 137.50

## data/sample_invalid.csv

2 valid rows (T001 row 2, T002 row 3), 7 invalid rows:

| row_number | id | reason should mention |
|---|---|---|
| 4 | T001 | duplicate id (first seen on row 2) |
| 5 | T004 | date (2026-02-30 does not exist) |
| 6 | T005 | amount (negative) |
| 7 | T006 | amount (not a number) |
| 8 | T007 | category (pets) |
| 9 | T008 | currency (JPY) |
| 10 | T009 | category (empty) |
