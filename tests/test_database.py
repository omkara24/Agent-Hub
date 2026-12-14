from uuid import uuid4

from app.database.connection import SessionLocal
from app.database.models import Agent, Task, ProcessingHistory


def test_database_operations():

    db = SessionLocal()

    agent = None
    task = None

    try:
        # 1. Create a uniquely named test agent
        agent = Agent(
            name=f"Database Test Agent {uuid4().hex[:8]}",
            description="Temporary agent for database testing",
            category="Testing"
        )

        db.add(agent)
        db.commit()
        db.refresh(agent)

        assert agent.id is not None
        print("Agent created:", agent.name)

        # 2. Create a sample task
        task = Task(
            agent_id=agent.id,
            task_name="Test Excel Processing",
            status="completed"
        )

        db.add(task)
        db.commit()
        db.refresh(task)

        assert task.id is not None
        print("Task created:", task.task_name)

        # 3. Create processing history
        history = ProcessingHistory(
            task_id=task.id,
            action="Task completed",
            details="Database operation test successful"
        )

        db.add(history)
        db.commit()

        print("Processing history saved!")

        # 4. Retrieve agent
        saved_agent = db.query(Agent).filter_by(
            id=agent.id
        ).first()

        assert saved_agent is not None
        print("Retrieved agent:", saved_agent.name)

        # 5. Verify relationships
        assert len(saved_agent.tasks) == 1
        assert len(task.history) == 1

        print("Agent tasks:", len(saved_agent.tasks))
        print("Task history:", len(task.history))

        print("\nAll database operations successful!")

    finally:
        # 6. Clean up temporary test records
        if task is not None:
            db.query(ProcessingHistory).filter_by(
                task_id=task.id
            ).delete()

            db.query(Task).filter_by(
                id=task.id
            ).delete()

        if agent is not None:
            db.query(Agent).filter_by(
                id=agent.id
            ).delete()

        db.commit()
        db.close()