# app/services/user_service.py
# ─────────────────────────────────────────────
# SERVICE LAYER = Business Logic.
# Services make decisions (e.g., "can this user register?").
# They use Repositories to touch the DB.
# Routers call Services — Routers never touch the DB directly.
#
# Flow: Router → Service → Repository → Database
# ─────────────────────────────────────────────

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.user_repository import UserRepository
from app.schemas.schemas import UserCreate, Token
from app.core.security import verify_password, create_access_token
from app.models.models import User


class UserService:
    """Business logic for user registration, login, and management."""

    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def register(self, user_data: UserCreate) -> User:
        """
        Register a new user.
        Business rules:
          - Username must be unique
          - Email must be unique
        """
        # Rule 1: Check username is not taken
        if self.repo.get_by_username(user_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken. Please choose another."
            )

        # Rule 2: Check email is not already registered
        if self.repo.get_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This email is already registered."
            )

        return self.repo.create(user_data)

    def login(self, username: str, password: str) -> Token:
        """
        Log in a user and return a JWT token.
        Business rules:
          - Username must exist
          - Password must match
          - Account must be active
        """
        user = self.repo.get_by_username(username)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password."
            )

        if not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password."
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account has been deactivated."
            )

        # Create JWT token — client stores this and sends it with every request
        token = create_access_token(data={"sub": user.username})
        return Token(access_token=token, token_type="bearer", username=user.username)

    def get_user_or_404(self, user_id: int) -> User:
        """Get user by ID or raise a 404 error."""
        user = self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found.")
        return user
