# Import CustomTkinter appearance controls.
import customtkinter as ctk

# Import application configuration.
import config


# Track the currently selected theme.
CURRENT_THEME = "Dark"


# Apply a theme to the application.
def apply_theme(theme_name):

    # Access the current theme variable.
    global CURRENT_THEME

    # Normalize the selected theme.
    theme_name = theme_name.title()

    # Validate the requested theme.
    if theme_name not in ("Dark", "Light", "System"):
        raise ValueError("Unsupported appearance theme.")

    # Tell CustomTkinter which appearance to use.
    ctk.set_appearance_mode(theme_name.lower())

    # Resolve the actual appearance.
    if theme_name == "System":
        actual_mode = ctk.get_appearance_mode().lower()
    else:
        actual_mode = theme_name.lower()

    # Select the matching custom colour palette.
    if actual_mode == "light":
        config.COLORS = config.LIGHT_THEME.copy()
    else:
        config.COLORS = config.DARK_THEME.copy()

    # Remember the selected preference.
    CURRENT_THEME = theme_name

    # Return the selected preference.
    return CURRENT_THEME


# Return the currently selected theme.
def get_current_theme():

    return CURRENT_THEME