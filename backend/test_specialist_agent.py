
from app.agents.lead_agent import create_agent_plan
from app.agents.specialist_agent import run_specialist

task = """
Analyse whether an Indian startup should expand
its electric vehicle business into rural markets.
"""

print("Creating specialist team...")

plan = create_agent_plan(task)

# Select the first specialist agent (not the Reviewer)
specialist = next(
    agent for agent in plan.agents
    if "reviewer" not in agent.name.lower()
)

print("\nSelected Agent:", specialist.name)
print("Executing specialist...\n")

result = run_specialist(
    specialist,
    task,
    plan.task_understanding
)

print("SPECIALIST FINDINGS:")
print(result["findings"])
