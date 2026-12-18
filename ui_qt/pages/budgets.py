
"""DENI monthly budget management page."""

from datetime import date

from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFormLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QDateEdit,
    QProgressBar,
    QFrame,
    QScrollArea,
    QMessageBox,
)

from core.budgets import (
    get_monthly_budgets,
    create_budget,
    update_budget,
    delete_budget,
)

from ui_qt.widgets.summary_card import SummaryCard


class BudgetDialog(QDialog):
    """Create or edit a monthly budget."""

    def __init__(self, theme, current_month, budget=None, parent=None):
        super().__init__(parent)

        self.theme = theme
        self.budget = budget
        self.saved_month = current_month

        self.setWindowTitle(
            "Edit Budget" if budget else "Create Budget"
        )
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel(
            "Edit Budget" if budget else "Create Budget"
        )
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        description = QLabel(
            "Set a monthly spending limit for a category."
        )
        description.setObjectName("PageSubtitle")
        layout.addWidget(description)

        form = QFormLayout()
        form.setSpacing(13)

        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("e.g. Food")

        self.limit_input = QLineEdit()
        self.limit_input.setPlaceholderText("e.g. 12000.00")

        self.month_input = QDateEdit()
        self.month_input.setCalendarPopup(True)
        self.month_input.setDisplayFormat("MMMM yyyy")

        selected_date = QDate.fromString(
            f"{current_month}-01",
            "yyyy-MM-dd",
        )

        if selected_date.isValid():
            self.month_input.setDate(selected_date)
        else:
            self.month_input.setDate(QDate.currentDate())

        form.addRow("Category", self.category_input)
        form.addRow("Monthly limit (KES)", self.limit_input)
        form.addRow("Budget month", self.month_input)

        layout.addLayout(form)

        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet(
            f"color: {theme['danger']};"
        )
        layout.addWidget(self.message_label)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel_button = QPushButton("Cancel")
        cancel_button.setObjectName("QuietButton")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton("Save Budget")
        save_button.setObjectName("PrimaryButton")
        save_button.clicked.connect(self.save_budget)

        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

        if budget:
            self.category_input.setText(budget["category"])
            self.limit_input.setText(str(budget["limit"]))

            existing_date = QDate.fromString(
                f"{budget['month']}-01",
                "yyyy-MM-dd",
            )

            if existing_date.isValid():
                self.month_input.setDate(existing_date)

    def save_budget(self):
        """Save through the existing budget engine."""

        category = self.category_input.text().strip()
        limit = self.limit_input.text().strip()

        month = self.month_input.date().toString("yyyy-MM")

        try:
            if self.budget:
                update_budget(
                    self.budget["id"],
                    category,
                    month,
                    limit,
                )
            else:
                create_budget(
                    category,
                    month,
                    limit,
                )

        except ValueError as error:
            self.message_label.setText(str(error))
            return

        except Exception as error:
            self.message_label.setText(
                f"Could not save budget: {error}"
            )
            return

        self.saved_month = month
        self.accept()


