
# ============================================================
# DENI — PERSONAL FINANCE MANAGER
# Main application window
# ============================================================


# Import CustomTkinter for the desktop interface.
import customtkinter as ctk

# Import application configuration.
import config

# Import database initialization.
from database.connection import initialize_database

# Import application settings.
from core.settings import get_setting

# Import the centralized theme manager.
from core.theme_manager import apply_theme

# Import financial calculations.
from core.finance import get_financial_summary

# Import debt summary calculations.
from core.debts import get_debt_summary

# Import the transaction entry window.
from ui.transactions import TransactionForm

# Import the transaction history window.
from ui.transaction_history import TransactionHistory

# Import the budget management window.
from ui.budgets import BudgetManager

# Import the debt management window.
from ui.debts import DebtManager

# Import the savings management window.
from ui.savings import SavingsManager

# Import the financial reports window.
from ui.reports import ReportsWindow

# Import the application settings window.
from ui.settings import SettingsWindow


# ============================================================
# MAIN APPLICATION CLASS
# ============================================================

class DeniApp(ctk.CTk):

    # --------------------------------------------------------
    # APPLICATION INITIALIZATION
    # --------------------------------------------------------

    def __init__(self):

        # Initialize the parent CustomTkinter window.
        super().__init__()

        # Configure the application title.
        self.title(
            f"{config.APP_NAME} | Personal Finance"
        )

        # Set the initial window dimensions.
        self.geometry(
            f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}"
        )

        # Define the minimum supported window dimensions.
        self.minsize(
            config.MIN_WIDTH,
            config.MIN_HEIGHT
        )

        # Apply the active application background colour.
        self.configure(
            fg_color=config.COLORS["background"]
        )

        # Configure the main application grid.
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create the navigation sidebar.
        self.create_sidebar()

        # Create the main dashboard.
        self.create_dashboard()

    # --------------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------------

    def create_sidebar(self):

        # Create the sidebar container.
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=config.COLORS["sidebar"]
        )

        # Position the sidebar.
        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Prevent the sidebar from shrinking below its width.
        self.sidebar.grid_propagate(False)

        # Create the application logo.
        self.logo = ctk.CTkLabel(
            self.sidebar,
            text="DENI",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["primary"]
        )

        self.logo.pack(
            pady=(35, 5)
        )

        # Create the application subtitle.
        self.subtitle = ctk.CTkLabel(
            self.sidebar,
            text="PERSONAL FINANCE",
            font=("Arial", 10),
            text_color=config.COLORS["muted"]
        )

        self.subtitle.pack(
            pady=(0, 35)
        )

        # Define the sidebar navigation options.
        navigation_items = [
            "Dashboard",
            "Transactions",
            "Budgets",
            "Debts",
            "Savings",
            "Reports",
            "Settings"
        ]

        # Store navigation button references.
        # These references allow us to update their colours later.
        self.navigation_buttons = []

        # Create one button for every navigation option.
        for item in navigation_items:

            # Assign the correct action to each navigation option.
            if item == "Transactions":

                command = self.open_transaction_history

            elif item == "Budgets":

                command = self.open_budget_manager

            elif item == "Debts":

                command = self.open_debt_manager

            elif item == "Savings":

                command = self.open_savings_manager

            elif item == "Reports":

                command = self.open_reports_window

            elif item == "Settings":

                command = self.open_settings_window

            else:

                # Dashboard is already the current main screen.
                command = None

            # Create the navigation button.
            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {item}",
                anchor="w",
                height=42,
                corner_radius=8,
                fg_color="transparent",
                hover_color=config.COLORS["card"],
                text_color=config.COLORS["text"],
                command=command
            )

            # Position the navigation button.
            button.pack(
                fill="x",
                padx=15,
                pady=4
            )

            # Store the button for future theme updates.
            self.navigation_buttons.append(button)

    # --------------------------------------------------------
    # DASHBOARD SUMMARY CARD
    # --------------------------------------------------------

    def create_summary_card(self, title, amount, color, column):

        # Create the card container.
        card = ctk.CTkFrame(
            self.main_frame,
            corner_radius=14,
            fg_color=config.COLORS["card"],
            border_width=1,
            border_color=config.COLORS["border"]
        )

        # Position the card in the dashboard grid.
        card.grid(
            row=3,
            column=column,
            sticky="nsew",
            padx=8,
            pady=10
        )

        # Create the financial category title.
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        )

        title_label.pack(
            anchor="w",
            padx=18,
            pady=(18, 8)
        )

        # Create the financial amount label.
        amount_label = ctk.CTkLabel(
            card,
            text=amount,
            font=("Arial", 23, "bold"),
            text_color=color
        )

        amount_label.pack(
            anchor="w",
            padx=18,
            pady=(0, 20)
        )

        # Return references to all card widgets.
        # This allows refresh_theme() to update them later.
        return {
            "frame": card,
            "title": title_label,
            "amount": amount_label
        }

    # --------------------------------------------------------
    # MAIN DASHBOARD
    # --------------------------------------------------------

    def create_dashboard(self):

        # Create the main dashboard container.
        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )

        # Position the main dashboard container.
        self.main_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=30,
            pady=25
        )

        # Give all four dashboard columns equal expansion priority.
        for column in range(4):

            self.main_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # Create the dashboard heading.
        self.heading = ctk.CTkLabel(
            self.main_frame,
            text="Financial Overview",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["text"]
        )

        self.heading.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(5, 5)
        )

        # Create the dashboard description.
        self.description = ctk.CTkLabel(
            self.main_frame,
            text="Your financial picture, in one place.",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        )

        self.description.grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(0, 15)
        )

        # Create the Add Transaction button.
        self.add_transaction_button = ctk.CTkButton(
            self.main_frame,
            text="+ Add Transaction",
            width=170,
            height=40,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["border"],
            text_color="#FFFFFF",
            command=self.open_transaction_form
        )

        self.add_transaction_button.grid(
            row=2,
            column=3,
            sticky="e",
            padx=8,
            pady=(0, 10)
        )

        # Create the income summary card.
        self.income_card = self.create_summary_card(
            "TOTAL INCOME",
            "KES 0.00",
            config.COLORS["success"],
            0
        )

        # Create the expenses summary card.
        self.expenses_card = self.create_summary_card(
            "TOTAL EXPENSES",
            "KES 0.00",
            config.COLORS["danger"],
            1
        )

        # Create the outstanding debt summary card.
        self.debt_card = self.create_summary_card(
            "OUTSTANDING DEBT",
            "KES 0.00",
            config.COLORS["primary"],
            2
        )

        # Create the net cash flow summary card.
        self.savings_card = self.create_summary_card(
            "NET CASH FLOW",
            "KES 0.00",
            config.COLORS["success"],
            3
        )

        # Load the latest financial figures from the database.
        self.refresh_dashboard()

    # --------------------------------------------------------
    # REFRESH DASHBOARD FINANCIAL FIGURES
    # --------------------------------------------------------

    def refresh_dashboard(self):

        # Retrieve the financial totals.
        summary = get_financial_summary()

        # Retrieve the debt totals.
        debt_summary = get_debt_summary()

        # Update the income card amount.
        self.income_card["amount"].configure(
            text=f"KES {summary['income']:,.2f}"
        )

        # Update the expenses card amount.
        self.expenses_card["amount"].configure(
            text=f"KES {summary['expenses']:,.2f}"
        )

        # Update the outstanding debt card amount.
        self.debt_card["amount"].configure(
            text=f"KES {debt_summary['total_outstanding']:,.2f}"
        )

        # Update the net cash flow card amount.
        self.savings_card["amount"].configure(
            text=f"KES {summary['net_cash_flow']:,.2f}"
        )

    # --------------------------------------------------------
    # REFRESH APPLICATION THEME
    # --------------------------------------------------------

    def refresh_theme(self):

        # Update the main application background.
        self.configure(
            fg_color=config.COLORS["background"]
        )

        # Update the sidebar background.
        self.sidebar.configure(
            fg_color=config.COLORS["sidebar"]
        )

        # Update the application logo.
        self.logo.configure(
            text_color=config.COLORS["primary"]
        )

        # Update the sidebar subtitle.
        self.subtitle.configure(
            text_color=config.COLORS["muted"]
        )

        # Update all navigation buttons.
        for button in self.navigation_buttons:

            button.configure(
                fg_color="transparent",
                hover_color=config.COLORS["card"],
                text_color=config.COLORS["text"]
            )

        # Update the dashboard heading.
        self.heading.configure(
            text_color=config.COLORS["text"]
        )

        # Update the dashboard description.
        self.description.configure(
            text_color=config.COLORS["muted"]
        )

        # Update the Add Transaction button.
        self.add_transaction_button.configure(
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["border"],
            text_color="#FFFFFF"
        )

        # Define each summary card and its accent colour.
        cards = [
            (self.income_card, "success"),
            (self.expenses_card, "danger"),
            (self.debt_card, "primary"),
            (self.savings_card, "success")
        ]

        # Refresh every summary card.
        for card, color_key in cards:

            # Update the card background and border.
            card["frame"].configure(
                fg_color=config.COLORS["card"],
                border_color=config.COLORS["border"]
            )

            # Update the card title colour.
            card["title"].configure(
                text_color=config.COLORS["muted"]
            )

            # Update the financial amount colour.
            card["amount"].configure(
                text_color=config.COLORS[color_key]
            )

    # --------------------------------------------------------
    # TRANSACTION WINDOWS
    # --------------------------------------------------------

    def open_transaction_form(self):

        # Open the transaction entry window.
        # Refresh the dashboard after a successful transaction.
        TransactionForm(
            self,
            on_success=self.refresh_dashboard
        )

    def open_transaction_history(self):

        # Check whether the transaction history window is already open.
        if (
            hasattr(self, "transaction_history_window")
            and self.transaction_history_window.winfo_exists()
        ):

            # Bring the existing window to the front.
            self.transaction_history_window.lift()
            return

        # Create the transaction history window.
        self.transaction_history_window = TransactionHistory(
            self,
            on_data_change=self.refresh_dashboard
        )

    # --------------------------------------------------------
    # BUDGET MANAGEMENT
    # --------------------------------------------------------

    def open_budget_manager(self):

        # Avoid opening duplicate budget windows.
        if (
            hasattr(self, "budget_window")
            and self.budget_window.winfo_exists()
        ):

            # Bring the existing window to the front.
            self.budget_window.lift()
            return

        # Create a new budget management window.
        self.budget_window = BudgetManager(self)

    # --------------------------------------------------------
    # DEBT MANAGEMENT
    # --------------------------------------------------------

    def open_debt_manager(self):

        # Avoid opening duplicate debt windows.
        if (
            hasattr(self, "debt_window")
            and self.debt_window.winfo_exists()
        ):

            # Bring the existing window to the front.
            self.debt_window.lift()
            return

        # Create the debt management window.
        # Refresh the dashboard after a debt change.
        self.debt_window = DebtManager(
            self,
            on_data_change=self.refresh_dashboard
        )

    # --------------------------------------------------------
    # SAVINGS MANAGEMENT
    # --------------------------------------------------------

    def open_savings_manager(self):

        # Avoid opening duplicate savings windows.
        if (
            hasattr(self, "savings_window")
            and self.savings_window.winfo_exists()
        ):

            # Bring the existing window to the front.
            self.savings_window.lift()
            return

        # Create the savings management window.
        # Refresh the dashboard after a savings change.
        self.savings_window = SavingsManager(
            self,
            on_data_change=self.refresh_dashboard
        )

    # --------------------------------------------------------
    # FINANCIAL REPORTS
    # --------------------------------------------------------

    def open_reports_window(self):

        # Open the financial reports window.
        ReportsWindow(self)

    # --------------------------------------------------------
    # APPLICATION SETTINGS
    # --------------------------------------------------------

    def open_settings_window(self):

        # Avoid opening duplicate settings windows.
        if (
            hasattr(self, "settings_window")
            and self.settings_window.winfo_exists()
        ):

            # Bring the existing settings window to the front.
            self.settings_window.lift()
            return

        # Create the application settings window.
        self.settings_window = SettingsWindow(self)


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

def main():
    """
    Initialize and run the DENI desktop application.

    Keeping startup inside this function allows the application
    to be launched through the installed 'deni' console command
    without starting the GUI merely because this module is imported.
    """

    # Initialize the database before loading saved preferences.
    initialize_database()

    # Load the user's saved appearance preference.
    saved_appearance = get_setting("appearance")

    # Apply the saved appearance and colour palette.
    apply_theme(saved_appearance)

    # Define the default CustomTkinter widget colour theme.
    ctk.set_default_color_theme("blue")

    # Create the main DENI application instance.
    app = DeniApp()

    # Start the application's event loop.
    app.mainloop()


if __name__ == "__main__":
    main()
