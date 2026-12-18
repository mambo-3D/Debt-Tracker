
"""DENI transaction management page — PySide6."""

from PySide6.QtCore import Qt, QDate, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QFrame,
)

from core.finance import (
    get_transactions,
    add_transaction,
    delete_transaction,
)
from core.money import from_minor_units
from ui_qt.widgets.summary_card import SummaryCard


class AddTransactionDialog(QDialog):
    """Dialog for recording income and expenses."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("DENI | Add Transaction")
        self.setMinimumWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 24, 25, 24)
        layout.setSpacing(16)

        title = QLabel("New transaction")
        title.setStyleSheet(
            "font-size: 22px; font-weight: 800;"
        )

        subtitle = QLabel(
            "Record money coming in or going out."
        )
        subtitle.setStyleSheet(
            "color: #91A4BC; font-size: 12px;"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(13)
        form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        self.type_input = QComboBox()
        self.type_input.addItems(["Expense", "Income"])

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("e.g. 1500.00")

        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("e.g. Food")

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText(
            "Optional details"
        )

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd MMM yyyy")
        self.date_input.setDate(QDate.currentDate())

        form.addRow("Transaction type", self.type_input)
        form.addRow("Amount (KES)", self.amount_input)
        form.addRow("Category", self.category_input)
        form.addRow("Description", self.description_input)
        form.addRow("Date", self.date_input)

        layout.addLayout(form)

        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet(
            "color: #FB7185; font-size: 12px;"
        )
        layout.addWidget(self.message_label)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        cancel_button.setObjectName("QuietButton")
        cancel_button.clicked.connect(self.reject)

        self.save_button = QPushButton("Save transaction")
        self.save_button.setObjectName("PrimaryButton")
        self.save_button.clicked.connect(
            self.save_transaction
        )

        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(self.save_button)

        layout.addLayout(buttons)

    def save_transaction(self):
        """Validate and save a transaction."""

        try:
            add_transaction(
                transaction_type=(
                    self.type_input.currentText().lower()
                ),
                amount=self.amount_input.text().strip(),
                category=self.category_input.text().strip(),
                description=(
                    self.description_input.text().strip()
                ),
                transaction_date=(
                    self.date_input.date().toString("yyyy-MM-dd")
                ),
            )

        except ValueError as error:
            self.message_label.setText(str(error))
            return

        except Exception as error:
            QMessageBox.critical(
                self,
                "Save Error",
                f"Could not save transaction:\n{error}",
            )
            return

        self.accept()


class TransactionsPage(QWidget):
    """Search, filter, add and delete transactions."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme

        # Debounce search so we don't query SQLite
        # for every individual keystroke.
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(250)
        self.search_timer.timeout.connect(
            self.refresh_data
        )

        self.create_interface()
        self.refresh_data()

    # ------------------------------------------
    # INTERFACE
    # ------------------------------------------

    def create_interface(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(17)

        # --------------------------------------
        # PAGE HEADER
        # --------------------------------------

        heading_row = QHBoxLayout()

        heading_group = QVBoxLayout()
        heading_group.setSpacing(4)

        heading = QLabel("Transactions")
        heading.setObjectName("PageTitle")

        subtitle = QLabel(
            "Track, search and manage your money activity."
        )
        subtitle.setObjectName("PageSubtitle")

        heading_group.addWidget(heading)
        heading_group.addWidget(subtitle)

        self.add_button = QPushButton(
            "+  Add transaction"
        )
        self.add_button.setObjectName("PrimaryButton")
        self.add_button.setMinimumHeight(40)
        self.add_button.clicked.connect(
            self.open_add_dialog
        )

        heading_row.addLayout(heading_group)
        heading_row.addStretch()
        heading_row.addWidget(self.add_button)

        layout.addLayout(heading_row)

        # --------------------------------------
        # SUMMARY CARDS
        # --------------------------------------

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(13)

        self.count_card = SummaryCard(
            "TRANSACTIONS",
            self.theme["primary"],
            self.theme,
            symbol="▤",
            description="Records in current view",
        )

        self.income_card = SummaryCard(
            "INCOME",
            self.theme["success"],
            self.theme,
            symbol="↗",
            description="Income in current view",
        )

        self.expense_card = SummaryCard(
            "EXPENSES",
            self.theme["danger"],
            self.theme,
            symbol="↘",
            description="Expenses in current view",
        )

        cards_layout.addWidget(self.count_card)
        cards_layout.addWidget(self.income_card)
        cards_layout.addWidget(self.expense_card)

        layout.addLayout(cards_layout)

        # --------------------------------------
        # SEARCH AND FILTER PANEL
        # --------------------------------------

        toolbar = QFrame()
        toolbar.setObjectName("SummaryCard")

        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(
            14, 12, 14, 12
        )
        toolbar_layout.setSpacing(11)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search category or description..."
        )
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumHeight(39)

        self.search_input.textChanged.connect(
            self.schedule_search
        )

        self.type_filter = QComboBox()
        self.type_filter.addItems([
            "All transactions",
            "Income",
            "Expense",
        ])
        self.type_filter.setMinimumWidth(160)
        self.type_filter.setMinimumHeight(39)
        self.type_filter.currentIndexChanged.connect(
            self.refresh_data
        )

        self.refresh_button = QPushButton("↻")
        self.refresh_button.setObjectName("QuietButton")
        self.refresh_button.setToolTip(
            "Refresh transactions"
        )
        self.refresh_button.setMinimumHeight(39)
        self.refresh_button.clicked.connect(
            self.refresh_data
        )

        toolbar_layout.addWidget(self.search_input, 1)
        toolbar_layout.addWidget(self.type_filter)
        toolbar_layout.addWidget(self.refresh_button)

        layout.addWidget(toolbar)

        # --------------------------------------
        # TABLE PANEL
        # --------------------------------------

        table_panel = QFrame()
        table_panel.setObjectName("SummaryCard")

        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(
            15, 14, 15, 12
        )
        table_layout.setSpacing(10)

        table_heading = QHBoxLayout()

        table_title = QLabel("Transaction activity")
        table_title.setStyleSheet(
            "font-size: 16px; font-weight: 700;"
        )

        self.count_label = QLabel("0 records")
        self.count_label.setStyleSheet(
            f"color: {self.theme['muted']};"
            "font-size: 11px;"
        )

        table_heading.addWidget(table_title)
        table_heading.addStretch()
        table_heading.addWidget(self.count_label)

        table_layout.addLayout(table_heading)

        self.transaction_table = QTableWidget()
        self.transaction_table.setColumnCount(5)

        self.transaction_table.setHorizontalHeaderLabels([
            "DATE",
            "CATEGORY",
            "DESCRIPTION",
            "TYPE",
            "AMOUNT (KES)",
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

        self.transaction_table.setAlternatingRowColors(False)
        self.transaction_table.setShowGrid(False)
        self.transaction_table.verticalHeader().setVisible(
            False
        )
        self.transaction_table.verticalHeader().setDefaultSectionSize(
            49
        )

        header = self.transaction_table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )

        table_layout.addWidget(
            self.transaction_table,
            stretch=1,
        )

        # Empty state
        self.empty_label = QLabel(
            "No transactions found.\n"
            "Try another search or add a transaction."
        )
        self.empty_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.empty_label.setMinimumHeight(180)
        self.empty_label.setStyleSheet(
            f"color: {self.theme['muted']};"
            "font-size: 13px;"
        )
        self.empty_label.hide()

        table_layout.addWidget(self.empty_label)

        # --------------------------------------
        # TABLE FOOTER
        # --------------------------------------

        footer = QHBoxLayout()

        self.delete_button = QPushButton(
            "Delete selected"
        )
        self.delete_button.setObjectName("QuietButton")
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(
            self.delete_selected
        )

        self.transaction_table.itemSelectionChanged.connect(
            self.update_selection_state
        )

        self.result_label = QLabel(
            "Select a transaction to manage it."
        )
        self.result_label.setStyleSheet(
            f"color: {self.theme['muted']};"
            "font-size: 11px;"
        )

        footer.addWidget(self.delete_button)
        footer.addStretch()
        footer.addWidget(self.result_label)

        table_layout.addLayout(footer)

        layout.addWidget(table_panel, stretch=1)

    # ------------------------------------------
    # SEARCH
    # ------------------------------------------

    def schedule_search(self):
        """Wait briefly before searching the database."""

        self.search_timer.start()

    # ------------------------------------------
    # LOAD TRANSACTIONS
    # ------------------------------------------

    def refresh_data(self):
        """Retrieve matching records from the finance engine."""

        filter_map = {
            "All transactions": "all",
            "Income": "income",
            "Expense": "expense",
        }

        try:
            transactions = get_transactions(
                search_text=self.search_input.text(),
                transaction_type=filter_map[
                    self.type_filter.currentText()
                ],
            )

            self.display_transactions(transactions)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Transactions Error",
                f"Could not load transactions:\n{error}",
            )

    # ------------------------------------------
    # UPDATE SUMMARY
    # ------------------------------------------

    def update_summary(self, transactions):
        """Calculate totals for the currently displayed records."""

        income_minor = sum(
            transaction["amount_minor"]
            for transaction in transactions
            if transaction["transaction_type"] == "income"
        )

        expense_minor = sum(
            transaction["amount_minor"]
            for transaction in transactions
            if transaction["transaction_type"] == "expense"
        )

        income = from_minor_units(income_minor)
        expenses = from_minor_units(expense_minor)

        self.count_card.set_amount(
            f"{len(transactions)} records"
        )

        self.income_card.set_amount(
            f"KES {income:,.2f}"
        )

        self.expense_card.set_amount(
            f"KES {expenses:,.2f}"
        )

    # ------------------------------------------
    # DISPLAY TRANSACTIONS
    # ------------------------------------------

    def display_transactions(self, transactions):
        """Render database records inside the table."""

        self.transaction_table.setRowCount(
            len(transactions)
        )

        for row_index, transaction in enumerate(transactions):

            amount = from_minor_units(
                transaction["amount_minor"]
            )

            transaction_type = transaction[
                "transaction_type"
            ]

            is_income = transaction_type == "income"

            values = [
                transaction["transaction_date"],
                transaction["category"],
                transaction.get("description") or "—",
                "INCOME" if is_income else "EXPENSE",
                f"{amount:,.2f}",
            ]

            for column_index, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                item.setFlags(
                    item.flags()
                    & ~Qt.ItemFlag.ItemIsEditable
                )

                if column_index == 0:
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        transaction["id"],
                    )

                if column_index == 3:
                    color = (
                        self.theme["success"]
                        if is_income
                        else self.theme["danger"]
                    )

                    item.setForeground(QColor(color))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                if column_index == 4:
                    color = (
                        self.theme["success"]
                        if is_income
                        else self.theme["danger"]
                    )

                    sign = "+" if is_income else "−"

                    item.setText(
                        f"{sign} {values[column_index]}"
                    )
                    item.setForeground(QColor(color))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight
                        | Qt.AlignmentFlag.AlignVCenter
                    )

                self.transaction_table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        self.update_summary(transactions)

        count = len(transactions)

        self.count_label.setText(
            f"{count} transaction(s)"
        )

        self.transaction_table.setVisible(count > 0)
        self.empty_label.setVisible(count == 0)

        self.update_selection_state()

    # ------------------------------------------
    # SELECTION
    # ------------------------------------------

    def update_selection_state(self):
        """Enable deletion only when a row is selected."""

        selected = (
            self.transaction_table.currentRow() >= 0
        )

        self.delete_button.setEnabled(selected)

        if selected:
            self.result_label.setText(
                "One transaction selected."
            )
        else:
            self.result_label.setText(
                "Select a transaction to manage it."
            )

    # ------------------------------------------
    # ADD TRANSACTION
    # ------------------------------------------

    def open_add_dialog(self):
        """Open the transaction creation dialog."""

        dialog = AddTransactionDialog(self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_data()

    # ------------------------------------------
    # DELETE TRANSACTION
    # ------------------------------------------

    def delete_selected(self):
        """Delete the selected record after confirmation."""

        row = self.transaction_table.currentRow()

        if row < 0:
            return

        id_item = self.transaction_table.item(row, 0)

        transaction_id = id_item.data(
            Qt.ItemDataRole.UserRole
        )

        answer = QMessageBox.question(
            self,
            "Confirm deletion",
            "Are you sure you want to delete this transaction?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            deleted = delete_transaction(transaction_id)

            if not deleted:
                QMessageBox.warning(
                    self,
                    "Not found",
                    "This transaction no longer exists.",
                )

            self.refresh_data()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Delete Error",
                f"Could not delete transaction:\n{error}",
            )
