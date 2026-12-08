# Import unittest.
import unittest

# Import temporary database tools.
import tempfile
from pathlib import Path

# Import database initialization.
from database.connection import initialize_database

# Import budget functions.
from core.budgets import (
    create_budget,
    get_monthly_budgets,
    update_budget,
    delete_budget
)

# Import transaction creation.
from core.finance import add_transaction


class TestBudgetEngine(unittest.TestCase):

    # Prepare a temporary database for each test.
    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = Path(self.temp_dir.name) / "test.db"

        initialize_database(self.db_path)

    # Clean up after each test.
    def tearDown(self):

        self.temp_dir.cleanup()

    # Test budget creation and spending calculations.
    def test_create_and_calculate_budget(self):

        create_budget(
            "Food",
            "2026-12",
            5000,
            db_path=self.db_path
        )

        add_transaction(
            "expense",
            2000,
            "Food",
            "Groceries",
            "2026-12-05",
            db_path=self.db_path
        )

        budgets = get_monthly_budgets(
            "2026-12",
            db_path=self.db_path
        )

        self.assertEqual(len(budgets), 1)

        self.assertEqual(budgets[0]["limit"], 5000)
        self.assertEqual(budgets[0]["spent"], 2000)
        self.assertEqual(budgets[0]["remaining"], 3000)

    # Test budget update.
    def test_update_budget(self):

        budget_id = create_budget(
            "Food",
            "2026-12",
            5000,
            db_path=self.db_path
        )

        updated = update_budget(
            budget_id,
            "Food",
            "2026-12",
            7000,
            db_path=self.db_path
        )

        self.assertTrue(updated)

        budgets = get_monthly_budgets(
            "2026-12",
            db_path=self.db_path
        )

        self.assertEqual(budgets[0]["limit"], 7000)

    # Test budget deletion.
    def test_delete_budget(self):

        budget_id = create_budget(
            "Transport",
            "2026-12",
            3000,
            db_path=self.db_path
        )

        deleted = delete_budget(
            budget_id,
            db_path=self.db_path
        )

        self.assertTrue(deleted)

        budgets = get_monthly_budgets(
            "2026-12",
            db_path=self.db_path
        )

        self.assertEqual(len(budgets), 0)

    # Test duplicate budget prevention.
    def test_duplicate_budget(self):

        create_budget(
            "Food",
            "2026-12",
            5000,
            db_path=self.db_path
        )

        with self.assertRaises(ValueError):

            create_budget(
                "Food",
                "2026-12",
                6000,
                db_path=self.db_path
            )


if __name__ == "__main__":
    unittest.main()
