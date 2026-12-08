
# ==========================================
# SYNAPSE MCP SERVER
# Persistent SQLite Task Storage
# ==========================================

from app.database.ledger import (
    initialize_database,
    save_mcp_task,
    get_mcp_task,
    update_mcp_task
)


# Ensure database tables exist
initialize_database()


def save_task(task_id, task_data):
    """Save a new MCP task in SQLite."""

    return save_mcp_task(
        task_id=task_id,
        question=task_data["question"],
        status=task_data.get("status", "pending")
    )


def get_task(task_id):
    """Retrieve an MCP task from SQLite."""

    return get_mcp_task(task_id)


def update_task(task_id, updates):
    """Update an existing MCP task."""

    return update_mcp_task(
        task_id=task_id,
        status=updates.get("status"),
        run_id=updates.get("run_id"),
        result=updates.get("result"),
        error=updates.get("error")
    )


def delete_task(task_id):
    """Delete an MCP task from SQLite."""

    from app.database.ledger import get_connection

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM mcp_tasks WHERE task_id = ?",
            (task_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
