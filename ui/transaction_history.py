# Import CustomTkinter for the interface.
import customtkinter as ctk

# Import Tkinter message boxes for delete confirmation.
from tkinter import messagebox

# Import application configuration.
import config

# Import transaction retrieval and deletion functions.
from core.finance import get_transactions, delete_transaction

# Import money conversion.
from core.money import from_minor_units

# Import the transaction entry form.
from ui.transactions import TransactionForm


# Display and manage transaction history.
class TransactionHistory(ctk.CTkToplevel):

    # Initialize the transaction history window.
    def __init__(self, parent, on_data_change=None):

        # Initialize the parent window.
        super().__init__(parent)

        # Store the parent dashboard callback.
        self.on_data_change = on_data_change

        # Configure the window.
        self.title("DENI | Transaction History")
        self.geometry("1050x680")
        self.minsize(850, 550)

        # Set the window background.
        self.configure(
            fg_color=config.COLORS["background"]
        )

        # Keep the window associated with the main application.
        self.transient(parent)

        # Store the current transaction type filter.
        self.transaction_filter = "all"

        # Build the interface.
        self.create_interface()

        # Load transactions from SQLite.
        self.refresh_transactions()

    # Build the transaction history interface.
    def create_interface(self):

        # Configure the main grid.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Create the page heading.
        self.heading = ctk.CTkLabel(
            self,
            text="Transaction History",
            font=("Arial", 26, "bold"),
            text_color=config.COLORS["text"]
        )

        self.heading.grid(
            row=0,
            column=0,
            sticky="w",
            padx=25,
            pady=(25, 5)
        )

        # Create the page description.
        self.description = ctk.CTkLabel(
            self,
            text="Search, filter and manage your financial records.",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        )

        self.description.grid(
            row=1,
            column=0,
            sticky="w",
            padx=25,
            pady=(0, 20)
        )

        # Create the toolbar.
        self.toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.toolbar.grid(
            row=2,
            column=0,
            sticky="new",
            padx=25,
            pady=(0, 15)
        )

        self.toolbar.grid_columnconfigure(0, weight=1)

        # Search input.
        self.search_entry = ctk.CTkEntry(
            self.toolbar,
            placeholder_text="Search category or description...",
            height=40,
            width=300
        )

        self.search_entry.grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 12)
        )

        # Refresh results while the user types.
        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_transactions()
        )

        # Transaction type filter.
        self.filter_selector = ctk.CTkSegmentedButton(
            self.toolbar,
            values=["all", "income", "expense"],
            command=self.change_filter
        )

        self.filter_selector.set("all")

        self.filter_selector.grid(
            row=0,
            column=1,
            padx=10
        )

        # Add transaction button.
        self.add_button = ctk.CTkButton(
            self.toolbar,
            text="+ Add Transaction",
            height=40,
            command=self.open_transaction_form
        )

        self.add_button.grid(
            row=0,
            column=2,
            padx=(10, 0)
        )

        # Create the transaction table container.
        self.table_frame = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        self.table_frame.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 15)
        )

        self.grid_rowconfigure(3, weight=1)

        self.table_frame.grid_columnconfigure(0, weight=1)
        self.table_frame.grid_rowconfigure(1, weight=1)

        # Create the table headings.
        self.create_table_header()

        # Create the scrollable transaction area.
        self.transaction_list = ctk.CTkScrollableFrame(
            self.table_frame,
            fg_color="transparent"
        )

        self.transaction_list.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(0, 10)
        )

        # Create a status label.
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        )

        self.status_label.grid(
            row=4,
            column=0,
            sticky="w",
            padx=25,
            pady=(0, 15)
        )

    # Create the table column headings.
    def create_table_header(self):

        # Header container.
        header = ctk.CTkFrame(
            self.table_frame,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=12
        )

        # Configure column proportions.
        widths = [100, 100, 130, 200, 150, 100]

        for column, width in enumerate(widths):
            header.grid_columnconfigure(
                column,
                minsize=width
            )

        # Column names.
        headings = [
            "DATE",
            "TYPE",
            "CATEGORY",
            "DESCRIPTION",
            "AMOUNT",
            "ACTION"
        ]

        # Display each heading.
        for column, heading in enumerate(headings):

            label = ctk.CTkLabel(
                header,
                text=heading,
                font=("Arial", 11, "bold"),
                text_color=config.COLORS["muted"],
                anchor="w"
            )

            label.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=5
            )

    # Change the transaction type filter.
    def change_filter(self, selected_filter):

        # Store the selected filter.
        self.transaction_filter = selected_filter

        # Reload matching transactions.
        self.refresh_transactions()

    # Retrieve and display transactions.
    def refresh_transactions(self):

        # Remove previously displayed rows.
        for widget in self.transaction_list.winfo_children():
            widget.destroy()

        # Read the search text.
        search_text = self.search_entry.get()

        # Retrieve matching records.
        transactions = get_transactions(
            search_text=search_text,
            transaction_type=self.transaction_filter
        )

        # Display an empty-state message.
        if not transactions:

            empty_label = ctk.CTkLabel(
                self.transaction_list,
                text="No transactions found.",
                font=("Arial", 14),
                text_color=config.COLORS["muted"]
            )

            empty_label.pack(pady=40)

        # Display every transaction.
        for transaction in transactions:
            self.create_transaction_row(transaction)

        # Update the record count.
        self.status_label.configure(
            text=f"{len(transactions)} transaction(s) found"
        )

    # Create one row in the transaction table.
    def create_transaction_row(self, transaction):

        # Create the row container.
        row = ctk.CTkFrame(
            self.transaction_list,
            fg_color="transparent",
            height=48
        )

        row.pack(
            fill="x",
            padx=5,
            pady=3
        )

        row.pack_propagate(False)

        # Configure column proportions.
        widths = [100, 100, 130, 200, 150, 100]

        for column, width in enumerate(widths):
            row.grid_columnconfigure(
                column,
                minsize=width
            )

        # Determine the transaction type.
        transaction_type = transaction["transaction_type"]

        # Choose a colour based on transaction type.
        type_color = (
            config.COLORS["success"]
            if transaction_type == "income"
            else config.COLORS["danger"]
        )

        # Convert the stored amount into KES.
        amount = from_minor_units(
            transaction["amount_minor"]
        )

        # Format the amount.
        amount_text = f"KES {amount:,.2f}"

        # Define the row information.
        values = [
            transaction["transaction_date"],
            transaction_type.upper(),
            transaction["category"],
            transaction["description"] or "-",
            amount_text
        ]

        # Display the transaction information.
        for column, value in enumerate(values):

            label = ctk.CTkLabel(
                row,
                text=value,
                anchor="w",
                font=("Arial", 12),
                text_color=(
                    type_color
                    if column in (1, 4)
                    else config.COLORS["text"]
                )
            )

            label.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=5
            )

        # Create the delete button.
        delete_button = ctk.CTkButton(
            row,
            text="Delete",
            width=65,
            height=28,
            fg_color=config.COLORS["danger"],
            hover_color="#E11D48",
            command=lambda transaction_id=transaction["id"]:
                self.confirm_delete(transaction_id)
        )

        delete_button.grid(
            row=0,
            column=5,
            padx=5
        )

    # Ask for confirmation before deleting a transaction.
    def confirm_delete(self, transaction_id):

        # Display a confirmation dialog.
        confirmed = messagebox.askyesno(
            "Delete Transaction",
            "Are you sure you want to delete this transaction?",
            parent=self
        )

        # Stop if the user cancels.
        if not confirmed:
            return

        # Delete the selected transaction.
        deleted = delete_transaction(transaction_id)

        # Refresh the interface after successful deletion.
        if deleted:
            self.refresh_transactions()

            # Notify the dashboard that financial data changed.
            if self.on_data_change:
                self.on_data_change()

    # Open the transaction entry form.
    def open_transaction_form(self):

        # Open the form and refresh data after saving.
        TransactionForm(
            self,
            on_success=self.handle_new_transaction
        )

    # Handle a newly saved transaction.
    def handle_new_transaction(self):

        # Refresh the history table.
        self.refresh_transactions()

        # Refresh the dashboard.
        if self.on_data_change:
            self.on_data_change()