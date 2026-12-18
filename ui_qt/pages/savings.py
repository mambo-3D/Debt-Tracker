
"""DENI savings management page.

The UI delegates all financial operations to core.savings.
No database queries or financial calculations belong here.
"""

from datetime import date

from PySide6.QtCore import Qt, QDate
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
    QCheckBox,
    QProgressBar,
    QFrame,
    QScrollArea,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)

from core.savings import (
    add_savings_goal,
    get_savings_goals,
    get_savings_summary,
    record_contribution,
    get_contributions,
)

from ui_qt.widgets.summary_card import SummaryCard


def money(value):
    """Format a financial value as Kenyan shillings."""
    return f"KES {value:,.2f}"


def qdate_to_iso(value):
    """Convert a Qt date into YYYY-MM-DD."""
    return value.toString("yyyy-MM-dd")


class SavingsGoalDialog(QDialog):
    """Dialog for creating a savings goal."""

    def __init__(self, theme, parent=None):
        super().__init__(parent)

        self.theme = theme

        self.setWindowTitle("Create Savings Goal")
        self.setMinimumWidth(440)

        self.build_interface()

    def build_interface(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 24, 25, 24)
        layout.setSpacing(16)

        title = QLabel("Create Savings Goal")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            "Give your savings a purpose and a target."
        )
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(14)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(
            "e.g. Emergency Fund"
        )

        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText(
            "e.g. 50000"
        )

        self.enable_date = QCheckBox(
            "Set a target date"
        )

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd MMM yyyy")
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setEnabled(False)

        self.enable_date.toggled.connect(
            self.date_input.setEnabled
        )

        form.addRow("Goal name", self.name_input)
        form.addRow("Target amount (KES)", self.target_input)
        form.addRow(self.enable_date)
        form.addRow("Target date", self.date_input)

        layout.addLayout(form)

        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet(
            f"color: {self.theme['danger']};"
        )
        layout.addWidget(self.message_label)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel = QPushButton("Cancel")
        cancel.setObjectName("QuietButton")
        cancel.clicked.connect(self.reject)

        save = QPushButton("Create Goal")
        save.setObjectName("PrimaryButton")
        save.clicked.connect(self.save_goal)

        buttons.addWidget(cancel)
        buttons.addWidget(save)

        layout.addLayout(buttons)

    def save_goal(self):
        """Create the goal using the existing core engine."""

        name = self.name_input.text().strip()
        target = self.target_input.text().strip()

        target_date = None

        if self.enable_date.isChecked():
            target_date = qdate_to_iso(
                self.date_input.date()
            )

        try:
            add_savings_goal(
                name,
                target,
                target_date,
            )

        except ValueError as error:
            self.message_label.setText(str(error))
            return

        except Exception as error:
            self.message_label.setText(
                f"Could not create goal: {error}"
            )
            return

        self.accept()


