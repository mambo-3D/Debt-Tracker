
# ui_qt/pages/debts.py

from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QScrollArea,
    QDialog,
    QFormLayout,
    QLineEdit,
    QDateEdit,
    QCheckBox,
    QComboBox,
    QProgressBar,
    QDialogButtonBox,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)

from core.debts import (
    add_debt,
    get_debts,
    get_debt_summary,
    record_debt_payment,
    get_debt_payments,
)

from ui_qt.widgets.summary_card import SummaryCard


def money(value):
    """Format a Decimal or numeric amount as Kenyan shillings."""
    return f"KES {value:,.2f}"


class DebtFormDialog(QDialog):
    """Dialog for registering a new debt."""

    def __init__(self, theme, parent=None):
        super().__init__(parent)

        self.theme = theme
        self.setWindowTitle("Register New Debt")
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        heading = QLabel("Register New Debt")
        heading.setObjectName("PageTitle")
        layout.addWidget(heading)

        description = QLabel(
            "Add the original amount and creditor details."
        )
        description.setObjectName("PageSubtitle")
        layout.addWidget(description)

        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Personal Loan")

        self.creditor_input = QLineEdit()
        self.creditor_input.setPlaceholderText(
            "e.g. Bank or individual"
        )

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("e.g. 25000")

        self.has_due_date = QCheckBox("Set a due date")
        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDisplayFormat("dd MMM yyyy")
        self.due_date_input.setDate(QDate.currentDate())
        self.due_date_input.setEnabled(False)

        self.has_due_date.toggled.connect(
            self.due_date_input.setEnabled
        )

        form.addRow("Debt name", self.name_input)
        form.addRow("Creditor", self.creditor_input)
        form.addRow("Original amount (KES)", self.amount_input)
        form.addRow(self.has_due_date)
        form.addRow("Due date", self.due_date_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.save_debt)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save_debt(self):
        due_date = None

        if self.has_due_date.isChecked():
            due_date = self.due_date_input.date().toString(
                "yyyy-MM-dd"
            )

        try:
            add_debt(
                name=self.name_input.text(),
                original_amount=self.amount_input.text(),
                creditor=self.creditor_input.text(),
                due_date=due_date,
            )
        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Invalid Debt Details",
                str(error),
            )
            return
        except Exception as error:
            QMessageBox.critical(
                self,
                "Database Error",
                str(error),
            )
            return

        self.accept()


class PaymentDialog(QDialog):
    """Dialog for recording a repayment."""

    def __init__(self, debt, parent=None):
        super().__init__(parent)

        self.debt = debt
        self.setWindowTitle("Record Repayment")
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        heading = QLabel("Record Repayment")
        heading.setObjectName("PageTitle")
        layout.addWidget(heading)

        debt_name = QLabel(debt["name"])
        debt_name.setStyleSheet(
            "font-size: 17px; font-weight: 700;"
        )
        layout.addWidget(debt_name)

        balance_label = QLabel(
            f"Outstanding balance: {money(debt['balance'])}"
        )
        balance_label.setStyleSheet(
            "font-weight: 600;"
        )
        layout.addWidget(balance_label)

        form = QFormLayout()
        form.setSpacing(12)

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("e.g. 3000")

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd MMM yyyy")
        self.date_input.setDate(QDate.currentDate())

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText(
            "e.g. Monthly repayment"
        )

        form.addRow("Payment amount (KES)", self.amount_input)
        form.addRow("Payment date", self.date_input)
        form.addRow("Note (optional)", self.note_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.save_payment)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save_payment(self):
        payment_date = self.date_input.date().toString(
            "yyyy-MM-dd"
        )

        try:
            record_debt_payment(
                debt_id=self.debt["id"],
                amount=self.amount_input.text(),
                payment_date=payment_date,
                note=self.note_input.text(),
            )
        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Invalid Repayment",
                str(error),
            )
            return
        except Exception as error:
            QMessageBox.critical(
                self,
                "Database Error",
                str(error),
            )
            return

        self.accept()


