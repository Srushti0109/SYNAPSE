
import json

from app.services.ai_service import generate_response


REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_assessment": {"type": "string"},
        "unsupported_claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "claim": {"type": "string"},
                    "reason": {"type": "string"},
                    "agents_responsible": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": [
                    "claim",
                    "reason",
                    "agents_responsible"
                ],
                "additionalProperties": False
            }
        },
        "contradictions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "issue": {"type": "string"},
                    "agents_involved": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "required_resolution": {"type": "string"}
                },
                "required": [
                    "issue",
                    "agents_involved",
                    "required_resolution"
                ],
                "additionalProperties": False
            }
        },
        "missing_information": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "information": {"type": "string"},
                    "agents_responsible": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": [
                    "information",
                    "agents_responsible"
                ],
                "additionalProperties": False
            }
        },
        "required_corrections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "correction": {"type": "string"},
                    "agents_responsible": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": [
                    "correction",
                    "agents_responsible"
                ],
                "additionalProperties": False
            }
        },
        "approval_status": {
            "type": "string",
            "enum": ["APPROVED", "NEEDS_REVISION"]
        }
    },
    "required": [
        "overall_assessment",
        "unsupported_claims",
        "contradictions",
        "missing_information",
        "required_corrections",
        "approval_status"
    ],
    "additionalProperties": False
}


def enforce_approval_consistency(review):
    """
    Prevent approval when the Reviewer report itself identifies
    unresolved critical issues.

    Missing information alone does not automatically prevent approval,
    because limitations may be disclosed in an otherwise adequate answer.
    """

    unresolved_categories = [
        "unsupported_claims",
        "contradictions",
        "required_corrections"
    ]

    has_unresolved_issues = any(
        review.get(category)
        for category in unresolved_categories
    )

    if (
        review.get("approval_status") == "APPROVED"
        and has_unresolved_issues
    ):
        review = dict(review)

        review["approval_status"] = "NEEDS_REVISION"

        explanation = (
            " Approval withheld by the consistency safeguard because "
            "the report still contains unresolved issues."
        )

        review["overall_assessment"] = (
            review["overall_assessment"].strip() + explanation
        )

        print(
            "Reviewer approval blocked: unresolved issues remain."
        )

    return review


