
import json

from app.services.gemini_service import generate_response


def review_specialist_findings(task: str, results: list) -> dict:
    """
    Independently reviews specialist findings and identifies
    unsupported claims, contradictions, and missing information.
    """

    findings_text = json.dumps(results, indent=2)

    prompt = f"""
    You are the Independent Reviewer Agent of SYNAPSE.

    Your job is to challenge the specialist agents, not simply
    agree with their conclusions.

    ORIGINAL USER TASK:
    {task}

    SPECIALIST FINDINGS:
    {findings_text}

    REVIEW INSTRUCTIONS:

    1. Identify claims that lack reliable supporting evidence.
    2. Identify contradictions between specialist agents.
    3. Identify assumptions presented as established facts.
    4. Identify missing information relevant to the task.
    5. Point out incorrect reasoning or overconfident conclusions.
    6. Do not invent sources or pretend that claims are verified.
    7. Recommend specific corrections where necessary.

    Return ONLY valid JSON using this structure:

    {{
        "overall_assessment": "Your assessment",
        "unsupported_claims": [
            {{
                "claim": "Claim requiring evidence",
                "reason": "Why it needs verification"
            }}
        ],
        "contradictions": [
            {{
                "issue": "Description of contradiction",
                "agents_involved": ["Agent A", "Agent B"]
            }}
        ],
        "missing_information": [
            "Information that is missing"
        ],
        "required_corrections": [
            "Specific correction needed"
        ],
        "approval_status": "APPROVED or NEEDS_REVISION"
    }}
    """

    response = generate_response(prompt, json_mode=True)

    # STEP 1: Parse the original response

    try:
        review = json.loads(response)

    except json.JSONDecodeError:

        print("Reviewer returned invalid JSON. Attempting repair...")

        repair_prompt = f"""
        Correct the JSON formatting of this response.

        Return ONLY valid JSON.
        Use double quotes for all keys and string values.
        Do not include Markdown code fences.
        Preserve the original information.
        Do not add explanations outside the JSON.

        REQUIRED STRUCTURE:

        {{
            "overall_assessment": "string",
            "unsupported_claims": [
                {{"claim": "string", "reason": "string"}}
            ],
            "contradictions": [
                {{"issue": "string", "agents_involved": []}}
            ],
            "missing_information": [],
            "required_corrections": [],
            "approval_status": "APPROVED or NEEDS_REVISION"
        }}

        RESPONSE TO REPAIR:
        {response}
        """

        repaired_response = generate_response(
            repair_prompt,
            json_mode=True
        )

        try:
            review = json.loads(repaired_response)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Reviewer JSON repair failed: {error}"
            ) from error

    # STEP 2: Validate required fields

    required_fields = [
        "overall_assessment",
        "unsupported_claims",
        "contradictions",
        "missing_information",
        "required_corrections",
        "approval_status"
    ]

    for field in required_fields:
        if field not in review:
            raise ValueError(
                f"Reviewer response is missing field: {field}"
            )

    # STEP 3: Validate approval status

    if review["approval_status"] not in [
        "APPROVED",
        "NEEDS_REVISION"
    ]:
        raise ValueError(
            "Reviewer returned an invalid approval status."
        )

    print("Reviewer report successfully validated.")

    return review