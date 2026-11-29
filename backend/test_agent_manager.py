
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team

task = """
Analyse whether an Indian startup should expand
its electric vehicle business into rural markets.
"""

print("STEP 1: Creating dynamic specialist team...")

plan = create_agent_plan(task)

print("\nSTEP 2: Executing all specialist agents...")

results = run_specialist_team(
    plan=plan,
    task=task
)

print("\nSTEP 3: TEAM EXECUTION SUMMARY")

for index, result in enumerate(results, start=1):
    print(f"\n{'=' * 50}")
    print(f"SPECIALIST {index}: {result['agent_name']}")
    print(f"ROLE: {result['role']}")
    print(f"{'=' * 50}")
    print(result["findings"])

print("\nAll specialist agents completed successfully!")
