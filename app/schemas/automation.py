from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AutomationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None
    agent_id: int
    trigger_type: str = "manual"


class AutomationResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    agent_id: int
    trigger_type: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)