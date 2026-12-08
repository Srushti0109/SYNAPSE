
import sqlite3
from pathlib import Path
import json

# Store the database inside the backend folder
BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"
DATABASE_PATH = DATA_DIR / "synapse.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH, timeout=30)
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

        connection.execute("""
            CREATE TABLE IF NOT EXISTS mcp_tasks (
                task_id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                status TEXT NOT NULL,
                run_id TEXT,
                result_json TEXT,
                error TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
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


def save_mcp_task(task_id, question, status="pending"):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO mcp_tasks (task_id, question, status)
            VALUES (?, ?, ?)
        """, (task_id, question, status))

        connection.commit()
        return True

    finally:
        connection.close()


def update_mcp_task(
    task_id,
    status=None,
    run_id=None,
    result=None,
    error=None
):
    connection = get_connection()

    try:
        existing = connection.execute("""
            SELECT task_id FROM mcp_tasks WHERE task_id = ?
        """, (task_id,)).fetchone()

        if existing is None:
            return False

        result_json = (
            json.dumps(
                result,
                default=lambda obj: (
                    obj.model_dump()
                    if hasattr(obj, "model_dump")
                    else str(obj)
                )
            )
            if result is not None
            else None
        )

        connection.execute("""
            UPDATE mcp_tasks
            SET
                status = COALESCE(?, status),
                run_id = COALESCE(?, run_id),
                result_json = COALESCE(?, result_json),
                error = COALESCE(?, error),
                updated_at = CURRENT_TIMESTAMP
            WHERE task_id = ?
        """, (
            status,
            run_id,
            result_json,
            error,
            task_id
        ))

        connection.commit()
        return True

    finally:
        connection.close()


def get_mcp_task(task_id):
    connection = get_connection()

    try:
        row = connection.execute("""
            SELECT *
            FROM mcp_tasks
            WHERE task_id = ?
        """, (task_id,)).fetchone()

        if row is None:
            return None

        task = dict(row)

        if task["result_json"]:
            task["result"] = json.loads(task["result_json"])
        else:
            task["result"] = None

        return task

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("SYNAPSE database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")
