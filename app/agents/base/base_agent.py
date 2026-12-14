
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class AgentResult:
    """Standard result returned by every agent."""

    success: bool
    message: str
    output_files: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """
    Common blueprint for all AgentHub automation agents.
    """

    name: str = "Base Agent"
    description: str = "Base automation agent"
    category: str = "General"
    supported_extensions: tuple[str, ...] = ()

    def __init__(self):
        self.agent_id = None

    @abstractmethod
    def get_operations(self) -> list[dict]:
        """Return operations supported by this agent."""
        pass

    @abstractmethod
    def execute(
        self,
        input_files: list[Path],
        operation: str,
        options: dict[str, Any] | None = None
    ) -> AgentResult:
        """Execute the selected automation operation."""
        pass

    def validate_files(self, input_files: list[Path]) -> None:
        """Validate input files before processing."""

        if not input_files:
            raise ValueError("No input files provided.")

        for file_path in input_files:

            if not file_path.exists():
                raise FileNotFoundError(
                    f"File not found: {file_path}"
                )

            if not file_path.is_file():
                raise ValueError(
                    f"Not a valid file: {file_path}"
                )

            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(
                    f"Unsupported file format: {file_path.suffix}"
                )

    def get_info(self) -> dict:
        """Return basic information about the agent."""

        return {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "supported_extensions": list(self.supported_extensions),
            "operations": self.get_operations()
        }
