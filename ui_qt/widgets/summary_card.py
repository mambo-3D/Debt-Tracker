
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel


class SummaryCard(QFrame):
    """Reusable financial metric card."""

    def __init__(self, title, accent_color, theme):
        super().__init__()

        self.theme = theme

        self.setObjectName("SummaryCard")
        self.setMinimumHeight(112)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(9)

        # Metric label
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(
            f"""
            color: {theme['muted']};
            font-size: 11px;
            font-weight: 600;
            """
        )

        # Metric value
        self.amount_label = QLabel("KES 0.00")
        self.amount_label.setStyleSheet(
            f"""
            color: {accent_color};
            font-size: 22px;
            font-weight: 700;
            """
        )

        self.amount_label.setMinimumWidth(0)

        layout.addWidget(self.title_label)
        layout.addWidget(self.amount_label)
        layout.addStretch()

    def set_amount(self, amount):
        """Update the displayed financial value."""

        self.amount_label.setText(str(amount))
