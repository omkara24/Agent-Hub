
import importlib
import inspect
import pkgutil

from app import agents
from app.agents.base.base_agent import BaseAgent


class AgentRegistry:
    """
    Central registry for discovering and managing
    AgentHub automation agent instances.
    """

    def __init__(self):
        self._agents = {}

    def register(self, agent: BaseAgent):
        """Register an agent instance."""

        if not isinstance(agent, BaseAgent):
            raise TypeError("Agent must inherit from BaseAgent")

        if inspect.isabstract(type(agent)):
            raise TypeError("Cannot register an abstract agent")

        if agent.name in self._agents:
            raise ValueError(
                f"Agent already registered: {agent.name}"
            )

        self._agents[agent.name] = agent

        return agent

    def discover_agents(self):
        """
        Automatically discover concrete BaseAgent
        subclasses inside the app.agents package.
        """

        discovered = []

        for module_info in pkgutil.walk_packages(
            agents.__path__,
            prefix=agents.__name__ + "."
        ):

            module = importlib.import_module(module_info.name)

            for _, agent_class in inspect.getmembers(
                module,
                inspect.isclass
            ):

                if (
                    issubclass(agent_class, BaseAgent)
                    and agent_class is not BaseAgent
                    and agent_class.__module__ == module.__name__
                    and not inspect.isabstract(agent_class)
                ):

                    agent = agent_class()
                    self.register(agent)
                    discovered.append(agent.name)

        return discovered

    def get_agent(self, name: str):
        """Retrieve an agent by name."""

        return self._agents.get(name)

    def get_all_agents(self):
        """Return all registered agent instances."""

        return list(self._agents.values())

    def get_agent_names(self):
        """Return all registered agent names."""

        return list(self._agents.keys())

    def is_registered(self, name: str) -> bool:
        """Check whether an agent is registered."""

        return name in self._agents
