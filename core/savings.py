# Import date handling.
from datetime import date

# Import our database path.
from config import DATABASE_PATH

# Import the managed database session.
from database.connection import database_session

# Import money conversion functions.
from core.money import to_minor_units, from_minor_units


# Validate that a savings goal ID is a positive integer.
def validate_goal_id(goal_id):

    # Reject booleans and non-integer values.
    if isinstance(goal_id, bool) or not isinstance(goal_id, int):
        raise ValueError("Goal ID must be an integer.")

    # Reject zero and negative IDs.
    if goal_id <= 0:
        raise ValueError("Goal ID must be positive.")


# Validate and normalize an optional date.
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


# Validate a savings goal name.
def validate_goal_name(name):

    # Ensure the name is non-empty text.
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Savings goal name cannot be empty.")

    # Return the cleaned name.
    return name.strip()


# Convert a database savings row into a readable dictionary.
def format_savings_goal(row):

    # Return None when no goal exists.
    if row is None:
        return None

    # Convert the SQLite row into a dictionary.
    goal = dict(row)

    # Convert stored minor units back into KES.
    goal["target"] = from_minor_units(
        goal["target_minor"]
    )

    goal["current"] = from_minor_units(
        goal["current_minor"]
    )

    # Calculate how much is left to reach the target.
    remaining_minor = max(
        0,
        goal["target_minor"] - goal["current_minor"]
    )

    goal["remaining"] = from_minor_units(
        remaining_minor
    )

    # Calculate progress as a percentage.
    goal["progress_percent"] = (
        goal["current_minor"] / goal["target_minor"]
    ) * 100

    # Determine whether the goal has been completed.
    goal["status"] = (
        "completed"
        if goal["current_minor"] >= goal["target_minor"]
        else "active"
    )

    return goal


# Register a new savings goal.
def add_savings_goal(
    name,
    target_amount,
    target_date=None,
    db_path=DATABASE_PATH
):

    # Validate the savings goal name.
    name = validate_goal_name(name)

    # Validate the optional target date.
    target_date = validate_date(
        target_date,
        "Target date"
    )

    # Convert the target into integer minor units.
    target_minor = to_minor_units(target_amount)

    # Insert the new goal into the database.
    with database_session(db_path) as connection:

        cursor = connection.execute(
            """
            INSERT INTO savings_goals (
                name,
                target_minor,
                current_minor,
                target_date
            )
            VALUES (?, ?, 0, ?)
            """,
            (
                name,
                target_minor,
                target_date
            )
        )

        # Return the newly created goal ID.
        return cursor.lastrowid


# Retrieve one savings goal using its ID.
def get_savings_goal(goal_id, db_path=DATABASE_PATH):

    # Validate the supplied goal ID.
    validate_goal_id(goal_id)

    with database_session(db_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM savings_goals
            WHERE id = ?
            """,
            (goal_id,)
        ).fetchone()

    # Convert the database row into a readable dictionary.
    return format_savings_goal(row)


# Retrieve all savings goals.
def get_savings_goals(db_path=DATABASE_PATH):

    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM savings_goals
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

    # Convert all database rows into readable dictionaries.
    return [
        format_savings_goal(row)
        for row in rows
    ]


# Record a contribution towards a savings goal.
def record_contribution(
    goal_id,
    amount,
    contribution_date=None,
    note="",
    db_path=DATABASE_PATH
):

    # Validate the savings goal ID.
    validate_goal_id(goal_id)

    # Convert the contribution into integer minor units.
    amount_minor = to_minor_units(amount)

    # Use today's date when no date is provided.
    if contribution_date is None:
        contribution_date = date.today().isoformat()

    else:
        # Validate the supplied contribution date.
        contribution_date = validate_date(
            contribution_date,
            "Contribution date"
        )

        # A supplied empty date is invalid.
        if contribution_date is None:
            raise ValueError(
                "Contribution date cannot be empty."
            )

    # Validate the optional contribution note.
    if not isinstance(note, str):
        raise ValueError("Contribution note must be text.")

    # Remove unnecessary whitespace.
    note = note.strip()

    with database_session(db_path) as connection:

        # Check that the savings goal exists.
        goal = connection.execute(
            """
            SELECT id
            FROM savings_goals
            WHERE id = ?
            """,
            (goal_id,)
        ).fetchone()

        # Reject unknown savings goal IDs.
        if goal is None:
            raise ValueError("Savings goal does not exist.")

        # Update the saved balance.
        cursor = connection.execute(
            """
            UPDATE savings_goals
            SET current_minor = current_minor + ?
            WHERE id = ?
            """,
            (
                amount_minor,
                goal_id
            )
        )

        # Ensure exactly one goal was updated.
        if cursor.rowcount != 1:
            raise ValueError(
                "Could not update the savings balance."
            )

        # Preserve the contribution in the history table.
        contribution_cursor = connection.execute(
            """
            INSERT INTO savings_contributions (
                goal_id,
                amount_minor,
                contribution_date,
                note
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                goal_id,
                amount_minor,
                contribution_date,
                note
            )
        )

        # Return the newly created contribution ID.
        return contribution_cursor.lastrowid


# Retrieve the contribution history for one savings goal.
def get_contributions(goal_id, db_path=DATABASE_PATH):

    # Validate the savings goal ID.
    validate_goal_id(goal_id)

    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM savings_contributions
            WHERE goal_id = ?
            ORDER BY contribution_date DESC, id DESC
            """,
            (goal_id,)
        ).fetchall()

    # Prepare a list for the contribution records.
    contributions = []

    # Convert each contribution row into a dictionary.
    for row in rows:

        contribution = dict(row)

        # Convert stored minor units into KES.
        contribution["amount"] = from_minor_units(
            contribution["amount_minor"]
        )

        contributions.append(contribution)

    return contributions


# Calculate the overall savings position.
def get_savings_summary(db_path=DATABASE_PATH):

    with database_session(db_path) as connection:

        row = connection.execute(
            """
            SELECT
                COALESCE(SUM(target_minor), 0)
                    AS total_target,

                COALESCE(SUM(current_minor), 0)
                    AS total_saved,

                COUNT(*) AS goal_count,

                COALESCE(
                    SUM(
                        CASE
                            WHEN current_minor >= target_minor
                            THEN 1
                            ELSE 0
                        END
                    ),
                    0
                ) AS completed_count

            FROM savings_goals
            """
        ).fetchone()

    # Calculate the remaining amount across active goals.
    remaining_minor = max(
        0,
        row["total_target"] - row["total_saved"]
    )

    # Return the overall savings summary.
    return {
        "total_target": from_minor_units(
            row["total_target"]
        ),

        "total_saved": from_minor_units(
            row["total_saved"]
        ),

        "total_remaining": from_minor_units(
            remaining_minor
        ),

        "goal_count": row["goal_count"],

        "completed_count": row["completed_count"],

        "active_count": (
            row["goal_count"] - row["completed_count"]
        )
    }
