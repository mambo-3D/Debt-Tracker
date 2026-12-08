# Import CustomTkinter.
import customtkinter as ctk

# Import message boxes.
from tkinter import messagebox

# Import date utilities.
from datetime import date

# Import Matplotlib figure tools.
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import application configuration.
import config

# Import reporting engine functions.
from core.reports import (
    get_cashflow_report,
    get_expense_breakdown,
    get_debt_progress_report,
    get_savings_progress_report
)


# ============================================================
# REPORTS WINDOW
# ============================================================

class ReportsWindow(ctk.CTkToplevel):

    # Initialize the reports window.
    def __init__(self, parent):

        super().__init__(parent)

        self.title("DENI | Financial Reports")

        # Read the available screen dimensions.
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # Calculate a window size that fits the screen.
        window_width = min(1100, screen_width - 40)
        window_height = min(850, screen_height - 60)

        self.geometry(
            f"{window_width}x{window_height}"
        )

        # Prevent the window from becoming too small.
        self.minsize(
            min(760, screen_width - 40),
            min(560, screen_height - 60)
        )

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)

        # Store the current reporting information.
        self.cashflow_data = None
        self.expense_data = None
        self.debt_data = None
        self.savings_data = None

        # Build the interface.
        self.create_interface()

        # Load the initial reports.
        self.refresh_reports()

    # --------------------------------------------------------
    # BUILD MAIN INTERFACE
    # --------------------------------------------------------

    def create_interface(self):

        # Create a scrollable page.
        self.page = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        self.page.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        self.page.grid_columnconfigure(
            0,
            weight=1
        )

        # Page heading.
        ctk.CTkLabel(
            self.page,
            text="Financial Reports",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["text"]
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(20, 5)
        )

        # Page description.
        ctk.CTkLabel(
            self.page,
            text="Understand your cash flow, spending, debt and savings.",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 15)
        )

        # Date selection toolbar.
        toolbar = ctk.CTkFrame(
            self.page,
            fg_color="transparent"
        )

        toolbar.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15)
        )

        # Start date label.
        ctk.CTkLabel(
            toolbar,
            text="From:",
            text_color=config.COLORS["text"]
        ).pack(
            side="left",
            padx=(0, 8)
        )

        # Start date input.
        today = date.today()

        self.start_date_entry = ctk.CTkEntry(
            toolbar,
            width=125,
            height=36,
            placeholder_text="YYYY-MM-DD"
        )

        self.start_date_entry.pack(
            side="left",
            padx=(0, 15)
        )

        self.start_date_entry.insert(
            0,
            today.replace(day=1).isoformat()
        )

        # End date label.
        ctk.CTkLabel(
            toolbar,
            text="To:",
            text_color=config.COLORS["text"]
        ).pack(
            side="left",
            padx=(0, 8)
        )

        # End date input.
        self.end_date_entry = ctk.CTkEntry(
            toolbar,
            width=125,
            height=36,
            placeholder_text="YYYY-MM-DD"
        )

        self.end_date_entry.pack(
            side="left",
            padx=(0, 15)
        )

        self.end_date_entry.insert(
            0,
            today.isoformat()
        )

        # Generate reports button.
        ctk.CTkButton(
            toolbar,
            text="Generate Reports",
            height=36,
            command=self.refresh_reports
        ).pack(side="left")

        # ----------------------------------------------------
        # SUMMARY CARDS
        # ----------------------------------------------------

        self.summary_frame = ctk.CTkFrame(
            self.page,
            fg_color="transparent"
        )

        self.summary_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=12,
            pady=(0, 15)
        )

        # Two equal-width columns.
        for column in range(2):

            self.summary_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # Income card.
        self.income_value = self.create_summary_card(
            "TOTAL INCOME",
            0,
            0
        )

        # Expenses card.
        self.expense_value = self.create_summary_card(
            "TOTAL EXPENSES",
            0,
            1
        )

        # Net cash flow card.
        self.cashflow_value = self.create_summary_card(
            "NET CASH FLOW",
            1,
            0
        )

        # Outstanding debt card.
        self.debt_value = self.create_summary_card(
            "OUTSTANDING DEBT",
            1,
            1
        )

        # ----------------------------------------------------
        # CHARTS
        # ----------------------------------------------------

        self.chart_frame = ctk.CTkFrame(
            self.page,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        self.chart_frame.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15)
        )

        self.chart_frame.grid_columnconfigure(
            0,
            weight=1
        )

        # Use a taller figure with vertically stacked charts.
        self.figure = Figure(
            figsize=(8, 6.5),
            dpi=90,
            facecolor=config.COLORS["card"]
        )

        # Monthly cash flow chart.
        self.cashflow_axis = self.figure.add_subplot(211)

        # Expense category chart.
        self.expense_axis = self.figure.add_subplot(212)

        # Embed the Matplotlib figure.
        self.chart_canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.chart_frame
        )

        self.chart_canvas.get_tk_widget().grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        # ----------------------------------------------------
        # DEBT AND SAVINGS PANELS
        # ----------------------------------------------------

        self.progress_frame = ctk.CTkFrame(
            self.page,
            fg_color="transparent"
        )

        self.progress_frame.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=12,
            pady=(0, 20)
        )

        # Two equal-width columns.
        self.progress_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.progress_frame.grid_columnconfigure(
            1,
            weight=1
        )

        # Debt progress panel.
        self.debt_panel = self.create_progress_panel(
            "Debt Progress",
            0
        )

        # Savings progress panel.
        self.savings_panel = self.create_progress_panel(
            "Savings Progress",
            1
        )

    # --------------------------------------------------------
    # SUMMARY CARDS
    # --------------------------------------------------------

    def create_summary_card(self, title, row, column):

        # Create the card container.
        card = ctk.CTkFrame(
            self.summary_frame,
            fg_color=config.COLORS["card"],
            corner_radius=12,
            border_width=1,
            border_color=config.COLORS["border"]
        )

        card.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=6,
            pady=5
        )

        # Card heading.
        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 5)
        )

        # Card amount.
        value_label = ctk.CTkLabel(
            card,
            text="KES 0.00",
            font=("Arial", 18, "bold"),
            text_color=config.COLORS["text"]
        )

        value_label.pack(
            anchor="w",
            padx=15,
            pady=(0, 15)
        )

        return value_label

    # --------------------------------------------------------
    # PROGRESS PANELS
    # --------------------------------------------------------

    def create_progress_panel(self, title, column):

        # Create the panel.
        panel = ctk.CTkFrame(
            self.progress_frame,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        panel.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=6,
            pady=5
        )

        # Panel heading.
        ctk.CTkLabel(
            panel,
            text=title,
            font=("Arial", 16, "bold"),
            text_color=config.COLORS["text"]
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 10)
        )

        # Content container.
        # The main page handles scrolling.
        content = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        content.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 10)
        )

        return content

    # --------------------------------------------------------
    # REFRESH REPORTS
    # --------------------------------------------------------

    def refresh_reports(self):

        # Read the selected reporting period.
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()

        try:

            # Retrieve cash flow information.
            self.cashflow_data = get_cashflow_report(
                start_date,
                end_date
            )

            # Retrieve spending by category.
            self.expense_data = get_expense_breakdown(
                start_date,
                end_date
            )

            # Retrieve historical debt information.
            self.debt_data = get_debt_progress_report(
                start_date,
                end_date
            )

            # Retrieve historical savings information.
            self.savings_data = get_savings_progress_report(
                start_date,
                end_date
            )

        except ValueError as error:

            messagebox.showerror(
                "Invalid Reporting Period",
                str(error),
                parent=self
            )

            return

        except Exception as error:

            messagebox.showerror(
                "Reports Error",
                f"Unable to generate reports:\n{error}",
                parent=self
            )

            return

        # Update summary cards.
        self.update_summary_cards()

        # Update charts.
        self.update_charts()

        # Update debt and savings panels.
        self.update_progress_panels()

    # --------------------------------------------------------
    # UPDATE SUMMARY CARDS
    # --------------------------------------------------------

    def update_summary_cards(self):

        # Retrieve cash flow totals.
        income = self.cashflow_data["total_income"]
        expenses = self.cashflow_data["total_expenses"]
        net_cashflow = self.cashflow_data["net_cash_flow"]

        # Retrieve outstanding debt.
        outstanding_debt = self.debt_data["total_outstanding"]

        # Update income card.
        self.income_value.configure(
            text=self.format_money(income),
            text_color=config.COLORS["success"]
        )

        # Update expenses card.
        self.expense_value.configure(
            text=self.format_money(expenses),
            text_color=config.COLORS["danger"]
        )

        # Update net cash flow card.
        self.cashflow_value.configure(
            text=self.format_money(net_cashflow),
            text_color=(
                config.COLORS["success"]
                if net_cashflow >= 0
                else config.COLORS["danger"]
            )
        )

        # Update outstanding debt card.
        self.debt_value.configure(
            text=self.format_money(outstanding_debt),
            text_color=config.COLORS["danger"]
        )

    # --------------------------------------------------------
    # UPDATE CHARTS
    # --------------------------------------------------------

    def update_charts(self):

        # Clear previous chart contents.
        self.cashflow_axis.clear()
        self.expense_axis.clear()

        # Set chart backgrounds.
        self.cashflow_axis.set_facecolor(
            config.COLORS["card"]
        )

        self.expense_axis.set_facecolor(
            config.COLORS["card"]
        )

        # ----------------------------------------------------
        # MONTHLY CASH FLOW
        # ----------------------------------------------------

        monthly_data = self.cashflow_data["monthly_data"]

        if monthly_data:

            # Extract month labels.
            months = [
                item["month"]
                for item in monthly_data
            ]

            # Extract income values.
            income_values = [
                float(item["income"])
                for item in monthly_data
            ]

            # Extract expense values.
            expense_values = [
                float(item["expenses"])
                for item in monthly_data
            ]

            # Calculate bar positions.
            positions = list(range(len(months)))
            width = 0.35

            # Draw income bars.
            self.cashflow_axis.bar(
                [position - width / 2 for position in positions],
                income_values,
                width,
                label="Income",
                color=config.COLORS["success"]
            )

            # Draw expense bars.
            self.cashflow_axis.bar(
                [position + width / 2 for position in positions],
                expense_values,
                width,
                label="Expenses",
                color=config.COLORS["danger"]
            )

            # Configure month labels.
            self.cashflow_axis.set_xticks(positions)

            self.cashflow_axis.set_xticklabels(
                months,
                rotation=25,
                ha="right"
            )

            self.cashflow_axis.set_ylabel(
                "Amount (KES)"
            )

            # Add chart title.
            self.cashflow_axis.set_title(
                "Monthly Cash Flow",
                color=config.COLORS["text"],
                fontsize=13,
                fontweight="bold",
                pad=12
            )

            # Add legend.
            self.cashflow_axis.legend(
                facecolor=config.COLORS["card"],
                labelcolor=config.COLORS["text"],
                fontsize=9
            )

            self.cashflow_axis.grid(
                axis="y",
                alpha=0.2
            )

            self.cashflow_axis.set_axisbelow(True)

        else:

            # Display an empty-state message.
            self.cashflow_axis.text(
                0.5,
                0.5,
                "No transaction data",
                ha="center",
                va="center",
                color=config.COLORS["muted"],
                transform=self.cashflow_axis.transAxes
            )

            self.cashflow_axis.set_title(
                "Monthly Cash Flow",
                color=config.COLORS["text"]
            )

        # ----------------------------------------------------
        # EXPENSES BY CATEGORY
        # ----------------------------------------------------

        categories = self.expense_data["categories"]

        if categories:

            # Extract category names.
            category_names = [
                item["category"]
                for item in categories
            ]

            # Extract category spending.
            category_amounts = [
                float(item["amount"])
                for item in categories
            ]

            # Draw horizontal bars.
            self.expense_axis.barh(
                category_names[::-1],
                category_amounts[::-1],
                color=config.COLORS["primary"]
            )

            # Configure chart title.
            self.expense_axis.set_title(
                "Expenses by Category",
                color=config.COLORS["text"],
                fontsize=13,
                fontweight="bold",
                pad=12
            )

            self.expense_axis.set_xlabel(
                "Amount (KES)"
            )

            self.expense_axis.grid(
                axis="x",
                alpha=0.2
            )

            self.expense_axis.set_axisbelow(True)

            # Keep category labels readable.
            self.expense_axis.tick_params(
                axis="y",
                labelsize=9
            )

        else:

            # Display an empty-state message.
            self.expense_axis.text(
                0.5,
                0.5,
                "No expense data",
                ha="center",
                va="center",
                color=config.COLORS["muted"],
                transform=self.expense_axis.transAxes
            )

            self.expense_axis.set_title(
                "Expenses by Category",
                color=config.COLORS["text"]
            )

        # ----------------------------------------------------
        # STYLE BOTH CHARTS
        # ----------------------------------------------------

        for axis in (
            self.cashflow_axis,
            self.expense_axis
        ):

            # Style axis labels.
            axis.tick_params(
                colors=config.COLORS["muted"]
            )

            axis.xaxis.label.set_color(
                config.COLORS["muted"]
            )

            axis.yaxis.label.set_color(
                config.COLORS["muted"]
            )

            # Style chart borders.
            for spine in axis.spines.values():

                spine.set_color(
                    config.COLORS["border"]
                )

        # Give both charts enough separation.
        self.figure.subplots_adjust(
            left=0.25,
            right=0.97,
            top=0.95,
            bottom=0.09,
            hspace=0.65
        )

        # Render updated charts.
        self.chart_canvas.draw()

    # --------------------------------------------------------
    # UPDATE DEBT AND SAVINGS PANELS
    # --------------------------------------------------------

    def update_progress_panels(self):

        # Clear previous debt entries.
        for widget in self.debt_panel.winfo_children():
            widget.destroy()

        # Clear previous savings entries.
        for widget in self.savings_panel.winfo_children():
            widget.destroy()

        # ----------------------------------------------------
        # DEBT INFORMATION
        # ----------------------------------------------------

        debts = self.debt_data["debts"]

        if not debts:

            ctk.CTkLabel(
                self.debt_panel,
                text="No debt records available.",
                text_color=config.COLORS["muted"]
            ).pack(
                anchor="w",
                padx=10,
                pady=10
            )

        for debt in debts:

            self.create_progress_entry(
                self.debt_panel,
                debt["name"],
                (
                    f"Outstanding: "
                    f"{self.format_money(debt['outstanding'])}"
                ),
                debt["percentage_paid"],
                config.COLORS["danger"]
            )

        # ----------------------------------------------------
        # SAVINGS INFORMATION
        # ----------------------------------------------------

        goals = self.savings_data["goals"]

        if not goals:

            ctk.CTkLabel(
                self.savings_panel,
                text="No savings goals available.",
                text_color=config.COLORS["muted"]
            ).pack(
                anchor="w",
                padx=10,
                pady=10
            )

        for goal in goals:

            self.create_progress_entry(
                self.savings_panel,
                goal["name"],
                (
                    f"Saved: "
                    f"{self.format_money(goal['saved_to_date'])}"
                    f" / {self.format_money(goal['target'])}"
                ),
                goal["progress_percent"],
                config.COLORS["success"]
            )

    # --------------------------------------------------------
    # REUSABLE PROGRESS ENTRY
    # --------------------------------------------------------

    def create_progress_entry(
        self,
        parent,
        title,
        description,
        percentage,
        color
    ):

        # Create an entry container.
        entry = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        entry.pack(
            fill="x",
            padx=8,
            pady=8
        )

        # Entry title.
        ctk.CTkLabel(
            entry,
            text=title,
            font=("Arial", 12, "bold"),
            text_color=config.COLORS["text"]
        ).pack(
            anchor="w"
        )

        # Entry description.
        ctk.CTkLabel(
            entry,
            text=description,
            font=("Arial", 10),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            pady=(3, 6)
        )

        # Create the progress bar.
        progress_bar = ctk.CTkProgressBar(
            entry,
            height=10,
            progress_color=color
        )

        progress_bar.pack(
            fill="x",
            pady=(0, 3)
        )

        # Clamp the displayed progress between zero and one.
        progress_value = max(
            0,
            min(percentage / 100, 1)
        )

        progress_bar.set(progress_value)

        # Display the percentage.
        ctk.CTkLabel(
            entry,
            text=f"{percentage:.1f}% complete",
            font=("Arial", 10),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="e"
        )

    # --------------------------------------------------------
    # MONEY FORMATTING
    # --------------------------------------------------------

    def format_money(self, amount):

        # Format a Decimal amount as Kenyan shillings.
        return f"KES {amount:,.2f}"