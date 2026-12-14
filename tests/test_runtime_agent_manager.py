
from app.services.runtime_agent_manager import RuntimeAgentManager
from tests.test_base_agent import DemoAgent


def test_runtime_manager():

    manager = RuntimeAgentManager()

    # Register a demo agent
    demo = DemoAgent()
    manager.register_agent(demo)

    print("Demo agent registered!")

    # Check availability
    assert manager.is_available("Demo Agent")

    print("Agent availability verified!")

    # Retrieve agent
    agent = manager.get_agent("Demo Agent")

    assert agent is not None

    print("Agent retrieval successful!")

    # Get agent information
    information = manager.get_agent_information()

    assert len(information) == 1

    print("Agent information retrieved!")

    # Check agent names
    names = manager.get_agent_names()

    print("Available agents:", names)

    print("\nAll Runtime Agent Manager tests passed!")


if __name__ == "__main__":
    test_runtime_manager()
