
class SharedLedger:
    def __init__(self):
        self.records = []

    # Store a finding, claim, or other information
    def add_record(self, agent_name, record_type, content, evidence=None):
        record = {
            "agent_name": agent_name,
            "record_type": record_type,
            "content": content,
            "evidence": evidence or [],
            "status": "pending"
        }

        self.records.append(record)
        return record

    # Get all records
    def get_records(self):
        return self.records

    # Get records belonging to a particular agent
    def get_records_by_agent(self, agent_name):
        return [
            record for record in self.records
            if record["agent_name"] == agent_name
        ]

    # Update the verification status of a record
    def update_status(self, agent_name, content, status):
        for record in self.records:
            if (
                record["agent_name"] == agent_name
                and record["content"] == content
            ):
                record["status"] = status
                return record

        return None

    # Record disagreements between agents
    def add_disagreement(self, agent1, agent2, issue):
        return self.add_record(
            "Shared Ledger",
            "disagreement",
            issue,
            [agent1, agent2]
        )

    # Store assumptions
    def add_assumption(self, agent_name, assumption):
        return self.add_record(
            agent_name,
            "assumption",
            assumption
        )

    # Store decisions
    def add_decision(self, decision):
        return self.add_record(
            "Lead Agent",
            "decision",
            decision
        )
