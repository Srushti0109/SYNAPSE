import json
import os

from app.services.ai_service import generate_response
from app.agents.reviewer_agent import review_specialist_findings
from app.database.ledger import record_event


MAX_CORRECTION_ROUNDS = 2


def normalize_agent_name(name):
    """Normalize specialist names to avoid spacing/capitalization mismatches."""
    return "".join(str(name).lower().split())


def get_specialist_feedback(agent_name, review):
    """Extract only the reviewer feedback assigned to a specialist."""
    feedback = {
        "unsupported_claims": [],
        "contradictions": [],
        "missing_information": [],
        "required_corrections": []
    }

    normalized_agent = normalize_agent_name(agent_name)

    for item in review.get("unsupported_claims", []):
        if any(
            normalized_agent == normalize_agent_name(name)
            for name in item.get("agents_responsible", [])
        ):
            feedback["unsupported_claims"].append(item)

    for item in review.get("contradictions", []):
        if any(
            normalized_agent == normalize_agent_name(name)
            for name in item.get("agents_involved", [])
        ):
            feedback["contradictions"].append(item)

    for item in review.get("missing_information", []):
        if any(
            normalized_agent == normalize_agent_name(name)
            for name in item.get("agents_responsible", [])
        ):
            feedback["missing_information"].append(item)

    for item in review.get("required_corrections", []):
        if any(
            normalized_agent == normalize_agent_name(name)
            for name in item.get("agents_responsible", [])
        ):
            feedback["required_corrections"].append(item)

    return feedback


def revise_specialist_findings(task, result, review, round_number):
    """Ask a specialist to revise findings using its assigned feedback."""
    agent_name = result["agent_name"]
    specialist_feedback = get_specialist_feedback(agent_name, review)

    prompt = f"""
You are {agent_name}, working as a specialist inside SYNAPSE.

ORIGINAL TASK:
{task}

YOUR ROLE:
{result["role"]}

YOUR RESPONSIBILITY:
{result["responsibility"]}

PREVIOUS FINDINGS:
{result["findings"]}

YOUR ASSIGNED REVIEWER FEEDBACK:
{json.dumps(specialist_feedback, separators=(",", ":"))}

OVERALL REVIEW ASSESSMENT:
{review["overall_assessment"]}

INSTRUCTIONS:
1. Address every objection assigned to you.
2. Resolve contradictions using clear reasoning.
3. Correct unsupported claims.
4. Never invent statistics, sources, URLs or evidence.
5. Separate verified facts, assumptions and unknown information.
6. If evidence is unavailable, disclose this limitation.
7. Preserve useful findings from previous analysis.
8. Stay within your assigned responsibility.
9. Explain how each objection was addressed.
10. Explain any unresolved objection.
11. Avoid repetition and unnecessary background.
12. Keep revised findings concise, ideally under 250 words.

CORRECTION ROUND:
{round_number}

Return revised findings using these headings:
FINDINGS:
KEY CLAIMS:
ASSUMPTIONS:
RISKS:
INFORMATION NEEDING VERIFICATION:
OBJECTION-BY-OBJECTION RESPONSES:
CORRECTIONS MADE:
UNRESOLVED ISSUES:
"""

    revision_provider = os.getenv(
        "REVISION_AI_PROVIDER",
        os.getenv("AI_PROVIDER", "gemini")
    ).strip().lower()

    revised_findings = generate_response(
        prompt,
        provider=revision_provider
    )

    print(f"Revision provider: {revision_provider}")
    print(
        f"Revised findings length for {agent_name}: "
        f"{len(revised_findings)} characters"
    )

    return {
        **result,
        "findings": revised_findings,
        "revision_round": round_number,
        "reviewer_feedback": specialist_feedback
    }


def record_review_failure(run_id, error, stage, correction_round=None):
    """Record a failed review without treating it as approval."""
    if run_id:
        metadata = {
            "status": "REVIEW_UNAVAILABLE",
            "stage": stage,
            "error": str(error)
        }

        if correction_round is not None:
            metadata["correction_round"] = correction_round

        record_event(
            run_id=run_id,
            agent_name="Reviewer Agent",
            event_type="REVIEW_FAILED",
            content=str(error),
            metadata_json=json.dumps(metadata)
        )


