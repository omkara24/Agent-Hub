
from pathlib import Path
from typing import Any
from app.database.connection import SessionLocal
from app.database.models import Agent, Task, ProcessingHistory

from app.services.runtime_agent_manager import RuntimeAgentManager
from app.services.task_manager import TaskManager
from app.agents.base.base_agent import AgentResult


class AgentOrchestrator:
    """
    Coordinates automation requests and agent execution.
    """

    def __init__(
        self,
        agent_manager: RuntimeAgentManager,
        task_manager: TaskManager
    ):
        self.agent_manager = agent_manager
        self.task_manager = task_manager

    def execute_task(
        self,
        agent_name: str,
        operation: str,
        input_files: list[Path],
        options: dict[str, Any] | None = None
    ) -> AgentResult:

        task = self.task_manager.create_task(
            agent_name=agent_name,
            operation=operation
        )

        task_id = task["id"]

        try:
            agent = self.agent_manager.get_agent(agent_name)

            if agent is None:
                raise ValueError(
                    f"Agent not available: {agent_name}"
                )

            agent.validate_files(input_files)

            operations = agent.get_operations()

            supported_operations = [
                item["id"] for item in operations
            ]

            if operation not in supported_operations:
                raise ValueError(
                    f"Unsupported operation: {operation}"
                )

            self.task_manager.update_status(
                task_id,
                "processing"
            )

            result = agent.execute(
                input_files=input_files,
                operation=operation,
                options=options or {}
            )

            if not isinstance(result, AgentResult):
                raise TypeError(
                    "Agent must return an AgentResult object"
                )

            if result.success:
                self.task_manager.update_status(
                    task_id,
                    "completed"
                )
            else:
                self.task_manager.update_status(
                    task_id,
                    "failed",
                    error=result.message
                )

            return result

        except Exception as error:
            self.task_manager.update_status(
                task_id,
                "failed",
                error=str(error)
            )

            raise
