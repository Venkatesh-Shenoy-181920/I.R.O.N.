import os
import sys
import sqlite3
from datetime import datetime

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout,
                             QVBoxLayout, QFrame, QLabel, QPushButton, QLineEdit,
                             QTextEdit, QToolButton, QMenu, QScrollArea, QSizePolicy)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QSettings
from PyQt6.QtGui import QAction, QFont, QIcon


# =====================================================================
# DATABASE (SQLite)
# =====================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "notepad.db")


class Database:
    def __init__(self, path=DB_PATH):
        self.path = path

    def connection(self):
        try:
            con = sqlite3.connect(self.path)
            return con
        except sqlite3.Error as e:
            print(f"Connection Error: {e}")
            return None

    def create_table(self):
        try:
            con = self.connection()
            if con is None:
                return False
            cur = con.cursor()
            query = """CREATE TABLE IF NOT EXISTS notepad(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title VARCHAR(300) NOT NULL,
                    content TEXT,
                    updated_at TIMESTAMP DEFAULT (datetime('now', 'localtime')));"""
            cur.execute(query)
            con.commit()
            cur.close()
            con.close()
            return True
        except sqlite3.Error as e:
            print(f"Failed to create table: {e}")
            return False

    def create_note(self, title, content):
        try:
            con = self.connection()
            if con is None:
                return None
            cur = con.cursor()
            query = "INSERT INTO notepad (title, content) VALUES (?, ?)"
            cur.execute(query, (title, content))
            con.commit()
            new_id = cur.lastrowid
            cur.close()
            con.close()
            return new_id
        except sqlite3.Error as e:
            print(f"Error saving note: {e}")
            return None

    def delete_note(self, note_id):
        try:
            con = self.connection()
            if con is None:
                return False
            cur = con.cursor()
            cur.execute("DELETE FROM notepad WHERE id = ?", (note_id,))
            con.commit()
            cur.close()
            con.close()
            return True
        except sqlite3.Error as e:
            print(f"Error deleting note: {e}")
            return False

    def EDIT_note(self, note_id, title, content):
        try:
            con = self.connection()
            if con is None:
                return False
            cur = con.cursor()
            # SQLite has no ON UPDATE CURRENT_TIMESTAMP, so set updated_at manually
            query = ("UPDATE notepad SET title = ?, content = ?, "
                     "updated_at = datetime('now', 'localtime') WHERE id = ?")
            cur.execute(query, (title, content, note_id))
            con.commit()
            cur.close()
            con.close()
            return True
        except sqlite3.Error as e:
            print(f"Error editing note: {e}")
            return False

    def view_note(self, note_id):
        try:
            con = self.connection()
            if con is None:
                return None
            cur = con.cursor()
            cur.execute("SELECT title, content, updated_at FROM notepad WHERE id = ?",
                        (note_id,))
            note = cur.fetchone()
            cur.close()
            con.close()
            if note is None:
                return None
            title, content, updated_at = note
            # Convert the stored text into a datetime, like MySQL's connector did
            try:
                updated_at = datetime.strptime(updated_at, "%Y-%m-%d %H:%M:%S")
            except (TypeError, ValueError):
                pass
            return (title, content or "", updated_at)
        except sqlite3.Error as e:
            print(f"Error viewing note: {e}")
            return None

    def slidebar_note(self):
        try:
            con = self.connection()
            if con is None:
                return []
            cur = con.cursor()
            cur.execute("SELECT id, title FROM notepad ORDER BY updated_at DESC, id DESC")
            r = cur.fetchall()
            cur.close()
            con.close()
            return r
        except sqlite3.Error as e:
            print(f"Error loading sidebar: {e}")
            return []


