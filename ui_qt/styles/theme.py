
# DENI Qt Design System
# Central location for application colours and widget styling.
# No finance or database logic belongs here.

DARK_THEME = {
    "background": "#0B1423",
    "sidebar": "#101E31",
    "card": "#142238",
    "surface": "#1B2B42",
    "input": "#101E31",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "success": "#34D399",
    "danger": "#FB7185",
    "warning": "#FBBF24",
    "text": "#F1F5F9",
    "muted": "#91A4BC",
    "border": "#263850",
    "selection": "#1D3C67",
}

LIGHT_THEME = {
    "background": "#F3F6FB",
    "sidebar": "#FFFFFF",
    "card": "#FFFFFF",
    "surface": "#F1F5F9",
    "input": "#FFFFFF",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "success": "#059669",
    "danger": "#E11D48",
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
    """Build the shared DENI application stylesheet."""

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

    QFrame#TopBar {{
        background-color: {theme['background']};
        border: none;
        border-bottom: 1px solid {theme['border']};
    }}

    QLabel#Brand {{
        color: {theme['primary']};
        font-size: 29px;
        font-weight: 800;
        letter-spacing: 1px;
    }}

    QLabel#BrandSubtitle {{
        color: {theme['muted']};
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 1px;
    }}

    QLabel#SectionLabel {{
        color: {theme['muted']};
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
    }}

    QLabel#TopBarLabel {{
        color: {theme['muted']};
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1px;
    }}

    QLabel#StatusPill {{
        background-color: {theme['surface']};
        color: {theme['success']};
        border: 1px solid {theme['border']};
        border-radius: 12px;
        padding: 6px 12px;
        font-size: 11px;
        font-weight: 600;
    }}

    QPushButton#NavButton {{
        background-color: transparent;
        color: {theme['muted']};
        border: none;
        border-radius: 8px;
        text-align: left;
        padding: 11px 13px;
        min-height: 22px;
        font-weight: 500;
    }}

    QPushButton#NavButton:hover {{
        background-color: {theme['surface']};
        color: {theme['text']};
    }}

    QPushButton#NavButton:checked {{
        background-color: {theme['selection']};
        color: {theme['text']};
        border-left: 3px solid {theme['primary']};
        font-weight: 700;
    }}

    QPushButton#NavButton:disabled {{
        color: {theme['muted']};
        background-color: transparent;
    }}

    QPushButton#PrimaryButton {{
        background-color: {theme['primary']};
        color: #FFFFFF;
        border: none;
        border-radius: 7px;
        padding: 9px 16px;
        font-weight: 600;
    }}

    QPushButton#PrimaryButton:hover {{
        background-color: {theme['primary_hover']};
    }}

    QPushButton#QuietButton {{
        background-color: {theme['surface']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 7px;
        padding: 8px 14px;
    }}

    QPushButton#QuietButton:hover {{
        border-color: {theme['primary']};
    }}

    QFrame#SummaryCard {{
        background-color: {theme['card']};
        border: 1px solid {theme['border']};
        border-radius: 11px;
    }}

    QLabel#PageTitle {{
        font-size: 27px;
        font-weight: 800;
    }}

    QLabel#PageSubtitle {{
        color: {theme['muted']};
        font-size: 13px;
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
        border-radius: 7px;
        padding: 8px 10px;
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
        border-radius: 9px;
        selection-background-color: {theme['selection']};
        selection-color: {theme['text']};
    }}

    QTableWidget::item {{
        padding: 9px;
        border-bottom: 1px solid {theme['border']};
    }}

    QHeaderView::section {{
        background-color: {theme['surface']};
        color: {theme['muted']};
        padding: 11px;
        border: none;
        border-bottom: 1px solid {theme['border']};
        font-weight: 700;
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
