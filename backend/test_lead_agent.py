
from app.agents.lead_agent import create_agent_plan

task = """
Analyse whether an Indian startup should expand
its electric vehicle business into rural markets.
"""

print("USER TASK:")
print(task)

print("\nVALIDATED LEAD AGENT PLAN:")

plan = create_agent_plan(task)

print("\nTask Understanding:")
print(plan.task_understanding)

print("\nSpecialist Team:")

for agent in plan.agents:
    print(f"\nAgent Name: {agent.name}")
    print(f"Role: {agent.role}")
    print(f"Responsibility: {agent.responsibility}")
