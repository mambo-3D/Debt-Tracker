# Import CustomTkinter.
import customtkinter as ctk

# Import message boxes.
from tkinter import messagebox

# Import application configuration.
import config

# Import savings engine functions.
from core.savings import (
    add_savings_goal,
    get_savings_goals,
    get_savings_summary,
    record_contribution,
    get_contributions
)


# ============================================================
# SAVINGS MANAGER WINDOW
# ============================================================

class SavingsManager(ctk.CTkToplevel):

    # Initialize the savings window.
    def __init__(self, parent, on_data_change=None):

        super().__init__(parent)

        self.title("DENI | Savings Management")
        self.geometry("1050x720")
        self.minsize(850, 600)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)

        # Store the optional dashboard refresh callback.
        self.on_data_change = on_data_change

        # Build the interface.
        self.create_interface()

        # Load savings information.
        self.refresh_savings()

    # --------------------------------------------------------
    # BUILD MAIN INTERFACE
    # --------------------------------------------------------

    def create_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Page heading.
        ctk.CTkLabel(
            self,
            text="Savings Management",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["text"]
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=25,
            pady=(25, 5)
        )

        # Page description.
        ctk.CTkLabel(
            self,
            text="Track your savings goals and record contributions.",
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

        # Create goal button.
        ctk.CTkButton(
            toolbar,
            text="+ Create Savings Goal",
            height=40,
            command=self.open_goal_form
        ).pack(side="left")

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

        # Savings summary cards.
        self.total_target_label = self.create_summary_card(
            "TOTAL TARGET",
            0
        )

        self.total_saved_label = self.create_summary_card(
            "TOTAL SAVED",
            1
        )

        self.remaining_label = self.create_summary_card(
            "REMAINING",
            2
        )

        # Scrollable savings goals list.
        self.goal_list = ctk.CTkScrollableFrame(
            self,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        self.goal_list.grid(
            row=4,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 20)
        )

        self.grid_rowconfigure(4, weight=1)

    # --------------------------------------------------------
    # SUMMARY CARDS
    # --------------------------------------------------------

    def create_summary_card(self, title, column):

        # Create the card container.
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

        # Display the card title.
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

        # Display the card amount.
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

    # --------------------------------------------------------
    # REFRESH SAVINGS INFORMATION
    # --------------------------------------------------------

    def refresh_savings(self):

        # Retrieve all savings goals.
        goals = get_savings_goals()

        # Retrieve overall savings statistics.
        summary = get_savings_summary()

        # Update summary cards.
        self.total_target_label.configure(
            text=f"KES {summary['total_target']:,.2f}"
        )

        self.total_saved_label.configure(
            text=f"KES {summary['total_saved']:,.2f}"
        )

        self.remaining_label.configure(
            text=f"KES {summary['total_remaining']:,.2f}"
        )

        # Rebuild the savings goal list.
        self.display_goals(goals)

        # Refresh the main dashboard when a callback exists.
        if self.on_data_change:
            self.on_data_change()

    # --------------------------------------------------------
    # DISPLAY SAVINGS GOALS
    # --------------------------------------------------------

    def display_goals(self, goals):

        # Remove previously displayed goal cards.
        for widget in self.goal_list.winfo_children():
            widget.destroy()

        # Display an empty state when no goals exist.
        if not goals:

            ctk.CTkLabel(
                self.goal_list,
                text="No savings goals yet. Create your first goal!",
                font=("Arial", 14),
                text_color=config.COLORS["muted"]
            ).pack(pady=40)

            return

        # Display each savings goal.
        for goal in goals:

            self.create_goal_card(goal)

    # --------------------------------------------------------
    # CREATE INDIVIDUAL SAVINGS GOAL CARD
    # --------------------------------------------------------

    def create_goal_card(self, goal):

        # Card container.
        card = ctk.CTkFrame(
            self.goal_list,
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

        # Goal name.
        ctk.CTkLabel(
            header,
            text=goal["name"],
            font=("Arial", 14, "bold"),
            text_color=config.COLORS["text"]
        ).pack(side="left")

        # Determine goal status.
        if goal["status"] == "completed":

            status_text = "COMPLETED"
            status_color = config.COLORS["success"]

        else:

            status_text = "ACTIVE"
            status_color = "#F59E0B"

        # Display goal status.
        ctk.CTkLabel(
            header,
            text=status_text,
            font=("Arial", 10, "bold"),
            text_color=status_color
        ).pack(side="right")

        # Display saved amount and target.
        ctk.CTkLabel(
            card,
            text=(
                f"KES {goal['current']:,.2f}"
                f" / KES {goal['target']:,.2f}"
            ),
            font=("Arial", 13),
            text_color=config.COLORS["text"]
        ).pack(
            anchor="w",
            padx=15,
            pady=5
        )

        # Convert percentage into a progress value.
        # The visual bar cannot exceed 100%.
        progress = max(
            0,
            min(float(goal["progress_percent"]) / 100, 1)
        )

        # Create the progress bar.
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

        # Display progress percentage and remaining amount.
        ctk.CTkLabel(
            card,
            text=(
                f"Progress: {goal['progress_percent']:.1f}%"
                f"    |    Remaining: "
                f"KES {goal['remaining']:,.2f}"
            ),
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            padx=15,
            pady=(0, 5)
        )

        # Display target date when available.
        if goal["target_date"]:

            ctk.CTkLabel(
                card,
                text=f"Target date: {goal['target_date']}",
                font=("Arial", 11),
                text_color=config.COLORS["muted"]
            ).pack(
                anchor="w",
                padx=15,
                pady=(0, 5)
            )

        # Action buttons.
        actions = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        actions.pack(
            anchor="e",
            padx=10,
            pady=(5, 10)
        )

        # Add contribution button.
        ctk.CTkButton(
            actions,
            text="Add Contribution",
            width=130,
            height=30,
            command=lambda item=goal:
                self.open_contribution_form(item)
        ).pack(
            side="left",
            padx=5
        )

        # View contribution history button.
        ctk.CTkButton(
            actions,
            text="History",
            width=80,
            height=30,
            fg_color=config.COLORS["card"],
            command=lambda item=goal:
                self.open_contribution_history(item)
        ).pack(
            side="left",
            padx=5
        )

    # --------------------------------------------------------
    # OPEN FORMS
    # --------------------------------------------------------

    def open_goal_form(self):

        SavingsGoalForm(
            self,
            on_success=self.refresh_savings
        )

    def open_contribution_form(self, goal):

        ContributionForm(
            self,
            goal,
            on_success=self.refresh_savings
        )

    def open_contribution_history(self, goal):

        ContributionHistory(
            self,
            goal
        )


# ============================================================
# SAVINGS GOAL FORM
# ============================================================

class SavingsGoalForm(ctk.CTkToplevel):

    def __init__(self, parent, on_success=None):

        super().__init__(parent)

        self.on_success = on_success

        self.title("DENI | Create Savings Goal")
        self.geometry("420x430")
        self.resizable(False, False)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)
        self.grab_set()

        self.create_form()

    # Build the goal form.
    def create_form(self):

        ctk.CTkLabel(
            self,
            text="Create Savings Goal",
            font=("Arial", 23, "bold"),
            text_color=config.COLORS["text"]
        ).pack(pady=(25, 20))

        # Goal name input.
        self.name_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Goal name"
        )

        self.name_entry.pack(pady=10)

        # Target amount input.
        self.target_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Target amount (KES)"
        )

        self.target_entry.pack(pady=10)

        # Optional target date input.
        self.date_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Target date (YYYY-MM-DD)"
        )

        self.date_entry.pack(pady=10)

        # Error message label.
        self.message_label = ctk.CTkLabel(
            self,
            text="",
            text_color=config.COLORS["danger"]
        )

        self.message_label.pack(pady=8)

        # Save button.
        ctk.CTkButton(
            self,
            text="Create Goal",
            width=300,
            height=42,
            command=self.save_goal
        ).pack(pady=10)

    # Save a new savings goal.
    def save_goal(self):

        try:

            # Read values from the form.
            name = self.name_entry.get().strip()
            target = self.target_entry.get().strip()
            target_date = self.date_entry.get().strip()

            # Convert an empty date into None.
            if not target_date:
                target_date = None

            # Create the goal through the savings engine.
            add_savings_goal(
                name,
                target,
                target_date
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


# ============================================================
# CONTRIBUTION FORM
# ============================================================

class ContributionForm(ctk.CTkToplevel):

    def __init__(self, parent, goal, on_success=None):

        super().__init__(parent)

        self.goal = goal
        self.on_success = on_success

        self.title("DENI | Add Contribution")
        self.geometry("420x470")
        self.resizable(False, False)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)
        self.grab_set()

        self.create_form()

    # Build the contribution form.
    def create_form(self):

        ctk.CTkLabel(
            self,
            text="Add Contribution",
            font=("Arial", 23, "bold"),
            text_color=config.COLORS["text"]
        ).pack(pady=(25, 10))

        # Display selected goal.
        ctk.CTkLabel(
            self,
            text=f"Goal: {self.goal['name']}",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        ).pack(pady=5)

        # Display current savings balance.
        ctk.CTkLabel(
            self,
            text=f"Current saved: KES {self.goal['current']:,.2f}",
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        ).pack(pady=5)

        # Contribution amount input.
        self.amount_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Contribution amount (KES)"
        )

        self.amount_entry.pack(pady=10)

        # Optional contribution date.
        self.date_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Date (YYYY-MM-DD)"
        )

        self.date_entry.pack(pady=10)

        # Optional contribution note.
        self.note_entry = ctk.CTkEntry(
            self,
            width=300,
            height=42,
            placeholder_text="Note (optional)"
        )

        self.note_entry.pack(pady=10)

        # Error message label.
        self.message_label = ctk.CTkLabel(
            self,
            text="",
            text_color=config.COLORS["danger"]
        )

        self.message_label.pack(pady=8)

        # Save contribution button.
        ctk.CTkButton(
            self,
            text="Save Contribution",
            width=300,
            height=42,
            command=self.save_contribution
        ).pack(pady=10)

    # Record a contribution.
    def save_contribution(self):

        try:

            # Read form values.
            amount = self.amount_entry.get().strip()
            contribution_date = self.date_entry.get().strip()
            note = self.note_entry.get()

            # Convert an empty date into None.
            if not contribution_date:
                contribution_date = None

            # Record the contribution through the engine.
            record_contribution(
                self.goal["id"],
                amount,
                contribution_date,
                note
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


# ============================================================
# CONTRIBUTION HISTORY WINDOW
# ============================================================

class ContributionHistory(ctk.CTkToplevel):

    def __init__(self, parent, goal):

        super().__init__(parent)

        self.goal = goal

        self.title("DENI | Contribution History")
        self.geometry("750x600")
        self.minsize(600, 450)

        self.configure(
            fg_color=config.COLORS["background"]
        )

        self.transient(parent)

        self.create_interface()

        self.refresh_history()

    # Build the history window.
    def create_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Window heading.
        ctk.CTkLabel(
            self,
            text="Contribution History",
            font=("Arial", 25, "bold"),
            text_color=config.COLORS["text"]
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=25,
            pady=(25, 5)
        )

        # Selected goal.
        ctk.CTkLabel(
            self,
            text=f"Goal: {self.goal['name']}",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=25,
            pady=(0, 20)
        )

        # Scrollable contribution history.
        self.history_list = ctk.CTkScrollableFrame(
            self,
            fg_color=config.COLORS["card"],
            corner_radius=12
        )

        self.history_list.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 20)
        )

    # Load contribution history.
    def refresh_history(self):

        contributions = get_contributions(
            self.goal["id"]
        )

        # Remove previous history records.
        for widget in self.history_list.winfo_children():
            widget.destroy()

        # Display an empty state.
        if not contributions:

            ctk.CTkLabel(
                self.history_list,
                text="No contributions recorded yet.",
                font=("Arial", 14),
                text_color=config.COLORS["muted"]
            ).pack(pady=40)

            return

        # Display each contribution.
        for contribution in contributions:

            self.create_history_card(contribution)

    # Create an individual contribution record.
    def create_history_card(self, contribution):

        card = ctk.CTkFrame(
            self.history_list,
            fg_color=config.COLORS["background"],
            corner_radius=10
        )

        card.pack(
            fill="x",
            padx=10,
            pady=7
        )

        # Contribution amount.
        ctk.CTkLabel(
            card,
            text=f"KES {contribution['amount']:,.2f}",
            font=("Arial", 16, "bold"),
            text_color=config.COLORS["success"]
        ).pack(
            anchor="w",
            padx=15,
            pady=(12, 3)
        )

        # Contribution date.
        ctk.CTkLabel(
            card,
            text=f"Date: {contribution['contribution_date']}",
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            padx=15,
            pady=3
        )

        # Optional contribution note.
        if contribution["note"]:

            ctk.CTkLabel(
                card,
                text=f"Note: {contribution['note']}",
                font=("Arial", 11),
                text_color=config.COLORS["text"]
            ).pack(
                anchor="w",
                padx=15,
                pady=(3, 12)
            )

        else:

            ctk.CTkLabel(
                card,
                text="No note",
                font=("Arial", 11),
                text_color=config.COLORS["muted"]
            ).pack(
                anchor="w",
                padx=15,
                pady=(3, 12)
            )
