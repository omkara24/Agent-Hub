
from app.database.connection import SessionLocal
from app.database.models import Agent, Task, ProcessingHistory


def test_database_operations():

    db = SessionLocal()

    try:
        # 1. Insert a sample agent
        agent = Agent(
            name="Excel Automation Agent",
            description="Automates Excel file operations",
            category="Data Processing"
        )

        db.add(agent)
        db.commit()
        db.refresh(agent)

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

        print("Task created:", task.task_name)

        # 3. Record processing history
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
            name="Excel Automation Agent"
        ).first()

        print("Retrieved agent:", saved_agent.name)

        # 5. Verify relationships
        print("Agent tasks:", len(saved_agent.tasks))
        print("Task history:", len(task.history))

        print("\nAll database operations successful!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    test_database_operations()
