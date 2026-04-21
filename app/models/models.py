# app/models/models.py
# ─────────────────────────────────────────────
# Models = your DATABASE TABLES in Python class form.
# SQLAlchemy reads these classes and creates real SQL tables.
# ─────────────────────────────────────────────

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class TaskStatus(str, enum.Enum):
    """Allowed values for task status — keeps data consistent."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(str, enum.Enum):
    """Allowed values for task priority."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class User(Base):
    """
    Maps to the 'users' table in SQLite.
    Each row = one registered user.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)           # Auto-increment ID
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)        # NEVER store plain text
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # One User → Many Tasks (relationship)
    tasks = relationship("Task", back_populates="owner", cascade="all, delete-orphan")


class Task(Base):
    """
    Maps to the 'tasks' table in SQLite.
    Each row = one task belonging to a user.
    """
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    due_date = Column(String(20), nullable=True)                  # stored as "YYYY-MM-DD"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign key links this task to a user
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Back-reference so task.owner gives you the User object
    owner = relationship("User", back_populates="tasks")
