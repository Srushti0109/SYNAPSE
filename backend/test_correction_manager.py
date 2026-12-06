
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team
from app.agents.correction_manager import run_correction_loop


def test_correction_loop_returns_expected_structure():
    """Test correction manager without making real AI API calls."""

    from unittest.mock import patch

    task = "Analyse rural electric vehicle market expansion."

    sample_review = {
        "overall_assessment": "The findings need more evidence.",
        "unsupported_claims": [],
        "contradictions": [],
        "missing_information": [],
        "required_corrections": [],
        "approval_status": "APPROVED"
    }

    sample_output = {
        "correction_rounds": 0,
        "approval_status": "APPROVED",
        "review": sample_review
    }

    with patch(
        "app.agents.correction_manager.review_specialist_findings",
        return_value=sample_review
    ):
        final_output = run_correction_loop(
            task=task,
            results=[
                {
                    "agent_name": "Market Research Agent",
                    "role": "Market Analyst",
                    "responsibility": "Analyse market demand.",
                    "findings": "Sample findings."
                }
            ],
            run_id="pytest_test_run"
        )

    assert isinstance(final_output, dict)
    assert "correction_rounds" in final_output
    assert "approval_status" in final_output
    assert "review" in final_output


if __name__ == "__main__":

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    print("\nSTEP 1: Creating specialist team...")

    plan = create_agent_plan(task)

    print("\nRun ID:", plan.run_id)

    print("\nSTEP 2: Executing specialist agents...")

    results = run_specialist_team(
        plan=plan,
        task=task
    )

    print("\nSTEP 3: Starting review and correction cycle...")

    final_output = run_correction_loop(
        task=task,
        results=results,
        run_id=plan.run_id
    )

    print("\n" + "=" * 55)
    print("SYNAPSE FINAL REPORT")
    print("=" * 55)

    print("\nRun ID:", plan.run_id)
    print("\nCorrection rounds:", final_output["correction_rounds"])
    print("\nFinal approval status:", final_output["approval_status"])

    print("\nFinal reviewer report:")
    print(final_output["review"])

    print("\nSYNAPSE CORRECTION TEST COMPLETED")
