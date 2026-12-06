# Retrieving the tasks from tasks.db file
import sqlite3, os

def get_tasks():
    DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),"tasks.db")
    con = sqlite3.connect(DB_PATH)
            
    cur = con.cursor()
    cur.execute("""
            CREATE TABLE IF NOT EXISTS TASKS(
            TASK_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            TASK TEXT NOT NULL,
            DUE TEXT,
            STATUS TEXT DEFAULT 'INCOMPLETE')
            """)

    cur.execute("""SELECT * FROM TASKS ORDER BY STATUS = 'COMPLETE', TASK_ID""")

    data = cur.fetchall()
    return data