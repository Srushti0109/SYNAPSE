
from pydantic import BaseModel, Field


class AgentSpec(BaseModel):
    name: str
    role: str
    responsibility: str


class AgentPlan(BaseModel):
    task_understanding: str
    agents: list[AgentSpec] = Field(
        min_length=2,
        max_length=6
    )
