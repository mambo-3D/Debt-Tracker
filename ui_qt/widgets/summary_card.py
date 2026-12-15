
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
)


class SummaryCard(QFrame):
    """Reusable financial metric card."""

    def __init__(
        self,
        title,
        accent_color,
        theme,
        symbol="●",
        description="Financial overview",
    ):
        super().__init__()

        self.theme = theme
        self.accent_color = accent_color

        self.setObjectName("SummaryCard")
        self.setMinimumHeight(142)

        # Give each card its own accent colour.
        self.setStyleSheet(
            f"""
            QFrame#SummaryCard {{
                background-color: {theme['card']};
                border: 1px solid {theme['border']};
                border-left: 4px solid {accent_color};
                border-radius: 10px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(17, 14, 17, 14)
        layout.setSpacing(10)

        # --------------------------------------
        # TOP ROW: SYMBOL AND METRIC TITLE
        # --------------------------------------

        top_row = QHBoxLayout()

        self.symbol_label = QLabel(symbol)
        self.symbol_label.setStyleSheet(
            f"""
            color: {accent_color};
            font-size: 19px;
            font-weight: bold;
            """
        )

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            f"""
            color: {theme['muted']};
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1px;
            """
        )

        top_row.addWidget(self.symbol_label)
        top_row.addWidget(self.title_label)
        top_row.addStretch()

        layout.addLayout(top_row)

        # --------------------------------------
        # FINANCIAL VALUE
        # --------------------------------------

        self.amount_label = QLabel("KES 0.00")
        self.amount_label.setStyleSheet(
            f"""
            color: {theme['text']};
            font-size: 23px;
            font-weight: 800;
            """
        )

        self.amount_label.setMinimumWidth(0)

        layout.addWidget(self.amount_label)

        # --------------------------------------
        # CONTEXT
        # --------------------------------------

        self.description_label = QLabel(description)
        self.description_label.setStyleSheet(
            f"""
            color: {theme['muted']};
            font-size: 11px;
            """
        )

        layout.addWidget(self.description_label)
        layout.addStretch()

    def set_amount(self, amount):
        """Update the displayed financial value."""
        self.amount_label.setText(str(amount))

    def set_description(self, description):
        """Update the supporting description."""
        self.description_label.setText(description)
