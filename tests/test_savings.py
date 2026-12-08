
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

# Import the savings engine functions.
from core.savings import (
    add_savings_goal,
    get_savings_goal,
    get_savings_goals,
    record_contribution,
    get_contributions,
    get_savings_summary
)


# Test the DENI savings management engine.
class TestSavingsEngine(unittest.TestCase):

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

    # Test creating a savings goal.
    def test_add_savings_goal(self):

        goal_id = add_savings_goal(
            name="Computer",
            target_amount=40000,
            target_date="2027-06-30",
            db_path=self.db_path
        )

        goal = get_savings_goal(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(goal["name"], "Computer")
        self.assertEqual(goal["target"], 40000)
        self.assertEqual(goal["current"], 0)
        self.assertEqual(goal["remaining"], 40000)
        self.assertEqual(goal["status"], "active")

    # Test recording a contribution.
    def test_record_contribution(self):

        goal_id = add_savings_goal(
            "Computer",
            40000,
            db_path=self.db_path
        )

        record_contribution(
            goal_id,
            5000,
            contribution_date="2026-12-08",
            note="First contribution",
            db_path=self.db_path
        )

        goal = get_savings_goal(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(goal["current"], 5000)
        self.assertEqual(goal["remaining"], 35000)
        self.assertEqual(goal["progress_percent"], 12.5)

    # Test that reaching the target completes the goal.
    def test_completed_goal(self):

        goal_id = add_savings_goal(
            "Emergency Fund",
            10000,
            db_path=self.db_path
        )

        record_contribution(
            goal_id,
            10000,
            db_path=self.db_path
        )

        goal = get_savings_goal(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(goal["current"], 10000)
        self.assertEqual(goal["remaining"], 0)
        self.assertEqual(goal["status"], "completed")
        self.assertEqual(goal["progress_percent"], 100)

    # Test that contributions can exceed the target.
    def test_contribution_can_exceed_target(self):

        goal_id = add_savings_goal(
            "Emergency Fund",
            10000,
            db_path=self.db_path
        )

        record_contribution(
            goal_id,
            12000,
            db_path=self.db_path
        )

        goal = get_savings_goal(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(goal["current"], 12000)
        self.assertEqual(goal["remaining"], 0)
        self.assertEqual(goal["progress_percent"], 120)
        self.assertEqual(goal["status"], "completed")

    # Test that contribution history is preserved.
    def test_contribution_history(self):

        goal_id = add_savings_goal(
            "Computer",
            40000,
            db_path=self.db_path
        )

        record_contribution(
            goal_id,
            3000,
            contribution_date="2026-12-06",
            note="First contribution",
            db_path=self.db_path
        )

        record_contribution(
            goal_id,
            2000,
            contribution_date="2026-12-08",
            note="Second contribution",
            db_path=self.db_path
        )

        contributions = get_contributions(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(len(contributions), 2)

        # Newest contribution should appear first.
        self.assertEqual(contributions[0]["amount"], 2000)
        self.assertEqual(contributions[1]["amount"], 3000)

    # Test retrieving all savings goals.
    def test_get_savings_goals(self):

        add_savings_goal(
            "Computer",
            40000,
            db_path=self.db_path
        )

        add_savings_goal(
            "Emergency Fund",
            20000,
            db_path=self.db_path
        )

        goals = get_savings_goals(
            db_path=self.db_path
        )

        self.assertEqual(len(goals), 2)

    # Test the overall savings summary.
    def test_savings_summary(self):

        first_goal = add_savings_goal(
            "Computer",
            40000,
            db_path=self.db_path
        )

        add_savings_goal(
            "Emergency Fund",
            20000,
            db_path=self.db_path
        )

        record_contribution(
            first_goal,
            10000,
            db_path=self.db_path
        )

        summary = get_savings_summary(
            db_path=self.db_path
        )

        self.assertEqual(summary["total_target"], 60000)
        self.assertEqual(summary["total_saved"], 10000)
        self.assertEqual(summary["total_remaining"], 50000)
        self.assertEqual(summary["goal_count"], 2)
        self.assertEqual(summary["active_count"], 2)
        self.assertEqual(summary["completed_count"], 0)

    # Test that unknown savings goal IDs are rejected.
    def test_unknown_goal(self):

        with self.assertRaises(ValueError):

            record_contribution(
                999,
                1000,
                db_path=self.db_path
            )

    # Test that negative or zero contributions are rejected.
    def test_invalid_contribution_amount(self):

        goal_id = add_savings_goal(
            "Computer",
            40000,
            db_path=self.db_path
        )

        for amount in (0, -100):

            with self.subTest(amount=amount):

                with self.assertRaises(ValueError):

                    record_contribution(
                        goal_id,
                        amount,
                        db_path=self.db_path
                    )

    # Test that a failed contribution insert rolls back the balance update.
    def test_failed_contribution_insert_rolls_back_balance(self):

        goal_id = add_savings_goal(
            "Computer",
            40000,
            db_path=self.db_path
        )

        # Open a separate database connection.
        connection = sqlite3.connect(self.db_path)

        try:

            # Create a trigger that deliberately rejects contributions.
            connection.execute(
                """
                CREATE TRIGGER reject_test_contribution
                BEFORE INSERT ON savings_contributions
                BEGIN
                    SELECT RAISE(ABORT, 'Test contribution failure');
                END;
                """
            )

        finally:

            # Always close the database connection.
            connection.close()

        # The contribution should fail.
        with self.assertRaises(sqlite3.IntegrityError):

            record_contribution(
                goal_id,
                5000,
                db_path=self.db_path
            )

        # The saved balance must remain unchanged.
        goal = get_savings_goal(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(goal["current"], 0)

        # No contribution should have been saved.
        contributions = get_contributions(
            goal_id,
            db_path=self.db_path
        )

        self.assertEqual(len(contributions), 0)


# Run tests directly when this file is executed.
if __name__ == "__main__":
    unittest.main()
