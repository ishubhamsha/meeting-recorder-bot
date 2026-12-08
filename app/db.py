import os, sqlite3
from contextlib import contextmanager

DB = os.getenv("DATABASE_PATH", "/data/meetings.db")

@contextmanager
def conn():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()

def init():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT NOT NULL,
            platform TEXT NOT NULL, duration INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            started_at TEXT, finished_at TEXT, drive_url TEXT, error TEXT)""")

def add(url, platform, duration):
    with conn() as c:
        return c.execute("INSERT INTO jobs(url,platform,duration) VALUES(?,?,?)", (url, platform, duration)).lastrowid

def list_jobs(limit=10):
    with conn() as c:
        return c.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

def next_job():
    with conn() as c:
        row = c.execute("SELECT * FROM jobs WHERE status='queued' ORDER BY id LIMIT 1").fetchone()
        if not row: return None
        c.execute("UPDATE jobs SET status='recording', started_at=CURRENT_TIMESTAMP WHERE id=?", (row['id'],))
        return dict(row)

def complete(job_id, drive_url):
    with conn() as c:
        c.execute("UPDATE jobs SET status='complete', finished_at=CURRENT_TIMESTAMP, drive_url=? WHERE id=?", (drive_url, job_id))

def fail(job_id, error):
    with conn() as c:
        c.execute("UPDATE jobs SET status='failed', finished_at=CURRENT_TIMESTAMP, error=? WHERE id=?", (error[:2000], job_id))

def cancel(job_id):
    with conn() as c:
        return c.execute("UPDATE jobs SET status='cancelled' WHERE id=? AND status='queued'", (job_id,)).rowcount > 0
