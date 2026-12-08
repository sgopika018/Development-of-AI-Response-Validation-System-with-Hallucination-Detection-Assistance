import json, os, sqlite3
from . import config


def _conn():
    os.makedirs(os.path.dirname(os.path.abspath(config.DB_PATH)), exist_ok=True)
    c = sqlite3.connect(config.DB_PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, question TEXT,
        support_score REAL, risk TEXT, data TEXT)""")
    return c


def save(report):
    d = report.to_dict() if hasattr(report, "to_dict") else report
    with _conn() as c:
        cur = c.execute("INSERT INTO reports(created_at,question,support_score,risk,data) VALUES(?,?,?,?,?)",
                        (d["created_at"], d["question"], d["support_score"], d["risk"], json.dumps(d)))
        return cur.lastrowid


def list_reports(limit=100):
    with _conn() as c:
        return c.execute("SELECT id,created_at,question,support_score,risk FROM reports ORDER BY id DESC LIMIT ?",
                         (limit,)).fetchall()


def get(report_id):
    with _conn() as c:
        row = c.execute("SELECT data FROM reports WHERE id=?", (report_id,)).fetchone()
    return json.loads(row[0]) if row else None
