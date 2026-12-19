
import sqlite3
import tempfile
import unittest

from pathlib import Path

from database.connection import migrate_legacy_database


class TestDatabaseMigration(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()

        self.root = Path(self.temp_directory.name)

        self.legacy = self.root / "legacy.db"
        self.target = self.root / "user_data" / "deni.db"

        with sqlite3.connect(self.legacy) as connection:
            connection.execute(
                "CREATE TABLE migration_test (value TEXT)"
            )
            connection.execute(
                "INSERT INTO migration_test VALUES (?)",
                ("DENI migration test",)
            )

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_migrates_existing_database(self):
        result = migrate_legacy_database(
            self.legacy,
            self.target
        )

        self.assertTrue(result)
        self.assertTrue(self.target.exists())

        with sqlite3.connect(self.target) as connection:
            value = connection.execute(
                "SELECT value FROM migration_test"
            ).fetchone()[0]

        self.assertEqual(value, "DENI migration test")

    def test_does_not_overwrite_existing_database(self):
        self.target.parent.mkdir(parents=True)

        with sqlite3.connect(self.target) as connection:
            connection.execute(
                "CREATE TABLE existing_data (value TEXT)"
            )
            connection.execute(
                "INSERT INTO existing_data VALUES (?)",
                ("Keep this data",)
            )

        result = migrate_legacy_database(
            self.legacy,
            self.target
        )

        self.assertFalse(result)

        with sqlite3.connect(self.target) as connection:
            value = connection.execute(
                "SELECT value FROM existing_data"
            ).fetchone()[0]

        self.assertEqual(value, "Keep this data")

    def test_missing_legacy_database(self):
        missing = self.root / "missing.db"

        result = migrate_legacy_database(
            missing,
            self.target
        )

        self.assertFalse(result)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
