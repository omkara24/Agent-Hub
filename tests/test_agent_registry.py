
from app.services.agent_registry import AgentRegistry
from tests.test_base_agent import DemoAgent


def test_agent_registry():

    registry = AgentRegistry()

    # Register Demo Agent
    demo_agent = DemoAgent()
    registry.register(demo_agent)

    print("Agent registered successfully!")

    # Retrieve agent
    retrieved = registry.get_agent("Demo Agent")

    assert retrieved is not None
    assert retrieved.name == "Demo Agent"

    print("Agent retrieval successful!")

    # Check registration
    assert registry.is_registered("Demo Agent")

    print("Registration check successful!")

    # Check duplicate prevention
    try:
        registry.register(DemoAgent())
        raise AssertionError("Duplicate registration was allowed")

    except ValueError:
        print("Duplicate prevention successful!")

    # Check agent listing
    names = registry.get_agent_names()

    print("Registered agents:", names)

    assert len(registry.get_all_agents()) == 1

    print("\nAll Agent Registry tests passed!")


if __name__ == "__main__":
    test_agent_registry()
