
from app.database.connection import SessionLocal
from app.services.task_manager import TaskManager


def create_test_task():

    db = SessionLocal()

    try:
        manager = TaskManager(db)

        task = manager.create_task(
            agent_name="API Test Agent",
            operation="api_test_operation"
        )

        print("Task created successfully!")
        print("Task ID:", task["id"])
        print("Agent ID:", task["agent_id"])
        print("Task status:", task["status"])

    finally:
        db.close()


if __name__ == "__main__":
    create_test_task()
