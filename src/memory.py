import sqlite3
import uuid
from datetime import datetime

MEMORY_DB_PATH = "data/memory.db"


def init_memory_db():
    """Initialize the memory database with required tables."""
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            conversation_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            message_id TEXT PRIMARY KEY,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id)
        )
    """)

    conn.commit()
    conn.close()


def create_conversation(conversation_id: str = None) -> str:
    """Create a new conversation and return its ID."""
    if conversation_id is None:
        conversation_id = str(uuid.uuid4())

    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()

    now = datetime.now().isoformat()
    cursor.execute(
        "INSERT OR IGNORE INTO conversations VALUES (?, ?, ?)",
        (conversation_id, now, now)
    )

    conn.commit()
    conn.close()
    return conversation_id


def save_message(conversation_id: str, role: str, content: str):
    """Save a message to the database."""
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()

    now = datetime.now().isoformat()
    message_id = str(uuid.uuid4())

    cursor.execute(
        "INSERT INTO messages VALUES (?, ?, ?, ?, ?)",
        (message_id, conversation_id, role, content, now)
    )

    cursor.execute(
        "UPDATE conversations SET updated_at = ? WHERE conversation_id = ?",
        (now, conversation_id)
    )

    conn.commit()
    conn.close()


def get_conversation_history(conversation_id: str, n: int = 6) -> list:
    """Retrieve the last n turns from the conversation history."""
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content FROM messages
        WHERE conversation_id = ?
        ORDER BY timestamp DESC
        LIMIT ?
    """, (conversation_id, n * 2))

    rows = cursor.fetchall()
    conn.close()

    # Reverse to get chronological order
    rows.reverse()
    return [{"role": row[0], "content": row[1]} for row in rows]


def format_history_for_prompt(history: list) -> str:
    """Format conversation history as a string for the prompt."""
    if not history:
        return ""

    formatted = "Previous conversation:\n"
    for msg in history:
        role = "User" if msg["role"] == "user" else "Assistant"
        formatted += f"{role}: {msg['content']}\n"
    return formatted + "\n"


def conversation_exists(conversation_id: str) -> bool:
    """Check if a conversation exists in the database."""
    conn = sqlite3.connect(MEMORY_DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT 1 FROM conversations WHERE conversation_id = ?",
        (conversation_id,)
    )
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


# Initialize the database when module is imported
init_memory_db()