# app/routers/auth_router.py
# ─────────────────────────────────────────────
# ROUTER = URL endpoints.
# Routers are thin — they only:
#   1. Receive the request
#   2. Call the service
#   3. Return the response
# All logic lives in services.
# ─────────────────────────────────────────────

from fastapi import APIRouter, Depends, Response, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.schemas import UserCreate, UserLogin, UserResponse, Token
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    POST /auth/register
    Register a new user account.
    Returns the created user (without password).
    """
    service = UserService(db)
    new_user = service.register(user_data)
    return new_user


@router.post("/login", response_model=Token)
def login(user_data: UserLogin, response: Response, db: Session = Depends(get_db)):
    """
    POST /auth/login
    Authenticate and receive a JWT token.
    Token is stored in an HTTP-only cookie (more secure than localStorage).
    """
    service = UserService(db)
    token = service.login(user_data.username, user_data.password)

    # Store token in a cookie — browser sends it automatically on every request
    response.set_cookie(
        key="access_token",
        value=token.access_token,
        httponly=True,    # JS cannot read this — prevents XSS attacks
        max_age=86400,    # 1 day in seconds
        samesite="lax",
    )
    return token


@router.post("/logout")
def logout(response: Response):
    """
    POST /auth/logout
    Clear the auth cookie — user is now logged out.
    """
    response.delete_cookie("access_token")
    return {"message": "Logged out successfully."}
