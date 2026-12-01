
# ==========================================
# SYNAPSE MCP SERVER
# Task Storage Module
# ==========================================

# Temporary in-memory task storage
tasks = {}


def save_task(task_id, task_data):
    """
    Save a new task in storage.
    """
    tasks[task_id] = task_data

    return True


def get_task(task_id):
    """
    Retrieve task information using task ID.
    """
    return tasks.get(task_id)


def update_task(task_id, updates):
    """
    Update existing task information.
    """

    if task_id in tasks:
        tasks[task_id].update(updates)
        return True

    return False


def delete_task(task_id):
    """
    Delete a task from storage.
    """

    if task_id in tasks:
        del tasks[task_id]
        return True

    return False
