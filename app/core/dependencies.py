# app/core/dependencies.py
# ─────────────────────────────────────────────
# FastAPI DEPENDENCY INJECTION.
# get_current_user() is injected into any route that needs auth.
# If the token is missing or invalid, FastAPI auto-returns 401.
# ─────────────────────────────────────────────

from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.repositories.user_repository import UserRepository
from app.models.models import User


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """
    Extract and validate the JWT token from cookies.
    Inject into any route with: current_user: User = Depends(get_current_user)
    """
    token = request.cookies.get("access_token")

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="You must be logged in to do this.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not token:
        raise credentials_exception

    username = decode_access_token(token)
    if not username:
        raise credentials_exception

    user = UserRepository(db).get_by_username(username)
    if not user or not user.is_active:
        raise credentials_exception

    return user
