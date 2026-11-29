
import json

from app.services.gemini_service import generate_response
from app.agents.reviewer_agent import review_specialist_findings


MAX_CORRECTION_ROUNDS = 2


def revise_specialist_findings(
    task: str,
    result: dict,
    review: dict,
    round_number: int
) -> dict:
    """
    Revises a specialist's findings using independent reviewer feedback.
    """

    prompt = f"""
You are {result["agent_name"]}, working as a specialist inside SYNAPSE.

ORIGINAL USER TASK:
{task}

YOUR ROLE:
{result["role"]}

YOUR RESPONSIBILITY:
{result["responsibility"]}

YOUR PREVIOUS FINDINGS:
{result["findings"]}

INDEPENDENT REVIEWER'S FEEDBACK:
{json.dumps(review, indent=2)}

YOUR INSTRUCTIONS:
1. Carefully examine the reviewer's feedback.
2. Correct unsupported or speculative claims.
3. Address contradictions relevant to your responsibility.
4. Clearly separate verified facts, assumptions, and unknown information.
5. Do not invent statistics, sources, URLs, or evidence.
6. If information cannot be verified, explicitly say so.
7. Preserve useful findings from your previous analysis.
8. Improve the quality and accuracy of your analysis.

This is correction round {round_number}.

Return your complete revised findings using these headings:

FINDINGS:
KEY CLAIMS:
ASSUMPTIONS:
RISKS:
INFORMATION NEEDING VERIFICATION:
CORRECTIONS MADE:
"""

    revised_findings = generate_response(prompt)

    return {
        **result,
        "findings": revised_findings,
        "revision_round": round_number
    }


def run_correction_loop(task: str, results: list) -> dict:
    """
    Runs the initial review and a maximum of two correction rounds.
    """

    current_results = results
    correction_rounds = 0

    print("\nSTEP 1: Initial independent review...")

    review = review_specialist_findings(
        task=task,
        results=current_results
    )

    print(
        f"Initial review status: {review['approval_status']}"
    )

    while (
        review["approval_status"] == "NEEDS_REVISION"
        and correction_rounds < MAX_CORRECTION_ROUNDS
    ):

        correction_rounds += 1

        print(
            f"\nSTEP 2: Starting correction round "
            f"{correction_rounds}..."
        )

        revised_results = []

        for result in current_results:

            print(f"Revising: {result['agent_name']}")

            revised_result = revise_specialist_findings(
                task=task,
                result=result,
                review=review,
                round_number=correction_rounds
            )

            revised_results.append(revised_result)

            print(f"Completed revision: {result['agent_name']}")

        current_results = revised_results

        print("\nSTEP 3: Reviewer checking revised findings...")

        review = review_specialist_findings(
            task=task,
            results=current_results
        )

        print(
            f"Review status after round {correction_rounds}: "
            f"{review['approval_status']}"
        )

    return {
        "results": current_results,
        "review": review,
        "correction_rounds": correction_rounds,
        "approval_status": review["approval_status"]
    }
