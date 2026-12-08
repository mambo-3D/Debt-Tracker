# Import CustomTkinter for the interface.
import customtkinter as ctk

# Import message boxes for confirmations and errors.
from tkinter import messagebox

# Import application configuration.
import config

# Import debt engine functions.
from core.debts import (
    add_debt,
    get_debts,
    get_debt_summary,
    record_debt_payment,
    get_debt_payments
)


# ============================================================
# DEBT MANAGER WINDOW
# ============================================================

class DebtManager(ctk.CTkToplevel):

    # Initialize the debt management window.
    def __init__(self, parent, on_data_change=None):

        super().__init__(parent)

        # Store the callback from the main dashboard.
        self.on_data_change = on_data_change

        # Configure the window.
        self.title("DENI | Debt Management")
        self.geometry("1100x720")
        self.minsize(900, 600)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        # Configure the window layout.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Build the interface.
        self.create_interface()

        # Load debt information.
        self.refresh_debts()

        # Keep the window associated with the main application.
        self.transient(parent)

    # --------------------------------------------------------
    # BUILD THE INTERFACE
    # --------------------------------------------------------

    def create_interface(self):

        # Create the heading frame.
        self.header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=25,
            pady=(25, 10)
        )

        self.header.grid_columnconfigure(0, weight=1)

        # Heading.
        self.heading = ctk.CTkLabel(
            self.header,
            text="Debt Management",
            font=("Arial", 27, "bold"),
            text_color=config.COLORS["text"]
        )

        self.heading.grid(
            row=0,
            column=0,
            sticky="w"
        )

        # Add debt button.
        self.add_button = ctk.CTkButton(
            self.header,
            text="+ Add Debt",
            width=130,
            height=38,
            command=self.open_debt_form
        )

        self.add_button.grid(
            row=0,
            column=1,
            sticky="e"
        )

        # Description.
        self.description = ctk.CTkLabel(
            self,
            text="Track outstanding balances and repayment activity.",
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        )

        self.description.grid(
            row=1,
            column=0,
            sticky="w",
            padx=28,
            pady=(0, 15)
        )

        # Create the summary section.
        self.summary_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.summary_frame.grid(
            row=2,
            column=0,
            sticky="new",
            padx=20,
            pady=5
        )

        for column in range(4):
            self.summary_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # Create summary cards.
        self.total_original_card = self.create_summary_card(
            "ORIGINAL DEBT",
            "KES 0.00",
            config.COLORS["primary"],
            0
        )

        self.total_outstanding_card = self.create_summary_card(
            "OUTSTANDING",
            "KES 0.00",
            config.COLORS["danger"],
            1
        )

        self.active_count_card = self.create_summary_card(
            "ACTIVE DEBTS",
            "0",
            config.COLORS["primary"],
            2
        )

        self.paid_count_card = self.create_summary_card(
            "PAID DEBTS",
            "0",
            config.COLORS["success"],
            3
        )

        # Create the debt list container.
        self.list_container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.list_container.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(15, 20)
        )

        self.list_container.grid_columnconfigure(
            0,
            weight=1
        )

        self.list_container.grid_rowconfigure(
            1,
            weight=1
        )

        # Debt list heading.
        self.list_heading = ctk.CTkLabel(
            self.list_container,
            text="Your Debts",
            font=("Arial", 18, "bold"),
            text_color=config.COLORS["text"]
        )

        self.list_heading.grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 12)
        )

        # Scrollable debt list.
        self.debt_list = ctk.CTkScrollableFrame(
            self.list_container,
            fg_color="transparent"
        )

        self.debt_list.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        # Allow debt cards to expand horizontally.
        self.debt_list.grid_columnconfigure(
            0,
            weight=1
        )

    # --------------------------------------------------------
    # SUMMARY CARDS
    # --------------------------------------------------------

    def create_summary_card(
        self,
        title,
        amount,
        color,
        column
    ):

        # Create the card.
        card = ctk.CTkFrame(
            self.summary_frame,
            corner_radius=12,
            fg_color=config.COLORS["card"],
            border_width=1,
            border_color=config.COLORS["border"]
        )

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=7,
            pady=5
        )

        # Card title.
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        )

        title_label.pack(
            anchor="w",
            padx=15,
            pady=(15, 7)
        )

        # Card amount.
        amount_label = ctk.CTkLabel(
            card,
            text=amount,
            font=("Arial", 20, "bold"),
            text_color=color
        )

        amount_label.pack(
            anchor="w",
            padx=15,
            pady=(0, 15)
        )

        # Return the amount label for future updates.
        return amount_label

    # --------------------------------------------------------
    # REFRESH DEBT INFORMATION
    # --------------------------------------------------------

    def refresh_debts(self):

        # Retrieve the debt summary.
        summary = get_debt_summary()

        # Update summary cards.
        self.total_original_card.configure(
            text=f"KES {summary['total_original']:,.2f}"
        )

        self.total_outstanding_card.configure(
            text=f"KES {summary['total_outstanding']:,.2f}"
        )

        self.active_count_card.configure(
            text=str(summary["active_count"])
        )

        self.paid_count_card.configure(
            text=str(summary["paid_count"])
        )

        # Retrieve all debts.
        debts = get_debts()

        # Display the debts.
        self.display_debts(debts)

        # Notify the main dashboard that debt data may have changed.
        if self.on_data_change:
            self.on_data_change()

    # --------------------------------------------------------
    # DISPLAY DEBT RECORDS
    # --------------------------------------------------------

    def display_debts(self, debts):

        # Remove previously displayed debt cards.
        for widget in self.debt_list.winfo_children():
            widget.destroy()

        # Display a message if there are no debts.
        if not debts:

            empty_label = ctk.CTkLabel(
                self.debt_list,
                text="No debts registered yet.",
                font=("Arial", 14),
                text_color=config.COLORS["muted"]
            )

            empty_label.pack(pady=50)

            return

        # Create one card for each debt.
        for debt in debts:

            self.create_debt_card(debt)

    # --------------------------------------------------------
    # CREATE A DEBT CARD
    # --------------------------------------------------------

    def create_debt_card(self, debt):

        # Create the debt card.
        card = ctk.CTkFrame(
            self.debt_list,
            corner_radius=12,
            fg_color=config.COLORS["card"],
            border_width=1,
            border_color=config.COLORS["border"]
        )

        card.pack(
            fill="x",
            padx=5,
            pady=7
        )

        # Configure card columns.
        card.grid_columnconfigure(0, weight=1)

        # Display debt name.
        name_label = ctk.CTkLabel(
            card,
            text=debt["name"],
            font=("Arial", 16, "bold"),
            text_color=config.COLORS["text"]
        )

        name_label.grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(15, 5)
        )

        # Display creditor.
        creditor = debt["creditor"] or "Not specified"

        creditor_label = ctk.CTkLabel(
            card,
            text=f"Creditor: {creditor}",
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        )

        creditor_label.grid(
            row=1,
            column=0,
            sticky="w",
            padx=18,
            pady=3
        )

        # Display original debt amount.
        original_label = ctk.CTkLabel(
            card,
            text=(
                f"Original: "
                f"KES {debt['original_amount']:,.2f}"
            ),
            font=("Arial", 12),
            text_color=config.COLORS["text"]
        )

        original_label.grid(
            row=2,
            column=0,
            sticky="w",
            padx=18,
            pady=3
        )

        # Display outstanding balance.
        balance_label = ctk.CTkLabel(
            card,
            text=(
                f"Outstanding: "
                f"KES {debt['balance']:,.2f}"
            ),
            font=("Arial", 13, "bold"),
            text_color=config.COLORS["danger"]
        )

        balance_label.grid(
            row=3,
            column=0,
            sticky="w",
            padx=18,
            pady=3
        )

        # Display due date.
        due_date = debt["due_date"] or "Not specified"

        due_label = ctk.CTkLabel(
            card,
            text=f"Due date: {due_date}",
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        )

        due_label.grid(
            row=4,
            column=0,
            sticky="w",
            padx=18,
            pady=(3, 10)
        )

        # Select the status color.
        if debt["status"] == "paid":
            status_color = config.COLORS["success"]
        else:
            status_color = config.COLORS["primary"]

        # Display debt status.
        status_label = ctk.CTkLabel(
            card,
            text=debt["status"].upper(),
            font=("Arial", 11, "bold"),
            text_color=status_color
        )

        status_label.grid(
            row=0,
            column=1,
            sticky="e",
            padx=18,
            pady=15
        )

        # Create the action frame.
        actions = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        actions.grid(
            row=2,
            column=1,
            rowspan=3,
            sticky="e",
            padx=15
        )

        # Record repayment button.
        if debt["status"] == "active":

            payment_button = ctk.CTkButton(
                actions,
                text="Record Payment",
                width=125,
                height=32,
                command=lambda selected_debt=debt:
                    self.open_payment_form(selected_debt)
            )

            payment_button.pack(
                pady=4
            )

        # Payment history button.
        history_button = ctk.CTkButton(
            actions,
            text="Payment History",
            width=125,
            height=32,
            fg_color=config.COLORS["border"],
            hover_color=config.COLORS["primary"],
            command=lambda selected_debt=debt:
                self.open_payment_history(selected_debt)
        )

        history_button.pack(
            pady=4
        )

    # --------------------------------------------------------
    # OPEN THE ADD DEBT FORM
    # --------------------------------------------------------

    def open_debt_form(self):

        DebtForm(
            self,
            on_success=self.refresh_debts
        )

    # --------------------------------------------------------
    # OPEN THE REPAYMENT FORM
    # --------------------------------------------------------

    def open_payment_form(self, debt):

        PaymentForm(
            self,
            debt,
            on_success=self.refresh_debts
        )

    # --------------------------------------------------------
    # OPEN PAYMENT HISTORY
    # --------------------------------------------------------

    def open_payment_history(self, debt):

        PaymentHistory(
            self,
            debt
        )


