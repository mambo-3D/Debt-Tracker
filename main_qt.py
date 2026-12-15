
import sys

from PySide6.QtWidgets import QApplication

from config import APP_NAME
from database.connection import initialize_database
from core.settings import get_setting

from ui_qt.main_window import DeniMainWindow


def main():
    """Start the DENI PySide6 application."""

    # Initialize the existing DENI database.
    initialize_database()

    # Load the user's saved appearance preference.
    appearance = get_setting("appearance") or "Dark"

    # Create the Qt application.
    app = QApplication(sys.argv)

    app.setApplicationName(APP_NAME)

    # Create and display the main window.
    window = DeniMainWindow(appearance)
    window.show()

    # Start the Qt event loop.
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
