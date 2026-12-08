
# Import SQLite for database-related errors.
import sqlite3

# Import date handling.
from datetime import date

# Import our database path.
from config import DATABASE_PATH

# Import the managed database session.
from database.connection import database_session

# Import money conversion functions.
from core.money import to_minor_units, from_minor_units


# Validate that a debt ID is a positive integer.
def validate_debt_id(debt_id):

    # Reject booleans and non-integer values.
    if isinstance(debt_id, bool) or not isinstance(debt_id, int):
        raise ValueError("Debt ID must be an integer.")

    # Reject zero and negative IDs.
    if debt_id <= 0:
        raise ValueError("Debt ID must be positive.")


# Validate and normalize a date.
def validate_date(value, field_name="Date"):

    # Allow an empty date when it is optional.
    if value is None or value == "":
        return None

    try:
        # Parse the supplied date.
        normalized = date.fromisoformat(str(value))

        # Require the exact YYYY-MM-DD representation.
        if normalized.isoformat() != str(value):
            raise ValueError

        # Return the normalized date.
        return normalized.isoformat()

    except ValueError:
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD format."
        )


# Validate a debt name.
def validate_debt_name(name):

    # Ensure the name is non-empty text.
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Debt name cannot be empty.")

    # Return the cleaned name.
    return name.strip()


# Convert a database debt row into a readable dictionary.
def format_debt(row):

    # Return None when no debt exists.
    if row is None:
        return None

    # Convert the SQLite row into a dictionary.
    debt = dict(row)

    # Convert stored minor units back into KES amounts.
    debt["original_amount"] = from_minor_units(
        debt["original_amount_minor"]
    )

    debt["balance"] = from_minor_units(
        debt["balance_minor"]
    )

    return debt


# Register a new debt.
def add_debt(
    name,
    original_amount,
    creditor="",
    due_date=None,
    db_path=DATABASE_PATH
):

    # Validate the debt name.
    name = validate_debt_name(name)

    # Validate the optional creditor name.
    if not isinstance(creditor, str):
        raise ValueError("Creditor must be text.")

    # Remove unnecessary whitespace.
    creditor = creditor.strip()

    # Validate the optional due date.
    due_date = validate_date(
        due_date,
        "Due date"
    )

    # Convert the amount into integer minor units.
    amount_minor = to_minor_units(original_amount)

    # Insert the new debt into the database.
    with database_session(db_path) as connection:

        cursor = connection.execute(
            """
            INSERT INTO debts (
                name,
                creditor,
                original_amount_minor,
                balance_minor,
                due_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                creditor,
                amount_minor,
                amount_minor,
                due_date
            )
        )

        # Return the newly created debt ID.
        return cursor.lastrowid


# Retrieve one debt using its ID.
def get_debt(debt_id, db_path=DATABASE_PATH):

    # Validate the supplied debt ID.
    validate_debt_id(debt_id)

    with database_session(db_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM debts
            WHERE id = ?
            """,
            (debt_id,)
        ).fetchone()

    # Convert the database row into a readable dictionary.
    return format_debt(row)


# Retrieve debts, optionally filtering by status.
def get_debts(status="all", db_path=DATABASE_PATH):

    # Validate the requested status.
    if status not in ("all", "active", "paid"):
        raise ValueError("Invalid debt status.")

    with database_session(db_path) as connection:

        # Retrieve every debt.
        if status == "all":

            rows = connection.execute(
                """
                SELECT *
                FROM debts
                ORDER BY created_at DESC, id DESC
                """
            ).fetchall()

        # Retrieve only debts matching the requested status.
        else:

            rows = connection.execute(
                """
                SELECT *
                FROM debts
                WHERE status = ?
                ORDER BY created_at DESC, id DESC
                """,
                (status,)
            ).fetchall()

    # Convert all database rows into readable dictionaries.
    return [format_debt(row) for row in rows]


# Calculate the overall debt position.
def get_debt_summary(db_path=DATABASE_PATH):

    with database_session(db_path) as connection:

        row = connection.execute(
            """
            SELECT
                COALESCE(SUM(original_amount_minor), 0)
                    AS total_original,

                COALESCE(SUM(balance_minor), 0)
                    AS total_outstanding,

                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END)
                    AS active_count,

                SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END)
                    AS paid_count

            FROM debts
            """
        ).fetchone()

    # Return the financial summary.
    return {
        "total_original": from_minor_units(
            row["total_original"]
        ),

        "total_outstanding": from_minor_units(
            row["total_outstanding"]
        ),

        "active_count": row["active_count"] or 0,

        "paid_count": row["paid_count"] or 0
    }


# Record a repayment against an existing debt.
def record_debt_payment(
    debt_id,
    amount,
    payment_date=None,
    note="",
    db_path=DATABASE_PATH
):

    # Validate the debt ID.
    validate_debt_id(debt_id)

    # Convert the payment into integer minor units.
    amount_minor = to_minor_units(amount)

    # Use today's date when no date is provided.
    if payment_date is None:
        payment_date = date.today().isoformat()

    else:
        # Validate the supplied payment date.
        payment_date = validate_date(
            payment_date,
            "Payment date"
        )

        # A supplied empty date is invalid for a repayment.
        if payment_date is None:
            raise ValueError("Payment date cannot be empty.")

    # Validate the optional repayment note.
    if not isinstance(note, str):
        raise ValueError("Payment note must be text.")

    # Remove unnecessary whitespace.
    note = note.strip()

    with database_session(db_path) as connection:

        # Check that the debt exists.
        debt = connection.execute(
            """
            SELECT balance_minor
            FROM debts
            WHERE id = ?
            """,
            (debt_id,)
        ).fetchone()

        # Reject unknown debt IDs.
        if debt is None:
            raise ValueError("Debt does not exist.")

        # Reject payments larger than the outstanding balance.
        if amount_minor > debt["balance_minor"]:
            raise ValueError(
                "Payment cannot exceed the outstanding balance."
            )

        # Update the balance and status together.
        cursor = connection.execute(
            """
            UPDATE debts

            SET
                balance_minor = balance_minor - ?,

                status = CASE
                    WHEN balance_minor - ? = 0
                    THEN 'paid'
                    ELSE 'active'
                END

            WHERE id = ?
            AND balance_minor >= ?
            """,
            (
                amount_minor,
                amount_minor,
                debt_id,
                amount_minor
            )
        )

        # Ensure exactly one debt was updated.
        if cursor.rowcount != 1:
            raise ValueError(
                "Could not update the debt balance."
            )

        # Preserve the repayment in the payment history.
        payment_cursor = connection.execute(
            """
            INSERT INTO debt_payments (
                debt_id,
                amount_minor,
                payment_date,
                note
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                debt_id,
                amount_minor,
                payment_date,
                note
            )
        )

        # Return the newly created payment ID.
        return payment_cursor.lastrowid


# Retrieve the repayment history for one debt.
def get_debt_payments(debt_id, db_path=DATABASE_PATH):

    # Validate the debt ID.
    validate_debt_id(debt_id)

    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM debt_payments
            WHERE debt_id = ?
            ORDER BY payment_date DESC, id DESC
            """,
            (debt_id,)
        ).fetchall()

    # Prepare a list for the repayment records.
    payments = []

    # Convert each repayment row into a dictionary.
    for row in rows:

        payment = dict(row)

        # Convert stored minor units into KES.
        payment["amount"] = from_minor_units(
            payment["amount_minor"]
        )

        payments.append(payment)

    return payments
