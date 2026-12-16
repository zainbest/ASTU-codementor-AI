"""SQLite persistence for AI Agent conversations and messages."""
import sqlite3
from datetime import datetime, timezone
from typing import Any
from src.progress_store import DB_PATH, _connect, initialize as initialize_progress


def _now():
    return datetime.now(timezone.utc).isoformat()


def _connection():
    db = _connect()
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize():
    initialize_progress()
    with _connection() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS agent_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New conversation',
                subject TEXT NOT NULL DEFAULT 'dsa',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS agent_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user','assistant')),
                content TEXT NOT NULL,
                tool_trace TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL,
                FOREIGN KEY(conversation_id) REFERENCES agent_conversations(id)
                    ON DELETE CASCADE
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_agent_messages_conversation ON agent_messages(conversation_id, id)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_agent_conversations_updated ON agent_conversations(updated_at DESC)")


def create_conversation(subject: str = "dsa", title: str = "New conversation") -> dict[str, Any]:
    initialize()
    now = _now()
    with _connection() as db:
        cur = db.execute(
            "INSERT INTO agent_conversations(title,subject,created_at,updated_at) VALUES(?,?,?,?)",
            (title[:100], subject, now, now)
        )
        row = db.execute("SELECT * FROM agent_conversations WHERE id=?", (cur.lastrowid,)).fetchone()
    return dict(row)


def list_conversations(search: str = "", limit: int = 100) -> list[dict[str, Any]]:
    initialize()
    query = """
        SELECT c.id,c.title,c.subject,c.created_at,c.updated_at,
               COUNT(m.id) AS message_count
        FROM agent_conversations c
        LEFT JOIN agent_messages m ON m.conversation_id=c.id
    """
    params: list[Any] = []
    if search.strip():
        query += " WHERE c.title LIKE ? OR EXISTS (SELECT 1 FROM agent_messages sm WHERE sm.conversation_id=c.id AND sm.content LIKE ?)"
        term = f"%{search.strip()[:120]}%"
        params.extend([term, term])
    query += " GROUP BY c.id ORDER BY c.updated_at DESC LIMIT ?"
    params.append(max(1, min(int(limit), 200)))
    with _connection() as db:
        rows = db.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_conversation(conversation_id: int) -> dict[str, Any] | None:
    initialize()
    with _connection() as db:
        conversation = db.execute(
            "SELECT * FROM agent_conversations WHERE id=?", (conversation_id,)
        ).fetchone()
        if not conversation:
            return None
        messages = db.execute(
            "SELECT id,role,content,tool_trace,created_at FROM agent_messages WHERE conversation_id=? ORDER BY id",
            (conversation_id,)
        ).fetchall()
    result = dict(conversation)
    result["messages"] = []
    import json
    for row in messages:
        item = dict(row)
        try:
            item["tool_trace"] = json.loads(item["tool_trace"] or "[]")
        except (TypeError, ValueError):
            item["tool_trace"] = []
        result["messages"].append(item)
    return result


def add_exchange(conversation_id: int, subject: str, user_message: str,
                 assistant_message: str, tool_trace: list | None = None) -> None:
    import json
    initialize()
    now = _now()
    with _connection() as db:
        exists = db.execute("SELECT id FROM agent_conversations WHERE id=?", (conversation_id,)).fetchone()
        if not exists:
            raise ValueError("Conversation not found.")
        count = db.execute("SELECT COUNT(*) FROM agent_messages WHERE conversation_id=?", (conversation_id,)).fetchone()[0]
        if count == 0:
            title = " ".join(user_message.strip().split())[:72] or "New conversation"
            db.execute("UPDATE agent_conversations SET title=?, subject=? WHERE id=?", (title, subject, conversation_id))
        else:
            db.execute("UPDATE agent_conversations SET subject=? WHERE id=?", (subject, conversation_id))
        db.execute(
            "INSERT INTO agent_messages(conversation_id,role,content,created_at) VALUES(?,?,?,?)",
            (conversation_id, "user", user_message, now)
        )
        db.execute(
            "INSERT INTO agent_messages(conversation_id,role,content,tool_trace,created_at) VALUES(?,?,?,?,?)",
            (conversation_id, "assistant", assistant_message, json.dumps(tool_trace or [], ensure_ascii=False), now)
        )
        db.execute("UPDATE agent_conversations SET updated_at=? WHERE id=?", (now, conversation_id))


def rename_conversation(conversation_id: int, title: str) -> bool:
    initialize()
    with _connection() as db:
        cur = db.execute(
            "UPDATE agent_conversations SET title=?, updated_at=? WHERE id=?",
            (title.strip()[:100], _now(), conversation_id)
        )
    return cur.rowcount > 0


def delete_conversation(conversation_id: int) -> bool:
    initialize()
    with _connection() as db:
        db.execute("PRAGMA foreign_keys=ON")
        cur = db.execute("DELETE FROM agent_conversations WHERE id=?", (conversation_id,))
    return cur.rowcount > 0