# ============================================================
# ADD DEBT FORM
# ============================================================

class DebtForm(ctk.CTkToplevel):

    def __init__(self, parent, on_success):

        super().__init__(parent)

        self.parent = parent
        self.on_success = on_success

        self.title("DENI | Add Debt")
        self.geometry("420x480")
        self.resizable(False, False)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.create_interface()

        self.transient(parent)
        self.grab_set()

    # Build the form.
    def create_interface(self):

        # Heading.
        heading = ctk.CTkLabel(
            self,
            text="Register New Debt",
            font=("Arial", 22, "bold"),
            text_color=config.COLORS["text"]
        )

        heading.pack(
            pady=(25, 20)
        )

        # Debt name.
        self.name_entry = self.create_field(
            "Debt Name",
            "e.g. Personal Loan"
        )

        # Creditor.
        self.creditor_entry = self.create_field(
            "Creditor",
            "e.g. Bank or individual"
        )

        # Original amount.
        self.amount_entry = self.create_field(
            "Original Amount (KES)",
            "e.g. 20000"
        )

        # Due date.
        self.date_entry = self.create_field(
            "Due Date (YYYY-MM-DD)",
            "e.g. 2027-01-15"
        )

        # Save button.
        save_button = ctk.CTkButton(
            self,
            text="Save Debt",
            height=40,
            command=self.save_debt
        )

        save_button.pack(
            fill="x",
            padx=35,
            pady=(20, 10)
        )

    # Create a reusable input field.
    def create_field(self, label_text, placeholder):

        label = ctk.CTkLabel(
            self,
            text=label_text,
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        )

        label.pack(
            anchor="w",
            padx=40,
            pady=(8, 3)
        )

        entry = ctk.CTkEntry(
            self,
            width=340,
            height=35,
            placeholder_text=placeholder
        )

        entry.pack(
            padx=35
        )

        return entry

    # Save the new debt.
    def save_debt(self):

        # Collect form information.
        name = self.name_entry.get()
        creditor = self.creditor_entry.get()
        amount = self.amount_entry.get()
        due_date = self.date_entry.get()

        try:

            # Register the debt through the engine.
            add_debt(
                name=name,
                original_amount=amount,
                creditor=creditor,
                due_date=due_date or None
            )

            # Inform the user.
            messagebox.showinfo(
                "Success",
                "Debt registered successfully.",
                parent=self
            )

            # Refresh the debt manager.
            self.on_success()

            # Close the form.
            self.destroy()

        except (ValueError, TypeError) as error:

            messagebox.showerror(
                "Invalid Information",
                str(error),
                parent=self
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self
            )


