
from datetime import date

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QFrame,
    QProgressBar,
    QScrollArea,
)

from PySide6.QtGui import QColor
from PySide6.QtCore import Qt

# Existing financial engine
from core.finance import (
    get_financial_summary,
    get_monthly_summary,
    get_recent_transactions,
)

from core.debts import get_debt_summary
from core.money import from_minor_units

from ui_qt.widgets.summary_card import SummaryCard
from ui_qt.widgets.cashflow_chart import CashflowChart


class DashboardPage(QWidget):
    """DENI financial overview dashboard."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme

        self.create_interface()
        self.refresh_data()

    # ==========================================
    # BUILD INTERFACE
    # ==========================================

    def create_interface(self):

        # --------------------------------------
        # OUTER LAYOUT
        # --------------------------------------

        outer_layout = QVBoxLayout(self)

        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        # --------------------------------------
        # SCROLL AREA
        # --------------------------------------

        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.content_widget = QWidget()

        self.content_widget.setObjectName(
            "DashboardContent"
        )

        main_layout = QVBoxLayout(self.content_widget)

        main_layout.setContentsMargins(
            30, 24, 30, 25
        )

        main_layout.setSpacing(17)

        self.scroll_area.setWidget(
            self.content_widget
        )

        outer_layout.addWidget(self.scroll_area)

        # --------------------------------------
        # PAGE HEADING
        # --------------------------------------

        heading_row = QHBoxLayout()

        heading_group = QVBoxLayout()
        heading_group.setSpacing(4)

        heading = QLabel("Financial Overview")
        heading.setObjectName("PageTitle")

        description = QLabel(
            "Your money. Your decisions. Your overview."
        )

        description.setObjectName("PageSubtitle")

        heading_group.addWidget(heading)
        heading_group.addWidget(description)

        self.refresh_button = QPushButton(
            "↻  Refresh"
        )

        self.refresh_button.setObjectName(
            "QuietButton"
        )

        self.refresh_button.clicked.connect(
            self.refresh_data
        )

        heading_row.addLayout(heading_group)
        heading_row.addStretch()
        heading_row.addWidget(self.refresh_button)

        main_layout.addLayout(heading_row)

        # --------------------------------------
        # FINANCIAL SUMMARY CARDS
        # --------------------------------------

        self.cards_layout = QGridLayout()
        self.cards_layout.setSpacing(13)

        self.income_card = SummaryCard(
            "TOTAL INCOME",
            self.theme["success"],
            self.theme,
            symbol="↗",
            description="Across recorded transactions",
        )

        self.expenses_card = SummaryCard(
            "TOTAL EXPENSES",
            self.theme["danger"],
            self.theme,
            symbol="↘",
            description="Across recorded transactions",
        )

        self.debt_card = SummaryCard(
            "OUTSTANDING DEBT",
            self.theme["primary"],
            self.theme,
            symbol="◉",
            description="Remaining debt balance",
        )

        self.cashflow_card = SummaryCard(
            "NET CASH FLOW",
            self.theme["warning"],
            self.theme,
            symbol="⇄",
            description="Income minus expenses",
        )

        self.summary_cards = [
            self.income_card,
            self.expenses_card,
            self.debt_card,
            self.cashflow_card,
        ]

        main_layout.addLayout(self.cards_layout)

        # Arrange cards according to available width
        self.arrange_summary_cards()

        # --------------------------------------
        # CASH-FLOW CHART
        # --------------------------------------

        self.cashflow_chart = CashflowChart(
            self.theme
        )

        main_layout.addWidget(
            self.cashflow_chart
        )

        # --------------------------------------
        # MONTHLY PERFORMANCE PANEL
        # --------------------------------------

        self.month_panel = QFrame()

        self.month_panel.setObjectName(
            "SummaryCard"
        )

        panel_layout = QVBoxLayout(
            self.month_panel
        )

        panel_layout.setContentsMargins(
            19, 15, 19, 16
        )

        panel_layout.setSpacing(12)

        # Monthly heading
        month_heading = QHBoxLayout()

        month_title_group = QVBoxLayout()
        month_title_group.setSpacing(3)

        month_title = QLabel(
            "Monthly cash flow"
        )

        month_title.setStyleSheet(
            "font-size: 17px; font-weight: 700;"
        )

        self.month_subtitle = QLabel(
            "Current month"
        )

        self.month_subtitle.setStyleSheet(
            f"color: {self.theme['muted']};"
            "font-size: 11px;"
        )

        month_title_group.addWidget(month_title)
        month_title_group.addWidget(
            self.month_subtitle
        )

        month_heading.addLayout(
            month_title_group
        )

        month_heading.addStretch()

        self.month_result = QLabel(
            "KES 0.00"
        )

        self.month_result.setStyleSheet(
            f"""
            color: {self.theme['text']};
            font-size: 18px;
            font-weight: 800;
            """
        )

        month_heading.addWidget(
            self.month_result
        )

        panel_layout.addLayout(
            month_heading
        )

        # Income progress bar
        self.month_income_label = QLabel(
            "Income  •  KES 0.00"
        )

        self.month_income_label.setStyleSheet(
            f"color: {self.theme['success']};"
            "font-weight: 600;"
        )

        self.month_income_bar = (
            self.create_progress_bar(
                self.theme["success"]
            )
        )

        panel_layout.addWidget(
            self.month_income_label
        )

        panel_layout.addWidget(
            self.month_income_bar
        )

        # Expense progress bar
        self.month_expense_label = QLabel(
            "Expenses  •  KES 0.00"
        )

        self.month_expense_label.setStyleSheet(
            f"color: {self.theme['danger']};"
            "font-weight: 600;"
        )

        self.month_expense_bar = (
            self.create_progress_bar(
                self.theme["danger"]
            )
        )

        panel_layout.addWidget(
            self.month_expense_label
        )

        panel_layout.addWidget(
            self.month_expense_bar
        )

        main_layout.addWidget(
            self.month_panel
        )

        # --------------------------------------
        # RECENT TRANSACTIONS HEADING
        # --------------------------------------

        transactions_heading = QHBoxLayout()

        title = QLabel(
            "Recent Transactions"
        )

        title.setStyleSheet(
            "font-size: 18px; font-weight: 700;"
        )

        self.transaction_count = QLabel(
            "Latest activity"
        )

        self.transaction_count.setStyleSheet(
            f"color: {self.theme['muted']};"
            "font-size: 11px;"
        )

        transactions_heading.addWidget(title)

        transactions_heading.addWidget(
            self.transaction_count
        )

        transactions_heading.addStretch()

        main_layout.addLayout(
            transactions_heading
        )

        # --------------------------------------
        # TRANSACTION TABLE
        # --------------------------------------

        self.transaction_table = QTableWidget()

        self.transaction_table.setColumnCount(5)

        self.transaction_table.setHorizontalHeaderLabels([
            "Date",
            "Type",
            "Category",
            "Description",
            "Amount",
        ])

        self.transaction_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.transaction_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.transaction_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.transaction_table.setAlternatingRowColors(
            True
        )

        self.transaction_table.verticalHeader().setVisible(
            False
        )

        self.transaction_table.verticalHeader().setDefaultSectionSize(
            39
        )

        header = (
            self.transaction_table.horizontalHeader()
        )

        for column in (0, 1, 2, 4):

            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch,
        )

        self.transaction_table.setMinimumHeight(245)
        self.transaction_table.setMaximumHeight(340)

        main_layout.addWidget(
            self.transaction_table
        )

        # Give the bottom of the dashboard some breathing room
        main_layout.addStretch()

    # ==========================================
    # RESPONSIVE SUMMARY CARDS
    # ==========================================

    def arrange_summary_cards(self):
        """Use four columns on wide screens and two on narrow ones."""

        # Remove existing card positions
        while self.cards_layout.count():

            item = self.cards_layout.takeAt(0)

            widget = item.widget()

            if widget:
                widget.setParent(None)

        # Available dashboard width
        available_width = self.width()

        if available_width >= 1100:

            # Wide layout: four cards in one row
            for index, card in enumerate(
                self.summary_cards
            ):

                self.cards_layout.addWidget(
                    card,
                    0,
                    index,
                )

        else:

            # Narrow layout: two cards per row
            for index, card in enumerate(
                self.summary_cards
            ):

                row = index // 2
                column = index % 2

                self.cards_layout.addWidget(
                    card,
                    row,
                    column,
                )

        self.cards_layout.setColumnStretch(0, 1)
        self.cards_layout.setColumnStretch(1, 1)

        if available_width >= 1100:
            self.cards_layout.setColumnStretch(2, 1)
            self.cards_layout.setColumnStretch(3, 1)

    def resizeEvent(self, event):
        """Rearrange cards when the window changes size."""

        super().resizeEvent(event)

        if hasattr(self, "summary_cards"):
            self.arrange_summary_cards()

    # ==========================================
    # PROGRESS BAR FACTORY
    # ==========================================

    def create_progress_bar(self, color):
        """Create a styled progress bar."""

        progress = QProgressBar()

        progress.setRange(0, 1000)
        progress.setValue(0)
        progress.setTextVisible(False)
        progress.setFixedHeight(9)

        progress.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: {self.theme['surface']};
                border: none;
                border-radius: 4px;
            }}

            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
            """
        )

        return progress

    # ==========================================
    # REFRESH FINANCIAL DATA
    # ==========================================

    def refresh_data(self):
        """Load dashboard information from SQLite."""

        try:

            summary = get_financial_summary()

            debt_summary = get_debt_summary()

            # Summary cards
            self.income_card.set_amount(
                f"KES {summary['income']:,.2f}"
            )

            self.expenses_card.set_amount(
                f"KES {summary['expenses']:,.2f}"
            )

            self.debt_card.set_amount(
                f"KES {debt_summary['total_outstanding']:,.2f}"
            )

            self.cashflow_card.set_amount(
                f"KES {summary['net_cash_flow']:,.2f}"
            )

            # Monthly performance
            self.refresh_monthly_performance()

            # Cash-flow chart
            self.cashflow_chart.refresh_chart()

            # Recent transactions
            transactions = get_recent_transactions(
                limit=10
            )

            self.display_transactions(
                transactions
            )

            self.transaction_count.setText(
                f"{len(transactions)} latest records"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Dashboard Error",
                f"Could not load dashboard data:\n{error}",
            )

    # ==========================================
    # MONTHLY PERFORMANCE
    # ==========================================

    def refresh_monthly_performance(self):
        """Compare income and expenses for the current month."""

        current_month = date.today().strftime(
            "%Y-%m"
        )

        monthly = get_monthly_summary(
            current_month
        )

        income = monthly["income"]
        expenses = monthly["expenses"]
        net = monthly["net_cash_flow"]

        self.month_subtitle.setText(
            date.today().strftime("%B %Y")
        )

        self.month_result.setText(
            f"KES {net:,.2f}"
        )

        # Relative progress bar lengths
        maximum = max(income, expenses)

        if maximum > 0:

            income_value = int(
                (income / maximum) * 1000
            )

            expense_value = int(
                (expenses / maximum) * 1000
            )

        else:

            income_value = 0
            expense_value = 0

        self.month_income_bar.setValue(
            income_value
        )

        self.month_expense_bar.setValue(
            expense_value
        )

        self.month_income_label.setText(
            f"Income  •  KES {income:,.2f}"
        )

        self.month_expense_label.setText(
            f"Expenses  •  KES {expenses:,.2f}"
        )

        result_color = (
            self.theme["success"]
            if net >= 0
            else self.theme["danger"]
        )

        self.month_result.setStyleSheet(
            f"""
            color: {result_color};
            font-size: 18px;
            font-weight: 800;
            """
        )

    # ==========================================
    # RECENT TRANSACTIONS
    # ==========================================

    def display_transactions(self, transactions):
        """Display recent financial transactions."""

        self.transaction_table.setRowCount(
            len(transactions)
        )

        for row_index, transaction in enumerate(
            transactions
        ):

            amount = from_minor_units(
                transaction["amount_minor"]
            )

            transaction_type = (
                transaction["transaction_type"]
            )

            values = [
                transaction["transaction_date"],
                transaction_type.title(),
                transaction["category"],
                transaction.get("description") or "",
                f"KES {amount:,.2f}",
            ]

            for column_index, value in enumerate(
                values
            ):

                item = QTableWidgetItem(
                    str(value)
                )

                # Alignment
                alignment = (
                    Qt.AlignmentFlag.AlignVCenter
                )

                if column_index == 4:

                    alignment |= (
                        Qt.AlignmentFlag.AlignRight
                    )

                else:

                    alignment |= (
                        Qt.AlignmentFlag.AlignLeft
                    )

                item.setTextAlignment(alignment)

                # Income / expense colours
                if column_index == 1:

                    color = (
                        self.theme["success"]
                        if transaction_type == "income"
                        else self.theme["danger"]
                    )

                    item.setForeground(
                        QColor(color)
                    )

                elif column_index == 4:

                    color = (
                        self.theme["success"]
                        if transaction_type == "income"
                        else self.theme["danger"]
                    )

                    item.setForeground(
                        QColor(color)
                    )

                self.transaction_table.setItem(
                    row_index,
                    column_index,
                    item,
                )
