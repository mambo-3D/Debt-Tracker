# Import date handling.
from datetime import date

# Import the default database location.
from config import DATABASE_PATH

# Import our managed database session.
from database.connection import database_session

# Import money conversion functions.
from core.money import to_minor_units, from_minor_units


# Validate the budget month.
def validate_month(month):

    # Require a string in YYYY-MM format.
    if not isinstance(month, str):
        raise ValueError("Month must use YYYY-MM format.")

    try:
        date.fromisoformat(f"{month}-01")

    except ValueError:
        raise ValueError("Month must use YYYY-MM format.")

    return month


# Validate the budget category.
def validate_category(category):

    # Require a non-empty string.
    if not isinstance(category, str):
        raise ValueError("Category must be text.")

    category = category.strip()

    if not category:
        raise ValueError("Category cannot be empty.")

    return category


# Validate the budget ID.
def validate_budget_id(budget_id):

    if (
        not isinstance(budget_id, int)
        or isinstance(budget_id, bool)
        or budget_id <= 0
    ):
        raise ValueError("Invalid budget ID.")


# Create a new monthly budget.
def create_budget(
    category,
    month,
    limit,
    db_path=DATABASE_PATH
):

    # Validate the category and month.
    category = validate_category(category)
    month = validate_month(month)

    # Convert the budget amount into minor units.
    limit_minor = to_minor_units(limit)

    # Save the budget.
    with database_session(db_path) as connection:

        try:
            cursor = connection.execute(
                """
                INSERT INTO budgets (
                    category,
                    month,
                    limit_minor
                )
                VALUES (?, ?, ?)
                """,
                (category, month, limit_minor)
            )

        except Exception as error:

            # Handle duplicate category/month combinations.
            import sqlite3

            if isinstance(error, sqlite3.IntegrityError):
                raise ValueError(
                    "A budget already exists for this category and month."
                )

            raise

        # Capture the new budget ID.
        budget_id = cursor.lastrowid

    return budget_id


# Retrieve monthly budgets with actual spending.
def get_monthly_budgets(
    month,
    db_path=DATABASE_PATH
):

    # Validate the requested month.
    month = validate_month(month)

    # Retrieve budgets and calculate actual expenses.
    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                b.id,
                b.category,
                b.month,
                b.limit_minor,

                COALESCE(
                    SUM(t.amount_minor),
                    0
                ) AS spent_minor

            FROM budgets b

            LEFT JOIN transactions t
                ON LOWER(TRIM(t.category)) = LOWER(b.category)
                AND substr(t.transaction_date, 1, 7) = b.month
                AND t.transaction_type = 'expense'

            WHERE b.month = ?

            GROUP BY b.id

            ORDER BY b.category COLLATE NOCASE
            """,
            (month,)
        ).fetchall()

    # Prepare the results.
    budgets = []

    for row in rows:

        # Convert stored integer values into Decimal.
        budget_limit = from_minor_units(row["limit_minor"])
        spent = from_minor_units(row["spent_minor"])

        # Calculate the remaining budget.
        remaining = budget_limit - spent

        # Calculate spending percentage.
        percentage = (spent / budget_limit) * 100

        # Determine budget status.
        if spent > budget_limit:
            status = "over"

        elif percentage >= 80:
            status = "warning"

        else:
            status = "normal"

        # Store the calculated budget information.
        budgets.append({
            "id": row["id"],
            "category": row["category"],
            "month": row["month"],
            "limit": budget_limit,
            "spent": spent,
            "remaining": remaining,
            "percentage": percentage,
            "status": status
        })

    return budgets


# Update an existing budget.
def update_budget(
    budget_id,
    category,
    month,
    limit,
    db_path=DATABASE_PATH
):

    # Validate all supplied information.
    validate_budget_id(budget_id)

    category = validate_category(category)
    month = validate_month(month)

    limit_minor = to_minor_units(limit)

    # Update the database record.
    with database_session(db_path) as connection:

        try:
            cursor = connection.execute(
                """
                UPDATE budgets

                SET
                    category = ?,
                    month = ?,
                    limit_minor = ?

                WHERE id = ?
                """,
                (
                    category,
                    month,
                    limit_minor,
                    budget_id
                )
            )

        except Exception as error:

            import sqlite3

            if isinstance(error, sqlite3.IntegrityError):
                raise ValueError(
                    "A budget already exists for this category and month."
                )

            raise

        # Check whether a record was updated.
        updated = cursor.rowcount > 0

    return updated


# Delete a budget.
def delete_budget(
    budget_id,
    db_path=DATABASE_PATH
):

    # Validate the budget ID.
    validate_budget_id(budget_id)

    # Delete the selected budget.
    with database_session(db_path) as connection:

        cursor = connection.execute(
            """
            DELETE FROM budgets
            WHERE id = ?
            """,
            (budget_id,)
        )

        deleted = cursor.rowcount > 0

    return deleted
