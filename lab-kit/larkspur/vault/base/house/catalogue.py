"""The catalogue lives in SQLite so the website can search it."""
import sqlite3


def open_catalogue(lots):
    """An in-memory catalogue holding `lots`."""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE lots (id TEXT PRIMARY KEY, title TEXT, status TEXT, start_cents INT, reserve_cents INT, consignor TEXT)")
    conn.executemany(
        "INSERT INTO lots VALUES (?, ?, ?, ?, ?, ?)",
        [(l.id, l.title, l.status, l.start_cents, l.reserve_cents, l.consignor) for l in lots],
    )
    return conn


def search(conn, text, **options):
    """Open lots whose title contains `text`, as (id, title) pairs. Option: limit (default 20)."""
    limit = int(options.get("limit", 20))
    rows = conn.execute(
        "SELECT id, title FROM lots WHERE status = 'open' AND title LIKE ? ORDER BY id LIMIT ?",
        (f"%{text}%", limit),
    )
    return rows.fetchall()
