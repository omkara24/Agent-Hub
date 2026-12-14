
from app.services.agent_registry import AgentRegistry
from app.agents.base.base_agent import BaseAgent


class RuntimeAgentManager:
    """
    Manages executable AgentHub agents.
    """

    def __init__(self):
        self.registry = AgentRegistry()
        self.initialized = False

    def initialize(self):
        """Discover and load available agents."""

        if self.initialized:
            return []

        discovered = self.registry.discover_agents()
        self.initialized = True

        return discovered

    def register_agent(self, agent: BaseAgent):
        """Register an executable agent."""

        return self.registry.register(agent)

    def get_agent(self, name: str):
        """Retrieve an agent by name."""

        return self.registry.get_agent(name)

    def get_all_agents(self):
        """Return all executable agents."""

        return self.registry.get_all_agents()

    def get_agent_names(self):
        """Return available agent names."""

        return self.registry.get_agent_names()

    def is_available(self, name: str) -> bool:
        """Check agent availability."""

        return self.registry.is_registered(name)

    def get_agent_information(self):
        """Return information about all available agents."""

        return [
            agent.get_info()
            for agent in self.get_all_agents()
        ]
