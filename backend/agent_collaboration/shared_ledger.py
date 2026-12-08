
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

    # Store Evidence Verifier results
    def add_evidence_result(self, evidence_result):

        assessment = evidence_result.get("claim_assessment") or {}

        record = self.add_record(
            agent_name=evidence_result.get(
                "agent_name", "Evidence Verifier"
            ),
            record_type="evidence_verification",
            content=evidence_result.get("claim", ""),
            evidence=evidence_result.get("evidence", [])
        )

        record["status"] = assessment.get(
            "status", "inconclusive"
        )

        record["assessment"] = assessment

        return record

    # Store Reviewer decisions and feedback
    def add_review_result(self, review_result):

        record = self.add_record(
            agent_name=review_result.get(
                "agent_name", "Reviewer Agent"
            ),
            record_type="review",
            content=review_result.get("claim", ""),
            evidence=review_result.get("evidence", [])
        )

        record["status"] = review_result.get(
            "status", "pending"
        )

        record["reviewer_feedback"] = review_result.get(
            "feedback", ""
        )

        record["gemini_assessment"] = review_result.get(
            "gemini_assessment", {}
        )

        record["correction_rounds"] = review_result.get(
            "correction_rounds", 0
        )

        return record

    # Update only the matching review record
    def update_review_result(self, review_result):

        for record in self.records:
            if (
                record["record_type"] == "review"
                and record["content"] == review_result.get("claim", "")
            ):
                record["status"] = review_result.get(
                    "status", "pending"
                )

                record["reviewer_feedback"] = review_result.get(
                    "feedback", ""
                )

                record["correction_rounds"] = review_result.get(
                    "correction_rounds", 0
                )

                return record

        return None

    # Get all review records
    def get_review_records(self):

        return [
            record for record in self.records
            if record["record_type"] == "review"
        ]

    # Get all evidence verification records
    def get_evidence_records(self):

        return [
            record for record in self.records
            if record["record_type"] == "evidence_verification"
        ]
