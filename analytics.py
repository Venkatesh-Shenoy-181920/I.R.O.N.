import os
import sys
import sqlite3
from datetime import date, timedelta

from PyQt6.QtWidgets import (
    QApplication, QLabel, QWidget, QVBoxLayout,
    QHBoxLayout, QFrame, QComboBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

from streak_tracker import StudyHeatmap
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg


def format_duration(minutes):
    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours}h {remaining_minutes}m"


# ==========================================================
# DASHBOARD
# ==========================================================

class dash_board(QWidget):
    def __init__(self):
        super().__init__()
        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets = os.path.join(current_dir, "Assets")
        icon = os.path.join(assets, "dashboard.png")
        self.db_path = os.path.join(current_dir, "tasks.db")

        self.setWindowTitle("Dashboard")
        self.setWindowIcon(QIcon(icon))
        self.setStyleSheet("background-color:#202330;")

        self.initUI()
        self.refresh_stats()

    def initUI(self):
        self.dashboard_layout = QVBoxLayout(self)
        self.dashboard_layout.setContentsMargins(20, 20, 20, 20)
        self.dashboard_layout.setSpacing(20)

        self.create_heatmap_section()
        self.create_stats_section()
        self.create_streak_section()

    def create_heatmap_section(self):
        self.heatmap_frame = QFrame()
        self.heatmap_frame.setObjectName("heatmap_frame")
        self.heatmap_frame.setStyleSheet("""
            QFrame#heatmap_frame {
                background-color: #252A38;
                border: 1px solid #343B4F;
                border-radius: 12px;
                font-family: 'Stark';
            }
        """)

        self.heatmap_layout = QVBoxLayout(self.heatmap_frame)
        self.heatmap_layout.setContentsMargins(15, 15, 15, 15)

        self.heatmap = StudyHeatmap()
        self.heatmap_layout.addWidget(self.heatmap)
        self.dashboard_layout.addWidget(self.heatmap_frame, 3)

    def create_stats_section(self):
        self.stats_frame = QFrame()
        self.stats_frame.setObjectName("stats_frame")
        self.stats_frame.setStyleSheet("""
            QFrame#stats_frame {
                background-color: transparent;
                border: none;
                font-family: 'Stark';
            }
        """)

        self.stats_layout = QHBoxLayout(self.stats_frame)
        self.stats_layout.setContentsMargins(0, 0, 0, 0)
        self.stats_layout.setSpacing(15)

        self.daily_card = self.create_stat_card("DAILY", "0h 0m")
        self.weekly_card = self.create_stat_card("WEEKLY", "0h 0m")
        self.monthly_card = self.create_stat_card("MONTHLY", "0h 0m")
        self.yearly_card = self.create_stat_card("YEARLY", "0h 0m")
        self.lifetime_card = self.create_stat_card("LIFETIME", "0h 0m")

        for card in (
            self.daily_card,
            self.weekly_card,
            self.monthly_card,
            self.yearly_card,
            self.lifetime_card
        ):
            self.stats_layout.addWidget(card)

        self.dashboard_layout.addWidget(self.stats_frame)

    def create_streak_section(self):
        self.streak_frame = QFrame()
        self.streak_layout = QHBoxLayout(self.streak_frame)
        self.streak_layout.setContentsMargins(0, 0, 0, 0)
        self.streak_layout.setSpacing(20)

        self.current_streak_card = self.create_stat_card("CURRENT STREAK", "0 DAYS")
        self.longest_streak_card = self.create_stat_card("LONGEST STREAK", "0 DAYS")

        self.streak_layout.addWidget(self.current_streak_card)
        self.streak_layout.addWidget(self.longest_streak_card)
        self.dashboard_layout.addWidget(self.streak_frame)

    def create_stat_card(self, title, value):
        card = QFrame()
        card.setObjectName("stats_card")
        card.setMinimumHeight(130)
        card.setStyleSheet("""
            QFrame#stats_card {
                background-color: #252A38;
                border: 1px solid #343B4F;
                border-radius: 12px;
                font-family: 'Stark';
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: #BFC4D2;
            font-size: 12px;
            font-weight: bold;
            background: transparent;
            border: none;
            font-family: 'Stark';
        """)

        value_label = QLabel(value)
        value_label.setStyleSheet("""
            color: #06B6D4;
            font-size: 25px;
            font-weight: bold;
            background: transparent;
            border: none;
            font-family: 'Stark';
        """)

        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(value_label)

        card.value_label = value_label
        return card

    def get_data(self):
        try:
            with sqlite3.connect(self.db_path) as con:
                cur = con.cursor()
                cur.execute("""
                    SELECT SESSION_DATE, SUM(DURATION)
                    FROM FOCUS_SESSIONS
                    GROUP BY SESSION_DATE
                """)
                records = cur.fetchall()

            return {record[0]: record[1] for record in records}

        except sqlite3.Error as error:
            print(f"Dashboard database error: {error}")
            return {}

    def calculate_streaks(self, days):
        active_dates = set()

        for day in days:
            try:
                active_dates.add(date.fromisoformat(day))
            except (ValueError, TypeError):
                continue

        if not active_dates:
            return 0, 0

        today = date.today()
        current_streak = 0
        check_date = today

        if check_date not in active_dates:
            check_date -= timedelta(days=1)

        while check_date in active_dates:
            current_streak += 1
            check_date -= timedelta(days=1)

        longest_streak = 0
        running_streak = 0
        previous_date = None

        for current_date in sorted(active_dates):
            if previous_date is not None and current_date == previous_date + timedelta(days=1):
                running_streak += 1
            else:
                running_streak = 1

            longest_streak = max(longest_streak, running_streak)
            previous_date = current_date

        return current_streak, longest_streak

    def refresh_stats(self):
        days = self.get_data()
        today = date.today()

        daily_total = days.get(today.isoformat(), 0)
        monday = today - timedelta(days=today.weekday())

        weekly_total = sum(
            duration for day, duration in days.items()
            if monday <= date.fromisoformat(day) <= today
        )

        monthly_total = sum(
            duration for day, duration in days.items()
            if day.startswith(today.strftime("%Y-%m"))
        )

        yearly_total = sum(
            duration for day, duration in days.items()
            if day.startswith(str(today.year))
        )

        lifetime_total = sum(days.values())

        self.daily_card.value_label.setText(format_duration(daily_total))
        self.weekly_card.value_label.setText(format_duration(weekly_total))
        self.monthly_card.value_label.setText(format_duration(monthly_total))
        self.yearly_card.value_label.setText(format_duration(yearly_total))
        self.lifetime_card.value_label.setText(format_duration(lifetime_total))

        current, longest = self.calculate_streaks(days)
        self.current_streak_card.value_label.setText(f"{current} DAYS")
        self.longest_streak_card.value_label.setText(f"{longest} DAYS")


