
from app.database.connection import SessionLocal
from app.database.models import Task, ProcessingHistory
from app.services.task_manager import TaskManager


def test_api_task():

    db = SessionLocal()
    task_id = None

    try:
        manager = TaskManager(db)

        task = manager.create_task(
            agent_name="API Test Agent",
            operation="api_test_operation"
        )

        task_id = task["id"]

        assert task_id is not None
        assert task["agent_id"] is not None
        assert task["status"] is not None

        print("Task created successfully!")
        print("Task ID:", task_id)
        print("Agent ID:", task["agent_id"])
        print("Task status:", task["status"])

    finally:
        if task_id is not None:
            db.query(ProcessingHistory).filter_by(
                task_id=task_id
            ).delete()

            db.query(Task).filter_by(
                id=task_id
            ).delete()

            db.commit()

        db.close()
    