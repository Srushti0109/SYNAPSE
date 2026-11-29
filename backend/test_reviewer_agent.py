
from app.agents.lead_agent import create_agent_plan
from app.agents.agent_manager import run_specialist_team
from app.agents.reviewer_agent import review_specialist_findings

task = """
Analyse whether an Indian startup should expand
its electric vehicle business into rural markets.
"""

print("STEP 1: Creating specialist team...")

plan = create_agent_plan(task)

print("\nSTEP 2: Executing specialist team...")

results = run_specialist_team(
    plan=plan,
    task=task
)

print("\nSTEP 3: Reviewer examining specialist findings...")

review = review_specialist_findings(
    task=task,
    results=results
)

print("\n" + "=" * 50)
print("INDEPENDENT REVIEW REPORT")
print("=" * 50)

print("\nOverall Assessment:")
print(review["overall_assessment"])

print("\nUnsupported Claims:")
for item in review["unsupported_claims"]:
    print(f"- Claim: {item['claim']}")
    print(f"  Reason: {item['reason']}")

print("\nContradictions:")
for item in review["contradictions"]:
    print(f"- Issue: {item['issue']}")
    print(f"  Agents: {item['agents_involved']}")

print("\nMissing Information:")
for item in review["missing_information"]:
    print(f"- {item}")

print("\nRequired Corrections:")
for item in review["required_corrections"]:
    print(f"- {item}")

print("\nApproval Status:", review["approval_status"])
