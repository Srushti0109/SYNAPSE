
from app.services.gemini_service import generate_response


def run_specialist(agent, task: str, task_understanding: str) -> dict:
    """
    Executes a specialist agent's assigned responsibility.
    """

    prompt = f"""
    You are a specialist AI agent working inside SYNAPSE.

    ORIGINAL USER TASK:
    {task}

    TASK UNDERSTANDING:
    {task_understanding}

    YOUR AGENT NAME:
    {agent.name}

    YOUR ROLE:
    {agent.role}

    YOUR RESPONSIBILITY:
    {agent.responsibility}

    INSTRUCTIONS:
    1. Focus only on your assigned responsibility.
    2. Analyse the task carefully.
    3. Provide clear, useful findings.
    4. Separate facts from assumptions.
    5. Do not invent statistics, sources, URLs or evidence.
    6. Clearly mention information that needs external verification.
    7. Identify important risks and limitations.

    Return your response in this structure:

    FINDINGS:
    Explain your analysis.

    KEY CLAIMS:
    List the important conclusions.

    ASSUMPTIONS:
    Mention any assumptions you made.

    RISKS:
    Identify potential risks.

    INFORMATION NEEDING VERIFICATION:
    Mention claims that require reliable external sources.
    """

    response = generate_response(prompt)

    return {
        "agent_name": agent.name,
        "role": agent.role,
        "responsibility": agent.responsibility,
        "findings": response
    }
