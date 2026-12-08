
# Import CustomTkinter.
import customtkinter as ctk

# Import message boxes.
from tkinter import messagebox

# Import date handling.
from datetime import date

# Import application configuration.
import config

# Import budget engine functions.
from core.budgets import (
    create_budget,
    get_monthly_budgets,
    update_budget,
    delete_budget
)


# Display and manage monthly budgets.
class BudgetManager(ctk.CTkToplevel):

    # Initialize the budget window.
    def __init__(self, parent):

        super().__init__(parent)

        self.title("DENI | Budget Management")
        self.geometry("1050x720")
        self.minsize(850, 600)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)

        # Store the selected month.
        self.current_month = date.today().strftime("%Y-%m")

        # Build the interface.
        self.create_interface()

        # Load monthly budgets.
        self.refresh_budgets()

    # Build the main interface.
    def create_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Page heading.
        self.heading = ctk.CTkLabel(
            self,
            text="Budget Management",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["text"]
        )

        self.heading.grid(
            row=0,
            column=0,
            sticky="w",
            padx=25,
            pady=(25, 5)
        )

        # Page description.
        ctk.CTkLabel(
            self,
            text="Plan your spending and monitor your monthly limits.",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=25,
            pady=(0, 20)
        )

        # Toolbar.
        toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        toolbar.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=25,
            pady=(0, 20)
        )

        toolbar.grid_columnconfigure(0, weight=1)

        # Month selector.
        self.month_entry = ctk.CTkEntry(
            toolbar,
            width=150,
            height=40,
            placeholder_text="YYYY-MM"
        )

        self.month_entry.insert(0, self.current_month)

        self.month_entry.grid(
            row=0,
            column=0,
            sticky="w"
        )

        # Load selected month.
        ctk.CTkButton(
            toolbar,
            text="Load Month",
            height=40,
            command=self.load_selected_month
        ).grid(
            row=0,
            column=1,
            padx=10
        )

        # Create budget button.
        ctk.CTkButton(
            toolbar,
            text="+ Create Budget",
            height=40,
            command=self.open_budget_form
        ).grid(
            row=0,
            column=2
        )

        # Summary cards container.
        self.summary_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.summary_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=17,
            pady=(0, 15)
        )

        for column in range(3):
            self.summary_frame.grid_columnconfigure(
                column,
                weight=1
            )

        # Budget cards.
        self.total_budget_label = self.create_summary_card(
            "TOTAL BUDGET",
            0
        )

        self.total_spent_label = self.create_summary_card(
            "TOTAL SPENT",
            1
        )

        self.remaining_label = self.create_summary_card(
            "REMAINING",
            2
        )

        # Scrollable budget list.
        self.budget_list = ctk.CTkScrollableFrame(
            self,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        self.budget_list.grid(
            row=4,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 20)
        )

        self.grid_rowconfigure(4, weight=1)

    # Create a summary card.
    def create_summary_card(self, title, column):

        card = ctk.CTkFrame(
            self.summary_frame,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=8
        )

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

        amount_label = ctk.CTkLabel(
            card,
            text="KES 0.00",
            font=("Arial", 21, "bold"),
            text_color=config.COLORS["text"]
        )

        amount_label.pack(
            anchor="w",
            padx=15,
            pady=(0, 15)
        )

        return amount_label

    # Load the selected month.
    def load_selected_month(self):

        month = self.month_entry.get().strip()

        try:

            # Validate month through the budget engine.
            budgets = get_monthly_budgets(month)

            self.current_month = month

            self.display_budgets(budgets)

        except ValueError as error:

            messagebox.showerror(
                "Invalid Month",
                str(error),
                parent=self
            )

    # Refresh all budget information.
    def refresh_budgets(self):

        budgets = get_monthly_budgets(
            self.current_month
        )

        self.display_budgets(budgets)

    # Display the budget cards and summary.
    def display_budgets(self, budgets):

        # Clear previous budget cards.
        for widget in self.budget_list.winfo_children():
            widget.destroy()

        total_budget = sum(
            (budget["limit"] for budget in budgets),
            start=0
        )

        total_spent = sum(
            (budget["spent"] for budget in budgets),
            start=0
        )

        remaining = total_budget - total_spent

        # Update summary cards.
        self.total_budget_label.configure(
            text=f"KES {total_budget:,.2f}"
        )

        self.total_spent_label.configure(
            text=f"KES {total_spent:,.2f}"
        )

        self.remaining_label.configure(
            text=f"KES {remaining:,.2f}",
            text_color=(
                config.COLORS["danger"]
                if remaining < 0
                else config.COLORS["success"]
            )
        )

        # Display empty state.
        if not budgets:

            ctk.CTkLabel(
                self.budget_list,
                text="No budgets found for this month.",
                font=("Arial", 14),
                text_color=config.COLORS["muted"]
            ).pack(pady=40)

            return

        # Display each budget.
        for budget in budgets:

            self.create_budget_card(budget)

    # Create an individual budget card.
    def create_budget_card(self, budget):

        card = ctk.CTkFrame(
            self.budget_list,
            fg_color=config.COLORS["background"],
            corner_radius=10
        )

        card.pack(
            fill="x",
            padx=10,
            pady=8
        )

        # Header.
        header = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=15,
            pady=(12, 5)
        )

        ctk.CTkLabel(
            header,
            text=budget["category"].upper(),
            font=("Arial", 14, "bold"),
            text_color=config.COLORS["text"]
        ).pack(side="left")

        # Determine status colour.
        if budget["status"] == "over":
            status_color = config.COLORS["danger"]
            status_text = "OVER BUDGET"

        elif budget["status"] == "warning":
            status_color = "#F59E0B"
            status_text = "WARNING"

        else:
            status_color = config.COLORS["success"]
            status_text = "ON TRACK"

        ctk.CTkLabel(
            header,
            text=status_text,
            font=("Arial", 10, "bold"),
            text_color=status_color
        ).pack(side="right")

        # Spending information.
        ctk.CTkLabel(
            card,
            text=(
                f"KES {budget['spent']:,.2f}"
                f" / KES {budget['limit']:,.2f}"
            ),
            font=("Arial", 13),
            text_color=config.COLORS["text"]
        ).pack(
            anchor="w",
            padx=15,
            pady=5
        )

        # Progress bar.
        progress = max(
            0,
            min(float(budget["percentage"]) / 100, 1)
        )

        progress_bar = ctk.CTkProgressBar(
            card,
            height=12,
            progress_color=status_color
        )

        progress_bar.pack(
            fill="x",
            padx=15,
            pady=8
        )

        progress_bar.set(progress)

        # Remaining amount.
        ctk.CTkLabel(
            card,
            text=(
                f"Remaining: KES "
                f"{budget['remaining']:,.2f}"
            ),
            font=("Arial", 11),
            text_color=(
                config.COLORS["danger"]
                if budget["remaining"] < 0
                else config.COLORS["muted"]
            )
        ).pack(
            anchor="w",
            padx=15,
            pady=(0, 8)
        )

        # Action buttons.
        actions = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        actions.pack(
            anchor="e",
            padx=10,
            pady=(0, 10)
        )

        ctk.CTkButton(
            actions,
            text="Edit",
            width=70,
            height=30,
            command=lambda item=budget: self.open_budget_form(item)
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="Delete",
            width=70,
            height=30,
            fg_color=config.COLORS["danger"],
            hover_color="#E11D48",
            command=lambda budget_id=budget["id"]:
                self.confirm_delete(budget_id)
        ).pack(side="left", padx=5)

    # Open the create or edit budget form.
    def open_budget_form(self, budget=None):

        BudgetForm(
            self,
            self.current_month,
            budget,
            on_success=self.refresh_budgets
        )

    # Confirm budget deletion.
    def confirm_delete(self, budget_id):

        confirmed = messagebox.askyesno(
            "Delete Budget",
            "Are you sure you want to delete this budget?",
            parent=self
        )

        if not confirmed:
            return

        try:

            deleted = delete_budget(budget_id)

            if deleted:
                self.refresh_budgets()

        except Exception as error:

            messagebox.showerror(
                "Delete Error",
                str(error),
                parent=self
            )


