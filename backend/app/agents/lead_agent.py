
import json
from app.services.gemini_service import generate_response
from app.models.agent_plan import AgentPlan


def create_agent_plan(task: str) -> AgentPlan:
    """
    Analyses a task and dynamically selects specialist agents.
    Returns a validated AgentPlan.
    """

    prompt = f"""
    You are the Lead Agent of SYNAPSE.

    Analyse the user's task and create a suitable team
    of specialist AI agents.

    USER TASK:
    {task}

    Instructions:
    1. Understand the task carefully.
    2. Select only the specialists required.
    3. Give each specialist a unique role.
    4. Define clear responsibilities.
    5. Always include an independent Reviewer Agent.
    6. Create between 2 and 6 agents.
    7. Avoid unnecessary agents.

    Return ONLY valid JSON in this structure:

    {{
        "task_understanding": "Brief explanation",
        "agents": [
            {{
                "name": "Research Agent",
                "role": "Research Specialist",
                "responsibility": "Research the task"
            }}
        ]
    }}
    """

    response = generate_response(prompt)

    try:
        # Convert Gemini JSON response into Python data
        plan_data = json.loads(response)

        # Validate the plan using our common model
        plan = AgentPlan.model_validate(plan_data)

        return plan

    except (json.JSONDecodeError, ValueError) as error:
        raise ValueError(
            f"Lead Agent generated an invalid plan: {error}"
        )
