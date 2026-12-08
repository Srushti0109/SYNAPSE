
import json

from app.services.ai_service import generate_response
from app.models.agent_plan import AgentPlan
from app.database.ledger import record_event


def create_agent_plan(task: str) -> AgentPlan:
    """
    Analyses a task, dynamically selects specialist agents,
    and records the generated plan in the Trace Ledger.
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

    response = generate_response(prompt, json_mode=True)

    try:
        plan_data = json.loads(response)

        plan = AgentPlan.model_validate(plan_data)

        # Record the Lead Agent's plan in the Trace Ledger
        record_event(
            run_id=plan.run_id,
            agent_name="Lead Agent",
            event_type="PLAN_CREATED",
            content=plan.task_understanding,
            metadata_json=plan.model_dump_json()
        )

        return plan

    except (json.JSONDecodeError, ValueError) as error:
        raise ValueError(
            f"Lead Agent generated an invalid plan: {error}"
        ) from error
