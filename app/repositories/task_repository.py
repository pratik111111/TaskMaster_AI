# app/repositories/task_repository.py
# ─────────────────────────────────────────────
# REPOSITORY for the 'tasks' table.
# All SQL for tasks lives here — one place, easy to find.
# ─────────────────────────────────────────────

from sqlalchemy.orm import Session
from typing import Optional, List

from app.models.models import Task, TaskStatus, TaskPriority
from app.schemas.schemas import TaskCreate, TaskUpdate


class TaskRepository:
    """Handles all SQL operations for the 'tasks' table."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, task_id: int) -> Optional[Task]:
        """SELECT * FROM tasks WHERE id = ?"""
        return self.db.query(Task).filter(Task.id == task_id).first()

    def get_all_by_user(
        self,
        user_id: int,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
    ) -> List[Task]:
        """
        SELECT * FROM tasks WHERE owner_id = ?
        Optionally filter by status and/or priority.
        """
        query = self.db.query(Task).filter(Task.owner_id == user_id)

        if status:
            query = query.filter(Task.status == status)
        if priority:
            query = query.filter(Task.priority == priority)

        return query.order_by(Task.created_at.desc()).all()

    def create(self, task_data: TaskCreate, user_id: int) -> Task:
        """INSERT INTO tasks (...) VALUES (...)"""
        new_task = Task(
            title=task_data.title,
            description=task_data.description,
            status=task_data.status,
            priority=task_data.priority,
            due_date=task_data.due_date,
            owner_id=user_id,
        )
        self.db.add(new_task)
        self.db.commit()
        self.db.refresh(new_task)
        return new_task

    def update(self, task: Task, updates: TaskUpdate) -> Task:
        """
        UPDATE tasks SET ... WHERE id = ?
        Only updates fields that were actually provided.
        """
        update_data = updates.model_dump(exclude_unset=True)  # Ignores None fields
        for field, value in update_data.items():
            setattr(task, field, value)   # Dynamically set each changed field

        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task: Task) -> None:
        """DELETE FROM tasks WHERE id = ?"""
        self.db.delete(task)
        self.db.commit()

    def count_by_user(self, user_id: int) -> dict:
        """Return task counts grouped by status — for the dashboard."""
        tasks = self.db.query(Task).filter(Task.owner_id == user_id).all()
        counts = {"todo": 0, "in_progress": 0, "done": 0, "total": len(tasks)}
        for task in tasks:
            counts[task.status.value] += 1
        return counts
