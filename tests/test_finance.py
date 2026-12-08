# Import unittest for automated testing.
import unittest
from decimal import Decimal
# Import TemporaryDirectory for isolated test databases.
from tempfile import TemporaryDirectory

# Import Path for filesystem paths.
from pathlib import Path

# Import the finance engine functions.
from core.finance import (
    add_transaction,
    get_financial_summary,
    get_monthly_summary,
    get_recent_transactions
)

# Import database initialization.
from database.connection import initialize_database

# Import money conversion functions.
from core.money import to_minor_units, from_minor_units


# Test DENI's financial engine.
class TestFinanceEngine(unittest.TestCase):

    # Prepare a fresh database before every test.
    def setUp(self):

        # Create a temporary directory.
        self.temp_directory = TemporaryDirectory()

        # Define a temporary database path.
        self.db_path = Path(self.temp_directory.name) / "test.db"

        # Create the test database tables.
        initialize_database(self.db_path)

    # Clean up the temporary database after each test.
    def tearDown(self):

        # Delete the temporary directory.
        self.temp_directory.cleanup()

    # Test money conversion.
    def test_money_conversion(self):

        # Convert KES 250.50 into minor units.
        self.assertEqual(to_minor_units("250.50"), 25050)

        # Convert minor units back into KES.
        self.assertEqual(from_minor_units(25050), Decimal("250.5"))

    # Test that invalid monetary amounts are rejected.
    def test_invalid_money(self):

        # Zero must not be accepted.
        with self.assertRaises(ValueError):
            to_minor_units("0")

        # Negative amounts must not be accepted.
        with self.assertRaises(ValueError):
            to_minor_units("-100")

        # More than two decimal places must be rejected.
        with self.assertRaises(ValueError):
            to_minor_units("10.555")

    # Test recording income and expenses.
    def test_add_transactions(self):

        # Record KES 10,000 income.
        add_transaction(
            "income",
            "10000.00",
            "Salary",
            "Weekly pay",
            "2026-12-01",
            self.db_path
        )

        # Record KES 2,500 expenses.
        add_transaction(
            "expense",
            "2500.00",
            "Food",
            "Groceries",
            "2026-12-02",
            self.db_path
        )

        # Retrieve the financial summary.
        summary = get_financial_summary(self.db_path)

        # Verify the income total.
        self.assertEqual(summary["income"], Decimal("10000"))

        # Verify the expense total.
        self.assertEqual(summary["expenses"], Decimal("2500"))

        # Verify net cash flow.
        self.assertEqual(summary["net_cash_flow"], Decimal("7500"))

    # Test monthly financial summaries.
    def test_monthly_summary(self):

        # Record income in December.
        add_transaction(
            "income",
            "5000",
            "Work",
            "December income",
            "2026-12-03",
            self.db_path
        )

        # Record expenses in November.
        add_transaction(
            "expense",
            "1000",
            "Food",
            "November groceries",
            "2026-11-15",
            self.db_path
        )

        # Retrieve December's summary.
        summary = get_monthly_summary("2026-12", self.db_path)

        # Verify December income.
        self.assertEqual(summary["income"], Decimal("5000"))

        # Verify December expenses.
        self.assertEqual(summary["expenses"], Decimal("0"))

    # Test recent transaction retrieval.
    def test_recent_transactions(self):

        # Record a transaction.
        add_transaction(
            "income",
            "1500",
            "Work",
            "Test payment",
            "2026-12-04",
            self.db_path
        )

        # Retrieve the latest transaction.
        transactions = get_recent_transactions(5, self.db_path)

        # Confirm one transaction was returned.
        self.assertEqual(len(transactions), 1)

        # Verify its category.
        self.assertEqual(transactions[0]["category"], "Work")


# Run the tests when this file is executed directly.
if __name__ == "__main__":
    unittest.main()
