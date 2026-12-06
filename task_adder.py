# Adding the tasks to the SQLite database in the tasks.db database file
from PyQt6.QtWidgets import QDialog, QPushButton, QLineEdit, QVBoxLayout
from PyQt6.QtGui import QFontDatabase, QIcon
import os, sqlite3

class task_adder(QDialog):
    def __init__(self):
        super().__init__()

        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets = os.path.join(current_dir, "Assets")
        icon = os.path.join(assets, "todo.jpg")

        self.setWindowTitle("Add Task")
        self.setFixedSize(300, 150)
        self.setWindowIcon(QIcon(icon))
        self.setStyleSheet("background-color:#252A38;")

        self.initUI()

    def initUI(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets = os.path.join(current_dir, "Assets")
        font = os.path.join(assets, "Stark.otf") 

        self.font_id = QFontDatabase.addApplicationFont(font)
        self.family_name = QFontDatabase.applicationFontFamilies(self.font_id)[0]
        
        layout = QVBoxLayout()

        self.task = QLineEdit()
        self.task.setPlaceholderText('Task')
        self.task.setStyleSheet("color:white;"
                                "font-size:16px;;"
                                "font-weight:bold;"
                                f"font-family:{self.family_name};")

        self.due = QLineEdit()
        self.due.setPlaceholderText('Due on HH:MM DD-MM-YYYY')
        self.due.setStyleSheet("color:white;"
                               "font-size:16px;"
                               "font-weight:bold;"
                               f"font-family:{self.family_name};")

        self.add_task = QPushButton("ADD TASK")
        self.add_task.setStyleSheet("color:white;"
                                    "background-color:#00C4FF;"
                                    "font-size:16px;"
                                    "font-weight:bold;"
                                    f"font-family:{self.family_name};")
        
        try:
            self.add_task.clicked.connect(self.added)
        except Exception as E:
            print(E)

        
        layout.addWidget(self.task)
        layout.addWidget(self.due)
        layout.addWidget(self.add_task)

        self.setLayout(layout)

    def added(self):
        DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),"tasks.db")

        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        cur.execute("""
                    CREATE TABLE IF NOT EXISTS TASKS(
                    TASK_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                    TASK TEXT NOT NULL,
                    DUE TEXT,
                    STATUS TEXT DEFAULT 'INCOMPLETE')""")

        task = self.task.text()
        due_time = self.due.text()

        query = f"""
        INSERT INTO TASKS (TASK, DUE)
        VALUES ('{task}', '{due_time}')
        """

        cur.execute(query)

        con.commit()
        con.close()
        
        self.accept() # To close the dialog automatically