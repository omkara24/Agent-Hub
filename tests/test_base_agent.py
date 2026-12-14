
from pathlib import Path

from app.agents.base.base_agent import BaseAgent, AgentResult


class DemoAgent(BaseAgent):

    name = "Demo Agent"
    description = "AgentHub architecture test"
    category = "Testing"
    supported_extensions = (".txt",)

    def get_operations(self):
        return [
            {
                "id": "clean_text",
                "name": "Clean Text"
            }
        ]

    def execute(self, input_files, operation, options=None):
        self.validate_files(input_files)

        if operation != "clean_text":
            raise ValueError("Unsupported operation")

        return AgentResult(
            success=True,
            message="Demo operation successful"
        )


if __name__ == "__main__":

    agent = DemoAgent()

    print("Agent information:")
    print(agent.get_info())

    print("\nBase Agent architecture imported successfully!")