class PaymentHistoryDialog(QDialog):
    """Display the repayment history for one debt."""

    def __init__(self, debt, parent=None):
        super().__init__(parent)

        self.debt = debt
        self.setWindowTitle("Repayment History")
        self.resize(700, 480)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        heading = QLabel(
            f"Payment History — {debt['name']}"
        )
        heading.setObjectName("PageTitle")
        layout.addWidget(heading)

        balance = QLabel(
            f"Current outstanding balance: {money(debt['balance'])}"
        )
        balance.setObjectName("PageSubtitle")
        layout.addWidget(balance)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(
            ["DATE", "AMOUNT", "NOTE"]
        )
        self.table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectRows
        )
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.Stretch
        )

        layout.addWidget(self.table)

        close_button = QPushButton("Close")
        close_button.setObjectName("QuietButton")
        close_button.clicked.connect(self.accept)
        layout.addWidget(
            close_button,
            alignment=Qt.AlignRight,
        )

        self.load_payments()

    def load_payments(self):
        payments = get_debt_payments(self.debt["id"])
        self.table.setRowCount(len(payments))

        for row, payment in enumerate(payments):
            values = [
                payment["payment_date"],
                money(payment["amount"]),
                payment["note"] or "—",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                if column == 1:
                    item.setTextAlignment(
                        Qt.AlignRight | Qt.AlignVCenter
                    )

                self.table.setItem(row, column, item)

        if not payments:
            self.table.setRowCount(1)
            self.table.setItem(
                0,
                0,
                QTableWidgetItem("No repayments recorded yet."),
            )
            self.table.setSpan(0, 0, 1, 3)


class DebtCard(QFrame):
    """Visual card representing one debt."""

    def __init__(self, debt, theme, on_payment, on_history):
        super().__init__()

        self.debt = debt
        self.theme = theme
        self.setObjectName("SummaryCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 17, 20, 17)
        layout.setSpacing(10)

        # Heading and status.
        top_row = QHBoxLayout()

        name = QLabel(debt["name"])
        name.setStyleSheet(
            "font-size: 17px; font-weight: 700;"
        )
        top_row.addWidget(name)

        top_row.addStretch()

        is_paid = debt["status"] == "paid"
        status_text = "PAID" if is_paid else "ACTIVE"
        status_color = (
            theme["success"] if is_paid else theme["primary"]
        )

        status = QLabel(status_text)
        status.setStyleSheet(
            f"color: {status_color}; font-weight: 800;"
        )
        top_row.addWidget(status)

        layout.addLayout(top_row)

        creditor = debt["creditor"] or "Creditor not specified"
        creditor_label = QLabel(creditor)
        creditor_label.setObjectName("PageSubtitle")
        layout.addWidget(creditor_label)

        # Amount information.
        original = debt["original_amount"]
        balance = debt["balance"]
        paid_amount = original - balance

        amount_row = QHBoxLayout()

        balance_label = QLabel(
            f"Outstanding  {money(balance)}"
        )
        balance_label.setStyleSheet(
            f"font-size: 16px; font-weight: 800; "
            f"color: {theme['danger'] if balance > 0 else theme['success']};"
        )

        original_label = QLabel(
            f"Original: {money(original)}"
        )
        original_label.setObjectName("PageSubtitle")

        amount_row.addWidget(balance_label)
        amount_row.addStretch()
        amount_row.addWidget(original_label)

        layout.addLayout(amount_row)

        # Repayment progress.
        percentage = (
            float((paid_amount / original) * 100)
            if original > 0 else 0
        )
        percentage = max(0, min(100, percentage))

        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(round(percentage))
        progress.setTextVisible(False)
        progress.setFixedHeight(9)
        progress.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: {theme['surface']};
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {theme['success']};
                border-radius: 4px;
            }}
            """
        )
        layout.addWidget(progress)

        progress_row = QHBoxLayout()

        paid_label = QLabel(
            f"Paid: {money(paid_amount)}"
        )
        paid_label.setObjectName("PageSubtitle")

        percent_label = QLabel(
            f"{percentage:.1f}% repaid"
        )
        percent_label.setObjectName("PageSubtitle")

        progress_row.addWidget(paid_label)
        progress_row.addStretch()
        progress_row.addWidget(percent_label)

        layout.addLayout(progress_row)

        # Due date.
        due_date = debt["due_date"] or "No due date set"
        due_label = QLabel(f"Due date: {due_date}")
        due_label.setObjectName("PageSubtitle")
        layout.addWidget(due_label)

        # Actions.
        actions = QHBoxLayout()
        actions.addStretch()

        history_button = QPushButton("Payment History")
        history_button.setObjectName("QuietButton")
        history_button.clicked.connect(
            lambda: on_history(debt)
        )
        actions.addWidget(history_button)

        if debt["status"] == "active":
            payment_button = QPushButton("Record Payment")
            payment_button.setObjectName("PrimaryButton")
            payment_button.clicked.connect(
                lambda: on_payment(debt)
            )
            actions.addWidget(payment_button)

        layout.addLayout(actions)


class DebtsPage(QWidget):
    """DENI debt management page."""

    def __init__(self, theme, on_data_change=None):
        super().__init__()

        self.theme = theme
        self.on_data_change = on_data_change

        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 20)
        root.setSpacing(18)

        # Page heading.
        header = QHBoxLayout()

        title_group = QVBoxLayout()

        title = QLabel("Debt Management")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Track outstanding balances and monitor repayment progress."
        )
        subtitle.setObjectName("PageSubtitle")

        title_group.addWidget(title)
        title_group.addWidget(subtitle)

        header.addLayout(title_group)
        header.addStretch()

        refresh_button = QPushButton("Refresh")
        refresh_button.setObjectName("QuietButton")
        refresh_button.clicked.connect(self.refresh_data)

        add_button = QPushButton("+ Add Debt")
        add_button.setObjectName("PrimaryButton")
        add_button.clicked.connect(self.open_debt_form)

        header.addWidget(refresh_button)
        header.addWidget(add_button)

        root.addLayout(header)

        # Summary cards.
        summary_grid = QGridLayout()
        summary_grid.setSpacing(12)

        self.original_card = SummaryCard(
            "ORIGINAL DEBT",
            self.theme["primary"],
            self.theme,
            symbol="◎",
            description="Total registered debt",
        )

        self.outstanding_card = SummaryCard(
            "OUTSTANDING",
            self.theme["danger"],
            self.theme,
            symbol="↘",
            description="Remaining to repay",
        )

        self.active_card = SummaryCard(
            "ACTIVE DEBTS",
            self.theme["warning"],
            self.theme,
            symbol="◷",
            description="Debts still being repaid",
        )

        self.paid_card = SummaryCard(
            "PAID DEBTS",
            self.theme["success"],
            self.theme,
            symbol="✓",
            description="Fully settled debts",
        )

        summary_cards = [
            self.original_card,
            self.outstanding_card,
            self.active_card,
            self.paid_card,
        ]

        for index, card in enumerate(summary_cards):
            summary_grid.addWidget(
                card,
                0,
                index,
            )

        root.addLayout(summary_grid)

        # List heading and filter.
        list_header = QHBoxLayout()

        list_title = QLabel("Your Debts")
        list_title.setStyleSheet(
            "font-size: 19px; font-weight: 800;"
        )

        self.status_filter = QComboBox()
        self.status_filter.addItem("All debts", "all")
        self.status_filter.addItem("Active only", "active")
        self.status_filter.addItem("Paid only", "paid")
        self.status_filter.currentIndexChanged.connect(
            self.display_debts
        )

        list_header.addWidget(list_title)
        list_header.addStretch()
        list_header.addWidget(self.status_filter)

        root.addLayout(list_header)

        # Scrollable debt list.
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)

        self.list_content = QWidget()
        self.debt_layout = QVBoxLayout(self.list_content)
        self.debt_layout.setContentsMargins(0, 0, 5, 0)
        self.debt_layout.setSpacing(12)
        self.debt_layout.addStretch()

        self.scroll.setWidget(self.list_content)
        root.addWidget(self.scroll, stretch=1)

    def refresh_data(self):
        """Reload debt totals and records from the core engine."""

        try:
            summary = get_debt_summary()

            self.original_card.set_amount(
                money(summary["total_original"])
            )
            self.outstanding_card.set_amount(
                money(summary["total_outstanding"])
            )
            self.active_card.set_amount(
                str(summary["active_count"])
            )
            self.paid_card.set_amount(
                str(summary["paid_count"])
            )

            self.display_debts()

            if self.on_data_change:
                self.on_data_change()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Could Not Load Debts",
                str(error),
            )

    def display_debts(self):
        """Display debts using the selected status filter."""

        while self.debt_layout.count():
            item = self.debt_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

        status = self.status_filter.currentData()
        debts = get_debts(status=status)

        if not debts:
            empty = QLabel(
                "No debts found. Add a debt to start tracking repayments."
            )
            empty.setAlignment(Qt.AlignCenter)
            empty.setObjectName("PageSubtitle")
            self.debt_layout.addWidget(empty)
            self.debt_layout.addStretch()
            return

        for debt in debts:
            card = DebtCard(
                debt,
                self.theme,
                self.open_payment_form,
                self.open_payment_history,
            )
            self.debt_layout.addWidget(card)

        self.debt_layout.addStretch()

    def open_debt_form(self):
        dialog = DebtFormDialog(self.theme, self)

        if dialog.exec():
            self.refresh_data()
            self.parent_status("New debt registered.")

    def open_payment_form(self, debt):
        dialog = PaymentDialog(debt, self)

        if dialog.exec():
            self.refresh_data()
            self.parent_status("Repayment recorded.")

    def open_payment_history(self, debt):
        dialog = PaymentHistoryDialog(debt, self)
        dialog.exec()

    def parent_status(self, message):
        window = self.window()

        if hasattr(window, "statusBar"):
            window.statusBar().showMessage(message)

