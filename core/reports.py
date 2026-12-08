# core/reports.py

# Import date handling.
from datetime import date

# Import the default database location.
from config import DATABASE_PATH

# Import the managed database session.
from database.connection import database_session

# Import money conversion.
from core.money import from_minor_units


# Validate a date supplied to a report.
def validate_report_date(value, field_name):

    # Require a string.
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD format."
        )

    try:
        # Parse the supplied date.
        parsed_date = date.fromisoformat(value)

        # Require the exact YYYY-MM-DD representation.
        if parsed_date.isoformat() != value:
            raise ValueError

        return value

    except ValueError:
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD format."
        )


# Validate the complete reporting period.
def validate_date_range(start_date, end_date):

    # Validate both dates individually.
    start_date = validate_report_date(
        start_date,
        "Start date"
    )

    end_date = validate_report_date(
        end_date,
        "End date"
    )

    # Reject a period where the start comes after the end.
    if start_date > end_date:
        raise ValueError(
            "Start date cannot be after end date."
        )

    return start_date, end_date


# Generate monthly income, expense and cash-flow figures.
def get_cashflow_report(
    start_date,
    end_date,
    db_path=DATABASE_PATH
):

    # Validate the requested reporting period.
    start_date, end_date = validate_date_range(
        start_date,
        end_date
    )

    # Retrieve monthly totals from the transactions table.
    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                substr(transaction_date, 1, 7) AS month,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'income'
                            THEN amount_minor
                            ELSE 0
                        END
                    ),
                    0
                ) AS income_minor,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense'
                            THEN amount_minor
                            ELSE 0
                        END
                    ),
                    0
                ) AS expenses_minor

            FROM transactions

            WHERE transaction_date BETWEEN ? AND ?

            GROUP BY substr(transaction_date, 1, 7)

            ORDER BY month
            """,
            (start_date, end_date)
        ).fetchall()

    # Prepare the monthly report.
    monthly_data = []

    # Initialize the overall totals in minor units.
    total_income_minor = 0
    total_expenses_minor = 0

    # Convert every monthly result into readable amounts.
    for row in rows:

        income_minor = row["income_minor"]
        expenses_minor = row["expenses_minor"]

        # Calculate the monthly net cash flow.
        net_minor = income_minor - expenses_minor

        monthly_data.append({
            "month": row["month"],
            "income": from_minor_units(income_minor),
            "expenses": from_minor_units(expenses_minor),
            "net_cash_flow": from_minor_units(net_minor)
        })

        # Add this month's values to the overall totals.
        total_income_minor += income_minor
        total_expenses_minor += expenses_minor

    # Calculate the overall net cash flow.
    total_net_minor = (
        total_income_minor - total_expenses_minor
    )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "monthly_data": monthly_data,
        "total_income": from_minor_units(
            total_income_minor
        ),
        "total_expenses": from_minor_units(
            total_expenses_minor
        ),
        "net_cash_flow": from_minor_units(
            total_net_minor
        )
    }


# Generate an expense breakdown grouped by category.
def get_expense_breakdown(
    start_date,
    end_date,
    db_path=DATABASE_PATH
):

    # Validate the requested reporting period.
    start_date, end_date = validate_date_range(
        start_date,
        end_date
    )

    # Retrieve expense totals grouped by normalized category.
    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                LOWER(TRIM(category)) AS category_key,
                MIN(TRIM(category)) AS category,
                SUM(amount_minor) AS amount_minor,
                COUNT(*) AS transaction_count

            FROM transactions

            WHERE transaction_type = 'expense'
            AND transaction_date BETWEEN ? AND ?

            GROUP BY LOWER(TRIM(category))

            ORDER BY amount_minor DESC
            """,
            (start_date, end_date)
        ).fetchall()

    # Prepare the category results.
    categories = []

    # Calculate the total expenses in minor units.
    total_minor = sum(
        row["amount_minor"]
        for row in rows
    )

    # Convert each category into a readable result.
    for row in rows:

        amount_minor = row["amount_minor"]

        # Calculate the percentage of total spending.
        percentage = (
            (amount_minor / total_minor) * 100
            if total_minor > 0
            else 0
        )

        categories.append({
            "category": row["category"],
            "amount": from_minor_units(amount_minor),
            "transaction_count": row["transaction_count"],
            "percentage": percentage
        })

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_expenses": from_minor_units(total_minor),
        "categories": categories
    }