def review_specialist_findings(
    task: str,
    results: list,
    evidence_context: list = None
) -> dict:
    """
    Independently reviews specialist findings and optional evidence context.

    Evidence is advisory input to the Reviewer Agent, not automatic approval.
    The Reviewer remains the sole authority for APPROVED / NEEDS_REVISION.
    """

    review_input = [
        {
            "agent_name": result.get("agent_name", "Unknown Agent"),
            "findings": result.get("findings", "")
        }
        for result in results
    ]

    findings_text = json.dumps(
        review_input,
        separators=(",", ":"),
        ensure_ascii=False
    )

    evidence_context = evidence_context or []

    evidence_text = json.dumps(
        evidence_context,
        separators=(",", ":"),
        ensure_ascii=False
    )

    prompt = f"""
You are the Independent Reviewer Agent of SYNAPSE.

Your job is to challenge specialist findings objectively. You receive specialist
findings and, when available, a separate evidence-verification report.

ORIGINAL USER TASK:
{task}

SPECIALIST FINDINGS:
{findings_text}

EVIDENCE VERIFICATION CONTEXT:
{evidence_text}

HOW TO USE THE EVIDENCE CONTEXT:
1. Treat evidence status and retrieved webpage text as information to inspect, not as automatic proof.
2. A URL being present or reachable does NOT mean that it supports a claim.
3. Only source records with status "retrieved" contain successfully retrieved webpage text.
4. Check each claim_assessment.status. "supported" means the assessment agent judged the retrieved text to support the claim; independently inspect the explanation, excerpt, source content, and limitations.
5. "contradicted" is a warning that the retrieved content conflicts with the claim.
6. "inconclusive", "unrelated", "assessment_failed", "unverified", or missing evidence must never be treated as support.
7. Do not say a claim is verified if its source retrieval failed or its assessment is inconclusive.
8. If evidence is unavailable, identify the limitation and ask the specialist to qualify the claim rather than inventing evidence.
9. Evidence context may be empty. Review the specialist findings normally in that case.

IDENTIFY:
- Unsupported claims
- Contradictions between specialists
- Unverified assumptions
- Incorrect reasoning
- Missing information
- Required corrections

RULES:
1. Never invent evidence, statistics, sources or URLs.
2. Use the exact specialist names supplied in the findings.
3. Assign issues to the responsible specialists.
4. Recommend specific, actionable corrections.
5. Do not demand unavailable evidence. Ask specialists to label uncertain information as unverified.
6. APPROVED means the task is adequately addressed and remaining limitations are clearly disclosed.
7. NEEDS_REVISION means important issues remain unresolved.
8. Do not require absolute certainty.
9. Never automatically approve a response.
10. Prioritize important issues and avoid duplicate findings.
11. Return no more than 5 items in each issue array.
12. Keep each text field concise, preferably under 25 words.
13. Do not treat the evidence assessment model's opinion as infallible; assess the supplied source text and limitations.
14. If unsupported claims, unresolved contradictions, or required corrections remain, return NEEDS_REVISION.

OUTPUT REQUIREMENTS:
Return ONLY one valid JSON object with exactly these six keys:
1. overall_assessment
2. unsupported_claims
3. contradictions
4. missing_information
5. required_corrections
6. approval_status

Required structure:
{{
    "overall_assessment": "Short assessment",
    "unsupported_claims": [],
    "contradictions": [],
    "missing_information": [],
    "required_corrections": [],
    "approval_status": "APPROVED or NEEDS_REVISION"
}}

Each unsupported_claims item must contain:
- claim
- reason
- agents_responsible (array)

Each contradictions item must contain:
- issue
- agents_involved (array)
- required_resolution

Each missing_information item must contain:
- information
- agents_responsible (array)

Each required_corrections item must contain:
- correction
- agents_responsible (array)

Use empty arrays when a category has no issues.
approval_status must be exactly APPROVED or NEEDS_REVISION.
Do not include Markdown fences or any text outside the JSON object.
"""

    response = generate_response(prompt, json_mode=True)

    nested_schemas = {
        "unsupported_claims": [
            "claim",
            "reason",
            "agents_responsible"
        ],
        "contradictions": [
            "issue",
            "agents_involved",
            "required_resolution"
        ],
        "missing_information": [
            "information",
            "agents_responsible"
        ],
        "required_corrections": [
            "correction",
            "agents_responsible"
        ]
    }

    required_fields = [
        "overall_assessment",
        "unsupported_claims",
        "contradictions",
        "missing_information",
        "required_corrections",
        "approval_status"
    ]

    for attempt in range(2):

        try:
            review = json.loads(response)

        except (json.JSONDecodeError, TypeError):
            review = None

        if isinstance(review, dict):

            missing_fields = [
                field
                for field in required_fields
                if field not in review
            ]

            extra_fields = [
                field
                for field in review
                if field not in required_fields
            ]

            valid_lists = all(
                isinstance(review.get(field), list)
                for field in nested_schemas
            )

            valid_status = review.get("approval_status") in [
                "APPROVED",
                "NEEDS_REVISION"
            ]

            valid_assessment = (
                isinstance(review.get("overall_assessment"), str)
                and bool(review.get("overall_assessment").strip())
            )

            nested_fields_valid = True

            if valid_lists:

                for category, fields in nested_schemas.items():

                    for item in review[category]:

                        if (
                            not isinstance(item, dict)
                            or set(item.keys()) != set(fields)
                        ):
                            nested_fields_valid = False
                            break

                        for field in fields:

                            if field in [
                                "agents_responsible",
                                "agents_involved"
                            ]:

                                if (
                                    not isinstance(item[field], list)
                                    or not all(
                                        isinstance(name, str)
                                        for name in item[field]
                                    )
                                ):
                                    nested_fields_valid = False
                                    break

                            elif not isinstance(item[field], str):
                                nested_fields_valid = False
                                break

                        if not nested_fields_valid:
                            break

                    if not nested_fields_valid:
                        break

            valid_item_limits = (
                valid_lists
                and all(
                    len(review[category]) <= 5
                    for category in nested_schemas
                )
            )

            if (
                not missing_fields
                and not extra_fields
                and valid_lists
                and valid_status
                and valid_assessment
                and nested_fields_valid
                and valid_item_limits
            ):

                # Deterministic approval consistency safeguard.
                review = enforce_approval_consistency(review)

                print("Reviewer report successfully validated.")

                return review

            print("Reviewer response has missing or invalid fields.")
            print("Missing fields:", missing_fields)
            print("Extra fields:", extra_fields)
            print("Valid lists:", valid_lists)
            print("Valid status:", valid_status)
            print("Valid assessment:", valid_assessment)
            print("Valid nested fields:", nested_fields_valid)
            print("Valid item limits:", valid_item_limits)

            if attempt == 0:

                repair_prompt = f"""
Your previous reviewer response did not follow the required JSON structure.
Correct it using the SAME original task, specialist findings, and evidence context below.
Do not ignore evidence limitations or treat failed/inconclusive evidence as support.

ORIGINAL TASK:
{task}

SPECIALIST FINDINGS:
{findings_text}

EVIDENCE VERIFICATION CONTEXT:
{evidence_text}

Return ONLY one valid JSON object with exactly these six keys:
- overall_assessment
- unsupported_claims
- contradictions
- missing_information
- required_corrections
- approval_status

Required structure:
{{
    "overall_assessment": "Short assessment",
    "unsupported_claims": [],
    "contradictions": [],
    "missing_information": [],
    "required_corrections": [],
    "approval_status": "APPROVED or NEEDS_REVISION"
}}

Every nested object must contain all required fields.
Use exact specialist names. Agent name fields must be arrays of strings.
Use empty arrays when there are no issues. Return no more than 5 items per issue array.
Keep text concise. Do not invent findings. Do not automatically approve.
If unsupported claims, unresolved contradictions, or required corrections remain,
approval_status MUST be NEEDS_REVISION.

Missing fields: {missing_fields}
Extra fields: {extra_fields}
PREVIOUS RESPONSE:
{json.dumps(review, ensure_ascii=False)}
"""

                response = generate_response(
                    repair_prompt,
                    json_mode=True
                )

                continue

        elif attempt == 0:

            print("Reviewer returned invalid JSON. Retrying...")

            retry_prompt = f"""
Return a valid reviewer report as one JSON object.
Use exactly these six keys:
- overall_assessment
- unsupported_claims
- contradictions
- missing_information
- required_corrections
- approval_status

Use the required nested fields for each category.
Use empty arrays when there are no issues. Use exact specialist names.
Do not invent findings or automatically approve. Keep the report concise.
Do not include Markdown fences or text outside the JSON object.
Determine approval_status independently.

If unsupported claims, unresolved contradictions, or required corrections remain,
approval_status MUST be NEEDS_REVISION.

ORIGINAL TASK:
{task}

SPECIALIST FINDINGS:
{findings_text}

EVIDENCE VERIFICATION CONTEXT:
{evidence_text}

Failed, inconclusive, unrelated, or missing evidence must not be treated as support.
"""

            response = generate_response(
                retry_prompt,
                json_mode=True
            )

            continue

        raise ValueError(
            "Reviewer failed to return a valid report "
            "with all required fields after retry."
        )

    raise ValueError("Reviewer validation failed.")


if __name__ == "__main__":

    from app.agents.lead_agent import create_agent_plan
    from app.agents.agent_manager import run_specialist_team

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
