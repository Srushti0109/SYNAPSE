
from agent_collaboration.specialist_agents import SpecialistAgentManager
from agent_collaboration.shared_ledger import SharedLedger
from agent_collaboration.agent_communication import AgentCommunication
from agent_collaboration.reviewer_verification import Reviewer
from agent_collaboration.execution_records import ExecutionRecords


def run_collaboration_demo():

    # Create the five system components
    agent_manager = SpecialistAgentManager()
    ledger = SharedLedger()
    communication = AgentCommunication()
    reviewer = Reviewer()
    execution_logs = ExecutionRecords()

    task_id = "SYNAPSE-DEMO-001"

    # Step 1: Create specialist agents
    research_agent = agent_manager.create_agent(
        "Research Agent",
        "Market Research Specialist",
        "Research the market demand for solar energy"
    )

    finance_agent = agent_manager.create_agent(
        "Finance Agent",
        "Financial Specialist",
        "Analyse the financial impact of solar energy"
    )

    execution_logs.add_record(
        task_id,
        "Lead Agent",
        "team_created",
        "Created Research Agent and Finance Agent"
    )

    # Step 2: Simulate specialist agent outputs
    # These are sample outputs, not real AI-generated findings.
    research_output = (
        "Solar energy may have strong market demand. "
        "This sample finding needs supporting evidence."
    )

    finance_output = (
        "Installation costs may affect the profitability "
        "of solar energy projects."
    )

    agent_manager.update_agent(
        "Research Agent", "completed", research_output
    )

    agent_manager.update_agent(
        "Finance Agent", "completed", finance_output
    )

    # Step 3: Store findings in the shared ledger
    ledger.add_record(
        "Research Agent",
        "finding",
        research_output
    )

    ledger.add_record(
        "Finance Agent",
        "finding",
        finance_output
    )

    execution_logs.add_record(
        task_id,
        "Research Agent",
        "finding_submitted",
        research_output
    )

    execution_logs.add_record(
        task_id,
        "Finance Agent",
        "finding_submitted",
        finance_output
    )

    # Step 4: Agents communicate
    communication.send_message(
        "Research Agent",
        "Finance Agent",
        "Please consider the market demand in your analysis."
    )

    communication.send_message(
        "Finance Agent",
        "Research Agent",
        "We should also consider installation costs."
    )

    # Step 5: Reviewer checks the research claim
    review = reviewer.review_claim(
        "Research Agent",
        research_output,
        evidence=[]
    )

    execution_logs.add_record(
        task_id,
        "Reviewer Agent",
        "review_started",
        "Checked research finding and requested evidence"
    )

    # Step 6: Reviewer challenges the research agent
    communication.send_challenge(
        "Reviewer Agent",
        "Research Agent",
        "Please provide supporting evidence for your claim."
    )

    reviewer.request_correction(review)

    # Step 7: Research agent submits a correction
    corrected_claim = (
        "Solar energy may have market demand, "
        "but this claim requires reliable market data."
    )

    evidence = [
        "Sample evidence placeholder - replace with a real source"
    ]

    reviewer.submit_correction(
        review,
        corrected_claim,
        evidence
    )

    communication.send_correction(
        "Research Agent",
        "Reviewer Agent",
        "I have revised the claim and added an evidence placeholder."
    )

    ledger.add_record(
        "Research Agent",
        "corrected_finding",
        corrected_claim,
        evidence
    )

    execution_logs.add_record(
        task_id,
        "Research Agent",
        "correction_submitted",
        corrected_claim
    )

    # Step 8: Final review
    # False because the sample evidence has not actually been verified.
    reviewer.finalize_review(review, is_supported=False)

    execution_logs.add_record(
        task_id,
        "Reviewer Agent",
        "review_completed",
        review["status"]
    )

    # Step 9: Return the complete workflow result
    return {
        "task_id": task_id,
        "agents": agent_manager.get_agents(),
        "shared_ledger": ledger.get_records(),
        "communication": communication.get_all_messages(),
        "reviews": reviewer.get_reviews(),
        "execution_records": execution_logs.get_task_records(task_id)
    }


if __name__ == "__main__":
    result = run_collaboration_demo()

    print("\n========== SYNAPSE WORKFLOW ==========")
    print("Task ID:", result["task_id"])

    print("\n--- Specialist Agents ---")
    for agent in result["agents"]:
        print(agent["name"], "-", agent["status"])

    print("\n--- Shared Ledger ---")
    for record in result["shared_ledger"]:
        print(record["record_type"], ":", record["content"])

    print("\n--- Agent Communication ---")
    for message in result["communication"]:
        print(
            message["sender"],
            "->",
            message["receiver"],
            ":",
            message["message"]
        )

    print("\n--- Reviewer Result ---")
    for review in result["reviews"]:
        print("Status:", review["status"])
        print("Feedback:", review["feedback"])

    print("\n--- Execution History ---")
    for record in result["execution_records"]:
        print(
            record["agent_name"],
            "-",
            record["action"]
        )
