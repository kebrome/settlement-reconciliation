"""Load transaction CSVs into SQLite and reconcile expected vs settled records."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "reconciliation.db"


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a CSV file and return its rows as dictionaries."""
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def validate_rows(rows: list[dict[str, str]], required_fields: set[str]) -> list[str]:
    """Return human-readable validation errors for missing or invalid fields."""
    errors = []
    for row_number, row in enumerate(rows, start=2):
        missing = [field for field in required_fields if not row.get(field, "").strip()]
        if missing:
            errors.append(f"Row {row_number}: missing {', '.join(sorted(missing))}")
            continue
        try:
            amount = int(row["amount_cents"])
            if amount < 0:
                errors.append(f"Row {row_number}: amount_cents cannot be negative")
        except (KeyError, ValueError):
            errors.append(f"Row {row_number}: amount_cents must be an integer")
    return errors


def duplicate_ids(rows: list[dict[str, str]]) -> list[str]:
    """Return transaction IDs that appear more than once."""
    seen = set()
    duplicates = set()
    for row in rows:
        transaction_id = row["transaction_id"]
        if transaction_id in seen:
            duplicates.add(transaction_id)
        seen.add(transaction_id)
    return sorted(duplicates)


def create_tables(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        DROP TABLE IF EXISTS expected_transactions;
        DROP TABLE IF EXISTS settled_transactions;
        DROP TABLE IF EXISTS reconciliation_results;

        CREATE TABLE expected_transactions (
            transaction_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
            currency TEXT NOT NULL
        );

        CREATE TABLE settled_transactions (
            transaction_id TEXT PRIMARY KEY,
            settlement_ref TEXT NOT NULL,
            amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
            currency TEXT NOT NULL
        );

        CREATE TABLE reconciliation_results (
            transaction_id TEXT PRIMARY KEY,
            order_id TEXT,
            settlement_ref TEXT,
            expected_amount_cents INTEGER,
            settled_amount_cents INTEGER,
            reconciliation_status TEXT NOT NULL
        );
        """
    )


def insert_first_occurrences(
    connection: sqlite3.Connection,
    table: str,
    rows: list[dict[str, str]],
    columns: tuple[str, ...],
) -> None:
    """Insert only the first row for each transaction ID."""
    seen = set()
    unique_rows = []
    for row in rows:
        transaction_id = row["transaction_id"]
        if transaction_id in seen:
            continue
        seen.add(transaction_id)
        unique_rows.append(tuple(row[column] for column in columns))

    placeholders = ", ".join("?" for _ in columns)
    column_names = ", ".join(columns)
    connection.executemany(
        f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})",
        unique_rows,
    )


def reconcile(connection: sqlite3.Connection) -> None:
    """Run the reconciliation query and save its results."""
    connection.executescript(
        """
        INSERT INTO reconciliation_results (
            transaction_id, order_id, settlement_ref,
            expected_amount_cents, settled_amount_cents, reconciliation_status
        )
        WITH all_ids AS (
            SELECT transaction_id FROM expected_transactions
            UNION
            SELECT transaction_id FROM settled_transactions
        )
        SELECT
            ids.transaction_id,
            expected.order_id,
            settled.settlement_ref,
            expected.amount_cents,
            settled.amount_cents,
            CASE
                WHEN expected.transaction_id IS NULL THEN 'UNEXPECTED_SETTLEMENT'
                WHEN settled.transaction_id IS NULL THEN 'MISSING_SETTLEMENT'
                WHEN expected.amount_cents != settled.amount_cents THEN 'AMOUNT_MISMATCH'
                WHEN expected.currency != settled.currency THEN 'CURRENCY_MISMATCH'
                ELSE 'MATCHED'
            END
        FROM all_ids AS ids
        LEFT JOIN expected_transactions AS expected
            ON expected.transaction_id = ids.transaction_id
        LEFT JOIN settled_transactions AS settled
            ON settled.transaction_id = ids.transaction_id;
        """
    )


def main() -> None:
    expected = read_csv(DATA_DIR / "expected_transactions.csv")
    settled = read_csv(DATA_DIR / "settled_transactions.csv")

    expected_errors = validate_rows(
        expected, {"transaction_id", "order_id", "amount_cents", "currency"}
    )
    settled_errors = validate_rows(
        settled, {"transaction_id", "settlement_ref", "amount_cents", "currency"}
    )

    if expected_errors or settled_errors:
        for error in expected_errors + settled_errors:
            print(f"VALIDATION ERROR: {error}")
        raise SystemExit("Input validation failed; reconciliation was not run.")

    expected_duplicates = duplicate_ids(expected)
    settled_duplicates = duplicate_ids(settled)

    with sqlite3.connect(DB_PATH) as connection:
        create_tables(connection)
        insert_first_occurrences(
            connection,
            "expected_transactions",
            expected,
            ("transaction_id", "order_id", "amount_cents", "currency"),
        )
        insert_first_occurrences(
            connection,
            "settled_transactions",
            settled,
            ("transaction_id", "settlement_ref", "amount_cents", "currency"),
        )
        reconcile(connection)

        results = connection.execute(
            """
            SELECT reconciliation_status, COUNT(*)
            FROM reconciliation_results
            GROUP BY reconciliation_status
            ORDER BY reconciliation_status
            """
        ).fetchall()

        print("\nRECONCILIATION SUMMARY")
        print("----------------------")
        for status, count in results:
            print(f"{status:24} {count}")

        print("\nDUPLICATE TRANSACTION IDS")
        print("------------------------")
        print(f"Expected source: {expected_duplicates or 'None'}")
        print(f"Settled source:  {settled_duplicates or 'None'}")
        print(f"\nDatabase written to: {DB_PATH}")


if __name__ == "__main__":
    main()
