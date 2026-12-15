
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
)

import config

from ui_qt.pages.dashboard import DashboardPage
from ui_qt.styles.theme import get_theme, build_stylesheet


class DeniMainWindow(QMainWindow):
    """Main DENI PySide6 application window."""

    def __init__(self, appearance="Dark"):
        super().__init__()

        self.theme = get_theme(appearance)

        self.setWindowTitle(
            f"{config.APP_NAME} | Personal Finance"
        )

        self.resize(
            config.WINDOW_WIDTH,
            config.WINDOW_HEIGHT,
        )

        self.setMinimumSize(
            config.MIN_WIDTH,
            config.MIN_HEIGHT,
        )

        # Apply the Qt stylesheet.
        self.setStyleSheet(
            build_stylesheet(self.theme)
        )

        self.create_interface()

        self.statusBar().showMessage(
            "DENI is ready."
        )

    def create_interface(self):
        """Build the main window and sidebar."""

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --------------------------------------------------
        # SIDEBAR
        # --------------------------------------------------

        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(15, 30, 15, 20)
        sidebar_layout.setSpacing(8)

        logo = QLabel("DENI")
        logo.setStyleSheet(
            f"""
            color: {self.theme['primary']};
            font-size: 29px;
            font-weight: bold;
            """
        )

        subtitle = QLabel("PERSONAL FINANCE")
        subtitle.setStyleSheet(
            f"color: {self.theme['muted']}; font-size: 10px;"
        )

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(25)

        # Navigation entries.
        navigation_items = [
            "Dashboard",
            "Transactions",
            "Budgets",
            "Debts",
            "Savings",
            "Reports",
            "Settings",
        ]

        for item in navigation_items:

            button = QPushButton(item)
            button.setMinimumHeight(42)

            if item == "Dashboard":
                button.setStyleSheet(
                    f"""
                    QPushButton {{
                        background-color: {self.theme['primary']};
                        color: #FFFFFF;
                        border: none;
                        font-weight: bold;
                        text-align: left;
                        padding-left: 14px;
                    }}
                    """
                )
                button.clicked.connect(
                    self.show_dashboard
                )

            else:
                # These pages will be migrated in later milestones.
                button.setEnabled(False)

            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()

        version_label = QLabel(
            f"Version {config.APP_VERSION}"
        )
        version_label.setStyleSheet(
            f"color: {self.theme['muted']}; font-size: 11px;"
        )

        sidebar_layout.addWidget(version_label)

        # --------------------------------------------------
        # MAIN CONTENT
        # --------------------------------------------------

        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(0, 0, 0, 0)

        self.dashboard = DashboardPage(self.theme)

        self.content_layout.addWidget(self.dashboard)

        # Add sidebar and content to the main layout.
        main_layout.addWidget(self.sidebar)
        main_layout.addLayout(
            self.content_layout,
            stretch=1,
        )

    def show_dashboard(self):
        """Refresh and display the dashboard."""

        self.dashboard.refresh_data()
        self.statusBar().showMessage(
            "Dashboard refreshed."
        )
