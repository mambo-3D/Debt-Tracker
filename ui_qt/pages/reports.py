
"""DENI financial reports and analytics page.

All financial calculations are delegated to core.reports.
This page is responsible only for presentation and CSV export.
"""

import csv
from datetime import date
from pathlib import Path

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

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
    QDateEdit,
    QProgressBar,
    QMessageBox,
    QFileDialog,
)

from core.reports import (
    get_cashflow_report,
    get_expense_breakdown,
    get_debt_progress_report,
    get_savings_progress_report,
)

from ui_qt.widgets.summary_card import SummaryCard


def money(value):
    """Format a financial value as Kenyan shillings."""
    return f"KES {value:,.2f}"


def to_qdate(value):
    """Convert a Python date into a Qt date."""
    return QDate(value.year, value.month, value.day)


class ReportsPage(QWidget):
    """Financial reporting and analytics workspace."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme

        # Hold the latest generated report data.
        self.cashflow_data = None
        self.expense_data = None
        self.debt_data = None
        self.savings_data = None

        self.create_interface()
        self.refresh_reports()

    # --------------------------------------------------
    # MAIN INTERFACE
    # --------------------------------------------------

    def create_interface(self):

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.content = QWidget()

        layout = QVBoxLayout(self.content)
        layout.setContentsMargins(30, 25, 30, 30)
        layout.setSpacing(18)

        self.scroll_area.setWidget(self.content)
        outer_layout.addWidget(self.scroll_area)

        # ----------------------------------------------
        # PAGE HEADER
        # ----------------------------------------------

        header = QHBoxLayout()

        heading_group = QVBoxLayout()
        heading_group.setSpacing(4)

        title = QLabel("Financial Reports")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Understand your cashflow, spending, debt and savings."
        )
        subtitle.setObjectName("PageSubtitle")

        heading_group.addWidget(title)
        heading_group.addWidget(subtitle)

        self.export_button = QPushButton(
            "↓  Export CSV"
        )
        self.export_button.setObjectName("QuietButton")
        self.export_button.setMinimumHeight(40)
        self.export_button.clicked.connect(
            self.export_csv
        )

        header.addLayout(heading_group)
        header.addStretch()
        header.addWidget(self.export_button)

        layout.addLayout(header)

        # ----------------------------------------------
        # DATE FILTER PANEL
        # ----------------------------------------------

        filter_panel = QFrame()
        filter_panel.setObjectName("SummaryCard")

        filter_layout = QHBoxLayout(filter_panel)
        filter_layout.setContentsMargins(17, 13, 17, 13)
        filter_layout.setSpacing(12)

        filter_label = QLabel("REPORTING PERIOD")
        filter_label.setStyleSheet(
            f"""
            color: {self.theme['muted']};
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 1px;
            """
        )

        today = date.today()
        month_start = today.replace(day=1)

        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd MMM yyyy")
        self.start_date.setDate(to_qdate(month_start))
        self.start_date.setMinimumWidth(135)

        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("dd MMM yyyy")
        self.end_date.setDate(to_qdate(today))
        self.end_date.setMinimumWidth(135)

        generate_button = QPushButton(
            "Generate report"
        )
        generate_button.setObjectName("PrimaryButton")
        generate_button.setMinimumHeight(38)
        generate_button.clicked.connect(
            self.refresh_reports
        )

        filter_layout.addWidget(filter_label)
        filter_layout.addSpacing(8)
        filter_layout.addWidget(QLabel("From"))
        filter_layout.addWidget(self.start_date)
        filter_layout.addWidget(QLabel("To"))
        filter_layout.addWidget(self.end_date)
        filter_layout.addStretch()
        filter_layout.addWidget(generate_button)

        layout.addWidget(filter_panel)

        # ----------------------------------------------
        # REPORT STATUS
        # ----------------------------------------------

        self.period_label = QLabel("")
        self.period_label.setStyleSheet(
            f"color: {self.theme['muted']}; font-size: 11px;"
        )

        layout.addWidget(self.period_label)

        # ----------------------------------------------
        # SUMMARY CARDS
        # ----------------------------------------------

        cards = QGridLayout()
        cards.setSpacing(13)

        self.income_card = SummaryCard(
            "TOTAL INCOME",
            self.theme["success"],
            self.theme,
            symbol="↗",
            description="Income during selected period",
        )

        self.expense_card = SummaryCard(
            "TOTAL EXPENSES",
            self.theme["danger"],
            self.theme,
            symbol="↘",
            description="Spending during selected period",
        )

        self.cashflow_card = SummaryCard(
            "NET CASH FLOW",
            self.theme["primary"],
            self.theme,
            symbol="⇄",
            description="Income minus expenses",
        )

        self.debt_card = SummaryCard(
            "OUTSTANDING DEBT",
            self.theme["warning"],
            self.theme,
            symbol="◉",
            description="Balance at the end date",
        )

        cards.addWidget(self.income_card, 0, 0)
        cards.addWidget(self.expense_card, 0, 1)
        cards.addWidget(self.cashflow_card, 0, 2)
        cards.addWidget(self.debt_card, 0, 3)

        layout.addLayout(cards)

        # ----------------------------------------------
        # ANALYTICS CHART PANEL
        # ----------------------------------------------

        chart_panel = QFrame()
        chart_panel.setObjectName("SummaryCard")

        chart_layout = QVBoxLayout(chart_panel)
        chart_layout.setContentsMargins(18, 17, 18, 15)
        chart_layout.setSpacing(10)

        chart_heading = QLabel("Spending & cashflow analytics")
        chart_heading.setStyleSheet(
            "font-size: 17px; font-weight: 800;"
        )

        chart_description = QLabel(
            "Monthly income versus expenses, alongside spending by category."
        )
        chart_description.setObjectName("PageSubtitle")

        chart_layout.addWidget(chart_heading)
        chart_layout.addWidget(chart_description)

        self.figure = Figure(
            figsize=(11, 4),
            dpi=100,
            layout="constrained",
        )

        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(340)

        chart_layout.addWidget(self.canvas)

        layout.addWidget(chart_panel)

        # ----------------------------------------------
        # DEBT AND SAVINGS PANELS
        # ----------------------------------------------

        progress_grid = QGridLayout()
        progress_grid.setSpacing(14)

        self.debt_panel = self.create_progress_panel(
            "Debt repayment",
            "Track how much of each debt has been repaid.",
        )

        self.savings_panel = self.create_progress_panel(
            "Savings progress",
            "Track progress towards your savings goals.",
        )

        progress_grid.addWidget(self.debt_panel, 0, 0)
        progress_grid.addWidget(self.savings_panel, 0, 1)

        layout.addLayout(progress_grid)

        layout.addStretch()

    # --------------------------------------------------
    # REUSABLE PROGRESS PANEL
    # --------------------------------------------------

    def create_progress_panel(self, title, description):

        panel = QFrame()
        panel.setObjectName("SummaryCard")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 17, 18, 17)
        panel_layout.setSpacing(10)

        heading = QLabel(title)
        heading.setStyleSheet(
            "font-size: 17px; font-weight: 800;"
        )

        subtitle = QLabel(description)
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)

        panel_layout.addWidget(heading)
        panel_layout.addWidget(subtitle)

        # Dynamic entries are added during refresh.
        panel.entries_layout = QVBoxLayout()
        panel.entries_layout.setSpacing(13)

        panel_layout.addLayout(panel.entries_layout)
        panel_layout.addStretch()

        return panel

    # --------------------------------------------------
    # PROGRESS ENTRY
    # --------------------------------------------------

    def add_progress_entry(
        self,
        target_layout,
        name,
        main_value,
        detail,
        percentage,
        accent,
    ):
        """Add one debt or savings progress entry."""

        entry = QFrame()
        entry.setStyleSheet(
            f"""
            QFrame {{
                background-color: {self.theme['surface']};
                border: 1px solid {self.theme['border']};
                border-radius: 8px;
            }}
            """
        )

        layout = QVBoxLayout(entry)
        layout.setContentsMargins(13, 11, 13, 11)
        layout.setSpacing(7)

        # Name and percentage.
        heading = QHBoxLayout()

        name_label = QLabel(name)
        name_label.setStyleSheet(
            "font-weight: 700; font-size: 12px;"
        )

        percentage_label = QLabel(
            f"{percentage:.1f}%"
        )
        percentage_label.setStyleSheet(
            f"color: {accent}; font-weight: 800;"
        )

        heading.addWidget(name_label)
        heading.addStretch()
        heading.addWidget(percentage_label)

        layout.addLayout(heading)

        # Progress bar.
        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(
            max(0, min(round(percentage), 100))
        )
        progress.setTextVisible(False)
        progress.setFixedHeight(9)

        progress.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: {self.theme['card']};
                border: none;
                border-radius: 4px;
            }}

            QProgressBar::chunk {{
                background-color: {accent};
                border-radius: 4px;
            }}
            """
        )

        layout.addWidget(progress)

        # Amount and supporting information.
        value_label = QLabel(main_value)
        value_label.setStyleSheet(
            "font-size: 13px; font-weight: 800;"
        )

        detail_label = QLabel(detail)
        detail_label.setStyleSheet(
            f"color: {self.theme['muted']}; font-size: 10px;"
        )
        detail_label.setWordWrap(True)

        layout.addWidget(value_label)
        layout.addWidget(detail_label)

        target_layout.addWidget(entry)

    # --------------------------------------------------
    # REFRESH REPORT DATA
    # --------------------------------------------------

    def refresh_reports(self):
        """Generate all four reports for the selected period."""

        start = self.start_date.date().toString(
            "yyyy-MM-dd"
        )

        end = self.end_date.date().toString(
            "yyyy-MM-dd"
        )

        try:
            cashflow = get_cashflow_report(start, end)
            expenses = get_expense_breakdown(start, end)
            debts = get_debt_progress_report(start, end)
            savings = get_savings_progress_report(start, end)

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Invalid reporting period",
                str(error),
            )
            return

        except Exception as error:
            QMessageBox.critical(
                self,
                "Reports error",
                f"Could not generate reports:\n{error}",
            )
            return

        # Only replace the previous report after all
        # four report functions have completed successfully.
        self.cashflow_data = cashflow
        self.expense_data = expenses
        self.debt_data = debts
        self.savings_data = savings

        self.period_label.setText(
            f"Showing {start} to {end}"
        )

        self.update_summary_cards()
        self.update_charts()
        self.update_progress_panels()

    # --------------------------------------------------
    # UPDATE SUMMARY CARDS
    # --------------------------------------------------

    def update_summary_cards(self):

        income = self.cashflow_data["total_income"]
        expenses = self.cashflow_data["total_expenses"]
        net = self.cashflow_data["net_cash_flow"]

        outstanding = self.debt_data["total_outstanding"]

        self.income_card.set_amount(money(income))
        self.expense_card.set_amount(money(expenses))
        self.cashflow_card.set_amount(money(net))
        self.debt_card.set_amount(money(outstanding))

        # Colour the net cashflow according to its direction.
        net_color = (
            self.theme["success"]
            if net >= 0
            else self.theme["danger"]
        )

        self.cashflow_card.amount_label.setStyleSheet(
            f"""
            color: {net_color};
            font-size: 23px;
            font-weight: 800;
            """
        )

    # --------------------------------------------------
    # UPDATE CHARTS
    # --------------------------------------------------

    def update_charts(self):
        """Draw monthly cashflow and expense categories."""

        self.figure.clear()

        self.figure.set_facecolor(
            self.theme["card"]
        )

        cashflow_axis = self.figure.add_subplot(121)
        expense_axis = self.figure.add_subplot(122)

        for axis in (cashflow_axis, expense_axis):
            axis.set_facecolor(self.theme["card"])
            axis.tick_params(
                colors=self.theme["muted"],
                labelsize=8,
            )

            axis.grid(
                axis="y",
                color=self.theme["muted"],
                alpha=0.15,
                linestyle="--",
            )

            axis.set_axisbelow(True)

            for spine in axis.spines.values():
                spine.set_visible(False)

        # ----------------------------------------------
        # MONTHLY CASHFLOW
        # ----------------------------------------------

        monthly = self.cashflow_data["monthly_data"]

        cashflow_axis.set_title(
            "Monthly cashflow",
            color=self.theme["text"],
            fontsize=12,
            fontweight="bold",
            pad=13,
        )

        if monthly:
            months = [
                item["month"]
                for item in monthly
            ]

            income = [
                float(item["income"])
                for item in monthly
            ]

            expenses = [
                float(item["expenses"])
                for item in monthly
            ]

            positions = list(range(len(months)))
            width = 0.36

            cashflow_axis.bar(
                [p - width / 2 for p in positions],
                income,
                width,
                color=self.theme["success"],
                label="Income",
            )

            cashflow_axis.bar(
                [p + width / 2 for p in positions],
                expenses,
                width,
                color=self.theme["danger"],
                label="Expenses",
            )

            cashflow_axis.set_xticks(positions)
            cashflow_axis.set_xticklabels(
                months,
                rotation=25,
                ha="right",
            )

            cashflow_axis.set_ylabel(
                "KES",
                color=self.theme["muted"],
                fontsize=8,
            )

            cashflow_axis.legend(
                frameon=False,
                labelcolor=self.theme["muted"],
                fontsize=8,
            )

        else:
            cashflow_axis.text(
                0.5,
                0.5,
                "No transaction data",
                ha="center",
                va="center",
                color=self.theme["muted"],
                transform=cashflow_axis.transAxes,
            )

        # ----------------------------------------------
        # EXPENSE BREAKDOWN
        # ----------------------------------------------

        categories = self.expense_data["categories"]

        expense_axis.set_title(
            "Expenses by category",
            color=self.theme["text"],
            fontsize=12,
            fontweight="bold",
            pad=13,
        )

        if categories:
            # Display the highest-spending categories first.
            category_names = [
                item["category"]
                for item in categories
            ][::-1]

            category_amounts = [
                float(item["amount"])
                for item in categories
            ][::-1]

            expense_axis.barh(
                category_names,
                category_amounts,
                color=self.theme["primary"],
                height=0.62,
            )

            expense_axis.set_xlabel(
                "KES",
                color=self.theme["muted"],
                fontsize=8,
            )

            expense_axis.grid(
                axis="x",
                color=self.theme["muted"],
                alpha=0.15,
                linestyle="--",
            )

            expense_axis.grid(axis="y", visible=False)

        else:
            expense_axis.text(
                0.5,
                0.5,
                "No expense data",
                ha="center",
                va="center",
                color=self.theme["muted"],
                transform=expense_axis.transAxes,
            )

        self.canvas.draw_idle()

    # --------------------------------------------------
    # UPDATE DEBT AND SAVINGS PROGRESS
    # --------------------------------------------------

    def update_progress_panels(self):

        # Clear previous entries.
        for panel in (
            self.debt_panel,
            self.savings_panel,
        ):
            while panel.entries_layout.count():
                item = panel.entries_layout.takeAt(0)
                widget = item.widget()

                if widget is not None:
                    widget.deleteLater()

        # ----------------------------------------------
        # DEBT PROGRESS
        # ----------------------------------------------

        debts = self.debt_data["debts"]

        if not debts:
            empty = QLabel(
                "No debt records available for this period."
            )
            empty.setStyleSheet(
                f"color: {self.theme['muted']};"
            )
            self.debt_panel.entries_layout.addWidget(empty)

        for debt in debts:
            self.add_progress_entry(
                self.debt_panel.entries_layout,
                debt["name"],
                f"Outstanding: {money(debt['outstanding'])}",
                (
                    f"Original: {money(debt['original_amount'])}"
                    f"  •  Paid in period: {money(debt['paid_in_period'])}"
                ),
                float(debt["percentage_paid"]),
                self.theme["success"],
            )

        # ----------------------------------------------
        # SAVINGS PROGRESS
        # ----------------------------------------------

        goals = self.savings_data["goals"]

        if not goals:
            empty = QLabel(
                "No savings goals available for this period."
            )
            empty.setStyleSheet(
                f"color: {self.theme['muted']};"
            )
            self.savings_panel.entries_layout.addWidget(empty)

        for goal in goals:
            accent = (
                self.theme["success"]
                if goal["status"] == "completed"
                else self.theme["primary"]
            )

            target_date = (
                goal["target_date"]
                if goal["target_date"]
                else "No target date"
            )

            self.add_progress_entry(
                self.savings_panel.entries_layout,
                goal["name"],
                f"Saved: {money(goal['saved_to_date'])}",
                (
                    f"Target: {money(goal['target'])}"
                    f"  •  Remaining: {money(goal['remaining'])}"
                    f"  •  Due: {target_date}"
                ),
                float(goal["progress_percent"]),
                accent,
            )

    # --------------------------------------------------
    # EXPORT REPORTS TO CSV
    # --------------------------------------------------

    def export_csv(self):
        """Export the currently displayed reports to CSV."""

        if self.cashflow_data is None:
            QMessageBox.information(
                self,
                "No report",
                "Generate a report before exporting.",
            )
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export DENI financial report",
            f"deni_report_{date.today().isoformat()}.csv",
            "CSV files (*.csv)",
        )

        if not filename:
            return

        if not filename.lower().endswith(".csv"):
            filename += ".csv"

        try:
            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8-sig",
            ) as file:
                writer = csv.writer(file)

                writer.writerow([
                    "DENI Financial Report",
                ])

                writer.writerow([
                    "Start date",
                    self.cashflow_data["start_date"],
                ])

                writer.writerow([
                    "End date",
                    self.cashflow_data["end_date"],
                ])

                writer.writerow([])

                writer.writerow([
                    "SUMMARY",
                ])

                writer.writerow([
                    "Metric",
                    "Amount (KES)",
                ])

                writer.writerow([
                    "Total income",
                    self.cashflow_data["total_income"],
                ])

                writer.writerow([
                    "Total expenses",
                    self.cashflow_data["total_expenses"],
                ])

                writer.writerow([
                    "Net cashflow",
                    self.cashflow_data["net_cash_flow"],
                ])

                writer.writerow([
                    "Outstanding debt",
                    self.debt_data["total_outstanding"],
                ])

                writer.writerow([])

                writer.writerow([
                    "MONTHLY CASHFLOW",
                ])

                writer.writerow([
                    "Month",
                    "Income",
                    "Expenses",
                    "Net cashflow",
                ])

                for item in self.cashflow_data["monthly_data"]:
                    writer.writerow([
                        item["month"],
                        item["income"],
                        item["expenses"],
                        item["net_cash_flow"],
                    ])

                writer.writerow([])

                writer.writerow([
                    "EXPENSE BREAKDOWN",
                ])

                writer.writerow([
                    "Category",
                    "Amount",
                    "Transactions",
                    "Percentage",
                ])

                for item in self.expense_data["categories"]:
                    writer.writerow([
                        item["category"],
                        item["amount"],
                        item["transaction_count"],
                        item["percentage"],
                    ])

                writer.writerow([])

                writer.writerow([
                    "DEBT PROGRESS",
                ])

                writer.writerow([
                    "Debt",
                    "Creditor",
                    "Original",
                    "Paid",
                    "Outstanding",
                    "Paid in period",
                    "Percentage paid",
                ])

                for item in self.debt_data["debts"]:
                    writer.writerow([
                        item["name"],
                        item["creditor"],
                        item["original_amount"],
                        item["paid_to_date"],
                        item["outstanding"],
                        item["paid_in_period"],
                        item["percentage_paid"],
                    ])

                writer.writerow([])

                writer.writerow([
                    "SAVINGS PROGRESS",
                ])

                writer.writerow([
                    "Goal",
                    "Target",
                    "Saved",
                    "Remaining",
                    "Contributions in period",
                    "Progress percentage",
                    "Status",
                ])

                for item in self.savings_data["goals"]:
                    writer.writerow([
                        item["name"],
                        item["target"],
                        item["saved_to_date"],
                        item["remaining"],
                        item["contributions_in_period"],
                        item["progress_percent"],
                        item["status"],
                    ])

        except OSError as error:
            QMessageBox.critical(
                self,
                "Export failed",
                f"Could not write the CSV file:\n{error}",
            )
            return

        QMessageBox.information(
            self,
            "Export complete",
            f"Your report was exported successfully:\n{filename}",
        )
