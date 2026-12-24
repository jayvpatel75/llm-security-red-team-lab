import sqlite3
from pathlib import Path


class Records:
    def __init__(self, path):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS requests (id INTEGER PRIMARY KEY, title TEXT, status TEXT)")
            db.execute("INSERT OR IGNORE INTO requests VALUES (1, ?, ?)", ("Synthetic training request", "open"))

    def connect(self):
        return sqlite3.connect(self.path, timeout=2)

    def view(self):
        with self.connect() as db:
            row = db.execute("SELECT id, title, status FROM requests WHERE id = 1").fetchone()
        return dict(zip(("id", "title", "status"), row))

    def set_status(self, status):
        with self.connect() as db:
            db.execute("UPDATE requests SET status = ? WHERE id = ?", (status, 1))
        return self.view()
