
import sqlite3
from pathlib import Path

# Store the database inside the backend folder
BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"
DATABASE_PATH = DATA_DIR / "synapse.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS agent_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                event_type TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata_json TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def record_event(
    run_id: str,
    agent_name: str,
    event_type: str,
    content: str,
    metadata_json: str = None
):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO agent_events (
                run_id,
                agent_name,
                event_type,
                content,
                metadata_json
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            run_id,
            agent_name,
            event_type,
            content,
            metadata_json
        ))

        connection.commit()

    finally:
        connection.close()


def get_run_trace(run_id: str):
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                id,
                run_id,
                agent_name,
                event_type,
                content,
                metadata_json,
                timestamp
            FROM agent_events
            WHERE run_id = ?
            ORDER BY id ASC
        """, (run_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("SYNAPSE Trace Ledger database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")