# ============================================================
# RECORD REPAYMENT FORM
# ============================================================

class PaymentForm(ctk.CTkToplevel):

    def __init__(self, parent, debt, on_success):

        super().__init__(parent)

        self.parent = parent
        self.debt = debt
        self.on_success = on_success

        self.title("DENI | Record Repayment")
        self.geometry("420x450")
        self.resizable(False, False)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.create_interface()

        self.transient(parent)
        self.grab_set()

    # Build the repayment form.
    def create_interface(self):

        # Heading.
        heading = ctk.CTkLabel(
            self,
            text="Record Repayment",
            font=("Arial", 22, "bold"),
            text_color=config.COLORS["text"]
        )

        heading.pack(
            pady=(25, 10)
        )

        # Display debt name.
        debt_label = ctk.CTkLabel(
            self,
            text=self.debt["name"],
            font=("Arial", 15, "bold"),
            text_color=config.COLORS["primary"]
        )

        debt_label.pack(
            pady=5
        )

        # Display remaining balance.
        balance_label = ctk.CTkLabel(
            self,
            text=(
                f"Outstanding: "
                f"KES {self.debt['balance']:,.2f}"
            ),
            font=("Arial", 13),
            text_color=config.COLORS["danger"]
        )

        balance_label.pack(
            pady=(0, 15)
        )

        # Payment amount.
        self.amount_entry = self.create_field(
            "Payment Amount (KES)",
            "e.g. 3000"
        )

        # Payment date.
        self.date_entry = self.create_field(
            "Payment Date (YYYY-MM-DD)",
            "Leave empty for today"
        )

        # Optional note.
        self.note_entry = self.create_field(
            "Payment Note",
            "e.g. Monthly repayment"
        )

        # Save repayment button.
        save_button = ctk.CTkButton(
            self,
            text="Save Repayment",
            height=40,
            command=self.save_payment
        )

        save_button.pack(
            fill="x",
            padx=35,
            pady=(20, 10)
        )

    # Create a reusable input field.
    def create_field(self, label_text, placeholder):

        label = ctk.CTkLabel(
            self,
            text=label_text,
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        )

        label.pack(
            anchor="w",
            padx=40,
            pady=(8, 3)
        )

        entry = ctk.CTkEntry(
            self,
            width=340,
            height=35,
            placeholder_text=placeholder
        )

        entry.pack(
            padx=35
        )

        return entry

    # Save a repayment.
    def save_payment(self):

        # Collect the form information.
        amount = self.amount_entry.get()
        payment_date = self.date_entry.get()
        note = self.note_entry.get()

        try:

            # Record the repayment through the debt engine.
            record_debt_payment(
                debt_id=self.debt["id"],
                amount=amount,
                payment_date=payment_date or None,
                note=note
            )

            # Inform the user.
            messagebox.showinfo(
                "Success",
                "Repayment recorded successfully.",
                parent=self
            )

            # Refresh the debt manager.
            self.on_success()

            # Close the form.
            self.destroy()

        except (ValueError, TypeError) as error:

            messagebox.showerror(
                "Invalid Repayment",
                str(error),
                parent=self
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self
            )


