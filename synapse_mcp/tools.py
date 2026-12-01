
# ==========================================
# SYNAPSE MCP SERVER
# MCP Tools Module
# ==========================================

from uuid import uuid4

from synapse_mcp.storage import save_task, get_task


def register_tools(mcp):

    # --------------------------------------
    # TOOL 1: PING
    # --------------------------------------

    @mcp.tool()
    def ping() -> str:
        """
        Check whether the SYNAPSE MCP Server
        is running successfully.
        """

        return "Hello! SYNAPSE MCP Server is running successfully."

    # --------------------------------------
    # TOOL 2: SOLVE TASK
    # --------------------------------------

    @mcp.tool()
    def solve_task(question: str) -> dict:
        """
        Submit a question to the SYNAPSE
        multi-agent system and receive a task ID.

        Currently uses dummy responses.
        """

        if not question.strip():
            return {
                "success": False,
                "message": "Question cannot be empty."
            }

        task_id = str(uuid4())[:8]

        task_data = {
            "task_id": task_id,
            "question": question,
            "status": "completed",
            "result": (
                "This is a sample SYNAPSE response. "
                "Real AI agent execution will be integrated later."
            ),
            "trace": [
                "Lead Agent created the specialist team.",
                "Research Agent collected information.",
                "Data Agent analysed the findings.",
                "Reviewer Agent checked the claims."
            ]
        }

        save_task(task_id, task_data)

        return {
            "success": True,
            "task_id": task_id,
            "status": "completed",
            "message": "Sample task created successfully."
        }

    # --------------------------------------
    # TOOL 3: GET STATUS
    # --------------------------------------

    @mcp.tool()
    def get_status(task_id: str) -> dict:
        """
        Check whether a SYNAPSE task is
        pending, running, completed or failed.
        """

        task = get_task(task_id)

        if task is None:
            return {
                "success": False,
                "message": "Task not found."
            }

        return {
            "success": True,
            "task_id": task_id,
            "status": task["status"]
        }

    # --------------------------------------
    # TOOL 4: GET TRACE
    # --------------------------------------

    @mcp.tool()
    def get_trace(task_id: str) -> dict:
        """
        Retrieve the execution history
        of the SYNAPSE specialist agents.
        """

        task = get_task(task_id)

        if task is None:
            return {
                "success": False,
                "message": "Task not found."
            }

        return {
            "success": True,
            "task_id": task_id,
            "trace": task["trace"]
        }

    # --------------------------------------
    # TOOL 5: GET RESULT
    # --------------------------------------

    @mcp.tool()
    def get_result(task_id: str) -> dict:
        """
        Retrieve the final answer generated
        for a SYNAPSE task.
        """

        task = get_task(task_id)

        if task is None:
            return {
                "success": False,
                "message": "Task not found."
            }

        return {
            "success": True,
            "task_id": task_id,
            "result": task["result"]
        }

    # --------------------------------------
    # TOOL 6: RUN SINGLE AGENT
    # --------------------------------------

    @mcp.tool()
    def run_single_agent(question: str) -> dict:
        """
        Run a question using one AI agent
        instead of the multi-agent system.

        Currently returns a dummy response.
        """

        if not question.strip():
            return {
                "success": False,
                "message": "Question cannot be empty."
            }

        return {
            "success": True,
            "mode": "single_agent",
            "question": question,
            "result": (
                "This is a sample single-agent response. "
                "Actual AI execution will be integrated later."
            )
        }
