# Settlement Reconciliation Pipeline

A Python and SQL demonstration of a transaction reconciliation workflow. It loads expected and settled transaction records, validates the inputs, compares both datasets, and reports records that need investigation.

## Overview

Financial reconciliation is not just a matching exercise. A useful workflow must also identify incomplete, duplicated, and inconsistent records. This project models that process with CSV input, SQLite storage, and SQL-based comparison logic.

## Capabilities

- Load expected and settled transaction data from CSV files.
- Validate required fields and non-negative integer amounts.
- Detect duplicate transaction IDs in each source.
- Match records across the two datasets.
- Identify missing settlements, unexpected settlements, amount mismatches, and currency mismatches.
- Store amounts as integer minor units to avoid floating-point rounding errors.
- Print a summary of reconciliation outcomes.

## Technology

- Python 3.10+
- SQL
- SQLite
- Python standard library

No third-party Python packages are required.

## Project structure

```text
.
├── data/
│   ├── expected_transactions.csv
│   └── settled_transactions.csv
├── sql/
│   └── reconciliation.sql
├── src/
│   └── pipeline.py
└── tests/
    └── test_pipeline.py
```

## Run

From the repository root:

```bash
python src/pipeline.py
```

The pipeline reads the sample CSV files, creates a local `reconciliation.db` SQLite database, runs the reconciliation, and prints a summary.

## Run tests

```bash
python -m unittest discover -s tests -v
```

The tests cover duplicate detection and input amount validation.

## Reconciliation outcomes

| Status | Meaning |
| --- | --- |
| `MATCHED` | A record exists in both sources and amount and currency agree. |
| `AMOUNT_MISMATCH` | A record exists in both sources but the amounts differ. |
| `CURRENCY_MISMATCH` | A record exists in both sources but the currencies differ. |
| `MISSING_SETTLEMENT` | An expected transaction has no corresponding settlement. |
| `UNEXPECTED_SETTLEMENT` | A settlement has no corresponding expected transaction. |

Duplicate transaction IDs are reported separately because they make a source record ambiguous. The sample pipeline keeps the first occurrence when constructing comparison tables.

## Data model

- `expected_transactions`: expected transaction ID, order ID, amount, and currency.
- `settled_transactions`: settlement transaction ID, settlement reference, amount, and currency.
- `reconciliation_results`: comparison output and reconciliation status.

## Scope

The included CSV files contain fictional sample data. The pipeline recreates its local demonstration tables when it runs, so it is intended for repeatable local analysis rather than persistent production accounting. It is not connected to a payment processor or live financial account.