class ContributionDialog(QDialog):
    """Dialog for recording a savings contribution."""

    def __init__(self, goal, theme, parent=None):
        super().__init__(parent)

        self.goal = goal
        self.theme = theme

        self.setWindowTitle("Add Contribution")
        self.setMinimumWidth(440)

        self.build_interface()

    def build_interface(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 24, 25, 24)
        layout.setSpacing(16)

        title = QLabel("Add Contribution")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        goal_label = QLabel(
            f"Goal: {self.goal['name']}"
        )
        goal_label.setObjectName("PageSubtitle")
        layout.addWidget(goal_label)

        current_label = QLabel(
            f"Currently saved: {money(self.goal['current'])}"
        )
        current_label.setStyleSheet(
            f"color: {self.theme['success']};"
            "font-weight: 700;"
        )
        layout.addWidget(current_label)

        form = QFormLayout()
        form.setSpacing(14)

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText(
            "e.g. 1000"
        )

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd MMM yyyy")
        self.date_input.setDate(QDate.currentDate())

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText(
            "Optional contribution note"
        )

        form.addRow("Amount (KES)", self.amount_input)
        form.addRow("Contribution date", self.date_input)
        form.addRow("Note", self.note_input)

        layout.addLayout(form)

        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet(
            f"color: {self.theme['danger']};"
        )
        layout.addWidget(self.message_label)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel = QPushButton("Cancel")
        cancel.setObjectName("QuietButton")
        cancel.clicked.connect(self.reject)

        save = QPushButton("Save Contribution")
        save.setObjectName("PrimaryButton")
        save.clicked.connect(self.save_contribution)

        buttons.addWidget(cancel)
        buttons.addWidget(save)

        layout.addLayout(buttons)

    def save_contribution(self):
        """Record a contribution using the core engine."""

        amount = self.amount_input.text().strip()

        contribution_date = qdate_to_iso(
            self.date_input.date()
        )

        note = self.note_input.text().strip()

        try:
            record_contribution(
                self.goal["id"],
                amount,
                contribution_date,
                note,
            )

        except ValueError as error:
            self.message_label.setText(str(error))
            return

        except Exception as error:
            self.message_label.setText(
                f"Could not record contribution: {error}"
            )
            return

        self.accept()


class ContributionHistoryDialog(QDialog):
    """Display the contribution history of one goal."""

    def __init__(self, goal, theme, parent=None):
        super().__init__(parent)

        self.goal = goal
        self.theme = theme

        self.setWindowTitle("Contribution History")
        self.resize(760, 520)

        self.build_interface()
        self.refresh_history()

    def build_interface(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 24, 25, 24)
        layout.setSpacing(14)

        title = QLabel("Contribution History")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            f"All recorded contributions for {self.goal['name']}"
        )
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(subtitle)

        self.table = QTableWidget(0, 3)

        self.table.setHorizontalHeaderLabels([
            "DATE",
            "AMOUNT",
            "NOTE",
        ])

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch,
        )

        layout.addWidget(self.table)

        close_button = QPushButton("Close")
        close_button.setObjectName("QuietButton")
        close_button.clicked.connect(self.accept)

        button_row = QHBoxLayout()
        button_row.addStretch()
        button_row.addWidget(close_button)

        layout.addLayout(button_row)

    def refresh_history(self):
        """Retrieve and display contribution records."""

        try:
            contributions = get_contributions(
                self.goal["id"]
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "History Error",
                str(error),
            )
            return

        self.table.setRowCount(0)

        for contribution in contributions:
            row = self.table.rowCount()
            self.table.insertRow(row)

            date_item = QTableWidgetItem(
                contribution["contribution_date"]
            )

            amount_item = QTableWidgetItem(
                money(contribution["amount"])
            )

            note_item = QTableWidgetItem(
                contribution["note"] or "No note"
            )

            amount_item.setTextAlignment(
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter
            )

            self.table.setItem(row, 0, date_item)
            self.table.setItem(row, 1, amount_item)
            self.table.setItem(row, 2, note_item)

        if not contributions:
            self.table.setRowCount(1)

            empty = QTableWidgetItem(
                "No contributions recorded yet."
            )

            self.table.setItem(0, 0, empty)
            self.table.setSpan(0, 0, 1, 3)


