# app/schemas/schemas.py
# ─────────────────────────────────────────────
# Schemas = VALIDATION RULES for data coming in and going out.
# Pydantic checks every field automatically — no manual if-checks needed.
# Separating "input schema" and "output schema" is best practice.
# ─────────────────────────────────────────────

from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime
from app.models.models import TaskStatus, TaskPriority


# ── USER SCHEMAS ──────────────────────────────

class UserCreate(BaseModel):
    """Data required to register a new user."""
    username: str
    email: EmailStr          # Pydantic validates email format automatically
    password: str

    @validator("username")
    def username_must_be_valid(cls, v):
        if len(v) < 3:
            raise ValueError("Username must be at least 3 characters")
        return v.strip()

    @validator("password")
    def password_must_be_strong(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UserLogin(BaseModel):
    """Data required to log in."""
    username: str
    password: str


class UserResponse(BaseModel):
    """What we send BACK to the client — notice: no password field!"""
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True   # Lets Pydantic read SQLAlchemy model objects


# ── TASK SCHEMAS ──────────────────────────────

class TaskCreate(BaseModel):
    """Data required to CREATE a new task."""
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[str] = None

    @validator("title")
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Title cannot be empty")
        return v.strip()


class TaskUpdate(BaseModel):
    """
    Data for UPDATING a task — all fields are optional.
    Only the fields provided will be updated (PATCH behaviour).
    """
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[str] = None


class TaskResponse(BaseModel):
    """What we send back when returning task data."""
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[str]
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


# ── TOKEN SCHEMA ──────────────────────────────

class Token(BaseModel):
    """Returned after successful login."""
    access_token: str
    token_type: str = "bearer"
    username: str
