# Import date handling.
from datetime import date

# Import the default database location.
from config import DATABASE_PATH

# Import the managed database session.
from database.connection import database_session

# Import our money conversion functions.
from core.money import to_minor_units, from_minor_units


# Record a new income or expense transaction.
def add_transaction(
    transaction_type,
    amount,
    category,
    description="",
    transaction_date=None,
    db_path=DATABASE_PATH
):

    # Only allow income or expense records.
    if transaction_type not in ("income", "expense"):
        raise ValueError("Transaction type must be income or expense.")

    # Convert the amount into integer minor units.
    amount_minor = to_minor_units(amount)

    # Remove unnecessary spaces from the category.
    category = category.strip()

    # Require a category.
    if not category:
        raise ValueError("Category cannot be empty.")

    # Use today's date when no date is provided.
    if transaction_date is None:
        transaction_date = date.today().isoformat()

    # Validate the date format.
    try:
        date.fromisoformat(transaction_date)
    except ValueError:
        raise ValueError("Date must use YYYY-MM-DD format.")

    # Open a managed database session.
    with database_session(db_path) as connection:

        # Insert the transaction into SQLite.
        cursor = connection.execute(
            """
            INSERT INTO transactions (
                transaction_type,
                amount_minor,
                category,
                description,
                transaction_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                transaction_type,
                amount_minor,
                category,
                description.strip(),
                transaction_date
            )
        )

        # Capture the new transaction's database ID.
        transaction_id = cursor.lastrowid

    # Return the ID to the caller.
    return transaction_id


# Calculate total income, expenses and net cash flow.
def get_financial_summary(db_path=DATABASE_PATH):

    # Open a managed database session.
    with database_session(db_path) as connection:

        # Calculate income and expenses directly in SQLite.
        row = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'income'
                            THEN amount_minor
                            ELSE 0
                        END
                    ), 0
                ) AS total_income,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense'
                            THEN amount_minor
                            ELSE 0
                        END
                    ), 0
                ) AS total_expenses

            FROM transactions
            """
        ).fetchone()

    # Convert database integers back into Decimal values.
    income = from_minor_units(row["total_income"])
    expenses = from_minor_units(row["total_expenses"])

    # Calculate the remaining cash flow.
    net_cash_flow = income - expenses

    # Return the financial summary.
    return {
        "income": income,
        "expenses": expenses,
        "net_cash_flow": net_cash_flow
    }


# Calculate financial totals for a specific month.
def get_monthly_summary(month, db_path=DATABASE_PATH):

    # Validate the supplied month.
    try:
        date.fromisoformat(f"{month}-01")
    except ValueError:
        raise ValueError("Month must use YYYY-MM format.")

    # Open a managed database session.
    with database_session(db_path) as connection:

        # Retrieve totals for the requested month.
        row = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'income'
                            THEN amount_minor
                            ELSE 0
                        END
                    ), 0
                ) AS total_income,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense'
                            THEN amount_minor
                            ELSE 0
                        END
                    ), 0
                ) AS total_expenses

            FROM transactions

            WHERE substr(transaction_date, 1, 7) = ?
            """,
            (month,)
        ).fetchone()

    # Convert integer amounts into Decimal.
    income = from_minor_units(row["total_income"])
    expenses = from_minor_units(row["total_expenses"])

    # Return the monthly financial summary.
    return {
        "month": month,
        "income": income,
        "expenses": expenses,
        "net_cash_flow": income - expenses
    }


# Retrieve the latest transactions.
def get_recent_transactions(limit=10, db_path=DATABASE_PATH):

    # Require a positive integer limit.
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    # Open a managed database session.
    with database_session(db_path) as connection:

        # Retrieve the newest transactions first.
        rows = connection.execute(
            """
            SELECT *
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    # Return the retrieved database rows.
    return [dict(row) for row in rows]

# Retrieve transactions using search and type filters.
def get_transactions(
    search_text="",
    transaction_type="all",
    db_path=DATABASE_PATH
):

    # Validate the transaction type filter.
    if transaction_type not in ("all", "income", "expense"):
        raise ValueError("Invalid transaction type filter.")

    # Prepare the search text.
    search_text = search_text.strip()

    # Build the SQL query.
    query = """
        SELECT *
        FROM transactions
        WHERE 1 = 1
    """

    # Store SQL parameters separately.
    parameters = []

    # Apply the transaction type filter when required.
    if transaction_type != "all":
        query += " AND transaction_type = ?"
        parameters.append(transaction_type)

    # Search both category and description.
    if search_text:
        query += """
            AND (
                category LIKE ?
                OR description LIKE ?
            )
        """

        search_pattern = f"%{search_text}%"

        parameters.extend([
            search_pattern,
            search_pattern
        ])

    # Show the newest transactions first.
    query += " ORDER BY transaction_date DESC, id DESC"

    # Retrieve matching records.
    with database_session(db_path) as connection:

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

    # Return ordinary dictionaries for the UI.
    return [dict(row) for row in rows]


# Delete a transaction using its database ID.
def delete_transaction(transaction_id, db_path=DATABASE_PATH):

    # Validate the transaction ID.
    if (
        not isinstance(transaction_id, int)
        or isinstance(transaction_id, bool)
        or transaction_id <= 0
    ):
        raise ValueError("Invalid transaction ID.")

    # Delete the selected transaction.
    with database_session(db_path) as connection:

        cursor = connection.execute(
            """
            DELETE FROM transactions
            WHERE id = ?
            """,
            (transaction_id,)
        )

        # Check whether a record was actually deleted.
        deleted = cursor.rowcount > 0

    # Return True if a record was deleted.
    return deleted




def get_daily_cashflow(start_date, end_date, db_path=DATABASE_PATH):
        """Return daily income and expenses for a date range."""

        # Validate both dates.
        try:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)
        except ValueError:
            raise ValueError("Dates must use YYYY-MM-DD format.")

        if start > end:
            raise ValueError("Start date cannot be after end date.")

        with database_session(db_path) as connection:
            rows = connection.execute(
                """
                SELECT
                    transaction_date,
                    SUM(
                        CASE WHEN transaction_type = 'income'
                        THEN amount_minor ELSE 0 END
                    ) AS income,
                    SUM(
                        CASE WHEN transaction_type = 'expense'
                        THEN amount_minor ELSE 0 END
                    ) AS expenses
                FROM transactions
                WHERE transaction_date BETWEEN ? AND ?
                GROUP BY transaction_date
                ORDER BY transaction_date ASC
                """,
                (start_date, end_date),
            ).fetchall()

        return [
            {
                "date": row["transaction_date"],
                "income": from_minor_units(row["income"]),
                "expenses": from_minor_units(row["expenses"]),
            }
            for row in rows
        ]


    