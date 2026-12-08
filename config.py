# DENI application configuration.

APP_NAME = "DENI"  # Name displayed in the application.
APP_VERSION = "1.0.0"  # Initial version of the new application.

WINDOW_WIDTH = 1200  # Starting window width in pixels.
WINDOW_HEIGHT = 760  # Starting window height in pixels.

MIN_WIDTH = 900  # Minimum supported window width.
MIN_HEIGHT = 600  # Minimum supported window height.

# Application colour palette.
COLORS = {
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
# Import Path to work with filesystem paths.
from pathlib import Path

# Find the directory containing this project.
BASE_DIR = Path(__file__).resolve().parent

# Define where DENI's SQLite database will live.
DATABASE_PATH = BASE_DIR / "database" / "deni.db"