class BudgetCard(QFrame):
    """Visual representation of one category budget."""

    def __init__(self, budget, theme, on_edit, on_delete):
        super().__init__()

        self.budget = budget
        self.theme = theme

        self.setObjectName("BudgetCard")

        self.setStyleSheet(
            f"""
            QFrame#BudgetCard {{
                background-color: {theme['card']};
                border: 1px solid {theme['border']};
                border-radius: 11px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(19, 16, 19, 16)
        layout.setSpacing(11)

        # Category and status.
        header = QHBoxLayout()

        category = QLabel(budget["category"].title())
        category.setStyleSheet(
            "font-size: 16px; font-weight: 700;"
        )

        status_config = {
            "normal": ("ON TRACK", theme["success"]),
            "warning": ("WARNING", theme["warning"]),
            "over": ("OVER BUDGET", theme["danger"]),
        }

        status_text, status_color = status_config[
            budget["status"]
        ]

        status = QLabel(status_text)
        status.setStyleSheet(
            f"""
            color: {status_color};
            font-size: 10px;
            font-weight: 800;
            """
        )

        header.addWidget(category)
        header.addStretch()
        header.addWidget(status)

        layout.addLayout(header)

        # Spending amount.
        amount_row = QHBoxLayout()

        amount = QLabel(
            f"KES {budget['spent']:,.2f}"
        )
        amount.setStyleSheet(
            "font-size: 19px; font-weight: 800;"
        )

        limit = QLabel(
            f"of KES {budget['limit']:,.2f}"
        )
        limit.setStyleSheet(
            f"color: {theme['muted']};"
        )

        amount_row.addWidget(amount)
        amount_row.addWidget(limit)
        amount_row.addStretch()

        layout.addLayout(amount_row)

        # Progress indicator.
        percentage = float(budget["percentage"])

        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(
            max(0, min(int(percentage), 100))
        )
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
                background-color: {status_color};
                border-radius: 4px;
            }}
            """
        )

        layout.addWidget(progress)

        # Remaining amount and percentage.
        footer = QHBoxLayout()

        remaining_color = (
            theme["danger"]
            if budget["remaining"] < 0
            else theme["muted"]
        )

        remaining = QLabel(
            f"Remaining: KES {budget['remaining']:,.2f}"
        )
        remaining.setStyleSheet(
            f"color: {remaining_color}; font-weight: 600;"
        )

        percent_label = QLabel(
            f"{percentage:.1f}% used"
        )
        percent_label.setStyleSheet(
            f"color: {theme['muted']};"
        )

        footer.addWidget(remaining)
        footer.addStretch()
        footer.addWidget(percent_label)

        layout.addLayout(footer)

        # Actions.
        actions = QHBoxLayout()
        actions.addStretch()

        edit_button = QPushButton("Edit")
        edit_button.setObjectName("QuietButton")
        edit_button.clicked.connect(
            lambda: on_edit(budget)
        )

        delete_button = QPushButton("Delete")
        delete_button.setObjectName("QuietButton")
        delete_button.clicked.connect(
            lambda: on_delete(budget["id"])
        )

        actions.addWidget(edit_button)
        actions.addWidget(delete_button)

        layout.addLayout(actions)


