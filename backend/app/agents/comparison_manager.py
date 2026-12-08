
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team
from app.agents.correction_manager import run_correction_loop
from app.agents.single_agent import run_single_agent
from agent_collaboration.run_collaboration import run_collaboration


def run_comparison(task: str) -> dict:
    """
    Runs the same task through:
    1. Dynamic multi-agent planning and execution
    2. Evidence discovery and verification
    3. Reviewer and correction workflow
    4. Independent single-agent baseline
    """

    if not task or not task.strip():
        raise ValueError("Task cannot be empty.")

    task = task.strip()

    multi_agent_result = None
    baseline_result = None

    multi_agent_error = None
    baseline_error = None
    collaboration_error = None

    collaboration_result = None
    evidence_context = []

    plan = None
    specialist_results = []

    # STEP 1: Multi-agent execution
    print("\nStarting SYNAPSE multi-agent execution...")

    try:
        plan = create_agent_plan(task)

        specialist_results = run_specialist_team(
            plan=plan,
            task=task
        )

        # STEP 2: Evidence discovery and verification
        print("\nStarting evidence discovery and verification...")

        try:
            collaboration_result = run_collaboration(
                plan=plan,
                task=task,
                specialist_results=specialist_results
            )

            evidence_context = (
                collaboration_result.get("evidence_context", [])
            ) or []

            print(
                "Evidence processing completed. "
                f"Evidence items: {len(evidence_context)}"
            )

        except Exception as error:
            collaboration_error = str(error)

            print(
                "\nCollaboration module encountered an error: "
                f"{collaboration_error}"
            )

            evidence_context = []

        # STEP 3: Reviewer and correction workflow
        print("\nStarting Reviewer and correction workflow...")

        multi_agent_result = run_correction_loop(
            task=task,
            results=specialist_results,
            run_id=plan.run_id,
            evidence_context=evidence_context
        )

    except Exception as error:
        multi_agent_error = str(error)

        print(
            "\nMulti-agent execution encountered an error: "
            f"{multi_agent_error}"
        )

    # STEP 4: Independent single-agent baseline
    print("\nStarting single-agent baseline...")

    try:
        baseline_result = run_single_agent(task)

    except Exception as error:
        baseline_error = str(error)

        print(
            "\nSingle-agent baseline encountered an error: "
            f"{baseline_error}"
        )

    # STEP 5: Determine execution statuses
    approval_status = (
        multi_agent_result.get("approval_status")
        if isinstance(multi_agent_result, dict)
        else None
    )

    if multi_agent_error:
        multi_agent_status = "EXECUTION_FAILED"

    elif approval_status == "REVIEW_UNAVAILABLE":
        multi_agent_status = "REVIEW_UNAVAILABLE"

    elif approval_status == "EXECUTION_INCOMPLETE":
        multi_agent_status = "EXECUTION_INCOMPLETE"

    elif approval_status == "NEEDS_REVISION":
        multi_agent_status = "NEEDS_REVISION"

    elif approval_status == "APPROVED":
        multi_agent_status = "COMPLETED"

    else:
        multi_agent_status = "EXECUTION_INCOMPLETE"

    baseline_status = (
        "COMPLETED"
        if baseline_result is not None
        else "EXECUTION_FAILED"
    )

    if collaboration_error:
        collaboration_status = "FAILED"

    elif collaboration_result is None:
        collaboration_status = "NOT_RUN"

    elif collaboration_result.get("failures"):
        collaboration_status = "PARTIAL"

    else:
        collaboration_status = "COMPLETED"

    # STEP 6: Return results
    return {
        "task": task,

        "multi_agent": {
            "status": multi_agent_status,
            "approval_status": approval_status,
            "run_id": plan.run_id if plan else None,
            "agent_plan": plan.model_dump() if plan else None,
            "specialist_results": specialist_results,

            "collaboration": {
                "status": collaboration_status,
                "evidence_context": evidence_context,
                "failures": (
                    collaboration_result.get("failures", [])
                    if collaboration_result else []
                ),
                "error": collaboration_error
            },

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
