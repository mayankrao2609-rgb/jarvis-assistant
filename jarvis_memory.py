import os
import sqlite3
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "jarvis_memory.db")


def connect():
    return sqlite3.connect(DB_PATH)


def initialize():
    with connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fact TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def remember(memory):
    memory = memory.strip()
    if not memory:
        return "I need some information to remember."

    with connect() as db:
        db.execute(
            "INSERT INTO memories (fact, created_at) VALUES (?, ?)",
            (memory, datetime.now().isoformat(timespec="seconds")),
        )

    return "I have saved that memory locally."


def recall():
    with connect() as db:
        rows = db.execute(
            "SELECT id, fact FROM memories ORDER BY id DESC"
        ).fetchall()

    if not rows:
        return "My memory database is currently empty."

    return "\n".join(f"{memory_id}. {fact}" for memory_id, fact in rows)


def forget_matching(query):
    query = query.strip().lower()
    if not query:
        return "Please specify what memory I should forget."

    with connect() as db:
        rows = db.execute("SELECT id, fact FROM memories").fetchall()
        matches = [
            memory_id
            for memory_id, fact in rows
            if query in fact.lower()
        ]

        if not matches:
            return "I couldn't find a matching memory."

        db.executemany(
            "DELETE FROM memories WHERE id = ?",
            [(memory_id,) for memory_id in matches],
        )

    count = len(matches)
    return f"I deleted {count} matching memory {'entry' if count == 1 else 'entries'}."


def forget_all():
    with connect() as db:
        db.execute("DELETE FROM memories")
    return "All saved memories have been deleted."


def get_context():
    with connect() as db:
        rows = db.execute(
            "SELECT fact FROM memories ORDER BY id DESC LIMIT 30"
        ).fetchall()
    return "\n".join(row[0] for row in rows)


initialize()
