
from pathlib import Path

from app.database.connection import SessionLocal
from app.database.models import Agent, Task, ProcessingHistory

from app.services.runtime_agent_manager import RuntimeAgentManager
from app.services.task_manager import TaskManager
from app.services.orchestrator import AgentOrchestrator

from tests.test_base_agent import DemoAgent


def test_orchestrator():

    db = SessionLocal()
    test_agent = None
    task_id = None

    try:
        # Create agent record in SQLite
        test_agent = Agent(
            name="Demo Agent",
            description="Orchestrator test agent",
            category="Testing",
            is_active=1
        )

        db.add(test_agent)
        db.commit()

        # Initialize managers
        agent_manager = RuntimeAgentManager()
        agent_manager.register_agent(DemoAgent())

        task_manager = TaskManager(db)

        orchestrator = AgentOrchestrator(
            agent_manager=agent_manager,
            task_manager=task_manager
        )

        # Create temporary input file
        test_file = Path("tests/demo.txt")
        test_file.write_text(
            "AgentHub orchestration test",
            encoding="utf-8"
        )

        try:
            result = orchestrator.execute_task(
                agent_name="Demo Agent",
                operation="clean_text",
                input_files=[test_file]
            )

            assert result.success is True

            # Retrieve the task created by this test
            tasks = task_manager.get_all_tasks()
            task = tasks[0]
            task_id = task["id"]

            assert task["status"] == "completed"
            assert task["completed_at"] is not None

            print("Agent execution successful!")
            print("Task status:", task["status"])

            # Verify task history
            history = db.query(ProcessingHistory).filter(
                ProcessingHistory.task_id == task_id
            ).all()

            assert len(history) == 3

            print("Processing history verified!")
            print("\nOrchestrator integration test passed!")

        finally:
            test_file.unlink(missing_ok=True)

    finally:
        # Clean up test records
        if task_id is not None:
            db.query(ProcessingHistory).filter(
                ProcessingHistory.task_id == task_id
            ).delete(synchronize_session=False)

            db.query(Task).filter(
                Task.id == task_id
            ).delete(synchronize_session=False)

        if test_agent is not None:
            db.delete(test_agent)

        db.commit()
        db.close()



def test_orchestrator_failure():

    db = SessionLocal()
    test_agent = None
    task_id = None

    try:
        # Create agent in database, but NOT in runtime manager
        test_agent = Agent(
            name="Unavailable Runtime Agent",
            description="Failure handling test",
            category="Testing",
            is_active=1
        )

        db.add(test_agent)
        db.commit()

        # Initialize managers
        agent_manager = RuntimeAgentManager()
        task_manager = TaskManager(db)

        orchestrator = AgentOrchestrator(
            agent_manager=agent_manager,
            task_manager=task_manager
        )

        # Agent exists in SQLite but not in runtime registry
        try:
            orchestrator.execute_task(
                agent_name="Unavailable Runtime Agent",
                operation="clean_text",
                input_files=[Path("tests/demo.txt")]
            )

            assert False, "Expected ValueError"

        except ValueError as error:

            tasks = task_manager.get_all_tasks()
            task = tasks[0]
            task_id = task["id"]

            assert task["status"] == "failed"
            assert task["error"] is not None

            print("Failure handling successful!")
            print("Failed task status:", task["status"])
            print("Recorded error:", error)

    finally:
        # Clean up test records
        if task_id is not None:
            db.query(ProcessingHistory).filter(
                ProcessingHistory.task_id == task_id
            ).delete(synchronize_session=False)

            db.query(Task).filter(
                Task.id == task_id
            ).delete(synchronize_session=False)

        if test_agent is not None:
            db.delete(test_agent)

        db.commit()
        db.close()
if __name__ == "__main__":
    test_orchestrator()
    test_orchestrator_failure()
