#!/usr/bin/env python3
"""Create a separate, disposable DENI database populated with sample data.

Run from the repository root:
    python3 scripts/seed_demo.py
    python3 scripts/seed_demo.py --db /tmp/deni-demo.db
    python3 scripts/seed_demo.py --reset

The default target is database/deni_demo.db. The user's normal database
(config.DATABASE_PATH) is never selected or modified by this script.
"""

import argparse
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

# Make project modules importable when this file is executed directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from database.connection import initialize_database


def seed_database(db_path: Path) -> None:
    """Initialize and populate the specified demo database."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    initialize_database(db_path)

    today = date.today()
    month_start = today.replace(day=1)

    transactions = [
        ("income", 8500000, "Salary", "Monthly salary", month_start.isoformat()),
        ("income", 1250000, "Freelance", "Small website project", (month_start + timedelta(days=3)).isoformat()),
        ("expense", 180000, "Food", "Groceries", (month_start + timedelta(days=1)).isoformat()),
        ("expense", 95000, "Transport", "Commuting", (month_start + timedelta(days=2)).isoformat()),
        ("expense", 220000, "Rent", "Monthly rent", (month_start + timedelta(days=2)).isoformat()),
        ("expense", 65000, "Utilities", "Electricity and water", (month_start + timedelta(days=4)).isoformat()),
        ("expense", 48000, "Internet", "Home internet", (month_start + timedelta(days=5)).isoformat()),
        ("expense", 120000, "Food", "Market shopping", (month_start + timedelta(days=7)).isoformat()),
        ("expense", 30000, "Health", "Pharmacy", (month_start + timedelta(days=8)).isoformat()),
        ("income", 400000, "Other", "One-off side income", (month_start + timedelta(days=10)).isoformat()),
    ]

    with sqlite3.connect(db_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        # Avoid duplicate demo records if the script is run repeatedly.
        # The demo database is intentionally reset by the --reset option.
        existing = connection.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]
        if existing:
            raise SystemExit(
                f"Demo database already contains data: {db_path}\n"
                "Use --reset to recreate this disposable database."
            )

        connection.executemany(
            """
            INSERT INTO transactions
                (transaction_type, amount_minor, category, description, transaction_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            transactions,
        )

        debt_cursor = connection.execute(
            """
            INSERT INTO debts
                (name, creditor, original_amount_minor, balance_minor, due_date, status)
            VALUES (?, ?, ?, ?, ?, 'active')
            """,
            ("Laptop loan", "Demo Credit Union", 4500000, 3000000,
             (today + timedelta(days=45)).isoformat()),
        )
        debt_id = debt_cursor.lastrowid
        connection.execute(
            """
            INSERT INTO debt_payments (debt_id, amount_minor, payment_date, note)
            VALUES (?, ?, ?, ?)
            """,
            (debt_id, 1500000, (today - timedelta(days=12)).isoformat(),
             "Sample partial repayment"),
        )

        connection.execute(
            """
            INSERT INTO debts
                (name, creditor, original_amount_minor, balance_minor, due_date, status)
            VALUES (?, ?, ?, 0, ?, 'paid')
            """,
            ("Phone loan", "Demo Retailer", 1800000,
             (today - timedelta(days=20)).isoformat()),
        )

        goal_cursor = connection.execute(
            """
            INSERT INTO savings_goals (name, target_minor, current_minor, target_date)
            VALUES (?, ?, ?, ?)
            """,
            ("Emergency fund", 10000000, 3500000,
             (today + timedelta(days=180)).isoformat()),
        )
        connection.execute(
            """
            INSERT INTO savings_contributions
                (goal_id, amount_minor, contribution_date, note)
            VALUES (?, ?, ?, ?)
            """,
            (goal_cursor.lastrowid, 3500000,
             (today - timedelta(days=5)).isoformat(), "Initial demo contribution"),
        )

        month = today.strftime("%Y-%m")
        connection.executemany(
            """
            INSERT INTO budgets (category, month, limit_minor)
            VALUES (?, ?, ?)
            """,
            [
                ("Food", month, 600000),
                ("Transport", month, 250000),
                ("Utilities", month, 150000),
                ("Entertainment", month, 200000),
            ],
        )

    print(f"Demo database created successfully: {db_path}")
    print("Sample data: 10 transactions, 2 debts, 1 savings goal, 4 budgets.")
    print("This is sample data only; do not treat it as real financial information.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a disposable DENI database with sample financial data."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=PROJECT_ROOT / "database" / "deni_demo.db",
        help="Demo database path (default: database/deni_demo.db)",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the selected demo database first, then recreate it.",
    )
    args = parser.parse_args()
    db_path = args.db.expanduser().resolve()

    # Safety guard: never overwrite the configured live database.
    from config import DATABASE_PATH
    if db_path == DATABASE_PATH.resolve():
        parser.error("Refusing to seed the live DENI database. Choose a separate demo path.")

    if args.reset and db_path.exists():
        db_path.unlink()

    seed_database(db_path)


if __name__ == "__main__":
    main()
