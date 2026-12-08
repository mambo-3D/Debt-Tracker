# Import unittest.
import unittest

# Import Decimal for precise money comparisons.
from decimal import Decimal

# Import temporary database tools.
from tempfile import TemporaryDirectory
from pathlib import Path

# Import the database initializer and session.
from database.connection import initialize_database, database_session

# Import transaction functions.
from core.finance import add_transaction

# Import debt functions.
from core.debts import add_debt, record_debt_payment

# Import savings functions.
from core.savings import add_savings_goal, record_contribution

# Import reporting functions.
from core.reports import (
    get_cashflow_report,
    get_expense_breakdown,
    get_debt_progress_report,
    get_savings_progress_report,
    validate_date_range
)


# Test DENI's reporting engine.
class TestReportsEngine(unittest.TestCase):

    # Create a separate database for every test.
    def setUp(self):

        self.temp_directory = TemporaryDirectory()

        self.db_path = Path(
            self.temp_directory.name
        ) / "reports_test.db"

        initialize_database(self.db_path)

    # Remove the temporary database after each test.
    def tearDown(self):

        self.temp_directory.cleanup()

    # Test an empty reporting database.
    def test_empty_reports(self):

        cashflow = get_cashflow_report(
            "2026-01-01",
            "2026-01-31",
            self.db_path
        )

        expenses = get_expense_breakdown(
            "2026-01-01",
            "2026-01-31",
            self.db_path
        )

        debts = get_debt_progress_report(
            "2026-01-01",
            "2026-01-31",
            self.db_path
        )

        savings = get_savings_progress_report(
            "2026-01-01",
            "2026-01-31",
            self.db_path
        )

        self.assertEqual(
            cashflow["total_income"],
            Decimal("0")
        )

        self.assertEqual(
            expenses["total_expenses"],
            Decimal("0")
        )

        self.assertEqual(
            debts["total_outstanding"],
            Decimal("0")
        )

        self.assertEqual(
            savings["total_saved_to_date"],
            Decimal("0")
        )

    # Test monthly income and expense reporting.
    def test_cashflow_report(self):

        # Add January income.
        add_transaction(
            "income",
            "10000",
            "Salary",
            "January pay",
            "2026-01-05",
            self.db_path
        )

        # Add January expenses.
        add_transaction(
            "expense",
            "2500",
            "Food",
            "Groceries",
            "2026-01-10",
            self.db_path
        )

        add_transaction(
            "expense",
            "1500",
            "Transport",
            "Bus fare",
            "2026-01-15",
            self.db_path
        )

        # Add February income outside the reporting period.
        add_transaction(
            "income",
            "5000",
            "Salary",
            "February pay",
            "2026-02-05",
            self.db_path
        )

        report = get_cashflow_report(
            "2026-01-01",
            "2026-01-31",
            self.db_path
        )

        self.assertEqual(
            report["total_income"],
            Decimal("10000")
        )

        self.assertEqual(
            report["total_expenses"],
            Decimal("4000")
        )

        self.assertEqual(
            report["net_cash_flow"],
            Decimal("6000")
        )

        self.assertEqual(
            len(report["monthly_data"]),
            1
        )

        self.assertEqual(
            report["monthly_data"][0]["month"],
            "2026-01"
        )

    # Test expense grouping and percentages.
    def test_expense_breakdown(self):

        # Add expenses in different categories.
        add_transaction(
            "expense",
            "2000",
            "Food",
            "Groceries",
            "2026-01-05",
            self.db_path
        )

        add_transaction(
            "expense",
            "1000",
            " food ",
            "More groceries",
            "2026-01-10",
            self.db_path
        )

        add_transaction(
            "expense",
            "1000",
            "Transport",
            "Bus fare",
            "2026-01-15",
            self.db_path
        )

        report = get_expense_breakdown(
            "2026-01-01",
            "2026-01-31",
            self.db_path
        )

        # Food entries should be grouped together.
        self.assertEqual(
            len(report["categories"]),
            2
        )

        food = next(
            item
            for item in report["categories"]
            if item["category"].lower() == "food"
        )

        self.assertEqual(
            food["amount"],
            Decimal("3000")
        )

        self.assertEqual(
            food["transaction_count"],
            2
        )

        self.assertEqual(
            food["percentage"],
            75
        )

        self.assertEqual(
            report["total_expenses"],
            Decimal("4000")
        )

    # Test historical debt repayment reporting.
    def test_debt_progress_report(self):

        debt_id = add_debt(
            "Personal Loan",
            "1000",
            "Test Creditor",
            db_path=self.db_path
        )

        # Set a known creation date for historical testing.
        with database_session(self.db_path) as connection:

            connection.execute(
                """
                UPDATE debts
                SET created_at = '2026-01-01 00:00:00'
                WHERE id = ?
                """,
                (debt_id,)
            )

        # Record repayments on different dates.
        record_debt_payment(
            debt_id,
            "200",
            "2026-01-10",
            "First payment",
            self.db_path
        )

        record_debt_payment(
            debt_id,
            "100",
            "2026-01-20",
            "Second payment",
            self.db_path
        )

        # Report the second half of January.
        report = get_debt_progress_report(
            "2026-01-15",
            "2026-01-31",
            self.db_path
        )

        self.assertEqual(
            report["total_original"],
            Decimal("1000")
        )

        self.assertEqual(
            report["total_paid_to_date"],
            Decimal("300")
        )

        self.assertEqual(
            report["total_paid_in_period"],
            Decimal("100")
        )

        self.assertEqual(
            report["total_outstanding"],
            Decimal("700")
        )

        self.assertEqual(
            report["debts"][0]["percentage_paid"],
            30
        )

    # Test historical savings contribution reporting.
    def test_savings_progress_report(self):

        goal_id = add_savings_goal(
            "Emergency Fund",
            "1000",
            db_path=self.db_path
        )

        # Set a known creation date.
        with database_session(self.db_path) as connection:

            connection.execute(
                """
                UPDATE savings_goals
                SET created_at = '2026-01-01 00:00:00'
                WHERE id = ?
                """,
                (goal_id,)
            )

        # Record contributions on different dates.
        record_contribution(
            goal_id,
            "100",
            "2026-01-10",
            "First contribution",
            self.db_path
        )

        record_contribution(
            goal_id,
            "150",
            "2026-01-20",
            "Second contribution",
            self.db_path
        )

        # Report the second half of January.
        report = get_savings_progress_report(
            "2026-01-15",
            "2026-01-31",
            self.db_path
        )

        self.assertEqual(
            report["total_target"],
            Decimal("1000")
        )

        self.assertEqual(
            report["total_saved_to_date"],
            Decimal("250")
        )

        self.assertEqual(
            report["total_contributions_in_period"],
            Decimal("150")
        )

        self.assertEqual(
            report["total_remaining"],
            Decimal("750")
        )

        self.assertEqual(
            report["goals"][0]["progress_percent"],
            25
        )

    # Test invalid reporting date ranges.
    def test_invalid_date_ranges(self):

        # Start date cannot come after end date.
        with self.assertRaises(ValueError):

            validate_date_range(
                "2026-02-01",
                "2026-01-01"
            )

        # Reject invalid date formats.
        with self.assertRaises(ValueError):

            validate_date_range(
                "01-01-2026",
                "2026-01-31"
            )


# Run tests directly when this file is executed.
if __name__ == "__main__":
    unittest.main()
