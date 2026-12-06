
import json

from app.services.ai_service import generate_response


# Reviewer output structure.
# Validation is performed in Python instead of sending this schema
# to Groq's constrained JSON generation.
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


def review_specialist_findings(task: str, results: list) -> dict:
    """
    Independently reviews specialist findings and identifies
    unsupported claims, contradictions, missing information,
    and required corrections.
    """

    review_input = [
        {
            "agent_name": result["agent_name"],
            "findings": result["findings"]
        }
        for result in results
    ]

    findings_text = json.dumps(
        review_input,
        separators=(",", ":"),
        ensure_ascii=False
    )

    prompt = f"""
You are the Independent Reviewer Agent of SYNAPSE.

Your job is to challenge specialist findings objectively.

Identify:
- Unsupported claims
- Contradictions between specialists
- Unverified assumptions
- Incorrect reasoning
- Missing information
- Required corrections

ORIGINAL USER TASK:
{task}

SPECIALIST FINDINGS:
{findings_text}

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

OUTPUT REQUIREMENTS:

Return ONLY one valid JSON object.

The JSON object must contain exactly these six keys:

1. overall_assessment
2. unsupported_claims
3. contradictions
4. missing_information
5. required_corrections
6. approval_status

The required structure is:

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

    # Initial reviewer call.
    # Use JSON mode without sending a constrained JSON schema to Groq.
    response = generate_response(
        prompt,
        json_mode=True
    )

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

            valid_status = (
                review.get("approval_status")
                in ["APPROVED", "NEEDS_REVISION"]
            )

            valid_assessment = (
                isinstance(review.get("overall_assessment"), str)
                and bool(review.get("overall_assessment").strip())
            )

            nested_fields_valid = True

            if valid_lists:

                for category, fields in nested_schemas.items():

                    for item in review[category]:

                        if not isinstance(item, dict):
                            nested_fields_valid = False
                            break

                        if set(item.keys()) != set(fields):
                            nested_fields_valid = False
                            break

                        for field in fields:
                            if field in [
                                "agents_responsible",
                                "agents_involved"
                            ]:
                                if not isinstance(item[field], list):
                                    nested_fields_valid = False
                                    break
                                if not all(
                                    isinstance(name, str)
                                    for name in item[field]
                                ):
                                    nested_fields_valid = False
                                    break
                            else:
                                if not isinstance(item[field], str):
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

Correct the previous reviewer report.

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

Use exact specialist names.
Agent name fields must be arrays of strings.
Use empty arrays when there are no issues.
Return no more than 5 items per issue array.
Keep text concise.
Do not invent findings.
Do not automatically approve.
Determine approval_status independently.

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
Use empty arrays when there are no issues.
Use exact specialist names.
Do not invent findings or automatically approve.
Keep the report concise.
Do not include Markdown fences or text outside the JSON object.

Determine approval_status independently.

ORIGINAL TASK:
{task}

SPECIALIST FINDINGS:
{findings_text}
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
