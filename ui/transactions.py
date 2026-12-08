
# Import CustomTkinter for interface components.
import customtkinter as ctk

# Import the application configuration.
import config

# Import the finance engine transaction function.
from core.finance import add_transaction


# Build the transaction entry window.
class TransactionForm(ctk.CTkToplevel):

    # Initialize the transaction form.
    def __init__(self, parent, on_success):

        # Initialize the parent window.
        super().__init__(parent)

        # Store the parent application.
        self.parent = parent

        # Store the callback for successful transactions.
        self.on_success = on_success

        # Configure the window.
        self.title("DENI | Add Transaction")
        self.geometry("480x620")
        self.resizable(False, False)

        # Apply the application background.
        self.configure(fg_color=config.COLORS["background"])

        # Keep the form above the main window.
        self.transient(parent)

        # Prevent interaction with the main window.
        self.grab_set()

        # Build the form components.
        self.create_form()

    # Create the transaction form components.
    def create_form(self):

        # Main form container.
        self.form_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.form_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        # Form heading.
        self.heading = ctk.CTkLabel(
            self.form_frame,
            text="Add Transaction",
            font=("Arial", 25, "bold"),
            text_color=config.COLORS["text"]
        )

        self.heading.pack(anchor="w", pady=(0, 5))

        # Form description.
        ctk.CTkLabel(
            self.form_frame,
            text="Record your income or expenses.",
            text_color=config.COLORS["muted"]
        ).pack(anchor="w", pady=(0, 25))

        # Transaction type label.
        self.create_label("Transaction Type")

        # Income or expense selector.
        self.type_selector = ctk.CTkSegmentedButton(
            self.form_frame,
            values=["Income", "Expense"],
            selected_color=config.COLORS["primary"],
            selected_hover_color=config.COLORS["primary"]
        )

        self.type_selector.set("Expense")

        self.type_selector.pack(fill="x", pady=(0, 15))

        # Amount label.
        self.create_label("Amount (KES)")

        # Amount input.
        self.amount_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="e.g. 1500.00",
            height=40
        )

        self.amount_entry.pack(fill="x", pady=(0, 15))

        # Category label.
        self.create_label("Category")

        # Category input.
        self.category_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="e.g. Salary, Food, Transport",
            height=40
        )

        self.category_entry.pack(fill="x", pady=(0, 15))

        # Description label.
        self.create_label("Description")

        # Description input.
        self.description_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Optional details",
            height=40
        )

        self.description_entry.pack(fill="x", pady=(0, 15))

        # Transaction date label.
        self.create_label("Transaction Date")

        # Date input.
        self.date_entry = ctk.CTkEntry(
            self.form_frame,
            height=40
        )

        # Default to today's date.
        from datetime import date
        self.date_entry.insert(0, date.today().isoformat())

        self.date_entry.pack(fill="x", pady=(0, 20))

        # Display validation or success messages.
        self.message_label = ctk.CTkLabel(
            self.form_frame,
            text="",
            text_color=config.COLORS["danger"]
        )

        self.message_label.pack(pady=(0, 10))

        # Save transaction button.
        self.save_button = ctk.CTkButton(
            self.form_frame,
            text="Save Transaction",
            height=45,
            font=("Arial", 14, "bold"),
            command=self.save_transaction
        )

        self.save_button.pack(fill="x")

    # Create a consistent form label.
    def create_label(self, text):

        # Display a label above an input.
        ctk.CTkLabel(
            self.form_frame,
            text=text,
            text_color=config.COLORS["muted"],
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 6))

    # Validate and save the transaction.
    def save_transaction(self):

        try:

            # Read the selected transaction type.
            transaction_type = self.type_selector.get().lower()

            # Read the amount.
            amount = self.amount_entry.get().strip()

            # Read the category.
            category = self.category_entry.get().strip()

            # Read the description.
            description = self.description_entry.get().strip()

            # Read the transaction date.
            transaction_date = self.date_entry.get().strip()

            # Save through the finance engine.
            add_transaction(
                transaction_type=transaction_type,
                amount=amount,
                category=category,
                description=description,
                transaction_date=transaction_date
            )

            # Refresh the dashboard after saving.
            self.on_success()

            # Close the form.
            self.destroy()

        except ValueError as error:

            # Display validation errors.
            self.message_label.configure(
                text=str(error),
                text_color=config.COLORS["danger"]
            )

        except Exception as error:

            # Display unexpected errors.
            self.message_label.configure(
                text=f"Could not save transaction: {error}",
                text_color=config.COLORS["danger"]
            )