# ==========================================================
# TIME TREND
# ==========================================================

class TimeTrend(QWidget):
    def __init__(self):
        super().__init__()
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(current_dir, "tasks.db")
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Time Trend")
        self.setStyleSheet("""
            QWidget {
                background-color: #202330;
                color: white;
            }
            QFrame {
                background-color: #171923;
                border: 1px solid #343B4F;
                border-radius: 12px;
            }
            QComboBox {
                background-color: #252A38;
                color: white;
                border: 1px solid #343B4F;
                padding: 6px;
                border-radius: 5px;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        title = QLabel("TIME TREND")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #06B6D4;
            font-family: 'Stark';
            background: transparent;
            border: none;
        """)
        main_layout.addWidget(title)

        stats_layout = QHBoxLayout()

        self.total_frame, self.total_label = self.create_stat("TOTAL FOCUS TIME", "0 hrs")
        self.average_frame, self.average_label = self.create_stat("DAILY AVERAGE", "0 min")
        self.sessions_frame, self.sessions_label = self.create_stat("TOTAL SESSIONS", "0")

        stats_layout.addWidget(self.total_frame)
        stats_layout.addWidget(self.average_frame)
        stats_layout.addWidget(self.sessions_frame)
        main_layout.addLayout(stats_layout)

        graph_frame = QFrame()
        graph_layout = QVBoxLayout(graph_frame)
        controls = QHBoxLayout()

        graph_heading = QLabel("FOCUS ACTIVITY")
        graph_heading.setStyleSheet("""
            color: #06B6D4;
            font-size: 16px;
            font-weight: bold;
            background: transparent;
            border: none;
        """)

        self.period = QComboBox()
        self.period.addItems(["Last 7 Days", "Last 30 Days", "Last 12 Months"])
        self.period.currentIndexChanged.connect(self.refresh_data)

        controls.addWidget(graph_heading)
        controls.addStretch()
        controls.addWidget(self.period)
        graph_layout.addLayout(controls)

        self.figure = Figure(facecolor="#171923")
        self.canvas = FigureCanvasQTAgg(self.figure)
        graph_layout.addWidget(self.canvas)
        main_layout.addWidget(graph_frame, 1)

        self.refresh_data()

    def create_stat(self, title, value):
        frame = QFrame()
        frame.setMinimumHeight(110)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)

        heading = QLabel(title)
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet("""
            color: #BFC4D2;
            font-size: 11px;
            border: none;
            background: transparent;
        """)

        value_label = QLabel(value)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("""
            color: #06B6D4;
            font-size: 23px;
            font-weight: bold;
            border: none;
            background: transparent;
            font-family: 'Stark';
        """)

        layout.addWidget(heading)
        layout.addWidget(value_label)
        return frame, value_label

    def get_data(self):
        try:
            with sqlite3.connect(self.db_path) as con:
                cur = con.cursor()
                cur.execute("""
                    SELECT SESSION_DATE, SUM(DURATION), COUNT(*)
                    FROM FOCUS_SESSIONS
                    GROUP BY SESSION_DATE
                    ORDER BY SESSION_DATE
                """)
                records = cur.fetchall()

                cur.execute("""
                    SELECT COALESCE(SUM(DURATION), 0), COUNT(*)
                    FROM FOCUS_SESSIONS
                """)
                total_duration, total_sessions = cur.fetchone()

            return records, total_duration, total_sessions

        except sqlite3.Error as error:
            print(f"Time Trend database error: {error}")
            return [], 0, 0

    def refresh_data(self):
        records, total_duration, total_sessions = self.get_data()
        days = {record[0]: record[1] for record in records}

        self.total_label.setText(f"{total_duration / 60:.1f} hrs")
        self.sessions_label.setText(str(total_sessions))

        active_days = len(days)
        average = total_duration / active_days if active_days else 0
        self.average_label.setText(f"{average:.0f} min")

        self.draw_graph(days)

    def draw_graph(self, days):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("#171923")

        today = date.today()
        selected = self.period.currentIndex()

        if selected == 0:
            dates = [today - timedelta(days=i) for i in range(6, -1, -1)]
            labels = [d.strftime("%a") for d in dates]

        elif selected == 1:
            dates = [today - timedelta(days=i) for i in range(29, -1, -1)]
            labels = [d.strftime("%d %b") for d in dates]

        else:
            dates = []

            for i in range(11, -1, -1):
                month_index = today.month - i
                year = today.year

                while month_index <= 0:
                    month_index += 12
                    year -= 1

                dates.append(date(year, month_index, 1))

            labels = [d.strftime("%b %y") for d in dates]

        values = []

        for d in dates:
            if selected == 2:
                month_total = sum(
                    duration for day, duration in days.items()
                    if day.startswith(d.strftime("%Y-%m"))
                )
                values.append(month_total)
            else:
                values.append(days.get(d.isoformat(), 0))

        positions = list(range(len(values)))

        ax.plot(
            positions, values,
            color="#06B6D4",
            marker="o",
            linewidth=2,
            markersize=5
        )

        ax.fill_between(
            positions, values, 0,
            color="#06B6D4",
            alpha=0.15
        )

        ax.set_xticks(positions)
        ax.set_xticklabels(labels)
        ax.set_ylabel("Focus time (minutes)", color="#BFC4D2")
        ax.tick_params(axis="x", colors="#BFC4D2", rotation=35)
        ax.tick_params(axis="y", colors="#BFC4D2")
        ax.grid(True, alpha=0.15)

        for spine in ax.spines.values():
            spine.set_color("#343B4F")

        self.figure.tight_layout()
        self.canvas.draw()