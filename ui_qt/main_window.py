
"""Main DENI PySide6 application window."""

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QStackedWidget,
)

import config

from ui_qt.pages.dashboard import DashboardPage
from ui_qt.pages.transactions import TransactionsPage
from ui_qt.pages.budgets import BudgetsPage
from ui_qt.pages.debts import DebtsPage
from ui_qt.pages.savings import SavingsPage
from ui_qt.pages.reports import ReportsPage
from ui_qt.pages.settings import SettingsPage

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

        # ==========================================
        # SIDEBAR
        # ==========================================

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

        # ==========================================
        # CONTENT PAGES
        # ==========================================

        self.pages = QStackedWidget()

        self.dashboard = DashboardPage(self.theme)

        self.transactions = TransactionsPage(self.theme)

        self.budgets = BudgetsPage(self.theme)

        self.debts = DebtsPage(
            self.theme,
            on_data_change=self.dashboard.refresh_data,
        )

        self.savings = SavingsPage(
            self.theme,
            on_data_change=self.dashboard.refresh_data,
        )

        self.reports = ReportsPage(self.theme)

        self.settings = SettingsPage(
            self.theme,
        )

        # Register every page in the stack.
        self.pages.addWidget(self.dashboard)
        self.pages.addWidget(self.transactions)
        self.pages.addWidget(self.budgets)
        self.pages.addWidget(self.debts)
        self.pages.addWidget(self.savings)
        self.pages.addWidget(self.reports)
        self.pages.addWidget(self.settings)

        # ==========================================
        # NAVIGATION
        # ==========================================

        navigation_items = [
            "Dashboard",
            "Transactions",
            "Budgets",
            "Debts",
            "Savings",
            "Reports",
            "Settings",
        ]

        self.navigation_buttons = {}

        for item in navigation_items:

            button = QPushButton(item)
            button.setObjectName("NavButton")
            button.setMinimumHeight(42)
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, name=item:
                self.show_page(name)
            )

            sidebar_layout.addWidget(button)

            self.navigation_buttons[item] = button

        sidebar_layout.addStretch()

        version_label = QLabel(
            f"Version {config.APP_VERSION}"
        )

        version_label.setStyleSheet(
            f"color: {self.theme['muted']}; font-size: 11px;"
        )

        sidebar_layout.addWidget(version_label)

        # ==========================================
        # MAIN WINDOW LAYOUT
        # ==========================================

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages, stretch=1)

        self.show_page("Dashboard")

    def show_page(self, page_name):
        """Switch between available application pages."""

        page_map = {
            "Dashboard": self.dashboard,
            "Transactions": self.transactions,
            "Budgets": self.budgets,
            "Debts": self.debts,
            "Savings": self.savings,
            "Reports": self.reports,
            "Settings": self.settings,
        }

        page = page_map.get(page_name)

        if page is None:
            return

        self.pages.setCurrentWidget(page)

        # Refresh pages when they are opened.
        if page_name == "Dashboard":
            self.dashboard.refresh_data()

        elif page_name == "Transactions":
            self.transactions.refresh_data()

        elif page_name == "Budgets":
            self.budgets.refresh_data()

        elif page_name == "Debts":
            self.debts.refresh_data()

        elif page_name == "Savings":
            self.savings.refresh_data()

        elif page_name == "Reports":
            self.reports.refresh_reports()

        # Settings loads its preferences during initialization.
        # No refresh_data() method is required.

        # Update active navigation button.
        for name, button in self.navigation_buttons.items():
            button.setChecked(name == page_name)

        self.statusBar().showMessage(
            f"{page_name} opened."
        )
