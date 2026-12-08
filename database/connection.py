# Import SQLite, Python's built-in database engine.
import sqlite3

# Import contextmanager to manage database connection lifecycles.
from contextlib import contextmanager

# Import the database path from our configuration.
from config import DATABASE_PATH

# Import Path for locating the schema file.
from pathlib import Path


# Create and return a database connection.
def get_connection(db_path=DATABASE_PATH):

    # Ensure the database directory exists.
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Connect to the SQLite database.
    connection = sqlite3.connect(db_path)

    # Enable foreign key enforcement.
    connection.execute("PRAGMA foreign_keys = ON")

    # Return rows as dictionary-like objects.
    connection.row_factory = sqlite3.Row

    # Return the active connection.
    return connection


# Manage a database connection safely.
@contextmanager
def database_session(db_path=DATABASE_PATH):

    # Open a database connection.
    connection = get_connection(db_path)

    try:

        # Give the caller access to the connection.
        yield connection

        # Save changes if everything succeeds.
        connection.commit()

    except Exception:

        # Undo unfinished changes if an error occurs.
        connection.rollback()

        # Pass the error back to the caller.
        raise

    finally:

        # Always close the connection.
        connection.close()


# Create database tables if they do not exist.
def initialize_database(db_path=DATABASE_PATH):

    # Locate the SQL schema file.
    schema_path = Path(__file__).with_name("schema.sql")

    # Read the SQL instructions.
    schema = schema_path.read_text(encoding="utf-8")

    # Open a managed database session.
    with database_session(db_path) as connection:

        # Execute all schema instructions.
        connection.executescript(schema)

    # Confirm successful initialization.
    print("DENI database initialized successfully.")