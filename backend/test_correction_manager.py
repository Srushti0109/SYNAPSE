
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team
from app.agents.correction_manager import run_correction_loop


task = """
Analyse whether an Indian startup should expand
its electric vehicle business into rural markets.
"""

print("\nSTEP 1: Creating specialist team...")

plan = create_agent_plan(task)

print("\nSTEP 2: Executing specialist agents...")

results = run_specialist_team(
    plan=plan,
    task=task
)

print("\nSTEP 3: Starting review and correction cycle...")

final_output = run_correction_loop(
    task=task,
    results=results
)

print("\n" + "=" * 55)
print("SYNAPSE FINAL REPORT")
print("=" * 55)

print("\nCorrection rounds:", final_output["correction_rounds"])

print("\nFinal approval status:", final_output["approval_status"])

print("\nFinal reviewer report:")
print(final_output["review"])

print("\nSYNAPSE CORRECTION TEST COMPLETED")
