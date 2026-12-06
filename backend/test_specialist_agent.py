
from app.agents.lead_agent import create_agent_plan
from app.agents.specialist_agent import run_specialist


def test_specialist_agent_execution():
    """
    Verify that a specialist agent can execute a task
    and return findings.

    AI execution is intentionally not performed during
    pytest collection. This test uses a mock response.
    """

    from unittest.mock import patch

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    plan = create_agent_plan(task)

    specialist = next(
        agent for agent in plan.agents
        if "reviewer" not in agent.name.lower()
    )

    with patch(
        "app.agents.specialist_agent.generate_response",
        return_value="Sample specialist findings for testing."
    ):

        result = run_specialist(
            specialist,
            task,
            plan.task_understanding
        )

    assert isinstance(result, dict)
    assert result["agent_name"] == specialist.name
    assert result["findings"] == (
        "Sample specialist findings for testing."
    )


if __name__ == "__main__":

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    print("Creating specialist team...")

    plan = create_agent_plan(task)

    specialist = next(
        agent for agent in plan.agents
        if "reviewer" not in agent.name.lower()
    )

    print("\nSelected Agent:", specialist.name)
    print("Executing specialist...\n")

    result = run_specialist(
        specialist,
        task,
        plan.task_understanding
    )

    print("SPECIALIST FINDINGS:")
    print(result["findings"])
