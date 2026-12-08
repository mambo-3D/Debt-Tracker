# Import CustomTkinter for the desktop interface.
import customtkinter as ctk

# Import the transaction history window.
from ui.transaction_history import TransactionHistory

# Import our application configuration.
import config


from core.settings import get_setting

# Import the database initialization function.
from database.connection import initialize_database

# Import financial calculations.
from core.finance import get_financial_summary

# Import the transaction entry window.
from ui.transactions import TransactionForm

# Import the budget management window.
from ui.budgets import BudgetManager

# Import the debt management window.
from ui.debts import DebtManager


# Import the savings management window.
from ui.savings import SavingsManager

# Import debt summary calculations.
from core.debts import get_debt_summary

# Import the financial reports window.
from ui.reports import ReportsWindow


from ui.settings import SettingsWindow

# Define the main DENI application class.
class DeniApp(ctk.CTk):

    # Constructor: Python calls this when we create DeniApp().
    def __init__(self):

        # Initialize the parent CustomTkinter window.
        super().__init__()

        # Configure the window title.
        self.title(f"{config.APP_NAME} | Personal Finance")

        # Set the initial window dimensions.
        self.geometry(
            f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}"
        )

        # Define the minimum window dimensions.
        self.minsize(
            config.MIN_WIDTH,
            config.MIN_HEIGHT
        )

        # Set the application background.
        self.configure(
            fg_color=config.COLORS["background"]
        )

        # Configure the application grid.
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create the application sidebar.
        self.create_sidebar()

        # Create the main dashboard area.
        self.create_dashboard()

    # Build the navigation sidebar.
    def create_sidebar(self):

        # Create a frame to hold navigation elements.
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=config.COLORS["sidebar"]
        )

        # Place the sidebar in the first grid column.
        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Prevent the sidebar from shrinking below its width.
        self.sidebar.grid_propagate(False)

        # Application logo/title.
        self.logo = ctk.CTkLabel(
            self.sidebar,
            text="DENI",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["primary"]
        )

        # Position the logo.
        self.logo.pack(pady=(35, 5))

        # Application subtitle.
        self.subtitle = ctk.CTkLabel(
            self.sidebar,
            text="PERSONAL FINANCE",
            font=("Arial", 10),
            text_color=config.COLORS["muted"]
        )

        # Position the subtitle.
        self.subtitle.pack(pady=(0, 35))

        # Navigation options.
        navigation_items = [
            "Dashboard",
            "Transactions",
            "Budgets",
            "Debts",
            "Savings",
            "Reports",
            "Settings"
        ]

        # Create one button for every navigation option.
        for item in navigation_items:

            # Assign actions to navigation buttons.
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

            # Add the button to the sidebar.
            button.pack(
                fill="x",
                padx=15,
                pady=4
            )

    # Create a reusable financial summary card.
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

        # Add the financial category title.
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

        # Create the amount label.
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

        # Return the label so its value can be updated later.
        return amount_label

    # Build the main dashboard area.
    def create_dashboard(self):

        # Create the main content frame.
        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )

        # Position the main content frame.
        self.main_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=30,
            pady=25
        )

        # Give all four dashboard columns equal expansion priority.
        for column in range(4):
            self.main_frame.grid_columnconfigure(column, weight=1)

        # Dashboard heading.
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

        # Dashboard description.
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

        # Create a separate action row for the transaction button.
        self.add_transaction_button = ctk.CTkButton(
            self.main_frame,
            text="+ Add Transaction",
            width=170,
            height=40,
            command=self.open_transaction_form
        )

        self.add_transaction_button.grid(
            row=2,
            column=3,
            sticky="e",
            padx=8,
            pady=(0, 10)
        )

        # Create and store the dashboard summary card labels.
        self.income_card = self.create_summary_card(
            "TOTAL INCOME",
            "KES 0.00",
            config.COLORS["success"],
            0
        )

        self.expenses_card = self.create_summary_card(
            "TOTAL EXPENSES",
            "KES 0.00",
            config.COLORS["danger"],
            1
        )

        self.debt_card = self.create_summary_card(
            "OUTSTANDING DEBT",
            "KES 0.00",
            config.COLORS["primary"],
            2
        )

        self.savings_card = self.create_summary_card(
            "NET CASH FLOW",
            "KES 0.00",
            config.COLORS["success"],
            3
        )

        # Load actual financial figures.
        self.refresh_dashboard()

    # Refresh dashboard figures from the database.
    def refresh_dashboard(self):

        # Retrieve financial totals.
        summary = get_financial_summary()

        # Retrieve debt totals.
        debt_summary = get_debt_summary()

        # Update the income card.
        self.income_card.configure(
            text=f"KES {summary['income']:,.2f}"
        )

        # Update the expenses card.
        self.expenses_card.configure(
            text=f"KES {summary['expenses']:,.2f}"
        )

        # Update the outstanding debt card.
        self.debt_card.configure(
            text=f"KES {debt_summary['total_outstanding']:,.2f}"
        )

        # Update the net cash flow card.
        self.savings_card.configure(
            text=f"KES {summary['net_cash_flow']:,.2f}"
        )

    # Open the transaction form.
    def open_transaction_form(self):

        # Create the transaction entry window.
        TransactionForm(
            self,
            on_success=self.refresh_dashboard
        )

    # Open the transaction history window.
    def open_transaction_history(self):

        # Avoid opening duplicate history windows.
        if (
            hasattr(self, "transaction_history_window")
            and self.transaction_history_window.winfo_exists()
        ):
            self.transaction_history_window.lift()
            return

        # Create the transaction history window.
        self.transaction_history_window = TransactionHistory(
            self,
            on_data_change=self.refresh_dashboard
        )

    # Open the budget management window.
    def open_budget_manager(self):

        # Check whether the budget window is already open.
        if (
            hasattr(self, "budget_window")
            and self.budget_window.winfo_exists()
        ):
            # Bring the existing window to the front.
            self.budget_window.lift()
            return

        # Create a new budget management window.
        self.budget_window = BudgetManager(self)

    # Open the debt management window.
    def open_debt_manager(self):

        # Avoid opening duplicate debt windows.
        if (
            hasattr(self, "debt_window")
            and self.debt_window.winfo_exists()
        ):
            self.debt_window.lift()
            return

        # Create the debt management window.
        # Pass the dashboard refresh function to the debt manager.
        self.debt_window = DebtManager(
            self,
            on_data_change=self.refresh_dashboard
        )


        # Open the savings management window.
    def open_savings_manager(self):

        # Avoid opening duplicate savings windows.
        if (
            hasattr(self, "savings_window")
            and self.savings_window.winfo_exists()
        ):
            self.savings_window.lift()
            return

        # Create the savings management window.
        # Pass the dashboard refresh function to the savings manager.
        self.savings_window = SavingsManager(
            self,
            on_data_change=self.refresh_dashboard
        )



    # Open the financial reports window.
    def open_reports_window(self):

        # Create the reports window.
        ReportsWindow(self)   



    # Open the application settings window.
    def open_settings_window(self):

        # Avoid opening duplicate settings windows.
        if (
            hasattr(self, "settings_window")
            and self.settings_window.winfo_exists()
        ):
            self.settings_window.lift()
            return

        # Create the settings window.
        self.settings_window = SettingsWindow(self)


# Initialize the database before loading saved preferences.
initialize_database()

# Load the user's saved appearance preference.
saved_appearance = get_setting("appearance")

# Apply the saved appearance mode.
ctk.set_appearance_mode(saved_appearance.lower())

# Define the default widget colour theme.
ctk.set_default_color_theme("blue")

# Create the application instance.
app = DeniApp()

# Start the application's event loop.
app.mainloop()