import sqlite3
from app.models import now_iso

def get_conn(db_path: str):
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def insert_message(conn, msg):
    try:
        conn.execute(
            """INSERT INTO messages
            (message_id, from_msisdn, to_msisdn, ts, text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                msg["message_id"],
                msg["from"],
                msg["to"],
                msg["ts"],
                msg.get("text"),
                now_iso()
            )
        )
        conn.commit()
        return "created"
    except sqlite3.IntegrityError:
        return "duplicate"

def query_messages(conn, limit, offset, from_, since, q):
    filters = []
    params = []

    if from_:
        filters.append("from_msisdn = ?")
        params.append(from_)
    if since:
        filters.append("ts >= ?")
        params.append(since)
    if q:
        filters.append("LOWER(text) LIKE ?")
        params.append(f"%{q.lower()}%")

    where = "WHERE " + " AND ".join(filters) if filters else ""

    total = conn.execute(
        f"SELECT COUNT(*) FROM messages {where}", params
    ).fetchone()[0]

    rows = conn.execute(
        f"""SELECT message_id, from_msisdn as 'from', to_msisdn as 'to', ts, text
            FROM messages
            {where}
            ORDER BY ts ASC, message_id ASC
            LIMIT ? OFFSET ?""",
        params + [limit, offset]
    ).fetchall()

    return total, [dict(r) for r in rows]

def stats(conn):
    total = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    senders = conn.execute(
        "SELECT COUNT(DISTINCT from_msisdn) FROM messages"
    ).fetchone()[0]

    per_sender = conn.execute(
        """SELECT from_msisdn as 'from', COUNT(*) as count
           FROM messages
           GROUP BY from_msisdn
           ORDER BY count DESC
           LIMIT 10"""
    ).fetchall()

    first = conn.execute(
        "SELECT MIN(ts) FROM messages"
    ).fetchone()[0]

    last = conn.execute(
        "SELECT MAX(ts) FROM messages"
    ).fetchone()[0]

    return {
        "total_messages": total,
        "senders_count": senders,
        "messages_per_sender": [dict(r) for r in per_sender],
        "first_message_ts": first,
        "last_message_ts": last
    }
