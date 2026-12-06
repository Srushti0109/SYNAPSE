
from uuid import uuid4
from pydantic import BaseModel, Field


class AgentSpec(BaseModel):
    name: str
    role: str
    responsibility: str


class AgentPlan(BaseModel):
    run_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    task_understanding: str

    agents: list[AgentSpec] = Field(
        min_length=2,
        max_length=6
    )
