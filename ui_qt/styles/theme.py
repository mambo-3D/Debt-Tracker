
# DENI Qt design system
#
# This module owns visual tokens and shared Qt widget styling.
# It contains no finance or database logic.

DARK_THEME = {
    "background": "#0F172A",
    "sidebar": "#111C30",
    "card": "#182438",
    "surface": "#1E2B40",
    "input": "#111C30",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "success": "#10B981",
    "danger": "#F87171",
    "warning": "#FBBF24",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "border": "#2B3A50",
    "selection": "#263F65",
}

LIGHT_THEME = {
    "background": "#F4F6FA",
    "sidebar": "#FFFFFF",
    "card": "#FFFFFF",
    "surface": "#F8FAFC",
    "input": "#FFFFFF",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "success": "#059669",
    "danger": "#DC2626",
    "warning": "#D97706",
    "text": "#172033",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "selection": "#DBEAFE",
}


def get_theme(appearance="Dark"):
    """Return an independent copy of the selected palette."""

    if appearance == "Light":
        return LIGHT_THEME.copy()

    return DARK_THEME.copy()


def build_stylesheet(theme):
    """Build the shared stylesheet for DENI's Qt interface."""

    return f"""
    QMainWindow {{
        background-color: {theme['background']};
    }}

    QWidget {{
        color: {theme['text']};
        font-family: "Noto Sans", "Segoe UI", Arial;
        font-size: 13px;
    }}

    QFrame#Sidebar {{
        background-color: {theme['sidebar']};
        border: none;
        border-right: 1px solid {theme['border']};
    }}

    QFrame#SummaryCard {{
        background-color: {theme['card']};
        border: 1px solid {theme['border']};
        border-radius: 10px;
    }}

    QLabel#PageTitle {{
        font-size: 25px;
        font-weight: 700;
    }}

    QLabel#PageSubtitle {{
        color: {theme['muted']};
        font-size: 13px;
    }}

    QPushButton {{
        background-color: {theme['surface']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
        padding: 8px 14px;
        min-height: 20px;
    }}

    QPushButton:hover {{
        border-color: {theme['primary']};
        background-color: {theme['selection']};
    }}

    QPushButton:pressed {{
        background-color: {theme['selection']};
    }}

    QPushButton:disabled {{
        color: {theme['muted']};
        background-color: {theme['background']};
        border-color: {theme['border']};
    }}

    QLineEdit,
    QComboBox,
    QDateEdit,
    QSpinBox,
    QDoubleSpinBox,
    QTextEdit {{
        background-color: {theme['input']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 5px;
        padding: 7px 9px;
        selection-background-color: {theme['primary']};
    }}

    QLineEdit:focus,
    QComboBox:focus,
    QDateEdit:focus,
    QSpinBox:focus,
    QDoubleSpinBox:focus,
    QTextEdit:focus {{
        border: 1px solid {theme['primary']};
    }}

    QTableWidget {{
        background-color: {theme['card']};
        alternate-background-color: {theme['surface']};
        color: {theme['text']};
        gridline-color: {theme['border']};
        border: 1px solid {theme['border']};
        border-radius: 7px;
        selection-background-color: {theme['selection']};
        selection-color: {theme['text']};
    }}

    QTableWidget::item {{
        padding: 7px;
        border-bottom: 1px solid {theme['border']};
    }}

    QHeaderView::section {{
        background-color: {theme['surface']};
        color: {theme['muted']};
        padding: 10px;
        border: none;
        border-bottom: 1px solid {theme['border']};
        font-weight: 600;
    }}

    QStatusBar {{
        background-color: {theme['sidebar']};
        color: {theme['muted']};
        border-top: 1px solid {theme['border']};
    }}

    QScrollBar:vertical {{
        background: {theme['background']};
        width: 9px;
        margin: 0;
    }}

    QScrollBar::handle:vertical {{
        background: {theme['border']};
        min-height: 25px;
        border-radius: 4px;
    }}

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    """
