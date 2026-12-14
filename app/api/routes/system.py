from pathlib import Path

from app.schemas.agent import TaskExecuteRequest
from app.services.runtime_agent_manager import RuntimeAgentManager
from app.services.task_manager import TaskManager
from app.services.orchestrator import AgentOrchestrator
from fastapi import HTTPException
from app.schemas.agent import AgentCreate, AgentResponse
from app.services.agent_manager import AgentManager

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Agent, Task, ProcessingHistory

router = APIRouter(prefix="/api", tags=["AgentHub Data"])
# Runtime manager for executable agents
runtime_agent_manager = RuntimeAgentManager()
runtime_agent_manager.initialize()

@router.post("/agents", response_model=AgentResponse)
def register_agent(
    agent_data: AgentCreate,
    db: Session = Depends(get_db)
):
    try:
        return AgentManager.register_agent(db, agent_data)

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.get("/agents/{agent_id}", response_model=AgentResponse)
def get_agent(
    agent_id: int,
    db: Session = Depends(get_db)
):
    agent = AgentManager.get_agent_by_id(db, agent_id)

    if not agent:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return agent



# Get all registered agents
@router.get("/agents")
def get_agents(db: Session = Depends(get_db)):

    agents = db.query(Agent).all()

    return [
        {
            "id": agent.id,
            "name": agent.name,
            "description": agent.description,
            "category": agent.category,
            "is_active": bool(agent.is_active)
        }
        for agent in agents
    ]


# Get all processing tasks
@router.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):

    tasks = db.query(Task).order_by(Task.id.desc()).all()

    return [
        {
            "id": task.id,
            "agent_id": task.agent_id,
            "task_name": task.task_name,
            "status": task.status,
            "created_at": task.created_at,
            "completed_at": task.completed_at
        }
        for task in tasks
    ]


# Get processing history
@router.get("/history")
def get_history(db: Session = Depends(get_db)):

    records = (
        db.query(ProcessingHistory)
        .order_by(ProcessingHistory.id.desc())
        .all()
    )

    return [
        {
            "id": record.id,
            "task_id": record.task_id,
            "action": record.action,
            "details": record.details,
            "created_at": record.created_at
        }
        for record in records
    ]

@router.post("/tasks/execute")
def execute_automation(
    request: TaskExecuteRequest,
    db: Session = Depends(get_db)
):
    # Define the permitted upload directory
    upload_dir = Path("storage/uploads").resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)

    input_files = []

    # Validate input file paths
    for file_name in request.input_files:

        file_path = (upload_dir / file_name).resolve()

        # Prevent access outside the upload directory
        try:
            file_path.relative_to(upload_dir)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="File path is outside the upload directory."
            )

        if not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail=f"Input file not found: {file_name}"
            )

        input_files.append(file_path)

    # Initialize task manager and orchestrator
    task_manager = TaskManager(db)

    orchestrator = AgentOrchestrator(
        agent_manager=runtime_agent_manager,
        task_manager=task_manager
    )

    try:
        result = orchestrator.execute_task(
            agent_name=request.agent_name,
            operation=request.operation,
            input_files=input_files,
            options=request.options
        )

        return {
            "success": result.success,
            "message": result.message,
            "output_files": result.output_files,
            "metadata": result.metadata
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

# Get details of an individual task
@router.get("/tasks/{task_id}")
def get_task_details(
    task_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    # Retrieve task processing history
    history = db.query(ProcessingHistory).filter(
        ProcessingHistory.task_id == task_id
    ).order_by(ProcessingHistory.id.asc()).all()

    return {
        "id": task.id,
        "agent_id": task.agent_id,
        "task_name": task.task_name,
        "status": task.status,
        "error_message": task.error_message,
        "created_at": task.created_at,
        "completed_at": task.completed_at,
        "history": [
            {
                "id": record.id,
                "action": record.action,
                "details": record.details,
                "created_at": record.created_at
            }
            for record in history
        ]
    }
