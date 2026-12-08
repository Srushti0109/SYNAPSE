
"""Evidence and communication adapter for already-executed specialists.

This module never creates or executes specialist agents and never approves claims.
The backend Reviewer Agent remains the sole approval authority.
"""

import json

from agent_collaboration.agent_communication import AgentCommunication
from agent_collaboration.shared_ledger import SharedLedger
from app.database.ledger import record_event, initialize_database


def _record(run_id, agent_name, event_type, content, metadata=None):
    """Write a collaboration event to the existing SQLite ledger."""
    record_event(
        run_id=run_id,
        agent_name=agent_name,
        event_type=event_type,
        content=(
            content
            if isinstance(content, str)
            else json.dumps(content, ensure_ascii=False)
        ),
        metadata_json=json.dumps(metadata or {}, ensure_ascii=False),
    )


def run_collaboration(
    plan,
    task,
    specialist_results,
    discovery_agent=None,
    evidence_verifier=None,
    communication=None,
    shared_ledger=None,
):
    """Process existing specialist findings and return reviewer evidence context.

    Specialist results are treated as read-only and returned unchanged.
    Dependencies can be injected for deterministic tests.
    """

    run_id = str(plan.run_id)

    initialize_database()

    communication = communication or AgentCommunication()
    shared_ledger = shared_ledger or SharedLedger()

    evidence_context = []
    failures = []

    # Initialize Evidence Discovery Agent.
    if discovery_agent is None:
        try:
            from agent_collaboration.evidence_discovery import (
                EvidenceDiscoveryAgent,
            )

            discovery_agent = EvidenceDiscoveryAgent()

        except Exception as exc:
            discovery_agent = None
            failures.append({
                "stage": "discovery_initialization",
                "error": str(exc),
            })

    # Initialize Evidence Verifier.
    if evidence_verifier is None:
        try:
            from agent_collaboration.evidence_verification import (
                EvidenceVerifier,
            )

            evidence_verifier = EvidenceVerifier()

        except Exception as exc:
            evidence_verifier = None
            failures.append({
                "stage": "verification_initialization",
                "error": str(exc),
            })

    _record(
        run_id,
        "Collaboration Module",
        "COLLABORATION_STARTED",
        "Evidence processing started.",
        {"specialist_count": len(specialist_results)},
    )

    for result in specialist_results:

        # Do not modify the original specialist result.
        agent_name = result.get("agent_name", "Unknown Agent")
        finding = result.get("findings", "")

        shared_ledger.add_record(
            agent_name,
            "finding",
            finding,
            evidence=[],
        )

        urls = []
        discovery_status = "not_attempted"

        # Step 1: Extract sources already present in specialist findings.
        if discovery_agent:
            try:
                urls = discovery_agent.extract_sources(finding) or []

                if urls:
                    discovery_status = "existing_sources"

            except Exception as exc:
                discovery_status = "discovery_failed"

                failures.append({
                    "agent_name": agent_name,
                    "stage": "source_extraction",
                    "error": str(exc),
                })

                _record(
                    run_id,
                    "Evidence Discovery Agent",
                    "EVIDENCE_EXTRACTION_FAILED",
                    str(exc),
                    {"specialist": agent_name},
                )

        # Step 2: Discover additional sources if none were extracted.
        if not urls and discovery_agent:

            try:
                discovered = discovery_agent.discover_sources(
                    finding,
                    agent_name,
                )

                if not isinstance(discovered, dict):
                    raise ValueError(
                        "Evidence Discovery returned an invalid response."
                    )

                urls = discovered.get("sources", []) or []
                discovery_status = discovered.get(
                    "status",
                    "no_sources_found",
                )

                _record(
                    run_id,
                    "Evidence Discovery Agent",
                    "EVIDENCE_DISCOVERY",
                    discovered,
                    {"specialist": agent_name},
                )

                if discovery_status == "discovery_failed":
                    failures.append({
                        "agent_name": agent_name,
                        "stage": "discovery",
                        "error": discovered.get(
                            "error",
                            "Evidence discovery failed.",
                        ),
                    })

            except Exception as exc:

                discovery_status = "discovery_failed"
                urls = []

                failures.append({
                    "agent_name": agent_name,
                    "stage": "discovery",
                    "error": str(exc),
                })

                _record(
                    run_id,
                    "Evidence Discovery Agent",
                    "EVIDENCE_DISCOVERY_FAILED",
                    str(exc),
                    {"specialist": agent_name},
                )

        elif not discovery_agent:
            discovery_status = "unavailable"

        # Step 3: Verify the candidate sources.
        if evidence_verifier:

            try:
                verification = evidence_verifier.verify_evidence(
                    agent_name,
                    finding,
                    urls,
                )

                if not isinstance(verification, dict):
                    raise ValueError(
                        "Evidence Verifier returned an invalid response."
                    )

            except Exception as exc:

                failures.append({
                    "agent_name": agent_name,
                    "stage": "verification",
                    "error": str(exc),
                })

                verification = {
                    "agent_name": agent_name,
                    "claim": finding,
                    "status": "unverified",
                    "message": (
                        "Evidence verification failed; "
                        "no approval can be inferred."
                    ),
                    "error": str(exc),
                    "evidence": [],
                    "claim_assessment": {
                        "status": "inconclusive",
                        "explanation": (
                            "Verification raised an exception."
                        ),
                        "limitations": str(exc),
                    },
                }

        else:

            verification = {
                "agent_name": agent_name,
                "claim": finding,
                "status": "unverified",
                "message": (
                    "Evidence verifier unavailable; "
                    "treated as inconclusive."
                ),
                "evidence": [],
                "claim_assessment": {
                    "status": "inconclusive",
                    "explanation": (
                        "Evidence verification could not be run."
                    ),
                    "limitations": (
                        "Verifier initialization failed or "
                        "dependency unavailable."
                    ),
                },
            }

        # Step 4: Normalize verification and assessment statuses.
        assessment = verification.get("claim_assessment") or {}

        if not isinstance(assessment, dict):
            assessment = {
                "status": "inconclusive",
                "explanation": "Invalid claim assessment response.",
                "limitations": "Assessment was not returned as a dictionary.",
            }

        verification_status = verification.get(
            "status",
            "unverified",
        )

        if (
            verification_status in {
                "unverified",
                "pending_claim_assessment",
                "assessment_failed",
            }
            or assessment.get("status") in {
                None,
                "assessment_failed",
            }
        ):

            assessment = dict(assessment)
            assessment["status"] = "inconclusive"

            verification["claim_assessment"] = assessment

            if verification_status == "assessment_failed":
                verification["status"] = "unverified"

        # Record source retrieval failures.
        evidence_items = verification.get("evidence", []) or []

        retrieval_failed = any(
            source.get("status") != "retrieved"
            for source in evidence_items
            if isinstance(source, dict)
        )

        if retrieval_failed:
            failures.append({
                "agent_name": agent_name,
                "stage": "source_retrieval",
                "error": (
                    "One or more evidence sources "
                    "could not be retrieved."
                ),
            })

        # Record model assessment failures.
        if assessment.get("explanation") == (
            "The model could not assess the evidence."
        ):
            failures.append({
                "agent_name": agent_name,
                "stage": "claim_assessment",
                "error": assessment.get(
                    "limitations",
                    "Evidence assessment failed.",
                ),
            })

        # Step 5: Prepare the evidence context for the Reviewer.
        context_item = {
            "agent_name": agent_name,
            "claim": finding,
            "discovery_status": discovery_status,
            "verification_status": verification.get(
                "status",
                "unverified",
            ),
            "claim_assessment": assessment,
            "evidence": evidence_items,
            "failure": verification.get("error"),
        }

        evidence_context.append(context_item)

        shared_ledger.add_evidence_result(verification)

        # Step 6: Send evidence context to the Reviewer.
        message = communication.send_message(
            sender="Evidence Verifier",
            receiver="Reviewer Agent",
            message=json.dumps(
                context_item,
                ensure_ascii=False,
            ),
            message_type="evidence_context",
        )

        _record(
            run_id,
            "Evidence Verifier",
            "EVIDENCE_VERIFICATION",
            verification,
            {"specialist": agent_name},
        )

        _record(
            run_id,
            "Evidence Verifier",
            "AGENT_MESSAGE",
            message,
            {"receiver": "Reviewer Agent"},
        )

    # Record component failures without stopping the remaining workflow.
    for failure in failures:
        _record(
            run_id,
            "Collaboration Module",
            "COLLABORATION_COMPONENT_FAILED",
            failure,
            {"run_id": run_id},
        )

    ledger_records = shared_ledger.get_records()
    history = communication.get_all_messages()

    _record(
        run_id,
        "Collaboration Module",
        "COLLABORATION_COMPLETED",
        "Evidence processing completed.",
        {
            "evidence_items": len(evidence_context),
            "failures": len(failures),
        },
    )

    return {
        "run_id": run_id,
        "specialist_results": specialist_results,
        "evidence_context": evidence_context,
        "evidence_verification_results": evidence_context,
        "collaboration_history": history,
        "ledger_records": ledger_records,
        "failures": failures,
    }
