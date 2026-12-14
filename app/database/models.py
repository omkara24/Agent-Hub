
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Boolean
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


# Agent registration table
class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    category = Column(String(100))
    is_active = Column(Integer, default=1)

    tasks = relationship("Task", back_populates="agent")
    automations = relationship("Automation", back_populates="agent")


# Task execution table
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"))

    task_name = Column(String(200), nullable=False)
    status = Column(String(50), default="pending")
    input_files = Column(Text)
    output_files = Column(Text)
    error_message = Column(Text)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    completed_at = Column(DateTime, nullable=True)

    agent = relationship("Agent", back_populates="tasks")
    history = relationship(
        "ProcessingHistory",
        back_populates="task"
    )


# Processing history table
class ProcessingHistory(Base):
    __tablename__ = "processing_history"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"))

    action = Column(String(200))
    details = Column(Text)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    task = relationship("Task", back_populates="history")


# Automation configuration table
class Automation(Base):
    __tablename__ = "automations"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)

    agent_id = Column(
        Integer,
        ForeignKey("agents.id"),
        nullable=False
    )

    trigger_type = Column(
        String(50),
        default="manual",
        nullable=False
    )

    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    agent = relationship("Agent", back_populates="automations")
