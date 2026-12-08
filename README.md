# SYNAPSE
### A Team of AI Agents That Has to Show Its Work

SYNAPSE is a multi-agent AI system that dynamically assembles a team of specialist agents to solve complex tasks, review one another's work, revise weak findings, and expose the execution process through transparent traces.

**Our principle: Challenge Before Conclusion.**

Instead of relying on a single AI response, SYNAPSE coordinates multiple agents and includes a reviewer that can request corrections before approving the final result.

## The Problem

People often ask the same question to different AI tools and receive conflicting answers. Single-agent systems can also produce unsupported claims, overlook important details, or provide conclusions without showing how they were reached.

## Our Solution

SYNAPSE brings collaborative AI problem-solving into one system.

- **Dynamic team formation:** A Lead Agent plans the task and selects relevant specialist agents.
- **Specialist collaboration:** Each agent works on a specific responsibility.
- **Critical review:** A Reviewer Agent checks the generated findings and identifies issues.
- **Correction cycle:** Agents revise their findings when the reviewer requests changes.
- **Transparent execution:** Trace events expose the stages of the task.
- **Single-agent comparison:** A separate baseline allows comparison with a single-agent approach.

## How SYNAPSE Works

1. A user submits a task.
2. The Lead Agent analyzes the task and creates a suitable team.
3. Specialist agents independently generate findings.
4. The collaboration and verification components process available information.
5. The Reviewer Agent evaluates the findings.
6. If revisions are required, the relevant agents improve their work.
7. The reviewer evaluates the revised findings and determines the final review status.
8. SYNAPSE exposes the result, task status, and execution trace.

## Architecture

```text
             USER TASK
                 |
                 v
             LEAD AGENT
                 |
        Dynamic Team Planning
                 |
       +---------+---------+
       |         |         |
       v         v         v
   Specialist  Specialist  Specialist
     Agent       Agent       Agent
       |         |         |
       +---------+---------+
                 |
                 v
        COLLABORATION MODULE
                 |
                 v
           REVIEWER AGENT
                 |
          +------+------+
          |             |
          v             v
       APPROVED     NEEDS REVISION
          |             |
          |       Correction Cycle
          |             |
          |       Revised Findings
          |             |
          +------<------+
                 |
                 v
          FINAL RESULT
                 |
          TRACE & STATUS
```

## MCP Tools

SYNAPSE exposes six tools through its public Model Context Protocol (MCP) server.

| Tool | Purpose |
|---|---|
| `ping` | Check server availability |
| `solve_task` | Start a multi-agent task |
| `get_status` | Retrieve task execution status |
| `get_trace` | Inspect the execution history |
| `get_result` | Retrieve the completed task result |
| `run_single_agent` | Run a single-agent baseline |

## Technology Stack

- Python
- FastAPI
- Model Context Protocol (MCP)
- Google Gemini API
- Groq integration
- SQLite
- Render (public deployment)
- Git and GitHub

## Public Deployment

**MCP Endpoint:**

https://synapse-mcp-oregon.onrender.com/mcp

**GitHub Repository:**

https://github.com/Srushti0109/SYNAPSE

The MCP server is publicly deployed. No user login is required to access the endpoint.

## Demonstration

A successful demonstration task used the prompt:

> Explain how solar panels convert sunlight into electricity in 5 simple points.

The execution demonstrated:

- Dynamic selection of specialist agents.
- Multi-agent task completion.
- An initial reviewer decision of `NEEDS_REVISION`.
- Revision of specialist findings.
- A subsequent reviewer decision of `APPROVED`.
- A completed single-agent baseline and comparison.
- An execution trace containing 14 events.

The trace makes the review and correction process visible rather than hiding it behind a final answer.

## Current Limitations

- External evidence discovery was not fully operational in the demonstrated deployment because its Groq API key was not configured.
- Consequently, external source verification should not be interpreted as completed for the demonstration task.
- The reviewer approval represents the review of generated findings; it is not a guarantee that every claim has been independently verified against external sources.
- The public service uses a free hosting instance and may take time to wake up after inactivity.

## Project Vision

SYNAPSE aims to make AI systems more collaborative, transparent, and accountable.

Our goal is not simply to generate an answer, but to show how a team of AI agents works toward one — challenging, improving, and reviewing its conclusions along the way.

---

**SYNAPSE — Think Together. Challenge Assumptions. Show Your Work.**


