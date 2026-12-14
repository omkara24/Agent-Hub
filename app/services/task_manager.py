
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import Agent, Task, ProcessingHistory


class TaskManager:
    """
    Manages automation tasks using SQLite.
    """

    def __init__(self, db: Session):
        self.db = db

    def create_task(self, agent_name, operation):

        # Find agent in database
        agent = self.db.query(Agent).filter(
            Agent.name == agent_name
        ).first()

        if agent is None:
            raise ValueError(
                f"Agent not found in database: {agent_name}"
            )

        # Create task
        task = Task(
            agent_id=agent.id,
            task_name=operation,
            status="pending"
        )

        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)

        # Record task creation
        history = ProcessingHistory(
            task_id=task.id,
            action="Task created",
            details=f"Agent: {agent_name}, Operation: {operation}"
        )

        self.db.add(history)
        self.db.commit()

        return self._format_task(task)

    def update_status(self, task_id, status, error=None):

        task = self.db.query(Task).filter(
            Task.id == task_id
        ).first()

        if task is None:
            raise ValueError("Task not found.")

        task.status = status
        task.error_message = error

        if status in ["completed", "failed"]:
            task.completed_at = datetime.now(timezone.utc)

        # Record status change
        history = ProcessingHistory(
            task_id=task.id,
            action=f"Task {status}",
            details=error or f"Task status changed to {status}"
        )

        self.db.add(history)
        self.db.commit()
        self.db.refresh(task)

        return self._format_task(task)

    def get_task(self, task_id):

        task = self.db.query(Task).filter(
            Task.id == task_id
        ).first()

        if task is None:
            return None

        return self._format_task(task)

    def get_all_tasks(self):

        tasks = self.db.query(Task).order_by(
            Task.id.desc()
        ).all()

        return [
            self._format_task(task)
            for task in tasks
        ]

    @staticmethod
    def _format_task(task):

        return {
            "id": task.id,
            "agent_id": task.agent_id,
            "task_name": task.task_name,
            "status": task.status,
            "error": task.error_message,
            "created_at": task.created_at,
            "completed_at": task.completed_at
        }
    