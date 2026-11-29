
from app.agents.specialist_agent import run_specialist


def run_specialist_team(plan, task: str) -> list:
    """
    Executes all specialist agents created by the Lead Agent.
    The Reviewer Agent is reserved for the verification stage.
    """

    results = []

    # Exclude the Reviewer Agent for now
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

        results.append(result)

        print(f"Completed: {agent.name}")

    return results
