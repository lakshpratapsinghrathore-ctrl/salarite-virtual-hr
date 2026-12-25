from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import sqlite3

app = FastAPI()

def db():
    return sqlite3.connect("salarite.db")

# Create tables
with db() as con:
    con.execute("""
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            hr TEXT,
            deadline TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS interviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            date TEXT,
            time TEXT,
            mode TEXT
        )
    """)

# Data models
class Task(BaseModel):
    task: str
    hr: str
    deadline: str

class Interview(BaseModel):
    name: str
    date: str
    time: str
    mode: str

class Status(BaseModel):
    status: str

# Add task
@app.post("/tasks")
def add_task(t: Task):
    with db() as con:
        con.execute(
            "INSERT INTO tasks(task,hr,deadline) VALUES(?,?,?)",
            (t.task, t.hr, t.deadline)
        )
    return {"message": "Task added"}

# Get tasks
@app.get("/tasks")
def get_tasks():
    con = db()
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    con.close()
    return [dict(row) for row in rows]

# Update task status
@app.put("/tasks/{id}")
def update_task(id: int, s: Status):
    with db() as con:
        con.execute(
            "UPDATE tasks SET status=? WHERE id=?",
            (s.status, id)
        )
    return {"message": "Status updated"}

# Schedule interview
@app.post("/interviews")
def add_interview(i: Interview):
    with db() as con:
        con.execute(
            "INSERT INTO interviews(name,date,time,mode) VALUES(?,?,?,?)",
            (i.name, i.date, i.time, i.mode)
        )
    return {"message": "Interview scheduled"}

# Get interviews
@app.get("/interviews")
def get_interviews():
    con = db()
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT * FROM interviews ORDER BY id DESC"
    ).fetchall()
    con.close()
    return [dict(row) for row in rows]

# Serve HTML
app.mount("/", StaticFiles(directory=".", html=True), name="frontend")