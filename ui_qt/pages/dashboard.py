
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
)

from PySide6.QtGui import QColor
from PySide6.QtCore import Qt

# Reuse the existing finance engine.
from core.finance import (
    get_financial_summary,
    get_recent_transactions,
)

from core.debts import get_debt_summary

# Convert stored integer minor units into readable money.
from core.money import from_minor_units

from ui_qt.widgets.summary_card import SummaryCard


class DashboardPage(QWidget):
    """DENI financial overview page."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme

        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        """Build the dashboard widgets."""

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        # --------------------------------------------------
        # PAGE HEADING
        # --------------------------------------------------

        heading = QLabel("Financial Overview")
        heading.setStyleSheet(
            "font-size: 27px; font-weight: bold;"
        )

        description = QLabel(
            "Your financial picture, in one place."
        )
        description.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        main_layout.addWidget(heading)
        main_layout.addWidget(description)

        # --------------------------------------------------
        # SUMMARY CARDS
        # --------------------------------------------------

        cards_layout = QGridLayout()
        cards_layout.setSpacing(14)

        self.income_card = SummaryCard(
            "TOTAL INCOME",
            self.theme["success"],
            self.theme,
        )

        self.expenses_card = SummaryCard(
            "TOTAL EXPENSES",
            self.theme["danger"],
            self.theme,
        )

        self.debt_card = SummaryCard(
            "OUTSTANDING DEBT",
            self.theme["primary"],
            self.theme,
        )

        self.cashflow_card = SummaryCard(
            "NET CASH FLOW",
            self.theme["text"],
            self.theme,
        )

        cards_layout.addWidget(self.income_card, 0, 0)
        cards_layout.addWidget(self.expenses_card, 0, 1)
        cards_layout.addWidget(self.debt_card, 0, 2)
        cards_layout.addWidget(self.cashflow_card, 0, 3)

        main_layout.addLayout(cards_layout)

        # --------------------------------------------------
        # RECENT TRANSACTIONS HEADING
        # --------------------------------------------------

        transactions_heading = QHBoxLayout()

        title = QLabel("Recent Transactions")
        title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(
            self.refresh_data
        )

        transactions_heading.addWidget(title)
        transactions_heading.addStretch()
        transactions_heading.addWidget(self.refresh_button)

        main_layout.addLayout(transactions_heading)

        # --------------------------------------------------
        # TRANSACTION TABLE
        # --------------------------------------------------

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

        self.transaction_table.setAlternatingRowColors(True)

        self.transaction_table.verticalHeader().setVisible(False)

        # Configure each column independently.
        header = self.transaction_table.horizontalHeader()

        # Date should use only the space it needs.
        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        # Transaction type should remain compact.
        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        # Category should fit its contents.
        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        # Description should absorb the remaining space.
        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch,
        )

        # Amount should fit its displayed value.
        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        # Give the table a useful minimum height.
        self.transaction_table.setMinimumHeight(280)
        main_layout.addWidget(
            self.transaction_table,
            stretch=1,
        )

    # ------------------------------------------------------
    # REFRESH DASHBOARD DATA
    # ------------------------------------------------------

    def refresh_data(self):
        """Load the latest information from SQLite."""

        try:
            # Retrieve actual financial totals.
            summary = get_financial_summary()

            # Retrieve actual debt totals.
            debt_summary = get_debt_summary()

            # Update the four summary cards.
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

            # Retrieve the latest transaction records.
            transactions = get_recent_transactions(limit=10)

            # Update the transaction table.
            self.display_transactions(transactions)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Dashboard Error",
                f"Could not load dashboard data:\n{error}",
            )

    # ------------------------------------------------------
    # DISPLAY TRANSACTIONS
    # ------------------------------------------------------

    def display_transactions(self, transactions):
        """Populate the table with real database records."""

        self.transaction_table.setRowCount(len(transactions))

        for row_index, transaction in enumerate(transactions):

            # Convert stored minor units into KES.
            amount = from_minor_units(
                transaction["amount_minor"]
            )

            transaction_type = transaction["transaction_type"]

            # Prepare the displayed values.
            values = [
                transaction["transaction_date"],
                transaction_type.title(),
                transaction["category"],
                transaction.get("description") or "",
                f"KES {amount:,.2f}",
            ]

            for column_index, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | (
                        Qt.AlignmentFlag.AlignRight
                        if column_index == 4
                        else Qt.AlignmentFlag.AlignLeft
                    )
                )

                # Distinguish income and expenses.
                if column_index == 1:
                    if transaction_type == "income":
                        item.setForeground(
                            QColor(self.theme["success"])
                        )
                    else:
                        item.setForeground(
                            QColor(self.theme["danger"])
                        )

                self.transaction_table.setItem(
                    row_index,
                    column_index,
                    item,
                )
