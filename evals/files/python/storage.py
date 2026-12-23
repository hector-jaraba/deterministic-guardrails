import sqlite3
from contextlib import closing


def remember(path, tenant, event_id, body):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS inbox ("
            "tenant TEXT, event_id TEXT, body TEXT, PRIMARY KEY (tenant, event_id))"
        )
        db.execute(
            "INSERT OR IGNORE INTO inbox VALUES (?, ?, ?)", (tenant, event_id, body)
        )
        return db.execute(
            "SELECT body FROM inbox WHERE tenant = ? AND event_id = ?",
            (tenant, event_id),
        ).fetchone()[0]
