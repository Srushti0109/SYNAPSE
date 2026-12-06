
from app.agents.lead_agent import create_agent_plan


def test_lead_agent_creates_valid_plan():
    """Test lead-agent plan creation without a real API call."""

    from unittest.mock import patch
    from app.models.agent_plan import AgentPlan, AgentSpec

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    mock_plan = AgentPlan(
        task_understanding="Analyse rural EV market expansion.",
        agents=[
            AgentSpec(
                name="Market Research Agent",
                role="Market Analyst",
                responsibility="Analyse rural EV market demand."
            ),
            AgentSpec(
                name="Financial Analyst",
                role="Financial Expert",
                responsibility="Analyse financial feasibility."
            )
        ]
    )

    with patch(
        "app.agents.lead_agent.generate_response",
        return_value=mock_plan.model_dump_json()
    ):
        plan = create_agent_plan(task)

    assert isinstance(plan, AgentPlan)
    assert len(plan.agents) >= 2
    assert plan.task_understanding


if __name__ == "__main__":

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    print("USER TASK:")
    print(task)

    print("\nVALIDATED LEAD AGENT PLAN:")

    plan = create_agent_plan(task)

    print("\nTask Understanding:")
    print(plan.task_understanding)

    print("\nSpecialist Team:")

    for agent in plan.agents:
        print(f"\nAgent Name: {agent.name}")
        print(f"Role: {agent.role}")
        print(f"Responsibility: {agent.responsibility}")