class SavingsGoalCard(QFrame):
    """Visual card for one savings goal."""

    def __init__(
        self,
        goal,
        theme,
        on_contribute,
        on_history,
    ):
        super().__init__()

        self.goal = goal
        self.theme = theme

        self.setObjectName("SavingsGoalCard")

        self.setStyleSheet(
            f"""
            QFrame#SavingsGoalCard {{
                background-color: {theme['card']};
                border: 1px solid {theme['border']};
                border-radius: 12px;
            }}
            """
        )

        self.build_interface(
            on_contribute,
            on_history,
        )

    def build_interface(
        self,
        on_contribute,
        on_history,
    ):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 17, 20, 17)
        layout.setSpacing(12)

        # Goal heading and status.
        header = QHBoxLayout()

        name = QLabel(self.goal["name"])
        name.setStyleSheet(
            "font-size: 17px; font-weight: 800;"
        )

        completed = self.goal["status"] == "completed"

        status_text = (
            "COMPLETED" if completed else "IN PROGRESS"
        )

        status_color = (
            self.theme["success"]
            if completed
            else self.theme["primary"]
        )

        status = QLabel(status_text)
        status.setStyleSheet(
            f"""
            color: {status_color};
            font-size: 10px;
            font-weight: 800;
            """
        )

        header.addWidget(name)
        header.addStretch()
        header.addWidget(status)

        layout.addLayout(header)

        # Financial values.
        amounts = QHBoxLayout()

        saved = QLabel(
            money(self.goal["current"])
        )

        saved.setStyleSheet(
            "font-size: 21px; font-weight: 800;"
        )

        target = QLabel(
            f"of {money(self.goal['target'])}"
        )

        target.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        amounts.addWidget(saved)
        amounts.addWidget(target)
        amounts.addStretch()

        layout.addLayout(amounts)

        # Progress indicator.
        percentage = float(
            self.goal["progress_percent"]
        )

        progress = QProgressBar()
        progress.setRange(0, 100)

        progress.setValue(
            max(0, min(round(percentage), 100))
        )

        progress.setTextVisible(False)
        progress.setFixedHeight(10)

        progress.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: {self.theme['surface']};
                border: none;
                border-radius: 5px;
            }}

            QProgressBar::chunk {{
                background-color: {status_color};
                border-radius: 5px;
            }}
            """
        )

        layout.addWidget(progress)

        # Progress description.
        footer = QHBoxLayout()

        progress_text = QLabel(
            f"{percentage:.1f}% completed"
        )

        progress_text.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        remaining_text = QLabel(
            f"{money(self.goal['remaining'])} remaining"
        )

        remaining_text.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        footer.addWidget(progress_text)
        footer.addStretch()
        footer.addWidget(remaining_text)

        layout.addLayout(footer)

        # Target date.
        target_date = self.goal.get("target_date")

        if target_date:
            date_label = QLabel(
                f"Target date: {target_date}"
            )

            date_label.setStyleSheet(
                f"color: {self.theme['muted']};"
                "font-size: 11px;"
            )

            layout.addWidget(date_label)

        # Actions.
        actions = QHBoxLayout()
        actions.addStretch()

        history_button = QPushButton("History")
        history_button.setObjectName("QuietButton")
        history_button.clicked.connect(
            lambda: on_history(self.goal)
        )

        actions.addWidget(history_button)

        if not completed:
            contribute_button = QPushButton(
                "+ Add Contribution"
            )

            contribute_button.setObjectName(
                "PrimaryButton"
            )

            contribute_button.clicked.connect(
                lambda: on_contribute(self.goal)
            )

            actions.addWidget(contribute_button)

        layout.addLayout(actions)


class SavingsPage(QWidget):
    """Main DENI savings management page."""

    def __init__(self, theme, on_data_change=None):
        super().__init__()

        self.theme = theme
        self.on_data_change = on_data_change

        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        """Build the Savings page."""

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 30)
        layout.setSpacing(18)

        # Heading.
        heading = QHBoxLayout()

        heading_group = QVBoxLayout()
        heading_group.setSpacing(4)

        title = QLabel("Savings Goals")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Build savings habits and track your financial targets."
        )

        subtitle.setObjectName("PageSubtitle")

        heading_group.addWidget(title)
        heading_group.addWidget(subtitle)

        heading.addLayout(heading_group)
        heading.addStretch()

        refresh_button = QPushButton("Refresh")
        refresh_button.setObjectName("QuietButton")
        refresh_button.clicked.connect(self.refresh_data)

        create_button = QPushButton(
            "+ Create Savings Goal"
        )

        create_button.setObjectName("PrimaryButton")
        create_button.clicked.connect(
            self.open_goal_dialog
        )

        heading.addWidget(refresh_button)
        heading.addWidget(create_button)

        layout.addLayout(heading)

        # Summary cards.
        self.summary_layout = QGridLayout()
        self.summary_layout.setSpacing(13)

        self.target_card = SummaryCard(
            "TOTAL TARGET",
            self.theme["primary"],
            self.theme,
            symbol="◎",
            description="Combined savings goals",
        )

        self.saved_card = SummaryCard(
            "TOTAL SAVED",
            self.theme["success"],
            self.theme,
            symbol="↗",
            description="Money contributed so far",
        )

        self.remaining_card = SummaryCard(
            "REMAINING",
            self.theme["warning"],
            self.theme,
            symbol="◷",
            description="Still needed to reach targets",
        )

        self.summary_layout.addWidget(
            self.target_card, 0, 0
        )

        self.summary_layout.addWidget(
            self.saved_card, 0, 1
        )

        self.summary_layout.addWidget(
            self.remaining_card, 0, 2
        )

        layout.addLayout(self.summary_layout)

        # Goals heading.
        goals_header = QHBoxLayout()

        goals_title = QLabel("Your Goals")
        goals_title.setStyleSheet(
            "font-size: 19px; font-weight: 800;"
        )

        self.goal_count_label = QLabel("0 goals")
        self.goal_count_label.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        goals_header.addWidget(goals_title)
        goals_header.addStretch()
        goals_header.addWidget(self.goal_count_label)

        layout.addLayout(goals_header)

        # Goal cards container.
        self.goals_layout = QVBoxLayout()
        self.goals_layout.setSpacing(13)

        layout.addLayout(self.goals_layout)
        layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll)

    def clear_goals(self):
        """Remove old goal cards from the layout."""

        while self.goals_layout.count():
            item = self.goals_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    def refresh_data(self):
        """Reload savings information from the core engine."""

        try:
            goals = get_savings_goals()
            summary = get_savings_summary()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Savings Error",
                f"Could not load savings information:\n{error}",
            )
            return

        self.target_card.set_amount(
            money(summary["total_target"])
        )

        self.saved_card.set_amount(
            money(summary["total_saved"])
        )

        self.remaining_card.set_amount(
            money(summary["total_remaining"])
        )

        self.goal_count_label.setText(
            f"{summary['goal_count']} goals"
            f"  ·  {summary['active_count']} active"
            f"  ·  {summary['completed_count']} completed"
        )

        self.display_goals(goals)

        if self.on_data_change:
            self.on_data_change()

    def display_goals(self, goals):
        """Rebuild the savings goal cards."""

        self.clear_goals()

        if not goals:
            empty = QFrame()
            empty.setObjectName("SummaryCard")

            empty_layout = QVBoxLayout(empty)
            empty_layout.setContentsMargins(25, 35, 25, 35)

            message = QLabel(
                "No savings goals yet.\n"
                "Create your first goal and start tracking progress."
            )

            message.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            message.setStyleSheet(
                f"color: {self.theme['muted']};"
                "font-size: 14px;"
            )

            empty_layout.addWidget(message)
            self.goals_layout.addWidget(empty)

            return

        for goal in goals:
            card = SavingsGoalCard(
                goal,
                self.theme,
                self.open_contribution_dialog,
                self.open_history_dialog,
            )

            self.goals_layout.addWidget(card)

    def open_goal_dialog(self):
        """Open the new savings goal form."""

        dialog = SavingsGoalDialog(
            self.theme,
            self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_data()

            self.window().statusBar().showMessage(
                "Savings goal created successfully."
            )

    def open_contribution_dialog(self, goal):
        """Open the contribution form for one goal."""

        dialog = ContributionDialog(
            goal,
            self.theme,
            self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_data()

            self.window().statusBar().showMessage(
                "Savings contribution recorded."
            )

    def open_history_dialog(self, goal):
        """Open contribution history for one goal."""

        dialog = ContributionHistoryDialog(
            goal,
            self.theme,
            self,
        )

        dialog.exec()
