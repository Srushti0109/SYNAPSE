
from types import SimpleNamespace

from agent_collaboration.run_collaboration import run_collaboration


# --------------------------------------------------
# TEST 1: Successful collaboration
# --------------------------------------------------

class FakeDiscoveryAgent:
    def extract_sources(self, finding):
        return []

    def discover_sources(self, finding, agent_name):
        return {
            "agent_name": agent_name,
            "claim": finding,
            "status": "sources_found",
            "sources": [
                {
                    "title": "Example source",
                    "url": "https://example.com/research",
                }
            ],
            "discovery_summary": "Fake discovery for testing.",
        }


class FakeEvidenceVerifier:
    def verify_evidence(self, agent_name, claim, evidence):
        return {
            "agent_name": agent_name,
            "claim": claim,
            "status": "assessment_completed",
            "message": "Fake verification completed.",
            "evidence": [
                {
                    "url": evidence[0]["url"],
                    "status": "retrieved",
                    "title": "Example source",
                    "content": "Example evidence content.",
                }
            ],
            "claim_assessment": {
                "status": "supported",
                "explanation": "Fake assessment for testing.",
                "supporting_excerpt": "Example evidence content.",
                "limitations": "This is a simulated test.",
            },
        }


def test_collaboration_integration_without_live_api():
    plan = SimpleNamespace(run_id="test-collaboration-001")

    specialist_results = [
        {
            "agent_name": "Market Research Agent",
            "findings": "The example market is growing.",
        }
    ]

    original_results = [
        dict(result) for result in specialist_results
    ]

    result = run_collaboration(
        plan=plan,
        task="Test market research.",
        specialist_results=specialist_results,
        discovery_agent=FakeDiscoveryAgent(),
        evidence_verifier=FakeEvidenceVerifier(),
    )

    assert specialist_results == original_results
    assert result["run_id"] == "test-collaboration-001"
    assert result["specialist_results"] == original_results
    assert len(result["evidence_context"]) == 1

    evidence = result["evidence_context"][0]

    assert evidence["agent_name"] == "Market Research Agent"
    assert evidence["verification_status"] == "assessment_completed"
    assert evidence["claim_assessment"]["status"] == "supported"

    assert len(result["collaboration_history"]) == 1

    message = result["collaboration_history"][0]

    assert message["receiver"] == "Reviewer Agent"
    assert message["message_type"] == "evidence_context"

    assert result["failures"] == []

    print("COLLABORATION INTEGRATION TEST PASSED")


# --------------------------------------------------
# TEST 2: Safe handling of discovery failure
# --------------------------------------------------

class FailingDiscoveryAgent:
    def extract_sources(self, finding):
        return []

    def discover_sources(self, finding, agent_name):
        return {
            "agent_name": agent_name,
            "claim": finding,
            "status": "discovery_failed",
            "sources": [],
            "discovery_summary": None,
            "error": "Simulated discovery failure.",
        }


class FakeVerifierWithoutEvidence:
    def verify_evidence(self, agent_name, claim, evidence):
        assert evidence == []

        return {
            "agent_name": agent_name,
            "claim": claim,
            "status": "unverified",
            "message": "No evidence available.",
            "evidence": [],
            "claim_assessment": {
                "status": "inconclusive",
                "explanation": "No evidence was available.",
                "supporting_excerpt": "Not available.",
                "limitations": "Simulated discovery failure.",
            },
        }


def test_discovery_failure_is_handled_safely():
    plan = SimpleNamespace(run_id="test-discovery-failure-001")

    specialist_results = [
        {
            "agent_name": "Market Research Agent",
            "findings": "The example market is growing.",
        }
    ]

    result = run_collaboration(
        plan=plan,
        task="Test safe failure handling.",
        specialist_results=specialist_results,
        discovery_agent=FailingDiscoveryAgent(),
        evidence_verifier=FakeVerifierWithoutEvidence(),
    )

    assert result["run_id"] == "test-discovery-failure-001"

    assert any(
        failure["stage"] == "discovery"
        for failure in result["failures"]
    )

    evidence = result["evidence_context"][0]

    assert evidence["discovery_status"] == "discovery_failed"
    assert evidence["verification_status"] == "unverified"
    assert evidence["claim_assessment"]["status"] == "inconclusive"

    assert len(result["collaboration_history"]) == 1
    assert result["collaboration_history"][0]["receiver"] == "Reviewer Agent"

    print("SAFE FAILURE-HANDLING TEST PASSED")
