
# Import CustomTkinter for the desktop interface.
import customtkinter as ctk

# Import the transaction history window.
from ui.transaction_history import TransactionHistory

# Import our application configuration.
import config

# Import the database initialization function.
from database.connection import initialize_database

# Import financial calculations.
from core.finance import get_financial_summary

# Import the transaction entry window.
from ui.transactions import TransactionForm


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

            # Assign an action to the Transactions navigation button.
            command = (
                self.open_transaction_history
                if item == "Transactions"
                else None
            )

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

        # Update the income card.
        self.income_card.configure(
            text=f"KES {summary['income']:,.2f}"
        )

        # Update the expenses card.
        self.expenses_card.configure(
            text=f"KES {summary['expenses']:,.2f}"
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

# Set the global appearance mode.
ctk.set_appearance_mode("dark")

# Define the default widget colour theme.
ctk.set_default_color_theme("blue")


# Initialize the database before starting the application.
initialize_database()

# Create the application instance.
app = DeniApp()

# Start the application's event loop.
app.mainloop()