# Create and edit budget forms.
class BudgetForm(ctk.CTkToplevel):

    def __init__(
        self,
        parent,
        current_month,
        budget=None,
        on_success=None
    ):

        super().__init__(parent)

        self.budget = budget
        self.on_success = on_success

        self.title("DENI | Budget Form")
        self.geometry("420x420")
        self.resizable(False, False)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)
        self.grab_set()

        self.create_form(current_month)

    # Build the form.
    def create_form(self, current_month):

        title = (
            "Edit Budget"
            if self.budget
            else "Create Budget"
        )

        ctk.CTkLabel(
            self,
            text=title,
            font=("Arial", 23, "bold"),
            text_color=config.COLORS["text"]
        ).pack(pady=(25, 20))

        # Category input.
        self.category_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Category"
        )

        self.category_entry.pack(pady=10)

        # Month input.
        self.month_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="YYYY-MM"
        )

        self.month_entry.pack(pady=10)

        self.month_entry.insert(0, current_month)

        # Budget amount input.
        self.limit_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Monthly limit (KES)"
        )

        self.limit_entry.pack(pady=10)

        # Fill fields when editing.
        if self.budget:

            self.category_entry.insert(
                0,
                self.budget["category"]
            )

            self.month_entry.delete(0, "end")

            self.month_entry.insert(
                0,
                self.budget["month"]
            )

            self.limit_entry.insert(
                0,
                str(self.budget["limit"])
            )

        # Status message.
        self.message_label = ctk.CTkLabel(
            self,
            text="",
            text_color=config.COLORS["danger"]
        )

        self.message_label.pack(pady=8)

        # Save button.
        ctk.CTkButton(
            self,
            text="Save Budget",
            width=300,
            height=42,
            command=self.save_budget
        ).pack(pady=10)

    # Save or update a budget.
    def save_budget(self):

        try:

            category = self.category_entry.get()
            month = self.month_entry.get()
            limit = self.limit_entry.get()

            if self.budget:

                update_budget(
                    self.budget["id"],
                    category,
                    month,
                    limit
                )

            else:

                create_budget(
                    category,
                    month,
                    limit
                )

            # Refresh the parent window.
            if self.on_success:
                self.on_success()

            self.destroy()

        except ValueError as error:

            self.message_label.configure(
                text=str(error)
            )

        except Exception as error:

            self.message_label.configure(
                text=f"Unexpected error: {error}"
            )
