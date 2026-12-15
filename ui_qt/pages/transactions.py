
"""DENI transaction management page."""

from datetime import date

from PySide6.QtCore import Qt, QDate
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
)

from core.finance import (
    get_transactions,
    add_transaction,
    delete_transaction,
)
from core.money import from_minor_units


class AddTransactionDialog(QDialog):
    """Dialog for recording income or expenses."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("DENI | Add Transaction")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.type_input = QComboBox()
        self.type_input.addItems(["Expense", "Income"])

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("e.g. 1500.00")

        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("e.g. Food")

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Optional details")

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setDate(QDate.currentDate())

        form.addRow("Transaction type:", self.type_input)
        form.addRow("Amount (KES):", self.amount_input)
        form.addRow("Category:", self.category_input)
        form.addRow("Description:", self.description_input)
        form.addRow("Date:", self.date_input)

        layout.addLayout(form)

        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)

        self.save_button = QPushButton("Save Transaction")
        self.save_button.clicked.connect(self.save_transaction)

        buttons.addWidget(cancel_button)
        buttons.addWidget(self.save_button)

        layout.addLayout(buttons)

    def save_transaction(self):
        """Validate input and save through the finance engine."""

        try:
            add_transaction(
                transaction_type=self.type_input.currentText().lower(),
                amount=self.amount_input.text().strip(),
                category=self.category_input.text().strip(),
                description=self.description_input.text().strip(),
                transaction_date=self.date_input.date().toString(
                    "yyyy-MM-dd"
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
    """Display, search, add and delete transactions."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme
        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(16)

        heading = QLabel("Transactions")
        heading.setStyleSheet(
            "font-size: 27px; font-weight: bold;"
        )

        description = QLabel(
            "Manage your income and expenses."
        )
        description.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        layout.addWidget(heading)
        layout.addWidget(description)

        # Search and filter controls.
        controls = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search category or description..."
        )
        self.search_input.textChanged.connect(
            self.refresh_data
        )

        self.type_filter = QComboBox()
        self.type_filter.addItems([
            "All transactions",
            "Income",
            "Expense",
        ])
        self.type_filter.currentIndexChanged.connect(
            self.refresh_data
        )

        controls.addWidget(self.search_input, stretch=1)
        controls.addWidget(self.type_filter)

        layout.addLayout(controls)

        # Action buttons.
        actions = QHBoxLayout()

        self.add_button = QPushButton("+ Add Transaction")
        self.add_button.clicked.connect(
            self.open_add_dialog
        )

        self.delete_button = QPushButton("Delete Selected")
        self.delete_button.clicked.connect(
            self.delete_selected
        )

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(
            self.refresh_data
        )

        actions.addWidget(self.add_button)
        actions.addWidget(self.delete_button)
        actions.addStretch()
        actions.addWidget(self.refresh_button)

        layout.addLayout(actions)

        # Transaction table.
        self.transaction_table = QTableWidget()
        self.transaction_table.setColumnCount(5)

        self.transaction_table.setHorizontalHeaderLabels([
            "Date",
            "Type",
            "Category",
            "Description",
            "Amount (KES)",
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

        header = self.transaction_table.horizontalHeader()

        for column in (0, 1, 2, 4):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch,
        )

        layout.addWidget(self.transaction_table, stretch=1)

        self.count_label = QLabel("0 transactions")
        self.count_label.setStyleSheet(
            f"color: {self.theme['muted']};"
        )
        layout.addWidget(self.count_label)

    def refresh_data(self):
        """Load records using the existing finance engine."""

        try:
            filter_map = {
                "All transactions": "all",
                "Income": "income",
                "Expense": "expense",
            }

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

    def display_transactions(self, transactions):
        """Populate the table with database records."""

        self.transaction_table.setRowCount(len(transactions))

        for row_index, transaction in enumerate(transactions):
            amount = from_minor_units(
                transaction["amount_minor"]
            )

            transaction_type = transaction["transaction_type"]

            values = [
                transaction["transaction_date"],
                transaction_type.title(),
                transaction["category"],
                transaction.get("description") or "",
                f"{amount:,.2f}",
            ]

            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                if column_index == 4:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight
                        | Qt.AlignmentFlag.AlignVCenter
                    )

                if column_index == 0:
                    # Keep the real database ID out of the visible table.
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        transaction["id"],
                    )

                if column_index == 1:
                    color = (
                        self.theme["success"]
                        if transaction_type == "income"
                        else self.theme["danger"]
                    )
                    item.setForeground(QColor(color))

                self.transaction_table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        self.count_label.setText(
            f"{len(transactions)} transaction(s)"
        )

    def open_add_dialog(self):
        """Open the transaction entry dialog."""

        dialog = AddTransactionDialog(self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_data()

    def delete_selected(self):
        """Delete the selected database record after confirmation."""

        row = self.transaction_table.currentRow()

        if row < 0:
            QMessageBox.information(
                self,
                "No Selection",
                "Select a transaction first.",
            )
            return

        id_item = self.transaction_table.item(row, 0)
        transaction_id = id_item.data(
            Qt.ItemDataRole.UserRole
        )

        answer = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Delete the selected transaction?",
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
                    "Not Found",
                    "The transaction no longer exists.",
                )

            self.refresh_data()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Delete Error",
                f"Could not delete transaction:\n{error}",
            )
