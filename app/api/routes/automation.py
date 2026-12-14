
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Automation, Agent
from app.schemas.automation import AutomationCreate, AutomationResponse


router = APIRouter(
    prefix="/api/automations",
    tags=["Automations"]
)


# Create a new automation
@router.post(
    "/",
    response_model=AutomationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_automation(
    automation_data: AutomationCreate,
    db: Session = Depends(get_db)
):
    # Check whether the selected agent exists and is active
    agent = db.query(Agent).filter(
        Agent.id == automation_data.agent_id,
        Agent.is_active == 1
    ).first()

    if not agent:
        raise HTTPException(
            status_code=404,
            detail="Selected agent does not exist or is inactive."
        )

    # Create automation record
    new_automation = Automation(
        name=automation_data.name,
        description=automation_data.description,
        agent_id=automation_data.agent_id,
        trigger_type=automation_data.trigger_type
    )

    db.add(new_automation)
    db.commit()
    db.refresh(new_automation)

    return new_automation


# Get all automations
@router.get("/", response_model=list[AutomationResponse])
def get_automations(db: Session = Depends(get_db)):

    automations = db.query(Automation).order_by(
        Automation.created_at.desc()
    ).all()

    return automations
