
from types import SimpleNamespace

from app.agents import correction_manager


def test_evidence_context_reaches_initial_and_followup_reviews(monkeypatch):
    evidence_context = [
        {
            "agent_name": "Market Research Agent",
            "claim": "The market is growing.",
            "discovery_status": "sources_found",
            "verification_status": "assessment_completed",
            "claim_assessment": {
                "status": "supported",
                "explanation": "Simulated evidence supports the claim."
            },
            "evidence": [],
            "failure": None
        }
    ]

    specialist_results = [
        {
            "agent_name": "Market Research Agent",
            "role": "Market research",
            "responsibility": "Analyze market trends.",
            "findings": "The market is growing."
        }
    ]

    reviewer_calls = []
    revision_calls = []

    def fake_reviewer(task, results, evidence_context=None):
        reviewer_calls.append({
            "task": task,
            "results": results,
            "evidence_context": evidence_context
        })

        if len(reviewer_calls) == 1:
            return {
                "overall_assessment": "One claim needs correction.",
                "unsupported_claims": [
                    {
                        "claim": "The market is growing.",
                        "agents_responsible": ["Market Research Agent"],
                        "reason": "Needs stronger supporting explanation."
                    }
                ],
                "contradictions": [],
                "missing_information": [],
                "required_corrections": [],
                "approval_status": "NEEDS_REVISION"
            }

        return {
            "overall_assessment": "Revised findings are acceptable.",
            "unsupported_claims": [],
            "contradictions": [],
            "missing_information": [],
            "required_corrections": [],
            "approval_status": "APPROVED"
        }

    def fake_revision(task, result, review, round_number):
        revision_calls.append(round_number)
        return {
            **result,
            "findings": "Revised findings with limitations disclosed.",
            "revision_round": round_number,
            "reviewer_feedback": {
                "unsupported_claims": review["unsupported_claims"],
                "contradictions": [],
                "missing_information": [],
                "required_corrections": []
            }
        }

    monkeypatch.setattr(
        correction_manager,
        "review_specialist_findings",
        fake_reviewer
    )

    monkeypatch.setattr(
        correction_manager,
        "revise_specialist_findings",
        fake_revision
    )

    result = correction_manager.run_correction_loop(
        task="Analyze the example market.",
        results=specialist_results,
        run_id=None,
        evidence_context=evidence_context
    )

    assert len(reviewer_calls) == 2
    assert revision_calls == [1]

    # Evidence must reach the initial review.
    assert reviewer_calls[0]["evidence_context"] == evidence_context

    # The same evidence must reach the follow-up review.
    assert reviewer_calls[1]["evidence_context"] == evidence_context

    # The correction loop must preserve the evidence context.
    assert result["evidence_context"] == evidence_context

    assert result["correction_rounds"] == 1
    assert result["approval_status"] == "APPROVED"
    assert result["status"] == "COMPLETED"

    print("REVIEWER EVIDENCE HANDOFF TEST PASSED")
