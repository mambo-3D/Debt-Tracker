import sqlite3

from datetime import datetime
from pathlib import Path

from config import DATABASE_PATH, BACKUP_DIRECTORY


def create_database_backup(backup_directory=None):
    """Create and verify a SQLite database backup."""

    if not DATABASE_PATH.is_file():
        raise FileNotFoundError(
            f"DENI database not found: {DATABASE_PATH}"
        )

    if backup_directory is None:
        backup_directory = BACKUP_DIRECTORY

    backup_directory = Path(backup_directory)

    backup_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_path = (
        backup_directory
        / f"deni_backup_{timestamp}.db"
    )

    try:
        with sqlite3.connect(DATABASE_PATH) as source:
            with sqlite3.connect(backup_path) as destination:
                source.backup(destination)

        # Verify the resulting backup.
        with sqlite3.connect(backup_path) as connection:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

        if result != "ok":
            raise sqlite3.DatabaseError(
                f"Backup integrity check failed: {result}"
            )

        return backup_path

    except Exception:
        backup_path.unlink(missing_ok=True)
        raise