# Generate debt balances and repayment progress as of a date.
def get_debt_progress_report(
    start_date,
    end_date,
    db_path=DATABASE_PATH
):

    # Validate the requested reporting period.
    start_date, end_date = validate_date_range(
        start_date,
        end_date
    )

    # Retrieve debts and calculate their historical balances.
    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                d.id,
                d.name,
                d.creditor,
                d.original_amount_minor,
                d.created_at,

                COALESCE(
                    (
                        SELECT SUM(p.amount_minor)
                        FROM debt_payments p
                        WHERE p.debt_id = d.id
                        AND p.payment_date <= ?
                    ),
                    0
                ) AS paid_to_date_minor,

                COALESCE(
                    (
                        SELECT SUM(p.amount_minor)
                        FROM debt_payments p
                        WHERE p.debt_id = d.id
                        AND p.payment_date BETWEEN ? AND ?
                    ),
                    0
                ) AS paid_in_period_minor

            FROM debts d

            WHERE substr(d.created_at, 1, 10) <= ?

            ORDER BY d.created_at, d.id
            """,
            (
                end_date,
                start_date,
                end_date,
                end_date
            )
        ).fetchall()

    # Prepare the debt report.
    debts = []

    # Initialize overall totals.
    total_original_minor = 0
    total_paid_minor = 0
    total_outstanding_minor = 0
    period_payments_minor = 0

    for row in rows:

        original_minor = row["original_amount_minor"]
        paid_minor = row["paid_to_date_minor"]
        period_minor = row["paid_in_period_minor"]

        # Calculate the outstanding balance at the end date.
        outstanding_minor = max(
            0,
            original_minor - paid_minor
        )

        # Calculate the percentage repaid.
        percentage_paid = (
            (paid_minor / original_minor) * 100
            if original_minor > 0
            else 0
        )

        debts.append({
            "id": row["id"],
            "name": row["name"],
            "creditor": row["creditor"],
            "original_amount": from_minor_units(
                original_minor
            ),
            "paid_to_date": from_minor_units(
                paid_minor
            ),
            "paid_in_period": from_minor_units(
                period_minor
            ),
            "outstanding": from_minor_units(
                outstanding_minor
            ),
            "percentage_paid": percentage_paid
        })

        # Accumulate the report totals.
        total_original_minor += original_minor
        total_paid_minor += paid_minor
        total_outstanding_minor += outstanding_minor
        period_payments_minor += period_minor

    return {
        "start_date": start_date,
        "end_date": end_date,
        "debts": debts,
        "total_original": from_minor_units(
            total_original_minor
        ),
        "total_paid_to_date": from_minor_units(
            total_paid_minor
        ),
        "total_paid_in_period": from_minor_units(
            period_payments_minor
        ),
        "total_outstanding": from_minor_units(
            total_outstanding_minor
        )
    }


# Generate savings progress as of a selected date.
def get_savings_progress_report(
    start_date,
    end_date,
    db_path=DATABASE_PATH
):

    # Validate the requested reporting period.
    start_date, end_date = validate_date_range(
        start_date,
        end_date
    )

    # Retrieve savings goals and their historical contributions.
    with database_session(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                g.id,
                g.name,
                g.target_minor,
                g.created_at,
                g.target_date,

                COALESCE(
                    (
                        SELECT SUM(c.amount_minor)
                        FROM savings_contributions c
                        WHERE c.goal_id = g.id
                        AND c.contribution_date <= ?
                    ),
                    0
                ) AS saved_to_date_minor,

                COALESCE(
                    (
                        SELECT SUM(c.amount_minor)
                        FROM savings_contributions c
                        WHERE c.goal_id = g.id
                        AND c.contribution_date BETWEEN ? AND ?
                    ),
                    0
                ) AS contributions_in_period_minor

            FROM savings_goals g

            WHERE substr(g.created_at, 1, 10) <= ?

            ORDER BY g.created_at, g.id
            """,
            (
                end_date,
                start_date,
                end_date,
                end_date
            )
        ).fetchall()

    # Prepare the savings report.
    goals = []

    # Initialize overall totals.
    total_target_minor = 0
    total_saved_minor = 0
    period_contributions_minor = 0

    for row in rows:

        target_minor = row["target_minor"]
        saved_minor = row["saved_to_date_minor"]
        period_minor = row["contributions_in_period_minor"]

        # Calculate the remaining amount.
        remaining_minor = max(
            0,
            target_minor - saved_minor
        )

        # Calculate progress towards the target.
        progress_percent = (
            (saved_minor / target_minor) * 100
            if target_minor > 0
            else 0
        )

        # Determine whether the goal was complete by the end date.
        status = (
            "completed"
            if saved_minor >= target_minor
            else "active"
        )

        goals.append({
            "id": row["id"],
            "name": row["name"],
            "target_date": row["target_date"],
            "target": from_minor_units(target_minor),
            "saved_to_date": from_minor_units(saved_minor),
            "contributions_in_period": from_minor_units(
                period_minor
            ),
            "remaining": from_minor_units(remaining_minor),
            "progress_percent": progress_percent,
            "status": status
        })

        # Accumulate overall totals.
        total_target_minor += target_minor
        total_saved_minor += saved_minor
        period_contributions_minor += period_minor

    # Calculate the remaining amount across all goals.
    total_remaining_minor = max(
        0,
        total_target_minor - total_saved_minor
    )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "goals": goals,
        "total_target": from_minor_units(
            total_target_minor
        ),
        "total_saved_to_date": from_minor_units(
            total_saved_minor
        ),
        "total_contributions_in_period": from_minor_units(
            period_contributions_minor
        ),
        "total_remaining": from_minor_units(
            total_remaining_minor
        )
    }
