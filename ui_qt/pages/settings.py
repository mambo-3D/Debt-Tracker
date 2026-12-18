
"""DENI settings page for the PySide6 application.

Settings are persisted through core.settings.
Database backups are handled by core.database_backup.
No CustomTkinter dependencies belong here.
"""

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QFrame,
    QMessageBox,
    QApplication,
)

import config

from core.settings import get_all_settings, save_setting
from core.database_backup import create_database_backup


class SettingsSection(QFrame):
    """Reusable card container for a settings group."""

    def __init__(self, title, description, theme, parent=None):
        super().__init__(parent)

        self.setObjectName("SummaryCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(9)

        heading = QLabel(title)
        heading.setStyleSheet("font-size: 17px; font-weight: 800;")

        detail = QLabel(description)
        detail.setObjectName("PageSubtitle")
        detail.setWordWrap(True)

        layout.addWidget(heading)
        layout.addWidget(detail)

        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(12)

        layout.addLayout(self.content_layout)


class SettingsPage(QWidget):
    """Application preferences, backups, and information."""

    def __init__(self, theme, on_appearance_change=None):
        super().__init__()

        self.theme = theme
        self.on_appearance_change = on_appearance_change

        self.settings = get_all_settings()

        self.build_interface()

    def build_interface(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(30, 26, 30, 26)
        outer.setSpacing(18)

        title = QLabel("Settings")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Configure DENI, manage your data, and customise your workspace."
        )
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)

        outer.addWidget(title)
        outer.addWidget(subtitle)

        # Scrollable settings content.
        from PySide6.QtWidgets import QScrollArea

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(2, 8, 8, 8)
        content_layout.setSpacing(15)

        content_layout.addWidget(self.build_appearance_section())
        content_layout.addWidget(self.build_date_section())
        content_layout.addWidget(self.build_database_section())
        content_layout.addWidget(self.build_about_section())
        content_layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll)

    def build_appearance_section(self):
        section = SettingsSection(
            "Appearance",
            "Choose the visual theme used by DENI.",
            self.theme,
        )

        row = QHBoxLayout()

        label = QLabel("Application theme")

        self.appearance_combo = QComboBox()
        self.appearance_combo.addItems(["Dark", "Light"])

        current = self.settings.get("appearance", "Dark")

        # The current Qt theme engine supports Dark and Light.
        # A legacy System preference is displayed as Dark until
        # system-palette support is implemented.
        if current not in ("Dark", "Light"):
            current = "Dark"

        self.appearance_combo.setCurrentText(current)

        apply_button = QPushButton("Apply Theme")
        apply_button.setObjectName("PrimaryButton")
        apply_button.clicked.connect(self.change_appearance)

        row.addWidget(label)
        row.addStretch()
        row.addWidget(self.appearance_combo)
        row.addWidget(apply_button)

        section.content_layout.addLayout(row)

        note = QLabel(
            "Changing the theme saves your preference. "
            "Restart DENI to apply it across the entire application."
        )
        note.setObjectName("PageSubtitle")
        note.setWordWrap(True)

        section.content_layout.addWidget(note)

        return section

    def build_date_section(self):
        section = SettingsSection(
            "Date Format",
            "Choose how dates should be displayed in DENI.",
            self.theme,
        )

        row = QHBoxLayout()

        label = QLabel("Preferred date format")

        self.date_combo = QComboBox()
        self.date_combo.addItems([
            "YYYY-MM-DD",
            "DD/MM/YYYY",
        ])

        current = self.settings.get("date_format", "YYYY-MM-DD")

        if current not in ("YYYY-MM-DD", "DD/MM/YYYY"):
            current = "YYYY-MM-DD"

        self.date_combo.setCurrentText(current)

        save_button = QPushButton("Save Format")
        save_button.setObjectName("PrimaryButton")
        save_button.clicked.connect(self.save_date_format)

        row.addWidget(label)
        row.addStretch()
        row.addWidget(self.date_combo)
        row.addWidget(save_button)

        section.content_layout.addLayout(row)

        note = QLabel(
            "The preference is saved. Application-wide date display "
            "integration is a separate remaining task."
        )
        note.setObjectName("PageSubtitle")
        note.setWordWrap(True)

        section.content_layout.addWidget(note)

        return section

    def build_database_section(self):
        section = SettingsSection(
            "Database & Backups",
            "Protect your financial records by creating regular backups.",
            self.theme,
        )

        database_path = Path(config.DATABASE_PATH)

        path_label = QLabel("Current database")
        path_label.setStyleSheet("font-weight: 700;")

        path_value = QLabel(str(database_path))
        path_value.setWordWrap(True)
        path_value.setTextInteractionFlags(
            path_value.textInteractionFlags()
            | path_value.textInteractionFlags().TextSelectableByMouse
        )
        path_value.setStyleSheet(
            f"color: {self.theme['muted']};"
        )

        section.content_layout.addWidget(path_label)
        section.content_layout.addWidget(path_value)

        buttons = QHBoxLayout()

        backup_button = QPushButton("Create Database Backup")
        backup_button.setObjectName("PrimaryButton")
        backup_button.clicked.connect(self.create_backup)

        folder_button = QPushButton("Open Database Folder")
        folder_button.setObjectName("QuietButton")
        folder_button.clicked.connect(self.open_database_folder)

        buttons.addWidget(backup_button)
        buttons.addWidget(folder_button)
        buttons.addStretch()

        section.content_layout.addLayout(buttons)

        return section

    def build_about_section(self):
        section = SettingsSection(
            "About DENI",
            "Your personal finance management application.",
            self.theme,
        )

        app_name = QLabel(config.APP_NAME)
        app_name.setStyleSheet(
            f"font-size: 24px; font-weight: 900; "
            f"color: {self.theme['primary']};"
        )

        version = QLabel(f"Version {config.APP_VERSION}")
        version.setObjectName("PageSubtitle")

        technology = QLabel(
            "Built with Python, PySide6, and SQLite."
        )
        technology.setObjectName("PageSubtitle")

        section.content_layout.addWidget(app_name)
        section.content_layout.addWidget(version)
        section.content_layout.addWidget(technology)

        return section

    def change_appearance(self):
        selected = self.appearance_combo.currentText()

        try:
            save_setting("appearance", selected)
            self.settings["appearance"] = selected

        except Exception as error:
            QMessageBox.critical(
                self,
                "Settings Error",
                f"Could not save appearance:\n{error}",
            )
            return

        QMessageBox.information(
            self,
            "Appearance Saved",
            "Your theme preference has been saved.\n"
            "Restart DENI to apply it everywhere.",
        )

        if self.on_appearance_change:
            self.on_appearance_change(selected)

    def save_date_format(self):
        selected = self.date_combo.currentText()

        try:
            save_setting("date_format", selected)
            self.settings["date_format"] = selected

        except Exception as error:
            QMessageBox.critical(
                self,
                "Settings Error",
                f"Could not save date format:\n{error}",
            )
            return

        QMessageBox.information(
            self,
            "Date Format Saved",
            "Your date format preference has been saved.",
        )

    def create_backup(self):
        answer = QMessageBox.question(
            self,
            "Create Database Backup",
            "Create a backup of your DENI financial database?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            backup_path = create_database_backup()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Backup Failed",
                f"Could not create database backup:\n{error}",
            )
            return

        QMessageBox.information(
            self,
            "Backup Created",
            f"Your backup was created successfully:\n\n{backup_path}",
        )

    def open_database_folder(self):
        folder = Path(config.DATABASE_PATH).parent

        try:
            opened = QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(folder.resolve()))
            )

            if not opened:
                raise RuntimeError("The file manager could not open the folder.")

        except Exception as error:
            QMessageBox.warning(
                self,
                "Could Not Open Folder",
                str(error),
            )
