
from pydantic import BaseModel, ConfigDict


class AgentCreate(BaseModel):
    name: str
    description: str
    category: str


class AgentResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    category: str | None = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
