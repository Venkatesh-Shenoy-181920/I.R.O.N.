# Check README for Documentations on this Project
# All the imports
import os, sys, sqlite3, calendar
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QPushButton, QDialog, 
                             QGridLayout, QHBoxLayout, QVBoxLayout, QFrame, QCheckBox, QScrollArea)
from PyQt6.QtGui import QFont, QFontDatabase, QIcon
from PyQt6.QtCore import Qt, QTimer
from dad import DAD
from task_adder import task_adder
from get_tasks import get_tasks
from datetime import date, timedelta
from graphite import GraphiteWindow
from analytics import dash_board, TimeTrend

# The main project window
class iron(QMainWindow):
    def __init__(self):
        super().__init__()

        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets = os.path.join(current_dir, "Assets")
        icon = os.path.join(assets, "icon.jpg")

        self.setWindowTitle("I.R.O.N.: Integrated Routine Objective Nucleus")
        self.setWindowIcon(QIcon(icon))

        self.initUI()

    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # The three main Frames that will show stuff the left sidebar, the right sidebar and the central frame for the timer
        self.sidebar = QFrame()
        self.sidebar.setStyleSheet("background-color:#171923;")

        self.workspace = QFrame()
        self.workspace.setStyleSheet("background-color:#202330;")

        self.right_panel = QFrame()
        self.right_panel.setStyleSheet("background-color:#171923;")

        main_layout.addWidget(self.sidebar, 1)
        main_layout.addWidget(self.workspace, 4)
        main_layout.addWidget(self.right_panel, 2)

        # Setting up and populating the 3 QFrames
        self.create_sidebar()
        self.create_workspace()
        self.create_right_panel()

    # The left side bar The Menu bar
    def create_sidebar(self):
        layout = QVBoxLayout(self.sidebar)

        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets = os.path.join(current_dir, "Assets")
        font = os.path.join(assets, "Stark.otf") 

        self.font_id = QFontDatabase.addApplicationFont(font)
        self.family_name = QFontDatabase.applicationFontFamilies(self.font_id)[0]

        title = QLabel("Menu")
        title.setStyleSheet("color:white;"
                            "font-size:22px;"
                            "font-weight:bold;"
                            f"font-family:{self.family_name};")

        layout.addWidget(title)
        layout.addSpacing(40)

        dash_board = QPushButton("Dashboard")
        dash_board.setStyleSheet("""
        QPushButton 
        {
            color:white;
            background-color:#00C4FF;
            font-weight:bold;
            font-size:16px;
            padding:12px;
            font-family:'Stark';
            border:None;
            text-align:left;
            border-radius:6px;
        }

        QPushButton:hover 
        {
            background-color:#06B6D4;
            color:#171923;
        }""")
        dash_board.clicked.connect(self.launch_dashboard)

        time_trend = QPushButton("Time Trend")
        time_trend.setStyleSheet("""
        QPushButton 
        {
            color:white;
            background-color:#00C4FF;
            font-weight:bold;
            font-size:16px;
            padding:12px;
            font-family:'Stark';
            border:None;
            text-align:left;
            border-radius:6px;
        }

        QPushButton:hover 
        {
            background-color:#06B6D4;
            color:#171923;
        }""")
        time_trend.clicked.connect(self.launch_time_trend)

        notepad = QPushButton("Graphite Notepad")
        notepad.setStyleSheet("""
        QPushButton 
        {
            color:white;
            background-color:#00C4FF;
            font-weight:bold;
            font-size:16px;
            padding:12px;
            font-family:'Stark';
            border:None;
            text-align:left;
            border-radius:6px;
        }

        QPushButton:hover 
        {
            background-color:#06B6D4;
            color:#171923;
        }""")
        notepad.clicked.connect(self.launch_notepad)

        dad = QPushButton("AI Asian Dad")
        dad.setStyleSheet("""
        QPushButton 
        {
            color:white;
            background-color:#00C4FF;
            font-weight:bold;
            font-size:16px;
            padding:12px;
            font-family:'Stark';
            border:None;
            text-align:left;
            border-radius:6px;
        }

        QPushButton:hover 
        {
            background-color:#06B6D4;
            color:#171923;
        }""")
        dad.clicked.connect(self.dad)

        feedback = QPushButton("Feedback")
        feedback.setStyleSheet("""
        QPushButton 
        {
            color:white;
            background-color:#00C4FF;
            font-weight:bold;
            font-size:16px;
            padding:12px;
            font-family:'Stark';
            border:None;
            text-align:left;
            border-radius:6px;
        }

        QPushButton:hover 
        {
            background-color:#06B6D4;
            color:#171923;
        }""")
        feedback.clicked.connect(self.feed_back)

        layout.addWidget(dash_board)
        layout.addWidget(time_trend)
        layout.addWidget(notepad)
        layout.addWidget(dad)
        layout.addWidget(feedback)

        layout.addStretch()

    def launch_notepad(self):
        notepad = GraphiteWindow()
        notepad.showMaximized()

    def launch_dashboard(self):
        self.dashboard = dash_board()
        self.dashboard.showMaximized()

    def launch_time_trend(self):
        self.time_trend = TimeTrend()
        self.time_trend.showMaximized()
        
    def feed_back(self):
        feedback_dialog = QDialog(self)
        feedback_dialog.setWindowTitle("Feedback - PROJECT IRON")
        feedback_dialog.setFixedSize(370, 250)

        feedback_dialog.setStyleSheet("""
            QDialog {
                background-color: #202330;
                border: 1px solid #343B4F;
                border-radius: 12px;
            }

            QLabel {
                color: #FFFFFF;
            }

            QPushButton {
                background-color: #06B6D4;
                color: #171923;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #22D3EE;
            }
        """)

        layout = QVBoxLayout(feedback_dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Title
        title = QLabel("We'd Love Your Feedback")
        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #06B6D4;
            font-family:'Stark';
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Feedback message
        message = QLabel(
            "Found a bug or have a suggestion?\n"
            "Feel free to reach out to me at:"
        )
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message.setWordWrap(True)

        # Email address
        email = QLabel("v66201200@gmail.com")
        email.setAlignment(Qt.AlignmentFlag.AlignCenter)
        email.setStyleSheet("""
            font-size: 14px;
            color: #22D3EE;
            font-weight: bold;
            font-family:'Stark';
        """)

        # Project note
        note = QLabel(
            "A little note: PROJECT IRON is my first project "
            "being launched for others. The visual theme is "
            "part of IRON's identity and isn't customizable, "
            "but suggestions for features and improvements "
            "are always welcome!"
        )
        note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        note.setWordWrap(True)
        note.setStyleSheet("""
            font-size: 11px;
            color: #BFC4D2;
            font-family:'Stark';
        """)

        # Close button
        close_button = QPushButton("Got it")
        close_button.clicked.connect(feedback_dialog.accept)

        # Add widgets
        layout.addWidget(title)
        layout.addWidget(message)
        layout.addWidget(email)
        layout.addWidget(note)
        layout.addStretch()
        layout.addWidget(close_button, alignment=Qt.AlignmentFlag.AlignCenter)

        feedback_dialog.exec()

    # The Central Frame that has the timer and stuff
    def create_workspace(self):
        self.workspace_layout = QVBoxLayout(self.workspace)
        self.workspace_layout.setContentsMargins(20, 20, 20, 20)
        self.workspace_layout.setSpacing(20)

        # ==========================================
        # TIMER FRAME
        # ==========================================
        self.timer_frame = QFrame()
        self.timer_frame.setObjectName("timer_frame")

        self.timer_frame.setStyleSheet("""
            QFrame#timer_frame {
                background-color: #171923;
                border: 1px solid #343B4F;
                border-radius: 15px;
                font-family:'Stark';
            }
        """)

        self.timer_layout = QVBoxLayout(self.timer_frame)
        self.timer_layout.setContentsMargins(25, 20, 25, 20)
        self.timer_layout.setSpacing(15)

        # Timer Title
        self.timer_title = QLabel("TIME REMAINING")
        self.timer_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.timer_title.setStyleSheet("""
            color: #06B6D4;
            font-size: 16px;
            font-weight: bold;
            border: none;
            font-family:'Stark';
        """)

        self.timer_layout.addWidget(self.timer_title)

        # Timer Display
        self.timer_display = QLabel("01 : 00 : 00")
        self.timer_display.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.timer_display.setStyleSheet("""
            color: #FFFFFF;
            background-color: #202330;
            font-size: 80px;
            font-weight: bold;
            padding: 25px;
            border: 1px solid #343B4F;
            border-radius: 10px;
            font-family:'Stark'
        """)

        self.timer_layout.addWidget(self.timer_display, 1)

        # Duration Selection
        self.duration_layout = QHBoxLayout()
        self.duration_layout.setSpacing(10)

        self.duration_buttons = []

        durations = [60, 90, 120, 150, 180]

        for minutes in durations:
            button = QPushButton(f"{minutes} MIN")
            button.setStyleSheet("""
                QPushButton {
                    background-color: #202330;
                    color: #BFC4D2;
                    border: 1px solid #343B4F;
                    border-radius: 6px;
                    padding: 10px;
                    font-weight: bold;
                    font-family: 'Stark';
                }

                QPushButton:hover {
                    background-color: #06B6D4;
                    color: #171923;
                    border: 1px solid #06B6D4;
                }
            """)
            self.duration_layout.addWidget(button)
            self.duration_buttons.append(button)
            button.clicked.connect(lambda checked=False, m=minutes:self.set_timer_duration(m))

        self.timer_layout.addLayout(self.duration_layout)

        # START Button
        self.start_button = QPushButton("START")

        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #06B6D4;
                color: #171923;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
                font-family: 'Stark';
            }

            QPushButton:hover {
                background-color: #22D3EE;
            }
        """)

        self.start_button.clicked.connect(self.start_timer)
        self.timer_layout.addWidget(self.start_button)

        # Countdown Timer
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self.update_timer)

        self.set_timer_duration(60)

        # ==========================================
        # HEATMAP + STREAK CONTAINER
        # ==========================================
        self.heatmap_container = QWidget()

        self.heatmap_container_layout = QHBoxLayout(self.heatmap_container)

        self.heatmap_container_layout.setContentsMargins(0, 0, 0, 0)
        self.heatmap_container_layout.setSpacing(12)

        # ==========================================
        # MONTHLY HEATMAP FRAME
        # ==========================================
        self.heatmap_frame = QFrame()
        self.heatmap_frame.setObjectName("heatmap_frame")
        self.heatmap_frame.setStyleSheet("""
            QFrame#heatmap_frame {
                background-color: #171923;
                border: 1px solid #343B4F;
                border-radius: 15px;
            }
        """)
        self.heatmap_layout = QVBoxLayout(self.heatmap_frame)
        self.heatmap_layout.setContentsMargins(20, 20, 20, 20)
        self.heatmap_layout.setSpacing(12)

        # Heatmap Heading
        self.heatmap_title = QLabel("MONTHLY FOCUS")
        self.heatmap_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.heatmap_title.setStyleSheet("""
            color: #06B6D4;
            font-size: 16px;
            font-weight: bold;
            border: none;
            font-family:'Stark';
        """)

        self.heatmap_layout.addWidget(self.heatmap_title)

        # Month and Year
        self.month_label = QLabel()
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.month_label.setStyleSheet("""
            color: white;
            font-size: 15px;
            font-weight: bold;
            border: none;
            font-family:'Stark';
        """)

        self.heatmap_layout.addWidget(self.month_label)

        # Heatmap Grid
        self.heatmap_grid = QGridLayout()

        self.heatmap_grid.setHorizontalSpacing(3)
        self.heatmap_grid.setVerticalSpacing(3)
        self.heatmap_grid.setContentsMargins(5, 5, 5, 5)

        self.heatmap_layout.addLayout(self.heatmap_grid)

        # ==========================================
        # STREAK FRAME
        # ==========================================
        self.streak_frame = QFrame()
        self.streak_frame.setObjectName("streak_frame")

        self.streak_frame.setMinimumWidth(125)

        self.streak_frame.setStyleSheet("""
            QFrame#streak_frame {
                background-color: #171923;
                border: 1px solid #343B4F;
                border-radius: 15px;
            }
        """)

        self.streak_layout = QVBoxLayout(self.streak_frame)

        self.streak_layout.setContentsMargins(10, 20, 10, 20)
        self.streak_layout.setSpacing(8)

        self.streak_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Numeric Streak
        self.streak_label = QLabel("0")
        self.streak_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.streak_label.setStyleSheet("""
            color: #06B6D4;
            font-size: 38px;
            font-weight: bold;
            border: none;
            font-family:'Stark';
        """)

        self.streak_layout.addWidget(self.streak_label)

        # Streak Description
        self.streak_subtitle = QLabel("DAY STREAK")
        self.streak_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.streak_subtitle.setStyleSheet("""
            color: #BFC4D2;
            font-size: 12px;
            font-weight: bold;
            border: none;
            font-family:'Stark';
        """)

        self.streak_layout.addWidget(self.streak_subtitle)

        # Add Heatmap and Streak Side by Side
        self.heatmap_container_layout.addWidget(
            self.heatmap_frame, 4
        )

        self.heatmap_container_layout.addWidget(
            self.streak_frame, 1
        )

        # ==========================================
        # DATABASE AND HEATMAP INITIALIZATION
        # ==========================================
        self.create_focus_table()
        self.refresh_heatmap()

        # ==========================================
        # ADD FRAMES TO WORKSPACE
        # ==========================================
        self.workspace_layout.addWidget(self.timer_frame, 3)
        self.workspace_layout.addWidget(self.heatmap_container, 2)

    # Set the timer duration
    def set_timer_duration(self, minutes):
        if self.countdown_timer.isActive():
            return

        self.selected_duration = minutes
        self.remaining_seconds = minutes * 60

        self.timer_title.setText("TIME REMAINING")
        self.start_button.setText("START")
        self.start_button.setEnabled(True)

        self.update_timer_display()

    # Update the timer display
    def update_timer_display(self):
        hours = self.remaining_seconds // 3600
        mins = (self.remaining_seconds % 3600) // 60
        seconds = self.remaining_seconds % 60

        self.timer_display.setText(
            f"{hours:02} : {mins:02} : {seconds:02}"
        )

    # Start the countdown
    def start_timer(self):
        if self.remaining_seconds <= 0:
            return

        if not self.countdown_timer.isActive():
            self.countdown_timer.start(1000)
            self.start_button.setEnabled(False)
            self.timer_title.setText("FOCUS SESSION IN PROGRESS")

            for button in self.duration_buttons:
                button.setEnabled(False)


    # Update countdown every second
    def update_timer(self):
        self.remaining_seconds -= 1
        self.update_timer_display()

        if self.remaining_seconds <= 0:
            self.countdown_timer.stop()
            self.start_button.setEnabled(True)
            for button in self.duration_buttons:
                button.setEnabled(True)
            self.finish_focus_session()

    # Create the focus sessions table
    def create_focus_table(self):

        DB_PATH = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "tasks.db"
        )

        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS FOCUS_SESSIONS (
                SESSION_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                SESSION_DATE TEXT NOT NULL,
                DURATION INTEGER NOT NULL
            )
        """)

        con.commit()
        con.close()


    # Retrieve focus session data
    def get_focus_days(self):

        DB_PATH = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "tasks.db"
        )

        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("""
            SELECT SESSION_DATE, SUM(DURATION)
            FROM FOCUS_SESSIONS
            GROUP BY SESSION_DATE
        """)

        records = cur.fetchall()
        con.close()

        return {record[0]: record[1] for record in records}

    # Record a completed focus session
    def finish_focus_session(self):
        today = date.today().isoformat()

        DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db")
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("""
            INSERT INTO FOCUS_SESSIONS (SESSION_DATE, DURATION)
            VALUES (?, ?)
        """, (today, self.selected_duration))

        con.commit()
        con.close()

        self.timer_title.setText("SESSION COMPLETED")

        self.refresh_heatmap()


    # Calculate current focus streak
    def calculate_streak(self, focus_days):
        streak = 0
        today = date.today()

        if today.isoformat() not in focus_days:
            today -= timedelta(days=1)

        while today.isoformat() in focus_days:
            streak += 1
            today -= timedelta(days=1)

        return streak


    # Refresh the monthly heatmap
    def refresh_heatmap(self):
        # Clear existing heatmap widgets
        while self.heatmap_grid.count():
            item = self.heatmap_grid.takeAt(0)
            widget = item.widget()

            if widget:
                widget.deleteLater()

        today = date.today()
        year = today.year
        month = today.month

        self.month_label.setText(f"{calendar.month_name[month]} {year}")
        focus_days = self.get_focus_days()

        # Weekday headings
        weekdays = ["MON", "TUE", "WED", "THU","FRI", "SAT", "SUN"]

        for column, day in enumerate(weekdays):
            label = QLabel(day)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            label.setStyleSheet("""
                color: #BFC4D2;
                font-size: 11px;
                border: none;
                font-family:'Stark';
            """)

            self.heatmap_grid.addWidget(label, 0, column)

        # Calendar squares
        month_calendar = calendar.monthcalendar(year, month)
        for row, week in enumerate(month_calendar, start=1):
            for column, day in enumerate(week):
                if day == 0:
                    continue
                day_date = date(year, month, day)
                date_key = day_date.isoformat()

                duration = focus_days.get(date_key, 0)

                square = QFrame()
                square.setFixedSize(28, 28)

                if duration == 0:
                    background = "#252A38"

                elif duration < 60:
                    background = "#155E75"

                elif duration < 120:
                    background = "#0891B2"

                else:
                    background = "#06B6D4"

                square.setStyleSheet(f"""
                    QFrame {{
                        background-color: {background};
                        border: 1px solid #343B4F;
                        border-radius: 5px;
                    }}
                """)

                square.setToolTip(
                    f"{date_key}: {duration} minutes focused"
                )

                self.heatmap_grid.addWidget(square, row, column, alignment=Qt.AlignmentFlag.AlignCenter)

        # Update streak counter
        streak = self.calculate_streak(focus_days)

        self.streak_label.setText(str(streak))

    # The right panel that has the To-Do-List and Stuff
    def create_right_panel(self):
        layout = QVBoxLayout(self.right_panel)
        layout.setContentsMargins(12, 15, 12, 15)
        layout.setSpacing(10)

        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets = os.path.join(current_dir, "Assets")
        font = os.path.join(assets, "Stark.otf") 

        self.font_id = QFontDatabase.addApplicationFont(font)
        self.family_name = QFontDatabase.applicationFontFamilies(self.font_id)[0]

        title = QLabel("To-Do-List")
        title.setStyleSheet("color : white;"
                            "font-size : 22px;"
                            "font-weight : bold;"
                            f"font-family : {self.family_name}")

        add = QPushButton("+ Add Task")
        add.setFixedSize(120, 40)
        add.setStyleSheet("""
        QPushButton 
        {
            color:white;
            background-color:#00C4FF;
            font-weight:bold;
            font-size:16px;
            padding:12px;
            font-family:'Stark';
            border:None;
            border-radius:6px;
        }

        QPushButton:hover 
        {
            background-color:#06B6D4;
            color:#171923;
        }""")
        add.clicked.connect(self.add_task)

        layout.addWidget(title)
        layout.addWidget(add)
        layout.addSpacing(25)

        self.task_scroll = QScrollArea()
        self.task_scroll.setWidgetResizable(True)
        self.task_scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.task_container = QWidget()

        self.task_layout = QVBoxLayout(self.task_container)
        self.task_layout.setContentsMargins(2, 5, 2, 5)
        self.task_layout.setSpacing(10)
        self.task_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.task_scroll.setWidget(self.task_container)

        self.refresh_tasks()

        layout.addStretch()
        layout.addWidget(self.task_scroll, 1)

    # Creating the tasks in the layout
    def create_task_card(self, task):

        task_id = task[0]
        task_name = task[1]
        due_time = task[2]
        status = task[3]

        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color:#252A38;
                border:1px solid #343B4F;
                border-radius:8px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(2)

        # Task checkbox
        checkbox = QCheckBox(task_name)
        checkbox.setChecked(status == "COMPLETE")

        font = checkbox.font()
        font.setStrikeOut(status == "COMPLETE")
        checkbox.setFont(font)

        checkbox.setStyleSheet("""
            QCheckBox {
                color: #BFC4D2;
                font-size: 14px;
                padding: 8px;
                spacing: 8px;
                font-family:'Stark';
            }
        """)

        checkbox.toggled.connect(lambda checked, tid=task_id:self.complete_task(tid, checked))
        # Due time label
        due_label = QLabel(f"Due: {due_time}" if due_time else "No due time set")

        due_label.setStyleSheet("""
            QLabel {
                color: #06B6D4;
                font-size: 11px;
                padding-left: 32px;
                padding-bottom: 6px;
                border: none;
                font-family:'Stark';
            }
        """)
        card_layout.addWidget(checkbox)
        card_layout.addWidget(due_label)

        return card

    # The things related to do related to teh completed tasks
    def complete_task(self, task_id, checked):
        checkbox = self.sender()

        font = checkbox.font()
        font.setStrikeOut(checked)
        checkbox.setFont(font)

        status = 'COMPLETE' if checked else "INCOMPLETE"
        DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),"tasks.db")

        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        query = "UPDATE TASKS SET STATUS = ? WHERE TASK_ID = ?"
        cur.execute(query, (status, task_id))
        con.commit()
        con.close()

    # To refresh the tasks added at the time of adding them to reflect in the list without restarting the app
    def refresh_tasks(self):
        while self.task_layout.count():
            item = self.task_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        task_list = get_tasks()
        for item in task_list:
            card = self.create_task_card(item)
            self.task_layout.addWidget(card)

    # To strike out the completed tasks
    def strike_task(self, checkbox, checked):
        font = checkbox.font()
        font.setStrikeOut(checked)
        checkbox.setFont(font)
        checkbox.update()

    # To add the tasks
    def add_task(self):
        dialog = task_adder()

        if dialog.exec():
            self.refresh_tasks()

    # TO launch the AI version of Steven He
    def dad(self):
        self.dad_window = DAD()
        self.dad_window.show()

def main():
    app = QApplication(sys.argv)
    window = iron()
    window.showMaximized()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()