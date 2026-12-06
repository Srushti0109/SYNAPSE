
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team


def test_specialist_team_execution():
    """Test specialist team execution without real AI API calls."""

    from unittest.mock import patch
    from app.models.agent_plan import AgentPlan, AgentSpec

    task = "Analyse rural electric vehicle market expansion."

    mock_plan = AgentPlan(
        task_understanding="Analyse rural EV market expansion.",
        agents=[
            AgentSpec(
                name="Market Research Agent",
                role="Market Analyst",
                responsibility="Analyse market demand."
            ),
            AgentSpec(
                name="Financial Analyst",
                role="Financial Expert",
                responsibility="Analyse financial feasibility."
            )
        ]
    )

    with patch(
        "app.agents.agent_manager.run_specialist",
        side_effect=[
            {
                "agent_name": "Market Research Agent",
                "role": "Market Analyst",
                "responsibility": "Analyse market demand.",
                "findings": "Sample market findings."
            },
            {
                "agent_name": "Financial Analyst",
                "role": "Financial Expert",
                "responsibility": "Analyse financial feasibility.",
                "findings": "Sample financial findings."
            }
        ]
    ):
        results = run_specialist_team(
            plan=mock_plan,
            task=task
        )

    assert len(results) == 2
    assert results[0]["agent_name"] == "Market Research Agent"
    assert results[1]["agent_name"] == "Financial Analyst"
    assert all(result["findings"] for result in results)


if __name__ == "__main__":

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    print("STEP 1: Creating dynamic specialist team...")

    plan = create_agent_plan(task)

    print("\nSTEP 2: Executing all specialist agents...")

    results = run_specialist_team(
        plan=plan,
        task=task
    )

    print("\nSTEP 3: TEAM EXECUTION SUMMARY")

    for index, result in enumerate(results, start=1):
        print(f"\n{'=' * 50}")
        print(f"SPECIALIST {index}: {result['agent_name']}")
        print(f"ROLE: {result['role']}")
        print(f"{'=' * 50}")
        print(result["findings"])

    print("\nAll specialist agents completed successfully!")
