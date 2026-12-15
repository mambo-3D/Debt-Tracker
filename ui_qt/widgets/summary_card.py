
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel


class SummaryCard(QFrame):
    """Reusable financial summary card."""

    def __init__(self, title, accent_color, theme):
        super().__init__()

        self.theme = theme

        # Give this frame a unique Qt object name.
        self.setObjectName("SummaryCard")

        # Create the card layout.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        # Card heading.
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            f"color: {theme['muted']}; font-size: 11px;"
            "font-weight: bold;"
        )

        # Financial amount.
        self.amount_label = QLabel("KES 0.00")
        self.amount_label.setStyleSheet(
            f"color: {accent_color}; font-size: 23px;"
            "font-weight: bold;"
        )

        layout.addWidget(self.title_label)
        layout.addWidget(self.amount_label)

        # Card appearance.
        self.setStyleSheet(
            f"""
            QFrame#SummaryCard {{
                background-color: {theme['card']};
                border: 1px solid {theme['border']};
                border-radius: 12px;
            }}
            """
        )

    def set_amount(self, amount):
        """Update the amount displayed on this card."""

        self.amount_label.setText(amount)

