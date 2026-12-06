
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team
from app.agents.reviewer_agent import review_specialist_findings


def test_reviewer_validates_report_structure():
    """Test reviewer output validation without real API calls."""

    from unittest.mock import patch

    task = "Analyse rural electric vehicle market expansion."

    sample_review = {
        "overall_assessment": "The findings need more evidence.",
        "unsupported_claims": [],
        "contradictions": [],
        "missing_information": [],
        "required_corrections": [],
        "approval_status": "NEEDS_REVISION"
    }

    sample_results = [
        {
            "agent_name": "Market Research Agent",
            "role": "Market Analyst",
            "responsibility": "Analyse market demand.",
            "findings": "Sample market findings."
        }
    ]

    with patch(
        "app.agents.reviewer_agent.generate_response",
        return_value=__import__("json").dumps(sample_review)
    ):
        review = review_specialist_findings(
            task=task,
            results=sample_results
        )

    assert isinstance(review, dict)
    assert "overall_assessment" in review
    assert "unsupported_claims" in review
    assert "contradictions" in review
    assert "missing_information" in review
    assert "required_corrections" in review
    assert review["approval_status"] in [
        "APPROVED",
        "NEEDS_REVISION"
    ]


if __name__ == "__main__":

    task = """
    Analyse whether an Indian startup should expand
    its electric vehicle business into rural markets.
    """

    print("STEP 1: Creating specialist team...")

    plan = create_agent_plan(task)

    print("\nSTEP 2: Executing specialist team...")

    results = run_specialist_team(
        plan=plan,
        task=task
    )

    print("\nSTEP 3: Reviewer examining specialist findings...")

    review = review_specialist_findings(
        task=task,
        results=results
    )

    print("\n" + "=" * 50)
    print("INDEPENDENT REVIEW REPORT")
    print("=" * 50)

    print("\nOverall Assessment:")
    print(review["overall_assessment"])

    print("\nUnsupported Claims:")
    for item in review["unsupported_claims"]:
        print(f"- {item}")

    print("\nContradictions:")
    for item in review["contradictions"]:
        print(f"- {item}")

    print("\nMissing Information:")
    for item in review["missing_information"]:
        print(f"- {item}")

    print("\nRequired Corrections:")
    for item in review["required_corrections"]:
        print(f"- {item}")

    print("\nApproval Status:", review["approval_status"])
