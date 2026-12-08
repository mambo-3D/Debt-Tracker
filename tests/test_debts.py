# Import unittest for automated testing.
import unittest

# Import tempfile for temporary test databases.
import tempfile

# Import Path for working with file paths.
from pathlib import Path

# Import SQLite for database inspection.
import sqlite3

# Import the database initializer.
from database.connection import initialize_database

# Import the debt engine functions.
from core.debts import (
    add_debt,
    get_debt,
    get_debts,
    get_debt_summary,
    record_debt_payment,
    get_debt_payments
)


# Test the DENI debt management engine.
class TestDebtEngine(unittest.TestCase):

    # Prepare a fresh database before every test.
    def setUp(self):

        # Create a temporary directory.
        self.temp_dir = tempfile.TemporaryDirectory()

        # Define the temporary database path.
        self.db_path = Path(self.temp_dir.name) / "test_deni.db"

        # Initialize the database schema.
        initialize_database(self.db_path)

    # Remove the temporary database after every test.
    def tearDown(self):

        self.temp_dir.cleanup()

    # Test registering a new debt.
    def test_add_debt(self):

        debt_id = add_debt(
            name="Personal Loan",
            original_amount=20000,
            creditor="ABC Finance",
            due_date="2027-01-15",
            db_path=self.db_path
        )

        debt = get_debt(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(debt["name"], "Personal Loan")
        self.assertEqual(debt["creditor"], "ABC Finance")
        self.assertEqual(debt["original_amount"], 20000)
        self.assertEqual(debt["balance"], 20000)
        self.assertEqual(debt["status"], "active")

    # Test recording a partial repayment.
    def test_partial_repayment(self):

        debt_id = add_debt(
            name="Personal Loan",
            original_amount=20000,
            db_path=self.db_path
        )

        record_debt_payment(
            debt_id=debt_id,
            amount=5000,
            payment_date="2026-12-08",
            note="First repayment",
            db_path=self.db_path
        )

        debt = get_debt(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(debt["balance"], 15000)
        self.assertEqual(debt["status"], "active")

    # Test that a fully repaid debt becomes paid.
    def test_full_repayment(self):

        debt_id = add_debt(
            name="Small Loan",
            original_amount=5000,
            db_path=self.db_path
        )

        record_debt_payment(
            debt_id=debt_id,
            amount=5000,
            db_path=self.db_path
        )

        debt = get_debt(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(debt["balance"], 0)
        self.assertEqual(debt["status"], "paid")

    # Test that an excessive repayment is rejected.
    def test_repayment_cannot_exceed_balance(self):

        debt_id = add_debt(
            name="Personal Loan",
            original_amount=10000,
            db_path=self.db_path
        )

        with self.assertRaises(ValueError):

            record_debt_payment(
                debt_id=debt_id,
                amount=12000,
                db_path=self.db_path
            )

        # Confirm that the balance remains unchanged.
        debt = get_debt(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(debt["balance"], 10000)

        # Confirm that no payment was recorded.
        payments = get_debt_payments(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(len(payments), 0)

    # Test that unknown debt IDs are rejected.
    def test_unknown_debt(self):

        with self.assertRaises(ValueError):

            record_debt_payment(
                debt_id=999,
                amount=1000,
                db_path=self.db_path
            )

    # Test repayment history.
    def test_payment_history(self):

        debt_id = add_debt(
            name="Personal Loan",
            original_amount=20000,
            db_path=self.db_path
        )

        record_debt_payment(
            debt_id,
            3000,
            payment_date="2026-12-06",
            note="First payment",
            db_path=self.db_path
        )

        record_debt_payment(
            debt_id,
            2000,
            payment_date="2026-12-08",
            note="Second payment",
            db_path=self.db_path
        )

        payments = get_debt_payments(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(len(payments), 2)

        # Newest payment should appear first.
        self.assertEqual(payments[0]["amount"], 2000)
        self.assertEqual(payments[1]["amount"], 3000)

    # Test the overall debt summary.
    def test_debt_summary(self):

        first_debt = add_debt(
            name="Loan A",
            original_amount=20000,
            db_path=self.db_path
        )

        add_debt(
            name="Loan B",
            original_amount=10000,
            db_path=self.db_path
        )

        record_debt_payment(
            first_debt,
            5000,
            db_path=self.db_path
        )

        summary = get_debt_summary(
            db_path=self.db_path
        )

        self.assertEqual(summary["total_original"], 30000)
        self.assertEqual(summary["total_outstanding"], 25000)
        self.assertEqual(summary["active_count"], 2)
        self.assertEqual(summary["paid_count"], 0)

    # Test that a failed payment insert rolls back the balance update.
    def test_failed_payment_insert_rolls_back_balance(self):

        debt_id = add_debt(
            name="Personal Loan",
            original_amount=10000,
            db_path=self.db_path
        )

        # Create a database trigger that deliberately rejects payments.

        connection = sqlite3.connect(self.db_path)

        try:
            connection.execute(
                """
                CREATE TRIGGER reject_test_payment
                BEFORE INSERT ON debt_payments
                BEGIN
                    SELECT RAISE(ABORT, 'Test payment failure');
                END;
                """
            )
        finally:
            connection.close()

        # The repayment should fail.
        with self.assertRaises(sqlite3.IntegrityError):

            record_debt_payment(
                debt_id,
                3000,
                db_path=self.db_path
            )

        # The balance must remain unchanged.
        debt = get_debt(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(debt["balance"], 10000)

        # No repayment should have been saved.
        payments = get_debt_payments(
            debt_id,
            db_path=self.db_path
        )

        self.assertEqual(len(payments), 0)


# Run tests directly when this file is executed.
if __name__ == "__main__":
    unittest.main()
