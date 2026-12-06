
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team
from app.agents.correction_manager import run_correction_loop
from app.agents.single_agent import run_single_agent


def run_comparison(task: str) -> dict:
    """
    Runs the same user task through:
    1. SYNAPSE multi-agent team
    2. Single-agent baseline

    Each execution is reported independently.
    A reviewer failure does not prevent the baseline
    from being attempted.
    """

    if not task or not task.strip():
        raise ValueError("Task cannot be empty.")

    task = task.strip()

    multi_agent_result = None
    baseline_result = None

    multi_agent_error = None
    baseline_error = None

    plan = None
    specialist_results = []

    # STEP 1: Run the multi-agent system
    print("\nStarting SYNAPSE multi-agent execution...")

    try:
        plan = create_agent_plan(task)

        specialist_results = run_specialist_team(
            plan=plan,
            task=task
        )

        multi_agent_result = run_correction_loop(
            task=task,
            results=specialist_results,
            run_id=plan.run_id
        )

    except Exception as error:
        multi_agent_error = str(error)

        print(
            "\nMulti-agent execution encountered an error: "
            f"{multi_agent_error}"
        )

    # STEP 2: Run the single-agent baseline independently
    print("\nStarting single-agent baseline...")

    try:
        baseline_result = run_single_agent(task)

    except Exception as error:
        baseline_error = str(error)

        print(
            "\nSingle-agent baseline encountered an error: "
            f"{baseline_error}"
        )

    # STEP 3: Determine execution statuses
    if multi_agent_error:
        multi_agent_status = "EXECUTION_FAILED"

    elif multi_agent_result["approval_status"] == "REVIEW_UNAVAILABLE":
        multi_agent_status = "REVIEW_UNAVAILABLE"

    elif multi_agent_result["approval_status"] == "EXECUTION_INCOMPLETE":
        multi_agent_status = "EXECUTION_INCOMPLETE"

    else:
        multi_agent_status = "COMPLETED"

    baseline_status = (
        "COMPLETED" if baseline_result is not None
        else "EXECUTION_FAILED"
    )

    # STEP 4: Return both execution results
    return {
        "task": task,

        "multi_agent": {
            "status": multi_agent_status,
            "run_id": plan.run_id if plan else None,
            "agent_plan": plan.model_dump() if plan else None,
            "specialist_results": specialist_results,
            "final_result": multi_agent_result,
            "error": multi_agent_error
        },

        "single_agent": {
            "status": baseline_status,
            "result": baseline_result,
            "error": baseline_error
        },

        "comparison_status": (
            "COMPLETED"
            if multi_agent_status == "COMPLETED"
            and baseline_status == "COMPLETED"
            else "PARTIAL"
        )
    }
