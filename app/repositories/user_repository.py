# app/repositories/user_repository.py
# ─────────────────────────────────────────────
# REPOSITORY PATTERN: All database queries live here.
# Services call repositories — they never touch the DB directly.
# This makes it easy to swap SQLite for PostgreSQL later.
# ─────────────────────────────────────────────

from sqlalchemy.orm import Session
from typing import Optional

from app.models.models import User
from app.schemas.schemas import UserCreate
from app.core.security import hash_password


class UserRepository:
    """Handles all SQL operations for the 'users' table."""

    def __init__(self, db: Session):
        self.db = db   # Injected database session

    def get_by_id(self, user_id: int) -> Optional[User]:
        """SELECT * FROM users WHERE id = ?"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_username(self, username: str) -> Optional[User]:
        """SELECT * FROM users WHERE username = ?"""
        return self.db.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """SELECT * FROM users WHERE email = ?"""
        return self.db.query(User).filter(User.email == email).first()

    def create(self, user_data: UserCreate) -> User:
        """INSERT INTO users (...) VALUES (...)"""
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hash_password(user_data.password),  # Always hash!
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)  # Reload to get auto-generated ID
        return new_user

    def deactivate(self, user: User) -> User:
        """Soft-delete: mark user inactive instead of deleting."""
        user.is_active = False
        self.db.commit()
        self.db.refresh(user)
        return user