class BudgetsPage(QWidget):
    """Display and manage monthly spending budgets."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme
        self.current_month = date.today().strftime("%Y-%m")

        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        """Build the budgets interface."""

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 28)
        layout.setSpacing(17)

        # Heading.
        heading_row = QHBoxLayout()

        heading_group = QVBoxLayout()
        heading_group.setSpacing(4)

        title = QLabel("Budget Management")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Plan your spending and monitor monthly limits."
        )
        subtitle.setObjectName("PageSubtitle")

        heading_group.addWidget(title)
        heading_group.addWidget(subtitle)

        refresh_button = QPushButton("Refresh")
        refresh_button.setObjectName("QuietButton")
        refresh_button.clicked.connect(self.refresh_data)

        heading_row.addLayout(heading_group)
        heading_row.addStretch()
        heading_row.addWidget(refresh_button)

        layout.addLayout(heading_row)

        # Month selector and create action.
        toolbar = QHBoxLayout()

        self.month_input = QDateEdit()
        self.month_input.setCalendarPopup(True)
        self.month_input.setDisplayFormat("MMMM yyyy")
        self.month_input.setDate(
            QDate.currentDate()
        )

        load_button = QPushButton("Load Month")
        load_button.setObjectName("QuietButton")
        load_button.clicked.connect(self.load_selected_month)

        create_button = QPushButton("+ Create Budget")
        create_button.setObjectName("PrimaryButton")
        create_button.clicked.connect(self.open_create_dialog)

        toolbar.addWidget(self.month_input)
        toolbar.addWidget(load_button)
        toolbar.addStretch()
        toolbar.addWidget(create_button)

        layout.addLayout(toolbar)

        # Summary cards.
        self.summary_layout = QGridLayout()
        self.summary_layout.setSpacing(13)

        self.total_card = SummaryCard(
            "TOTAL BUDGET",
            self.theme["primary"],
            self.theme,
            symbol="◎",
            description="Combined monthly limits",
        )

        self.spent_card = SummaryCard(
            "TOTAL SPENT",
            self.theme["warning"],
            self.theme,
            symbol="↘",
            description="Recorded category expenses",
        )

        self.remaining_card = SummaryCard(
            "REMAINING",
            self.theme["success"],
            self.theme,
            symbol="◷",
            description="Available budget",
        )

        self.summary_layout.addWidget(self.total_card, 0, 0)
        self.summary_layout.addWidget(self.spent_card, 0, 1)
        self.summary_layout.addWidget(self.remaining_card, 0, 2)

        layout.addLayout(self.summary_layout)

        # Budget list.
        self.budget_container = QWidget()
        self.budget_layout = QVBoxLayout(self.budget_container)
        self.budget_layout.setContentsMargins(0, 0, 0, 0)
        self.budget_layout.setSpacing(12)

        layout.addWidget(self.budget_container)
        layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll)

    def load_selected_month(self):
        """Load the selected calendar month."""

        self.current_month = (
            self.month_input.date().toString("yyyy-MM")
        )

        self.refresh_data()

    def refresh_data(self):
        """Retrieve budgets and update the interface."""

        try:
            budgets = get_monthly_budgets(
                self.current_month
            )

            self.display_budgets(budgets)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Budget Error",
                f"Could not load budgets:\n{error}",
            )

    def display_budgets(self, budgets):
        """Update summary cards and category cards."""

        # Remove previous category cards.
        while self.budget_layout.count():
            item = self.budget_layout.takeAt(0)

            widget = item.widget()

            if widget:
                widget.deleteLater()

        total_budget = sum(
            (item["limit"] for item in budgets),
            start=0,
        )

        total_spent = sum(
            (item["spent"] for item in budgets),
            start=0,
        )

        remaining = total_budget - total_spent

        self.total_card.set_amount(
            f"KES {total_budget:,.2f}"
        )

        self.spent_card.set_amount(
            f"KES {total_spent:,.2f}"
        )

        self.remaining_card.set_amount(
            f"KES {remaining:,.2f}"
        )

        self.remaining_card.amount_label.setStyleSheet(
            f"""
            color: {
                self.theme['danger']
                if remaining < 0
                else self.theme['success']
            };
            font-size: 23px;
            font-weight: 800;
            """
        )

        # Empty state.
        if not budgets:
            empty = QLabel(
                "No budgets for this month yet.\n"
                "Create a budget to start tracking spending."
            )
            empty.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            empty.setMinimumHeight(180)
            empty.setStyleSheet(
                f"""
                color: {self.theme['muted']};
                background-color: {self.theme['card']};
                border: 1px solid {self.theme['border']};
                border-radius: 11px;
                """
            )

            self.budget_layout.addWidget(empty)
            return

        # Category cards.
        for budget in budgets:
            card = BudgetCard(
                budget,
                self.theme,
                self.open_edit_dialog,
                self.confirm_delete,
            )

            self.budget_layout.addWidget(card)

    def open_create_dialog(self):
        """Open the new budget dialog."""

        dialog = BudgetDialog(
            self.theme,
            self.current_month,
            parent=self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.set_month(dialog.saved_month)
            self.refresh_data()

    def open_edit_dialog(self, budget):
        """Open the edit budget dialog."""

        dialog = BudgetDialog(
            self.theme,
            self.current_month,
            budget=budget,
            parent=self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.set_month(dialog.saved_month)
            self.refresh_data()

    def set_month(self, month):
        """Update the calendar selector to a saved month."""

        selected_date = QDate.fromString(
            f"{month}-01",
            "yyyy-MM-dd",
        )

        if selected_date.isValid():
            self.month_input.setDate(selected_date)

        self.current_month = month

    def confirm_delete(self, budget_id):
        """Delete a budget after confirmation."""

        answer = QMessageBox.question(
            self,
            "Delete Budget",
            "Are you sure you want to delete this budget?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            deleted = delete_budget(budget_id)

            if deleted:
                self.refresh_data()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Delete Error",
                f"Could not delete budget:\n{error}",
            )
