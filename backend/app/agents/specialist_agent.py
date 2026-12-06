
from app.services.ai_service import generate_response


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
3. Provide useful, specific findings.
4. Separate facts from assumptions.
5. Never invent statistics, sources, URLs or evidence.
6. Clearly identify claims needing external verification.
7. Identify important risks and limitations.
8. Avoid repetition and unnecessary background.
9. Keep the complete response concise, ideally under 250 words.

Return your response using this structure:

FINDINGS:
Summarise your analysis.

KEY CLAIMS:
List the most important conclusions.

ASSUMPTIONS:
Mention assumptions made.

RISKS:
Identify important risks and limitations.

INFORMATION NEEDING VERIFICATION:
List claims requiring reliable external sources.
"""

    response = generate_response(prompt)

    return {
        "agent_name": agent.name,
        "role": agent.role,
        "responsibility": agent.responsibility,
        "findings": response
    }
