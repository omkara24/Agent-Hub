
from app.database.connection import engine, Base

# Import models so SQLAlchemy knows about the tables
from app.database.models import Agent, Task, ProcessingHistory, Automation

def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("AgentHub database initialized successfully!")


if __name__ == "__main__":
    initialize_database()