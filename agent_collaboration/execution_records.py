
from datetime import datetime, timezone


class ExecutionRecords:
    def __init__(self):
        self.records = []

    # Record an activity performed during a task
    def add_record(self, task_id, agent_name, action, details):
        record = {
            "task_id": task_id,
            "agent_name": agent_name,
            "action": action,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        self.records.append(record)
        return record

    # Get all records belonging to a particular task
    def get_task_records(self, task_id):
        return [
            record for record in self.records
            if record["task_id"] == task_id
        ]

    # Get all execution records
    def get_all_records(self):
        return self.records

    # Get records belonging to a particular agent
    def get_agent_records(self, agent_name):
        return [
            record for record in self.records
            if record["agent_name"] == agent_name
        ]

    # Clear records for a task
    def clear_task_records(self, task_id):
        self.records = [
            record for record in self.records
            if record["task_id"] != task_id
        ]