def run_correction_loop(task, results, run_id=None, evidence_context=None):
    """
    Review findings and coordinate up to two correction rounds.

    The same evidence_context is supplied to the initial review and every
    follow-up review so the Reviewer can reassess revised claims against
    the evidence discovered for this run.
    """
    current_results = results
    evidence_context = evidence_context or []
    correction_rounds = 0

    print("\nSTEP 1: Initial independent review...")

    try:
        review = review_specialist_findings(
            task=task,
            results=current_results,
            evidence_context=evidence_context
        )
    except Exception as error:
        print(f"Initial review unavailable: {error}")
        record_review_failure(run_id, error, "INITIAL_REVIEW")
        return {
            "results": current_results,
            "review": None,
            "correction_rounds": correction_rounds,
            "approval_status": "REVIEW_UNAVAILABLE",
            "status": "REVIEW_UNAVAILABLE",
            "evidence_context": evidence_context,
            "error": str(error)
        }

    if run_id:
        record_event(
            run_id=run_id,
            agent_name="Reviewer Agent",
            event_type="INITIAL_REVIEW",
            content=json.dumps(review),
            metadata_json=json.dumps({
                "approval_status": review["approval_status"]
            })
        )

    print(f"Initial review status: {review['approval_status']}")

    while (
        review["approval_status"] == "NEEDS_REVISION"
        and correction_rounds < MAX_CORRECTION_ROUNDS
    ):
        correction_rounds += 1
        print(f"\nStarting correction round {correction_rounds}...")

        revised_results = []

        for result in current_results:
            specialist_feedback = get_specialist_feedback(
                result["agent_name"],
                review
            )

            has_feedback = any(
                specialist_feedback[key]
                for key in specialist_feedback
            )

            if not has_feedback:
                print(
                    f"Skipping {result['agent_name']}: "
                    "No assigned corrections."
                )
                revised_results.append(result)
                continue

            print(f"Revising: {result['agent_name']}")

            try:
                revised_result = revise_specialist_findings(
                    task=task,
                    result=result,
                    review=review,
                    round_number=correction_rounds
                )
            except Exception as error:
                print(f"Specialist revision failed: {error}")
                revised_results.append(result)

                processed_names = {
                    item["agent_name"] for item in revised_results
                }
                for remaining_result in current_results:
                    if remaining_result["agent_name"] not in processed_names:
                        revised_results.append(remaining_result)

                if run_id:
                    record_event(
                        run_id=run_id,
                        agent_name=result["agent_name"],
                        event_type="REVISION_FAILED",
                        content=str(error),
                        metadata_json=json.dumps({
                            "correction_round": correction_rounds,
                            "provider": os.getenv(
                                "REVISION_AI_PROVIDER",
                                os.getenv("AI_PROVIDER", "gemini")
                            )
                        })
                    )

                return {
                    "results": revised_results,
                    "review": review,
                    "correction_rounds": correction_rounds,
                    "approval_status": "EXECUTION_INCOMPLETE",
                    "status": "EXECUTION_INCOMPLETE",
                    "evidence_context": evidence_context,
                    "error": str(error)
                }

            if run_id:
                record_event(
                    run_id=run_id,
                    agent_name=result["agent_name"],
                    event_type="FINDINGS_REVISED",
                    content=revised_result["findings"],
                    metadata_json=json.dumps({
                        "correction_round": correction_rounds,
                        "reviewer_feedback": revised_result["reviewer_feedback"]
                    })
                )

            revised_results.append(revised_result)
            print(f"Completed revision: {result['agent_name']}")

        current_results = revised_results
        print("\nReviewer checking revised findings...")

        try:
            review = review_specialist_findings(
                task=task,
                results=current_results,
                evidence_context=evidence_context
            )
        except Exception as error:
            print(f"Follow-up review unavailable: {error}")
            record_review_failure(
                run_id=run_id,
                error=error,
                stage="REVIEW_AFTER_CORRECTION",
                correction_round=correction_rounds
            )
            return {
                "results": current_results,
                "review": None,
                "correction_rounds": correction_rounds,
                "approval_status": "REVIEW_UNAVAILABLE",
                "status": "REVIEW_UNAVAILABLE",
                "evidence_context": evidence_context,
                "error": str(error)
            }

        if run_id:
            record_event(
                run_id=run_id,
                agent_name="Reviewer Agent",
                event_type="REVIEW_AFTER_CORRECTION",
                content=json.dumps(review),
                metadata_json=json.dumps({
                    "approval_status": review["approval_status"],
                    "correction_round": correction_rounds
                })
            )

        print(
            f"Review status after round {correction_rounds}: "
            f"{review['approval_status']}"
        )

    return {
        "results": current_results,
        "review": review,
        "correction_rounds": correction_rounds,
        "approval_status": review["approval_status"],
        "status": "COMPLETED",
        "evidence_context": evidence_context
    }
