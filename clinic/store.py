"""A small database that remembers every accepted request."""
import json
import sqlite3
import threading


class Store:
    def __init__(self, path, safe=True):
        self.lock = threading.Lock()  # one thread uses the database at a time
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("PRAGMA journal_mode=WAL")
        # FULL waits for the disk on every save; OFF is faster but less safe
        self.db.execute("PRAGMA synchronous=" + ("FULL" if safe else "OFF"))
        self.db.execute("CREATE TABLE IF NOT EXISTS jobs "
                        "(id TEXT PRIMARY KEY, data TEXT NOT NULL, risk REAL)")
        self.db.commit()

    def add(self, job_id, data):
        """Save a new request. Returns False if the id already exists."""
        with self.lock, self.db:
            cursor = self.db.execute("INSERT OR IGNORE INTO jobs (id, data) VALUES (?, ?)",
                                     (job_id, json.dumps(data)))
            return cursor.rowcount == 1

    def finish(self, job_id, risk):
        with self.lock, self.db:
            self.db.execute("UPDATE jobs SET risk = ? WHERE id = ?", (risk, job_id))

    def unfinished(self):
        with self.lock:
            rows = self.db.execute("SELECT id, data FROM jobs WHERE risk IS NULL").fetchall()
        return [(job_id, json.loads(data)) for job_id, data in rows]

    def risk(self, job_id):
        with self.lock:
            row = self.db.execute("SELECT risk FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return row[0] if row else None

    def count_finished(self):
        with self.lock:
            return self.db.execute("SELECT COUNT(risk) FROM jobs").fetchone()[0]

    def close(self):
        self.db.close()