# ============================================================
# PAYMENT HISTORY WINDOW
# ============================================================

class PaymentHistory(ctk.CTkToplevel):

    def __init__(self, parent, debt):

        super().__init__(parent)

        self.debt = debt

        self.title("DENI | Payment History")
        self.geometry("650x550")
        self.minsize(500, 400)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.create_interface()

        self.transient(parent)

    # Build the payment history window.
    def create_interface(self):

        # Heading.
        heading = ctk.CTkLabel(
            self,
            text=f"Payment History: {self.debt['name']}",
            font=("Arial", 20, "bold"),
            text_color=config.COLORS["text"]
        )

        heading.pack(
            anchor="w",
            padx=25,
            pady=(25, 15)
        )

        # Display outstanding balance.
        balance_label = ctk.CTkLabel(
            self,
            text=(
                f"Current Balance: "
                f"KES {self.debt['balance']:,.2f}"
            ),
            font=("Arial", 13),
            text_color=config.COLORS["primary"]
        )

        balance_label.pack(
            anchor="w",
            padx=25,
            pady=(0, 15)
        )

        # Create scrollable history container.
        self.history_list = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        self.history_list.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        # Retrieve payment records.
        payments = get_debt_payments(
            self.debt["id"]
        )

        # Display an empty message when there are no payments.
        if not payments:

            empty_label = ctk.CTkLabel(
                self.history_list,
                text="No repayments recorded yet.",
                text_color=config.COLORS["muted"]
            )

            empty_label.pack(
                pady=40
            )

            return

        # Display every repayment.
        for payment in payments:

            self.create_payment_card(payment)

    # Create an individual repayment record.
    def create_payment_card(self, payment):

        card = ctk.CTkFrame(
            self.history_list,
            fg_color=config.COLORS["card"],
            corner_radius=10
        )

        card.pack(
            fill="x",
            padx=5,
            pady=5
        )

        # Payment amount.
        amount_label = ctk.CTkLabel(
            card,
            text=f"KES {payment['amount']:,.2f}",
            font=("Arial", 16, "bold"),
            text_color=config.COLORS["success"]
        )

        amount_label.pack(
            anchor="w",
            padx=15,
            pady=(12, 4)
        )

        # Payment date.
        date_label = ctk.CTkLabel(
            card,
            text=f"Date: {payment['payment_date']}",
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        )

        date_label.pack(
            anchor="w",
            padx=15,
            pady=3
        )

        # Payment note.
        note = payment["note"] or "No note"

        note_label = ctk.CTkLabel(
            card,
            text=f"Note: {note}",
            font=("Arial", 11),
            text_color=config.COLORS["text"]
        )

        note_label.pack(
            anchor="w",
            padx=15,
            pady=(3, 12)
        )
