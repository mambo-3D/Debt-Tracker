
from datetime import date, timedelta

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
)

from core.finance import get_daily_cashflow


class CashflowChart(QFrame):
    """Interactive income-versus-expenses chart."""

    def __init__(self, theme):
        super().__init__()

        self.theme = theme
        self.days = 30

        self.setObjectName("CashflowPanel")
        self.setMinimumHeight(310)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        # --------------------------------------
        # HEADER
        # --------------------------------------

        header = QHBoxLayout()

        heading = QVBoxLayout()
        heading.setSpacing(4)

        title = QLabel("Cash-flow activity")
        title.setStyleSheet(
            "font-size: 17px; font-weight: 700;"
        )

        subtitle = QLabel("Income versus expenses")
        subtitle.setStyleSheet(
            f"color: {theme['muted']}; font-size: 11px;"
        )

        heading.addWidget(title)
        heading.addWidget(subtitle)

        header.addLayout(heading)
        header.addStretch()

        # Date-range controls
        self.range_buttons = {}

        for days, label in [
            (7, "7D"),
            (30, "30D"),
            (90, "90D"),
        ]:
            button = QPushButton(label)
            button.setCheckable(True)
            button.setChecked(days == self.days)
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, value=days:
                self.set_range(value)
            )

            self.range_buttons[days] = button
            header.addWidget(button)

        layout.addLayout(header)

        # --------------------------------------
        # CHART CANVAS
        # --------------------------------------

        self.figure = Figure(
            figsize=(8, 3),
            dpi=100,
            layout="constrained",
        )

        self.canvas = FigureCanvasQTAgg(self.figure)

        self.canvas.setMinimumHeight(225)
        self.canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        layout.addWidget(self.canvas)

        self.refresh_chart()

    # ------------------------------------------
    # CHANGE DATE RANGE
    # ------------------------------------------

    def set_range(self, days):
        """Change the chart's visible date range."""

        self.days = days

        for value, button in self.range_buttons.items():
            button.setChecked(value == days)

        self.refresh_chart()

    # ------------------------------------------
    # REFRESH CHART
    # ------------------------------------------

    def refresh_chart(self):
        """Load and display daily income and expenses."""

        end = date.today()
        start = end - timedelta(days=self.days - 1)

        records = get_daily_cashflow(
            start.isoformat(),
            end.isoformat(),
        )

        self.figure.clear()

        ax = self.figure.add_subplot(111)

        background = self.theme["card"]
        text_color = self.theme["muted"]

        income_color = self.theme["success"]
        expense_color = self.theme["danger"]

        self.figure.set_facecolor(background)
        ax.set_facecolor(background)

        # --------------------------------------
        # PREPARE DAILY DATA
        # --------------------------------------

        daily = {
            record["date"]: record
            for record in records
        }

        dates = [
            start + timedelta(days=i)
            for i in range(self.days)
        ]

        income = [
            float(
                daily.get(d.isoformat(), {}).get(
                    "income", 0
                )
            )
            for d in dates
        ]

        expenses = [
            float(
                daily.get(d.isoformat(), {}).get(
                    "expenses", 0
                )
            )
            for d in dates
        ]

        x = list(range(self.days))

        # --------------------------------------
        # DRAW LINES
        # --------------------------------------

        ax.plot(
            x,
            income,
            color=income_color,
            linewidth=2.5,
            label="Income",
            solid_capstyle="round",
        )

        ax.plot(
            x,
            expenses,
            color=expense_color,
            linewidth=2.5,
            label="Expenses",
            solid_capstyle="round",
        )

        # Subtle area fills
        ax.fill_between(
            x,
            income,
            color=income_color,
            alpha=0.08,
        )

        ax.fill_between(
            x,
            expenses,
            color=expense_color,
            alpha=0.06,
        )

        # --------------------------------------
        # AXIS STYLING
        # --------------------------------------

        ax.set_xlim(0, self.days - 1)
        ax.set_ylim(bottom=0)

        ax.tick_params(
            axis="both",
            colors=text_color,
            labelsize=8,
        )

        ax.grid(
            axis="y",
            color=text_color,
            alpha=0.15,
            linestyle="--",
        )

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)

        ax.spines["bottom"].set_color(text_color)

        # Date labels
        step = max(1, self.days // 7)

        tick_positions = list(
            range(0, self.days, step)
        )

        ax.set_xticks(tick_positions)

        ax.set_xticklabels([
            dates[index].strftime("%d %b")
            for index in tick_positions
        ])

        ax.set_ylabel(
            "KES",
            color=text_color,
            fontsize=8,
        )

        # --------------------------------------
        # LEGEND
        # --------------------------------------

        ax.legend(
            loc="upper left",
            frameon=False,
            labelcolor=text_color,
            fontsize=8,
        )

        # --------------------------------------
        # EMPTY STATE
        # --------------------------------------

        if not records:
            ax.text(
                0.5,
                0.5,
                "No transaction activity in this period",
                transform=ax.transAxes,
                horizontalalignment="center",
                verticalalignment="center",
                color=text_color,
                fontsize=10,
            )

        self.canvas.draw_idle()
