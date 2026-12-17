
import sqlite3
from pathlib import Path
from uuid import uuid4
from datetime import datetime


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
DB_PATH = DATA_DIR / "assistente.db"


def connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_conversation
            ON messages(conversation_id, id)
        """)


def create_conversation(title="Nova conversa"):
    conversation_id = str(uuid4())
    now = datetime.now().isoformat(timespec="seconds")

    with connect() as conn:
        conn.execute("""
            INSERT INTO conversations
            (id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?)
        """, (conversation_id, title, now, now))

    return conversation_id


def list_conversations():
    with connect() as conn:
        rows = conn.execute("""
            SELECT id, title, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


def conversation_exists(conversation_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT id FROM conversations WHERE id = ?
        """, (conversation_id,)).fetchone()

    return row is not None


def add_message(conversation_id, role, content):
    now = datetime.now().isoformat(timespec="seconds")

    with connect() as conn:
        conn.execute("""
            INSERT INTO messages
            (conversation_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
        """, (conversation_id, role, content, now))

        conn.execute("""
            UPDATE conversations
            SET updated_at = ?
            WHERE id = ?
        """, (now, conversation_id))


def get_messages(conversation_id, limit=None):
    with connect() as conn:

        if limit is None:
            rows = conn.execute("""
                SELECT role, content, created_at
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id ASC
            """, (conversation_id,)).fetchall()

        else:
            rows = conn.execute("""
                SELECT role, content, created_at
                FROM (
                    SELECT id, role, content, created_at
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                )
                ORDER BY id ASC
            """, (conversation_id, limit)).fetchall()

    return [dict(row) for row in rows]


def update_conversation_title(conversation_id, title):
    with connect() as conn:
        conn.execute("""
            UPDATE conversations
            SET title = ?
            WHERE id = ?
        """, (title[:60], conversation_id))


def delete_conversation(conversation_id):
    with connect() as conn:
        conn.execute("""
            DELETE FROM conversations WHERE id = ?
        """, (conversation_id,))
