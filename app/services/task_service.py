# app/services/task_service.py
# ─────────────────────────────────────────────
# SERVICE LAYER for Tasks.
# Key business rule: users can only access THEIR OWN tasks.
# ─────────────────────────────────────────────

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional, List

from app.repositories.task_repository import TaskRepository
from app.schemas.schemas import TaskCreate, TaskUpdate
from app.models.models import Task, TaskStatus, TaskPriority


class TaskService:
    """Business logic for creating, reading, updating, deleting tasks."""

    def __init__(self, db: Session):
        self.repo = TaskRepository(db)

    def create_task(self, task_data: TaskCreate, user_id: int) -> Task:
        """Create a new task for the logged-in user."""
        return self.repo.create(task_data, user_id)

    def get_all_tasks(
        self,
        user_id: int,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
    ) -> List[Task]:
        """Get all tasks for the logged-in user, with optional filters."""
        return self.repo.get_all_by_user(user_id, status, priority)

    def get_task(self, task_id: int, user_id: int) -> Task:
        """
        Get one task.
        Business rule: task must belong to the requesting user.
        """
        task = self.repo.get_by_id(task_id)

        if not task:
            raise HTTPException(status_code=404, detail="Task not found.")

        # Ownership check — prevents user A from reading user B's tasks
        if task.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this task."
            )

        return task

    def update_task(self, task_id: int, updates: TaskUpdate, user_id: int) -> Task:
        """Update a task — must own the task."""
        task = self.get_task(task_id, user_id)  # Reuses ownership check
        return self.repo.update(task, updates)

    def delete_task(self, task_id: int, user_id: int) -> dict:
        """Delete a task — must own the task."""
        task = self.get_task(task_id, user_id)  # Reuses ownership check
        self.repo.delete(task)
        return {"message": f"Task '{task.title}' deleted successfully."}

    def get_dashboard_stats(self, user_id: int) -> dict:
        """Return task count summary for the dashboard."""
        return self.repo.count_by_user(user_id)
