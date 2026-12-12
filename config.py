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

# Import Path to work with filesystem paths.
from pathlib import Path

# Find the directory containing this project.
BASE_DIR = Path(__file__).resolve().parent

# Define where DENI's SQLite database will live.
DATABASE_PATH = BASE_DIR / "database" / "deni.db"