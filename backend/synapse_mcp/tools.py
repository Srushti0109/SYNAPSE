
# ==========================================
# SYNAPSE MCP SERVER
# Real AI Agent Integration
# ==========================================

from uuid import uuid4

from synapse_mcp.storage import (
    save_task,
    get_task,
    update_task
)

from app.database.ledger import get_run_trace


def register_tools(mcp):

    # --------------------------------------
    # TOOL 1: PING
    # --------------------------------------

    @mcp.tool()
    def ping() -> str:
        """Check whether the SYNAPSE MCP Server is running."""

        return "SYNAPSE MCP Server is running successfully."

    # --------------------------------------
    # TOOL 2: SOLVE TASK
    # --------------------------------------

    @mcp.tool()
    def solve_task(question: str) -> dict:
        """
        Execute the real SYNAPSE multi-agent workflow.
        """

        if not question or not question.strip():
            return {
                "success": False,
                "message": "Question cannot be empty."
            }

        from app.agents.comparison_manager import run_comparison

        task_id = str(uuid4())

        try:
            save_task(
                task_id,
                {
                    "question": question,
                    "status": "running"
                }
            )

            result = run_comparison(question)

            multi_agent = result.get("multi_agent", {})
            run_id = multi_agent.get("run_id")

            status = result.get(
                "comparison_status",
                "PARTIAL"
            )

            task_status = (
                "completed" if status == "COMPLETED"
                else "partial"
            )

            update_task(
                task_id,
                {
                    "status": task_status,
                    "run_id": run_id,
                    "result": result
                }
            )

            return {
                "success": True,
                "task_id": task_id,
                "status": task_status,
                "run_id": run_id,
                "message": "SYNAPSE multi-agent execution finished."
            }

        except Exception as exc:

            update_task(
                task_id,
                {
                    "status": "failed",
                    "error": str(exc)
                }
            )

            return {
                "success": False,
                "task_id": task_id,
                "status": "failed",
                "message": str(exc)
            }

    # --------------------------------------
    # TOOL 3: GET STATUS
    # --------------------------------------

    @mcp.tool()
    def get_status(task_id: str) -> dict:
        """Retrieve the current status of a SYNAPSE task."""

        task = get_task(task_id)

        if task is None:
            return {
                "success": False,
                "message": "Task not found."
            }

        return {
            "success": True,
            "task_id": task_id,
            "status": task["status"],
            "run_id": task["run_id"]
        }

    # --------------------------------------
    # TOOL 4: GET TRACE
    # --------------------------------------

    @mcp.tool()
    def get_trace(task_id: str) -> dict:
        """Retrieve actual agent execution events."""

        task = get_task(task_id)

        if task is None:
            return {
                "success": False,
                "message": "Task not found."
            }

        run_id = task.get("run_id")

        if not run_id:
            return {
                "success": True,
                "task_id": task_id,
                "trace": [],
                "message": "No multi-agent run trace is available."
            }

        trace = get_run_trace(run_id)

        return {
            "success": True,
            "task_id": task_id,
            "run_id": run_id,
            "trace": trace
        }

    # --------------------------------------
    # TOOL 5: GET RESULT
    # --------------------------------------

    @mcp.tool()
    def get_result(task_id: str) -> dict:
        """Retrieve the actual SYNAPSE execution result."""

        task = get_task(task_id)

        if task is None:
            return {
                "success": False,
                "message": "Task not found."
            }

        return {
            "success": True,
            "task_id": task_id,
            "status": task["status"],
            "result": task["result"],
            "error": task["error"]
        }

    # --------------------------------------
    # TOOL 6: RUN SINGLE AGENT
    # --------------------------------------

    @mcp.tool()
    def run_single_agent(question: str) -> dict:
        """Execute the real single-agent baseline."""

        if not question or not question.strip():
            return {
                "success": False,
                "message": "Question cannot be empty."
            }

        from app.agents.single_agent import run_single_agent as execute_single_agent

        task_id = str(uuid4())

        try:
            save_task(
                task_id,
                {
                    "question": question,
                    "status": "running"
                }
            )

            result = execute_single_agent(question)

            update_task(
                task_id,
                {
                    "status": "completed",
                    "run_id": result.get("run_id"),
                    "result": result
                }
            )

            return {
                "success": True,
                "task_id": task_id,
                "status": "completed",
                "mode": "single_agent",
                "result": result
            }

        except Exception as exc:

            update_task(
                task_id,
                {
                    "status": "failed",
                    "error": str(exc)
                }
            )

            return {
                "success": False,
                "task_id": task_id,
                "status": "failed",
                "message": str(exc)
            }
