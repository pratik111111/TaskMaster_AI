# app/routers/task_router.py
# ─────────────────────────────────────────────
# TASK ENDPOINTS — full CRUD:
#   C = Create  → POST   /tasks/
#   R = Read    → GET    /tasks/  and GET /tasks/{id}
#   U = Update  → PUT    /tasks/{id}
#   D = Delete  → DELETE /tasks/{id}
#
# Every route requires a logged-in user (Depends(get_current_user)).
# ─────────────────────────────────────────────

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.schemas import TaskCreate, TaskUpdate, TaskResponse
from app.services.task_service import TaskService
from app.models.models import User, TaskStatus, TaskPriority

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),   # Auth required
):
    """
    POST /tasks/
    Create a new task for the logged-in user.
    """
    service = TaskService(db)
    return service.create_task(task_data, current_user.id)


@router.get("/", response_model=List[TaskResponse])
def get_all_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    GET /tasks/
    Get all tasks for the logged-in user.
    Optional query params: ?status=todo  ?priority=high
    """
    service = TaskService(db)
    return service.get_all_tasks(current_user.id, status, priority)


@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    GET /tasks/stats
    Returns task count by status for the dashboard.
    """
    service = TaskService(db)
    return service.get_dashboard_stats(current_user.id)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    GET /tasks/{task_id}
    Get a single task by ID.
    """
    service = TaskService(db)
    return service.get_task(task_id, current_user.id)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    updates: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    PUT /tasks/{task_id}
    Update any fields of a task.
    Send only the fields you want to change.
    """
    service = TaskService(db)
    return service.update_task(task_id, updates, current_user.id)


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    DELETE /tasks/{task_id}
    Permanently delete a task.
    """
    service = TaskService(db)
    return service.delete_task(task_id, current_user.id)
