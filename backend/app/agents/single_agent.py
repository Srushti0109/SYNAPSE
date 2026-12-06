
from uuid import uuid4

from app.services.ai_service import generate_response
from app.database.ledger import record_event


def run_single_agent(task: str, run_id=None) -> dict:
    """
    Executes a task using one AI agent
    instead of a multi-agent team.
    """

    if not task or not task.strip():
        raise ValueError("Task cannot be empty.")

    if run_id is None:
        run_id = str(uuid4())

    prompt = f"""
You are a capable AI research and reasoning assistant.

Your task is to independently solve the user's problem.

USER TASK:
{task}

INSTRUCTIONS:

1. Understand the complete task before answering.
2. Analyse the problem carefully.
3. Separate established facts from assumptions.
4. Never invent statistics, sources, URLs or evidence.
5. Clearly identify information requiring external verification.
6. Explain important risks and limitations.
7. Provide a practical and structured conclusion.

Return your answer using these headings:

TASK UNDERSTANDING:
ANALYSIS:
KEY FINDINGS:
ASSUMPTIONS:
RISKS AND LIMITATIONS:
INFORMATION NEEDING VERIFICATION:
FINAL CONCLUSION:
"""

    findings = generate_response(prompt)

    record_event(
        run_id=run_id,
        agent_name="Single Agent Baseline",
        event_type="SINGLE_AGENT_RESULT",
        content=findings,
        metadata_json='{"execution_type": "single_agent"}'
    )

    return {
        "run_id": run_id,
        "agent_name": "Single Agent Baseline",
        "task": task,
        "findings": findings
    }
