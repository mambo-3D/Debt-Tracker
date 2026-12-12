# Import CustomTkinter.
import customtkinter as ctk

# Import message boxes.
from tkinter import messagebox

# Import application configuration.
import config

# Import settings engine functions.
from core.settings import (
    get_all_settings,
    save_setting
)

# Import database backup function.
from core.database_backup import create_database_backup


# Import the centralized theme manager.
from core.theme_manager import apply_theme

# ============================================================
# SETTINGS WINDOW
# ============================================================

class SettingsWindow(ctk.CTkToplevel):

    # Initialize the settings window.
    def __init__(self, parent):

        super().__init__(parent)

        # Configure window title.
        self.title("DENI | Settings")

        # Set window dimensions.
        self.geometry("850x720")

        # Set minimum window dimensions.
        self.minsize(650, 600)

        # Apply application background.
        self.configure(
            fg_color=config.COLORS["background"]
        )

        # Keep the settings window associated with its parent.
        self.transient(parent)

        # Load saved preferences.
        self.settings = get_all_settings()

        # Build the interface.
        self.create_interface()

    # --------------------------------------------------------
    # BUILD INTERFACE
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
            padx=15,
            pady=15
        )

        # Configure the main column.
        self.page.grid_columnconfigure(
            0,
            weight=1
        )

        # Page heading.
        ctk.CTkLabel(
            self.page,
            text="Settings",
            font=("Arial", 28, "bold"),
            text_color=config.COLORS["text"]
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=10,
            pady=(10, 5)
        )

        # Page description.
        ctk.CTkLabel(
            self.page,
            text="Manage your DENI application preferences and data.",
            font=("Arial", 13),
            text_color=config.COLORS["muted"]
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=10,
            pady=(0, 20)
        )

        # Build individual settings sections.
        self.create_appearance_section()
        self.create_date_section()
        self.create_database_section()
        self.create_about_section()

    # --------------------------------------------------------
    # REUSABLE SECTION CONTAINER
    # --------------------------------------------------------

    def create_section(self, title, row, description=None):

        # Create a section card.
        section = ctk.CTkFrame(
            self.page,
            fg_color=config.COLORS["card"],
            corner_radius=12,
            border_width=1,
            border_color=config.COLORS["border"]
        )

        section.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=10,
            pady=8
        )

        # Section heading.
        ctk.CTkLabel(
            section,
            text=title,
            font=("Arial", 17, "bold"),
            text_color=config.COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 8)
        )

        # Optional section description.
        if description:

            ctk.CTkLabel(
                section,
                text=description,
                font=("Arial", 12),
                text_color=config.COLORS["muted"],
                wraplength=650,
                justify="left"
            ).pack(
                anchor="w",
                padx=20,
                pady=(0, 12)
            )

        return section

    # --------------------------------------------------------
    # APPEARANCE SETTINGS
    # --------------------------------------------------------

    def create_appearance_section(self):

        # Create appearance section.
        section = self.create_section(
            "Appearance",
            2,
            "Choose how DENI looks on your desktop."
        )

        # Create a row for the appearance controls.
        controls = ctk.CTkFrame(
            section,
            fg_color="transparent"
        )

        controls.pack(
            fill="x",
            padx=20,
            pady=(0, 18)
        )

        # Appearance label.
        ctk.CTkLabel(
            controls,
            text="Appearance mode",
            text_color=config.COLORS["text"]
        ).pack(
            side="left"
        )

        # Appearance selector.
        self.appearance_option = ctk.CTkOptionMenu(
            controls,
            values=["Dark", "Light", "System"],
            width=150,
            command=self.change_appearance
        )

        self.appearance_option.pack(
            side="right"
        )

        # Display saved appearance.
        self.appearance_option.set(
            self.settings["appearance"]
        )

    def change_appearance(self, selected_value):

        try:

            # Apply the selected theme and update the colour palette.
            apply_theme(selected_value)

            # Save the selected preference.
            save_setting(
                "appearance",
                selected_value
            )

            # Update local settings.
            self.settings["appearance"] = selected_value

            # Inform the application that its theme has changed.
            if hasattr(self.master, "refresh_theme"):
                self.master.refresh_theme()

        except Exception as error:

            messagebox.showerror(
                "Settings Error",
                f"Unable to apply appearance:\n{error}",
                parent=self
            )
    # --------------------------------------------------------
    # DATE FORMAT SETTINGS
    # --------------------------------------------------------

    def create_date_section(self):

        # Create date settings section.
        section = self.create_section(
            "Date Format",
            3,
            "Choose your preferred date display format."
        )

        # Create controls container.
        controls = ctk.CTkFrame(
            section,
            fg_color="transparent"
        )

        controls.pack(
            fill="x",
            padx=20,
            pady=(0, 18)
        )

        # Date format label.
        ctk.CTkLabel(
            controls,
            text="Date format",
            text_color=config.COLORS["text"]
        ).pack(
            side="left"
        )

        # Date format selector.
        self.date_option = ctk.CTkOptionMenu(
            controls,
            values=[
                "YYYY-MM-DD",
                "DD/MM/YYYY"
            ],
            width=150,
            command=self.change_date_format
        )

        self.date_option.pack(
            side="right"
        )

        # Display saved date format.
        self.date_option.set(
            self.settings["date_format"]
        )

        # Explain current implementation status.
        ctk.CTkLabel(
            section,
            text=(
                "Preference is saved. Full integration across "
                "all screens is still pending."
            ),
            font=("Arial", 11),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

    def change_date_format(self, selected_value):

        try:

            # Save the selected date format.
            save_setting(
                "date_format",
                selected_value
            )

            # Update local settings.
            self.settings["date_format"] = selected_value

            messagebox.showinfo(
                "Date Format Saved",
                "Your date format preference has been saved.\n"
                "Full application-wide integration is pending.",
                parent=self
            )

        except Exception as error:

            messagebox.showerror(
                "Settings Error",
                f"Unable to save date format:\n{error}",
                parent=self
            )

    # --------------------------------------------------------
    # DATABASE SETTINGS
    # --------------------------------------------------------

    def create_database_section(self):

        # Create database section.
        section = self.create_section(
            "Database & Backups",
            4,
            "Manage your financial data and create database backups."
        )

        # Display database location.
        ctk.CTkLabel(
            section,
            text="Database location:",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS["text"]
        ).pack(
            anchor="w",
            padx=20
        )

        # Show database path.
        ctk.CTkLabel(
            section,
            text=str(config.DATABASE_PATH),
            font=("Arial", 11),
            text_color=config.COLORS["muted"],
            wraplength=650,
            justify="left"
        ).pack(
            anchor="w",
            padx=20,
            pady=(5, 15)
        )

        # Backup controls.
        controls = ctk.CTkFrame(
            section,
            fg_color="transparent"
        )

        controls.pack(
            fill="x",
            padx=20,
            pady=(0, 18)
        )

        # Create backup button.
        ctk.CTkButton(
            controls,
            text="Create Database Backup",
            height=38,
            command=self.backup_database
        ).pack(
            side="left"
        )

    def backup_database(self):

        # Ask for confirmation before creating a backup.
        confirm = messagebox.askyesno(
            "Create Backup",
            "Create a backup of your DENI database?",
            parent=self
        )

        if not confirm:
            return

        try:

            # Create the backup.
            backup_path = create_database_backup()

            # Display the backup location.
            messagebox.showinfo(
                "Backup Successful",
                f"Your database backup was created successfully.\n\n"
                f"Location:\n{backup_path}",
                parent=self
            )

        except Exception as error:

            # Report backup failure.
            messagebox.showerror(
                "Backup Failed",
                f"Unable to create database backup:\n{error}",
                parent=self
            )

    # --------------------------------------------------------
    # ABOUT DENI
    # --------------------------------------------------------

    def create_about_section(self):

        # Create about section.
        section = self.create_section(
            "About DENI",
            5,
            "Your personal finance management application."
        )

        # Application name.
        ctk.CTkLabel(
            section,
            text=config.APP_NAME,
            font=("Arial", 23, "bold"),
            text_color=config.COLORS["primary"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 5)
        )

        # Application version.
        ctk.CTkLabel(
            section,
            text=f"Version {config.APP_VERSION}",
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 5)
        )

        # Application description.
        ctk.CTkLabel(
            section,
            text="Built with Python, CustomTkinter and SQLite.",
            font=("Arial", 12),
            text_color=config.COLORS["muted"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 18)
        )
