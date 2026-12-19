# DENI application configuration.

APP_NAME = "DENI"
APP_VERSION = "1.0.0"

WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 760

MIN_WIDTH = 900
MIN_HEIGHT = 600


# ============================================================
# DARK THEME
# ============================================================

DARK_THEME = {
    "background": "#0B1120",
    "sidebar": "#111827",
    "card": "#172235",
    "primary": "#38BDF8",
    "success": "#34D399",
    "danger": "#FB7185",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "border": "#263449",
}


# ============================================================
# LIGHT THEME
# ============================================================

LIGHT_THEME = {
    "background": "#F1F5F9",
    "sidebar": "#E2E8F0",
    "card": "#FFFFFF",
    "primary": "#0284C7",
    "success": "#059669",
    "danger": "#E11D48",
    "text": "#0F172A",
    "muted": "#64748B",
    "border": "#CBD5E1",
}


# ============================================================
# ACTIVE COLOUR PALETTE
# ============================================================

# Start with dark colours.
# The theme manager will update this dictionary later.

COLORS = DARK_THEME.copy()


# ============================================================
# FILESYSTEM CONFIGURATION
# ============================================================

import os
import sys
from pathlib import Path


# Directory containing the installed package or source project.
BASE_DIR = Path(__file__).resolve().parent


# Detect whether DENI is running directly from its source checkout.
IS_SOURCE_CHECKOUT = (
    (BASE_DIR / "pyproject.toml").is_file()
    and (BASE_DIR / "database" / "schema.sql").is_file()
)


# Original database location.
# This is retained for safe migration during installed launches.
LEGACY_DATABASE_PATH = BASE_DIR / "database" / "deni.db"


def get_user_data_directory():
    """
    Return DENI's persistent user-data directory.

    Development:
        Uses the project's database directory.

    Linux:
        ~/.local/share/deni/

    Windows:
        %APPDATA%/DENI/

    macOS:
        ~/Library/Application Support/DENI/
    """

    if IS_SOURCE_CHECKOUT:
        return BASE_DIR / "database"

    if sys.platform == "win32":
        base = Path(
            os.environ.get(
                "APPDATA",
                Path.home() / "AppData" / "Roaming"
            )
        )

    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"

    else:
        base = Path(
            os.environ.get(
                "XDG_DATA_HOME",
                Path.home() / ".local" / "share"
            )
        )

    return base / "deni"


# Persistent application data directory.
USER_DATA_DIR = get_user_data_directory()


# Active database location.
DATABASE_PATH = USER_DATA_DIR / "deni.db"


# Backup directory.
BACKUP_DIRECTORY = USER_DATA_DIR / "backups"
