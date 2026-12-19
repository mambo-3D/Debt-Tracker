"""
DENI application compatibility entry point.

The primary application is built with PySide6.
The actual startup logic lives in main_qt.py.
"""

from main_qt import main


if __name__ == "__main__":
    main()
