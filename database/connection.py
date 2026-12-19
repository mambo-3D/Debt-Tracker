import os
import sqlite3

from contextlib import contextmanager
from pathlib import Path

from config import (
    DATABASE_PATH,
    LEGACY_DATABASE_PATH,
)


def migrate_legacy_database(
    legacy_path=LEGACY_DATABASE_PATH,
    target_path=DATABASE_PATH,
):
    """
    Safely copy an existing database to its new location.

    Never overwrites an existing destination.
    Uses SQLite's online backup mechanism.
    """

    legacy_path = Path(legacy_path)
    target_path = Path(target_path)

    # Nothing to migrate if both paths are identical.
    if legacy_path.resolve() == target_path.resolve():
        return False

    # Never overwrite an existing user database.
    if target_path.exists():
        return False

    # Nothing to migrate if the legacy database is absent.
    if not legacy_path.is_file():
        return False

    target_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Reserve the destination without overwriting another file.
    try:
        file_descriptor = os.open(
            target_path,
            os.O_CREAT | os.O_EXCL | os.O_WRONLY,
            0o600
        )
        os.close(file_descriptor)

    except FileExistsError:
        return False

    try:
        # Copy the database safely.
        with sqlite3.connect(legacy_path) as source:
            with sqlite3.connect(target_path) as destination:
                source.backup(destination)

        # Verify the copied database.
        with sqlite3.connect(target_path) as connection:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

        if result != "ok":
            raise sqlite3.DatabaseError(
                f"Database migration integrity check failed: {result}"
            )

        print("Legacy database migrated successfully.")
        print(f"New database: {target_path}")

        return True

    except Exception:
        # Remove an incomplete migration.
        target_path.unlink(missing_ok=True)
        raise


def get_connection(db_path=DATABASE_PATH):
    """Create and return a database connection."""

    db_path = Path(db_path)

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(db_path)

    connection.execute("PRAGMA foreign_keys = ON")

    connection.row_factory = sqlite3.Row

    return connection


@contextmanager
def database_session(db_path=DATABASE_PATH):
    """Manage database transactions safely."""

    connection = get_connection(db_path)

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database(db_path=DATABASE_PATH):
    """Initialize the database and create required tables."""

    db_path = Path(db_path)

    # Migrate only when initializing DENI's configured database.
    if db_path.resolve() == Path(DATABASE_PATH).resolve():
        migrate_legacy_database()

    schema_path = Path(__file__).with_name("schema.sql")

    schema = schema_path.read_text(
        encoding="utf-8"
    )

    with database_session(db_path) as connection:
        connection.executescript(schema)

    print("DENI database initialized successfully.")
