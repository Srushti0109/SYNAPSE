
import json

from app.agents.specialist_agent import run_specialist
from app.database.ledger import record_event


def run_specialist_team(plan, task: str) -> list:
    """
    Executes all specialist agents created by the Lead Agent.
    Records every specialist's findings in the Trace Ledger.
    The Reviewer Agent is reserved for the verification stage.
    """

    results = []

    # Exclude the Reviewer Agent
    specialists = [
        agent for agent in plan.agents
        if "reviewer" not in agent.name.lower()
    ]

    if not specialists:
        raise ValueError("No specialist agents found in the plan.")

    # Execute specialists one by one
    for agent in specialists:
        print(f"\nExecuting: {agent.name}")

        result = run_specialist(
            agent=agent,
            task=task,
            task_understanding=plan.task_understanding
        )

        # Save specialist findings in the Trace Ledger
        record_event(
            run_id=plan.run_id,
            agent_name=agent.name,
            event_type="FINDINGS_CREATED",
            content=result["findings"],
            metadata_json=json.dumps({
                "role": agent.role,
                "responsibility": agent.responsibility
            })
        )

        results.append(result)

        print(f"Completed: {agent.name}")

    return results
