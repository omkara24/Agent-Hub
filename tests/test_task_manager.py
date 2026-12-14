
from app.database.connection import SessionLocal
from app.database.models import Agent, Task, ProcessingHistory
from app.services.task_manager import TaskManager


def test_task_manager():

    db = SessionLocal()
    test_agent = None
    task = None

    try:
        # Create a temporary test agent in SQLite
        test_agent = Agent(
            name="Task Manager Test Agent",
            description="Temporary testing agent",
            category="Testing",
            is_active=1
        )

        db.add(test_agent)
        db.commit()
        db.refresh(test_agent)

        manager = TaskManager(db)

        # 1. Create task
        task = manager.create_task(
            agent_name=test_agent.name,
            operation="test_operation"
        )

        assert task["status"] == "pending"
        print("Database task creation successful!")

        # 2. Update task status
        updated_task = manager.update_status(
            task_id=task["id"],
            status="completed"
        )

        assert updated_task["status"] == "completed"
        print("Database task update successful!")

        # 3. Retrieve task
        retrieved_task = manager.get_task(task["id"])

        assert retrieved_task is not None
        assert retrieved_task["task_name"] == "test_operation"
        print("Database task retrieval successful!")

        # 4. Retrieve all tasks
        all_tasks = manager.get_all_tasks()

        assert any(
            item["id"] == task["id"]
            for item in all_tasks
        )

        print("Database task listing successful!")

        # 5. Verify processing history
        history = db.query(ProcessingHistory).filter(
            ProcessingHistory.task_id == task["id"]
        ).all()

        assert len(history) == 2
        print("Processing history saved successfully!")

        # 6. Test invalid task ID
        try:
            manager.update_status(999999, "completed")
            assert False, "Expected ValueError"
        except ValueError:
            print("Invalid task handling successful!")

        print("\nAll database Task Manager tests passed!")

    finally:
        # Remove only the temporary test records
        if test_agent is not None:
            db.query(ProcessingHistory).filter(
                ProcessingHistory.task_id == task["id"]
            ).delete(synchronize_session=False) if task else None

            if task:
                db.query(Task).filter(
                    Task.id == task["id"]
                ).delete(synchronize_session=False)

            db.delete(test_agent)
            db.commit()

        db.close()


if __name__ == "__main__":
    test_task_manager()
