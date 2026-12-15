
# DENI Qt theme definitions.
# This module is independent of CustomTkinter.

DARK_THEME = {
    "background": "#0B1120",
    "sidebar": "#111827",
    "card": "#172235",
    "primary": "#38BDF8",
    "success": "#34D399",
    "danger": "#FB7185",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "border": "#263449",
}

LIGHT_THEME = {
    "background": "#F1F5F9",
    "sidebar": "#E2E8F0",
    "card": "#FFFFFF",
    "primary": "#0284C7",
    "success": "#059669",
    "danger": "#E11D48",
    "text": "#0F172A",
    "muted": "#64748B",
    "border": "#CBD5E1",
}


def get_theme(appearance="Dark"):
    """Return the colour palette for the selected appearance."""

    if appearance == "Light":
        return LIGHT_THEME.copy()

    # System currently uses the dark palette as a predictable fallback.
    # We can add automatic OS theme detection later.
    return DARK_THEME.copy()


def build_stylesheet(theme):
    """Build the global Qt stylesheet from the selected palette."""

    return f"""
    QMainWindow, QWidget {{
        background-color: {theme['background']};
        color: {theme['text']};
        font-family: "Arial";
        font-size: 13px;
    }}

    QFrame#Sidebar {{
        background-color: {theme['sidebar']};
        border: none;
    }}

    QPushButton {{
        background-color: {theme['card']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 8px;
        padding: 9px 14px;
    }}

    QPushButton:hover {{
        border-color: {theme['primary']};
    }}

    QPushButton:disabled {{
        color: {theme['muted']};
        background-color: {theme['sidebar']};
    }}

    QTableWidget {{
        background-color: {theme['card']};
        alternate-background-color: {theme['sidebar']};
        color: {theme['text']};
        gridline-color: {theme['border']};
        border: 1px solid {theme['border']};
        border-radius: 8px;
        selection-background-color: {theme['primary']};
        selection-color: #FFFFFF;
    }}

    QHeaderView::section {{
        background-color: {theme['sidebar']};
        color: {theme['muted']};
        padding: 9px;
        border: none;
        border-bottom: 1px solid {theme['border']};
        font-weight: bold;
    }}

    QStatusBar {{
        background-color: {theme['sidebar']};
        color: {theme['muted']};
    }}
    """
