import datetime as dt
import sqlite3
import math
from pathlib import Path

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QWidget, QToolTip, QSizePolicy


DEFAULT_DB = Path(__file__).with_name("study_heatmap.db")

LEVEL_THRESHOLDS = [(1, 1), (60, 2), (120, 3), (240, 4)]

COLORS = [
    "#161b22",
    "#0e4429",
    "#006d32",
    "#26a641",
    "#39d353"
]

BG = "#0d1117"
MUTED = "#8b949e"
CELL_BORDER = "#1b1f24"


# ---------------------------------------------------------
# DATABASE
# ---------------------------------------------------------

def _conn(db_path=None):
    conn = sqlite3.connect(db_path or DEFAULT_DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_log (
            day TEXT PRIMARY KEY,
            minutes INTEGER NOT NULL CHECK (minutes > 0)
        )
    """)

    return conn


def log_study(minutes, day=None, db_path=None):
    day = day or dt.date.today()

    with _conn(db_path) as c:
        c.execute("""
            INSERT INTO study_log (day, minutes)
            VALUES (?, ?)
            ON CONFLICT(day)
            DO UPDATE SET minutes = minutes + excluded.minutes
        """, (day.isoformat(), minutes))


def set_study(minutes, day=None, db_path=None):
    day = day or dt.date.today()

    with _conn(db_path) as c:
        if minutes <= 0:
            c.execute(
                "DELETE FROM study_log WHERE day = ?",
                (day.isoformat(),)
            )
        else:
            c.execute("""
                INSERT INTO study_log (day, minutes)
                VALUES (?, ?)
                ON CONFLICT(day)
                DO UPDATE SET minutes = excluded.minutes
            """, (day.isoformat(), minutes))


def get_year(year, db_path=None):
    with _conn(db_path) as c:
        rows = c.execute("""
            SELECT day, minutes
            FROM study_log
            WHERE day BETWEEN ? AND ?
        """, (f"{year}-01-01", f"{year}-12-31")).fetchall()

    return {
        dt.date.fromisoformat(day): minutes
        for day, minutes in rows
    }


def level_for(minutes):
    level = 0

    for threshold, lvl in LEVEL_THRESHOLDS:
        if minutes >= threshold:
            level = lvl

    return level


def _fmt(minutes):
    hours, mins = divmod(int(minutes), 60)

    if hours and mins:
        return f"{hours}h {mins}m"

    if hours:
        return f"{hours}h"

    return f"{mins}m"


# ---------------------------------------------------------
# RESPONSIVE HEATMAP
# ---------------------------------------------------------

class StudyHeatmap(QWidget):

    dayClicked = pyqtSignal(object)

    def __init__(self, parent=None, year=None, db_path=None):
        super().__init__(parent)

        self.db_path = db_path
        self.year = year or dt.date.today().year
        self.data = {}

        self.setMouseTracking(True)

        # Allow the heatmap to expand inside its parent frame.
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        self.setMinimumSize(650, 190)

        self.refresh()

    # -----------------------------------------------------

    def set_year(self, year):
        self.year = year
        self.refresh()

    def refresh(self):
        self.data = get_year(self.year, self.db_path)
        self.update()

    # -----------------------------------------------------
    # GRID CALCULATIONS
    # -----------------------------------------------------

    def _grid_start(self):
        jan1 = dt.date(self.year, 1, 1)

        return jan1 - dt.timedelta(
            days=(jan1.weekday() + 1) % 7
        )

    def _geometry(self):

        width = self.width()
        height = self.height()

        left = 45
        top = 35
        right = 18
        bottom = 42

        columns = 54
        rows = 7

        available_width = width - left - right
        available_height = height - top - bottom

        gap = 4

        cell_width = (available_width / columns) - gap
        cell_height = (available_height / rows) - gap

        cell = max(4, min(cell_width, cell_height))
        step = cell + gap

        return {
            "left": left,
            "top": top,
            "cell": cell,
            "gap": gap,
            "step": step
        }

    def _day_at(self, pos):

        g = self._geometry()

        x = pos.x() - g["left"]
        y = pos.y() - g["top"]

        cell = g["cell"]
        step = g["step"]

        if x < 0 or y < 0:
            return None

        if x % step >= cell or y % step >= cell:
            return None

        col = int(x // step)
        row = int(y // step)

        if col >= 54 or row >= 7:
            return None

        day = self._grid_start() + dt.timedelta(
            days=col * 7 + row
        )

        return day if day.year == self.year else None

    # -----------------------------------------------------
    # MOUSE EVENTS
    # -----------------------------------------------------

    def mouseMoveEvent(self, event):

        day = self._day_at(event.position())

        if day is None:
            QToolTip.hideText()
            return

        minutes = self.data.get(day, 0)

        when = day.strftime("%b %d, %Y")

        if minutes:
            text = f"{_fmt(minutes)} studied on {when}"
        else:
            text = f"No study on {when}"

        QToolTip.showText(
            event.globalPosition().toPoint(),
            text,
            self
        )

    def mousePressEvent(self, event):

        day = self._day_at(event.position())

        if day is not None:
            self.dayClicked.emit(day)

    def leaveEvent(self, event):
        QToolTip.hideText()

    # -----------------------------------------------------
    # DRAWING
    # -----------------------------------------------------

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(self.rect(), QColor(BG))

        g = self._geometry()

        LEFT = g["left"]
        TOP = g["top"]
        CELL = g["cell"]
        STEP = g["step"]

        painter.setFont(QFont("Segoe UI", 9))

        today = dt.date.today()

        jan1 = dt.date(self.year, 1, 1)
        dec31 = dt.date(self.year, 12, 31)

        start = self._grid_start()

        # ---------------------------------------------
        # WEEKDAY LABELS
        # ---------------------------------------------

        painter.setPen(QColor(MUTED))

        for row, name in (
            (1, "Mon"),
            (3, "Wed"),
            (5, "Fri")
        ):

            rect = QRectF(
                0,
                TOP + row * STEP,
                LEFT - 8,
                CELL
            )

            painter.drawText(
                rect,
                int(
                    Qt.AlignmentFlag.AlignRight |
                    Qt.AlignmentFlag.AlignVCenter
                ),
                name
            )

        # ---------------------------------------------
        # MONTH LABELS AND DAY SQUARES
        # ---------------------------------------------

        day = jan1
        last_label_col = -10

        while day <= dec31:

            col = (day - start).days // 7
            row = (day.weekday() + 1) % 7

            x = LEFT + col * STEP
            y = TOP + row * STEP

            # Month labels
            if day.day == 1 and col - last_label_col >= 3:

                painter.setPen(QColor(MUTED))

                painter.drawText(
                    QPointF(x, TOP - 12),
                    day.strftime("%b")
                )

                last_label_col = col

            # Day square
            painter.setPen(
                QPen(
                    QColor(
                        "#ffffff" if day == today
                        else CELL_BORDER
                    )
                )
            )

            painter.setBrush(
                QColor(
                    COLORS[
                        level_for(self.data.get(day, 0))
                    ]
                )
            )

            painter.drawRoundedRect(
                QRectF(x, y, CELL, CELL),
                3,
                3
            )

            day += dt.timedelta(days=1)

        # ---------------------------------------------
        # SUMMARY
        # ---------------------------------------------

        legend_y = self.height() - 30

        painter.setPen(QColor(MUTED))

        painter.drawText(
            QRectF(LEFT, legend_y, 300, 22),
            int(
                Qt.AlignmentFlag.AlignLeft |
                Qt.AlignmentFlag.AlignVCenter
            ),
            f"{len(self.data)} days studied in {self.year}"
        )

        # ---------------------------------------------
        # COLOUR LEGEND
        # ---------------------------------------------

        painter.setFont(QFont("Segoe UI", 9))
        painter.setPen(QColor(MUTED))

        right = self.width() - 12

        painter.drawText(
            QRectF(right - 38, legend_y, 38, 22),
            int(
                Qt.AlignmentFlag.AlignRight |
                Qt.AlignmentFlag.AlignVCenter
            ),
            "More"
        )

        x = right - 45 - CELL

        for color in reversed(COLORS):

            painter.setPen(QPen(QColor(CELL_BORDER)))
            painter.setBrush(QColor(color))

            painter.drawRoundedRect(
                QRectF(x, legend_y + 2, CELL, CELL),
                3,
                3
            )

            x -= STEP

        painter.setPen(QColor(MUTED))

        painter.drawText(
            QRectF(x - 38, legend_y, 38, 22),
            int(
                Qt.AlignmentFlag.AlignRight |
                Qt.AlignmentFlag.AlignVCenter
            ),
            "Less"
        )

        painter.end()