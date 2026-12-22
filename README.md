# Mini Settlement Reconciliation Pipeline

A lightweight Python and SQL pipeline for reconciling expected transaction records against settlement records.

## What it does

- Loads two CSV files into a local SQLite database.
- Checks for duplicate transaction IDs in each source.
- Compares expected and settled amounts.
- Identifies missing settlements, unexpected settlements, and amount mismatches.
- Produces a reconciliation summary in the terminal.

## Requirements

- Python 3.10+
- No third-party packages are required.

## Run it

From the project root:

```bash
python src/pipeline.py
```

The script creates `reconciliation.db` in the project root and prints a summary.

## Data model

- `expected_transactions`: transactions expected to settle.
- `settled_transactions`: transactions reported as settled.
- `reconciliation_results`: comparison result for each transaction ID.

Amounts are stored as integer minor units (for example, cents) to avoid floating-point rounding errors. The sample data uses USD cents.

## Reconciliation rules

- `MATCHED`: transaction exists in both sources and amounts agree.
- `AMOUNT_MISMATCH`: transaction exists in both sources but amounts differ.
- `MISSING_SETTLEMENT`: transaction is expected but no settlement record exists.
- `UNEXPECTED_SETTLEMENT`: settlement exists but no expected transaction exists.

Duplicate IDs are reported separately because duplicates can make a reconciliation ambiguous. The pipeline keeps the first row for each ID when building the comparison tables, while still reporting all duplicate IDs.

## Limitations

This project uses fictional sample data and SQLite. It is intended as a compact demonstration of data ingestion, validation, SQL reconciliation, and reporting; it is not production accounting software.