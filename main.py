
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
        """Build the application shell."""

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ------------------------------------------
        # SIDEBAR
        # ------------------------------------------

        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(235)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(
            17, 27, 17, 20
        )
        sidebar_layout.setSpacing(7)

        # Brand identity
        brand = QLabel("DENI")
        brand.setObjectName("Brand")

        brand_subtitle = QLabel("PERSONAL FINANCE")
        brand_subtitle.setObjectName("BrandSubtitle")

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(brand_subtitle)
        sidebar_layout.addSpacing(35)

        # Navigation section heading
        section_label = QLabel("WORKSPACE")
        section_label.setObjectName("SectionLabel")

        sidebar_layout.addWidget(section_label)
        sidebar_layout.addSpacing(8)

        # ------------------------------------------
        # CONTENT PAGES
        # ------------------------------------------

        self.pages = QStackedWidget()

        self.dashboard = DashboardPage(self.theme)
        self.transactions = TransactionsPage(self.theme)

        self.pages.addWidget(self.dashboard)
        self.pages.addWidget(self.transactions)

        # ------------------------------------------
        # NAVIGATION
        # ------------------------------------------

        navigation_items = [
            ("Dashboard", "◈", True),
            ("Transactions", "⇄", True),
            ("Budgets", "▤", False),
            ("Debts", "◉", False),
            ("Savings", "◇", False),
            ("Reports", "▥", False),
            ("Settings", "⚙", False),
        ]

        self.navigation_buttons = {}

        for name, symbol, available in navigation_items:

            button = QPushButton(
                f"{symbol}    {name}"
            )

            button.setObjectName("NavButton")
            button.setMinimumHeight(44)
            button.setCheckable(True)
            button.setEnabled(available)

            if available:
                button.clicked.connect(
                    lambda checked=False, page=name:
                    self.show_page(page)
                )
            else:
                button.setToolTip(
                    f"{name} page is not available yet."
                )

            sidebar_layout.addWidget(button)
            self.navigation_buttons[name] = button

        # Sidebar footer
        sidebar_layout.addStretch()

        footer_line = QFrame()
        footer_line.setFrameShape(
            QFrame.Shape.HLine
        )
        footer_line.setStyleSheet(
            f"color: {self.theme['border']};"
        )

        sidebar_layout.addWidget(footer_line)

        version_label = QLabel(
            f"DENI  •  Version {config.APP_VERSION}"
        )
        version_label.setStyleSheet(
            f"color: {self.theme['muted']}; font-size: 10px;"
        )

        sidebar_layout.addWidget(version_label)

        # ------------------------------------------
        # MAIN WORKSPACE
        # ------------------------------------------

        workspace = QWidget()

        workspace_layout = QVBoxLayout(workspace)
        workspace_layout.setContentsMargins(0, 0, 0, 0)
        workspace_layout.setSpacing(0)

        # Top application bar
        topbar = QFrame()
        topbar.setObjectName("TopBar")
        topbar.setFixedHeight(66)

        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(28, 0, 28, 0)

        topbar_title = QLabel(
            "PERSONAL FINANCE WORKSPACE"
        )
        topbar_title.setObjectName("TopBarLabel")

        topbar_layout.addWidget(topbar_title)
        topbar_layout.addStretch()

        local_status = QLabel(
            "●  LOCAL-FIRST"
        )
        local_status.setObjectName("StatusPill")

        topbar_layout.addWidget(local_status)

        # Add header and pages
        workspace_layout.addWidget(topbar)
        workspace_layout.addWidget(
            self.pages,
            stretch=1,
        )

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(
            workspace,
            stretch=1,
        )

        self.show_page("Dashboard")

    def show_page(self, page_name):
        """Switch between available application pages."""

        page_map = {
            "Dashboard": self.dashboard,
            "Transactions": self.transactions,
        }

        page = page_map.get(page_name)

        if page is None:
            return

        self.pages.setCurrentWidget(page)

        if page_name == "Dashboard":
            self.dashboard.refresh_data()

        elif page_name == "Transactions":
            self.transactions.refresh_data()

        # Update selected navigation item
        for name, button in self.navigation_buttons.items():
            button.setChecked(name == page_name)

        self.statusBar().showMessage(
            f"{page_name} opened."
        )
