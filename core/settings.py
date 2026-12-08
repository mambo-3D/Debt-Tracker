# Import the database session manager.
from database.connection import database_session


# Default application preferences.
DEFAULT_SETTINGS = {
    "appearance": "Dark",
    "date_format": "YYYY-MM-DD",
}


# Return one saved setting.
def get_setting(setting_key):

    # Open a database session.
    with database_session() as connection:

        # Search for the requested setting.
        result = connection.execute(
            """
            SELECT setting_value
            FROM app_settings
            WHERE setting_key = ?
            """,
            (setting_key,)
        ).fetchone()

    # Return the saved value if it exists.
    if result:
        return result["setting_value"]

    # Otherwise, return the default value.
    return DEFAULT_SETTINGS.get(setting_key)


# Save or update an application setting.
def save_setting(setting_key, setting_value):

    # Reject unknown setting names.
    if setting_key not in DEFAULT_SETTINGS:
        raise ValueError("Unknown application setting.")

    # Validate appearance preference.
    if setting_key == "appearance":
        if setting_value not in ("Dark", "Light", "System"):
            raise ValueError("Invalid appearance setting.")

    # Validate date format preference.
    if setting_key == "date_format":
        if setting_value not in ("YYYY-MM-DD", "DD/MM/YYYY"):
            raise ValueError("Invalid date format.")

    # Save the preference in SQLite.
    with database_session() as connection:

        connection.execute(
            """
            INSERT INTO app_settings (
                setting_key,
                setting_value,
                updated_at
            )
            VALUES (?, ?, CURRENT_TIMESTAMP)

            ON CONFLICT(setting_key)
            DO UPDATE SET
                setting_value = excluded.setting_value,
                updated_at = CURRENT_TIMESTAMP
            """,
            (setting_key, setting_value)
        )


# Return all saved settings.
def get_all_settings():

    # Start with default preferences.
    settings = DEFAULT_SETTINGS.copy()

    # Retrieve saved preferences.
    with database_session() as connection:

        rows = connection.execute(
            """
            SELECT setting_key, setting_value
            FROM app_settings
            """
        ).fetchall()

    # Replace defaults with saved values.
    for row in rows:
        if row["setting_key"] in DEFAULT_SETTINGS:
            settings[row["setting_key"]] = row["setting_value"]

    return settings