# =====================================================================
# THEMES
# =====================================================================
THEMES = {
    "Light": """
        QWidget { background-color: #ffffff; color: #333333; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #111111; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #222222; }
        QLabel#MetaData { color: #888888; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #dddddd; border-radius: 5px; padding: 5px; background-color: #ffffff; }
        QPushButton:hover { background-color: #f0f0f0; }
        QPushButton#SidebarToggle { 
            border: 1px solid #cccccc; 
            background-color: #e8e8e8; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #007acc; }
        QFrame#Sidebar { background-color: #f8f9fa; border-right: 1px solid #e0e0e0; }
        QLabel#SidebarTitle { color: #111111; font-weight: bold; background-color: transparent; }
        QPushButton#NewNoteBtn { border: 2px solid #222222; background-color: #ffffff; color: #111111; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #111111; color: #ffffff; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; background: transparent; }
        QToolButton:hover { background-color: #e0e0e0; border-radius: 4px; }
    """,
    "Dark": """
        QWidget { background-color: #1e1e1e; color: #cccccc; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #ffffff; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #cccccc; }
        QLabel#MetaData { color: #888888; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #444444; border-radius: 5px; padding: 5px; background-color: #2d2d2d; color: #cccccc; }
        QPushButton:hover { background-color: #3d3d3d; }
        QPushButton#SidebarToggle { 
            border: 1px solid #444444; 
            background-color: #333333; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #007acc; }
        QFrame#Sidebar { background-color: #252526; border-right: 1px solid #333333; }
        QLabel#SidebarTitle { color: #ffffff; font-weight: bold; background-color: transparent; }
        QPushButton#NewNoteBtn { border: 2px solid #cccccc; background-color: #2d2d2d; color: #ffffff; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #ffffff; color: #111111; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #cccccc; background: transparent; }
        QToolButton:hover { background-color: #3e3e42; border-radius: 4px; }
    """,
    "Sepia": """
        QWidget { background-color: #f4ecd8; color: #433422; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #433422; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #433422; }
        QLabel#MetaData { color: #8c7b65; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #dcd3c1; border-radius: 5px; padding: 5px; background-color: #ebe3d0; color: #433422; }
        QPushButton:hover { background-color: #e0d7c3; }
        QPushButton#SidebarToggle { 
            border: 1px solid #dcd3c1; 
            background-color: #dcd3c1; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #8c7b65; }
        QFrame#Sidebar { background-color: #ebe3d0; border-right: 1px solid #dcd3c1; }
        QLabel#SidebarTitle { color: #433422; font-weight: bold; background: transparent; }
        QPushButton#NewNoteBtn { border: 2px solid #433422; background-color: #ebe3d0; color: #433422; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #433422; color: #f4ecd8; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #433422; background: transparent; }
    """,
    "Midnight Blue": """
        QWidget { background-color: #0f172a; color: #cbd5e1; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #f8fafc; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #cbd5e1; }
        QLabel#MetaData { color: #64748b; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #334155; border-radius: 5px; padding: 5px; background-color: #1e293b; color: #cbd5e1; }
        QPushButton:hover { background-color: #334155; }
        QPushButton#SidebarToggle { 
            border: 1px solid #334155; 
            background-color: #334155; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #38bdf8; }
        QFrame#Sidebar { background-color: #1e293b; border-right: 1px solid #334155; }
        QLabel#SidebarTitle { color: #f8fafc; font-weight: bold; background-color: transparent;}
        QPushButton#NewNoteBtn { border: 2px solid #cbd5e1; background-color: #1e293b; color: #f8fafc; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #cbd5e1; color: #0f172a; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #cbd5e1; background: transparent; }
    """,
    "Hacker": """
        QWidget { background-color: #000000; color: #00ff00; font-family: 'Courier New', monospace; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #00ff00; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #00ff00; }
        QLabel#MetaData { color: #008800; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #005500; border-radius: 0px; padding: 5px; background-color: #001100; color: #00ff00; }
        QPushButton:hover { background-color: #003300; }
        QPushButton#SidebarToggle { 
            border: 1px solid #005500; 
            background-color: #002200; 
            width: 14px; 
            border-top-right-radius: 0px; 
            border-bottom-right-radius: 0px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #00ff00; }
        QFrame#Sidebar { background-color: #000a00; border-right: 1px solid #005500; }
        QLabel#SidebarTitle { color: #00ff00; font-weight: bold; background-color: transparent; }
        QPushButton#NewNoteBtn { border: 2px solid #00ff00; background-color: #000000; color: #00ff00; border-radius: 0px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #00ff00; color: #000000; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #00ff00; background: transparent; }
    """,
    "Rosé Pine": """
        QWidget { background-color: #191724; color: #e0def4; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #eb6f92; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #e0def4; }
        QLabel#MetaData { color: #908caa; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #26233a; border-radius: 5px; padding: 5px; background-color: #26233a; color: #e0def4; }
        QPushButton:hover { background-color: #31748f; }
        QPushButton#SidebarToggle { 
            border: 1px solid #26233a; 
            background-color: #26233a; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #ebbcba; }
        QFrame#Sidebar { background-color: #1f1d2e; border-right: 1px solid #26233a; }
        QLabel#SidebarTitle { color: #eb6f92; font-weight: bold; background-color: transparent; }
        QPushButton#NewNoteBtn { border: 2px solid #ebbcba; background-color: #1f1d2e; color: #ebbcba; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #ebbcba; color: #191724; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #e0def4; background: transparent; }
        QToolButton:hover { background-color: #26233a; border-radius: 4px; }
    """,
    "Gruvbox": """
        QWidget { background-color: #282828; color: #ebdbb2; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #fabd2f; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #ebdbb2; }
        QLabel#MetaData { color: #928374; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #3c3836; border-radius: 5px; padding: 5px; background-color: #3c3836; color: #ebdbb2; }
        QPushButton:hover { background-color: #504945; }
        QPushButton#SidebarToggle { 
            border: 1px solid #3c3836; 
            background-color: #3c3836; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #fe8019; }
        QFrame#Sidebar { background-color: #1d2021; border-right: 1px solid #3c3836; }
        QLabel#SidebarTitle { color: #fabd2f; font-weight: bold; background-color: transparent;}
        QPushButton#NewNoteBtn { border: 2px solid #fabd2f; background-color: #1d2021; color: #fabd2f; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #fabd2f; color: #282828; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #ebdbb2; background: transparent; }
        QToolButton:hover { background-color: #3c3836; border-radius: 4px; }
    """,
    "Evergreen": """
        QWidget { background-color: #0d1b1e; color: #d0e1d4; font-family: 'Segoe UI', Arial, sans-serif; }
        QLineEdit { border: none; background: transparent; padding: 2px; color: #80ed99; }
        QTextEdit { border: none; font-size: 15px; background: transparent; padding: 5px; color: #d0e1d4; }
        QLabel#MetaData { color: #52796f; font-size: 13px; font-weight: 500; }
        QPushButton { border: 1px solid #284b50; border-radius: 5px; padding: 5px; background-color: #1d3539; color: #d0e1d4; }
        QPushButton:hover { background-color: #284b50; }
        QPushButton#SidebarToggle { 
            border: 1px solid #284b50; 
            background-color: #1d3539; 
            width: 14px; 
            border-top-right-radius: 6px; 
            border-bottom-right-radius: 6px; 
        }
        QPushButton#SidebarToggle:hover { background-color: #57cc99; }
        QFrame#Sidebar { background-color: #15282b; border-right: 1px solid #284b50; }
        QLabel#SidebarTitle { color: #80ed99; font-weight: bold; background-color: transparent; }
        QPushButton#NewNoteBtn { border: 2px solid #80ed99; background-color: #15282b; color: #80ed99; border-radius: 6px; font-weight: bold; }
        QPushButton#NewNoteBtn:hover { background-color: #80ed99; color: #0d1b1e; }
        QToolButton { border: none; font-weight: bold; font-size: 20px; color: #d0e1d4; background: transparent; }
        QToolButton:hover { background-color: #1d3539; border-radius: 4px; }
    """
}


