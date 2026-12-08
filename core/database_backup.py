# Import SQLite database utilities.
import sqlite3

# Import filesystem utilities.
from pathlib import Path

# Import date and time utilities.
from datetime import datetime

# Import the configured database location.
from config import DATABASE_PATH


# Create a database backup.
def create_database_backup(backup_directory=None):

    # Use the project's backups directory by default.
    if backup_directory is None:
        backup_directory = DATABASE_PATH.parent / "backups"

    # Convert the backup directory into a Path object.
    backup_directory = Path(backup_directory)

    # Create the directory if it does not exist.
    backup_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate a timestamp for the backup filename.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Define the backup file location.
    backup_path = backup_directory / f"deni_backup_{timestamp}.db"

    # Open the existing database.
    with sqlite3.connect(DATABASE_PATH) as source:

        # Open the destination backup database.
        with sqlite3.connect(backup_path) as destination:

            # Use SQLite's safe backup mechanism.
            source.backup(destination)

    # Return the location of the created backup.
    return backup_path