# =====================================================================
# UI
# =====================================================================
class NoteListItem(QWidget):
    def __init__(self, note_id, title, main_window):
        super().__init__()
        self.note_id = note_id
        self.main_window = main_window

        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        self.title_btn = QPushButton(f"› {title}")
        self.title_btn.setFont(QFont("Segoe UI", 11))
        self.title_btn.setStyleSheet("border: none; text-align: left; background: transparent;")
        self.title_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.title_btn.clicked.connect(self.load_note)

        self.menu_btn = QToolButton()
        self.menu_btn.setText("⋮")
        self.menu_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

        menu = QMenu(self)
        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(self.edit_note)
        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self.delete_note)

        menu.addAction(edit_action)
        menu.addAction(delete_action)
        self.menu_btn.setMenu(menu)

        layout.addWidget(self.title_btn)
        layout.addWidget(self.menu_btn)

    def load_note(self):
        self.main_window.open_note(self.note_id)

    def edit_note(self):
        self.main_window.open_note(self.note_id)
        self.main_window.set_edit_mode(True)

    def delete_note(self):
        self.main_window.db.delete_note(self.note_id)
        self.main_window.load_sidebar_notes()
        if self.main_window.current_note_id == self.note_id:
            self.main_window.clear_editor()


class GraphiteWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GRAPHITE")
        self.resize(950, 650)
        self.setWindowIcon(QIcon(os.path.join(BASE_DIR, "logo.png")))

        # Initialize persistent settings
        self.settings = QSettings("GraphiteApp", "ThemeSettings")

        self.db = Database()
        self.db.create_table()

        self.current_note_id = None
        self.is_editing = False
        self.saved_timestamp = ""

        self.setup_ui()

        saved_theme = self.settings.value("theme", "Sepia")
        self.apply_theme(saved_theme)

        self.load_sidebar_notes()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ================= SIDEBAR =================
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setMinimumWidth(0)
        self.sidebar.setMaximumWidth(280)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(15, 15, 15, 15)
        sidebar_layout.setSpacing(12)

        # Top Bar (Big "NOTES" title)
        top_sidebar_layout = QHBoxLayout()
        notes_title = QLabel("NOTES")
        notes_title.setObjectName("SidebarTitle")
        notes_title.setFont(QFont("Segoe UI", 34, QFont.Weight.Bold))

        self.theme_btn = QToolButton()
        self.theme_btn.setText("🎨")
        self.theme_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

        theme_menu = QMenu(self)
        for theme_name in THEMES.keys():
            action = QAction(theme_name, self)
            action.triggered.connect(lambda checked, t=theme_name: self.apply_theme(t))
            theme_menu.addAction(action)
        self.theme_btn.setMenu(theme_menu)

        top_sidebar_layout.addWidget(notes_title)
        top_sidebar_layout.addStretch()
        top_sidebar_layout.addWidget(self.theme_btn)
        sidebar_layout.addLayout(top_sidebar_layout)

        # Large Bold "+ NEW NOTE" Button
        self.new_note_btn = QPushButton("+ NEW NOTE")
        self.new_note_btn.setObjectName("NewNoteBtn")
        self.new_note_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.new_note_btn.setFixedHeight(42)
        self.new_note_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_note_btn.clicked.connect(self.prepare_new_note)
        sidebar_layout.addWidget(self.new_note_btn)

        # Scroll Area for Notes List
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_widget = QWidget()
        self.notes_layout = QVBoxLayout(self.scroll_widget)
        self.notes_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_area.setWidget(self.scroll_widget)
        sidebar_layout.addWidget(self.scroll_area)

        # ================= MAIN CONTENT AREA =================
        self.content_area = QWidget()
        content_layout = QHBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Sidebar Toggle handle bar
        self.toggle_btn = QPushButton("")
        self.toggle_btn.setObjectName("SidebarToggle")
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.toggle_btn.setFixedWidth(14)
        self.toggle_btn.setToolTip("Toggle Sidebar")
        self.toggle_btn.clicked.connect(self.toggle_sidebar)

        # Editor Area
        editor_widget = QWidget()
        editor_layout = QVBoxLayout(editor_widget)
        editor_layout.setContentsMargins(25, 20, 25, 20)

        # Title & Action Buttons
        title_layout = QHBoxLayout()
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Title")
        self.title_input.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self.title_input.textChanged.connect(self.trigger_edit_mode)

        self.btn_cancel = QPushButton("✖")
        self.btn_save = QPushButton("✔")
        self.btn_save.setFixedSize(32, 32)
        self.btn_cancel.setFixedSize(32, 32)
        self.btn_save.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.btn_cancel.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self.save_note)
        self.btn_cancel.clicked.connect(self.cancel_edit)

        self.btn_save.hide()
        self.btn_cancel.hide()

        title_layout.addWidget(self.title_input)
        title_layout.addWidget(self.btn_cancel)
        title_layout.addWidget(self.btn_save)

        # Meta Data Label
        self.meta_label = QLabel("")
        self.meta_label.setObjectName("MetaData")

        # Text Area
        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("start Typing...")
        self.text_area.setFont(QFont("Segoe UI", 12))
        self.text_area.textChanged.connect(self.update_char_count_only)
        self.text_area.textChanged.connect(self.trigger_edit_mode)

        editor_layout.addLayout(title_layout)
        editor_layout.addWidget(self.meta_label)
        editor_layout.addWidget(self.text_area)

        content_layout.addWidget(self.toggle_btn)
        content_layout.addWidget(editor_widget)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_area)

    def apply_theme(self, theme_name):
        if theme_name in THEMES:
            self.setStyleSheet(THEMES[theme_name])
            self.settings.setValue("theme", theme_name)

    def toggle_sidebar(self):
        current_width = self.sidebar.width()
        target_width = 0 if current_width > 50 else 280

        self.anim = QPropertyAnimation(self.sidebar, b"maximumWidth")
        self.anim.setDuration(250)
        self.anim.setStartValue(current_width)
        self.anim.setEndValue(target_width)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutQuart)
        self.anim.start()

    def load_sidebar_notes(self):
        for i in reversed(range(self.notes_layout.count())):
            widget = self.notes_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        notes = self.db.slidebar_note()
        if not notes:
            return

        for note_id, title in notes:
            item = NoteListItem(note_id, title, self)
            self.notes_layout.addWidget(item)

    def trigger_edit_mode(self):
        if not self.is_editing:
            self.set_edit_mode(True)

    def set_edit_mode(self, state):
        self.is_editing = state
        self.btn_save.setVisible(state)
        self.btn_cancel.setVisible(state)

    def update_char_count_only(self):
        char_count = len(self.text_area.toPlainText())
        if self.saved_timestamp:
            self.meta_label.setText(f"{self.saved_timestamp} | {char_count} characters")

    def prepare_new_note(self):
        self.current_note_id = None
        self.title_input.clear()
        self.text_area.clear()
        self.saved_timestamp = datetime.now().strftime("%d %B %I:%M %p")
        self.set_edit_mode(True)
        self.update_char_count_only()
        self.title_input.setFocus()

    def open_note(self, note_id):
        note = self.db.view_note(note_id)
        if note:
            self.title_input.blockSignals(True)
            self.text_area.blockSignals(True)

            self.current_note_id = note_id
            self.title_input.setText(note[0])
            self.text_area.setPlainText(note[1])

            if len(note) >= 3 and note[2]:
                if isinstance(note[2], datetime):
                    self.saved_timestamp = note[2].strftime("%d %B %I:%M %p")
                else:
                    self.saved_timestamp = str(note[2])
            else:
                self.saved_timestamp = datetime.now().strftime("%d %B %I:%M %p")

            self.update_char_count_only()
            self.set_edit_mode(False)

            self.title_input.blockSignals(False)
            self.text_area.blockSignals(False)

    def save_note(self):
        title = self.title_input.text().strip() or "Untitled"
        content = self.text_area.toPlainText()

        self.saved_timestamp = datetime.now().strftime("%d %B %I:%M %p")

        if self.current_note_id is None:
            self.current_note_id = self.db.create_note(title, content)
        else:
            self.db.EDIT_note(self.current_note_id, title, content)

        self.set_edit_mode(False)
        self.load_sidebar_notes()
        self.update_char_count_only()

    def cancel_edit(self):
        self.set_edit_mode(False)
        if self.current_note_id:
            self.open_note(self.current_note_id)
        else:
            self.clear_editor()

    def clear_editor(self):
        self.current_note_id = None
        self.title_input.clear()
        self.text_area.clear()
        self.saved_timestamp = ""
        self.meta_label.setText("Start Typing...")
        self.set_edit_mode(False)