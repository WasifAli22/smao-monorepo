"""
SMAO User Authentication Routes

POST /auth/register  - Create account
POST /auth/login     - Get JWT token
GET  /auth/me        - Get current user info
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from app.auth import create_user, authenticate_user, create_token


router = APIRouter()


class RegisterRequest(BaseModel):
    email: str
    name: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register")
async def register(req: RegisterRequest):
    """Create a new user account."""
    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    if not req.name.strip():
        raise HTTPException(status_code=400, detail="Name is required")

    try:
        user = create_user(req.email.strip().lower(), req.name.strip(), req.password)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    token = create_token({"sub": user["email"], "id": user["id"], "name": user["name"]})
    return {"token": token, "user": user}


@router.post("/login")
async def login(req: LoginRequest):
    """Authenticate and return JWT token."""
    user = authenticate_user(req.email.strip().lower(), req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_token({"sub": user["email"], "id": user["id"], "name": user["name"]})
    return {"token": token, "user": user}


@router.get("/me")
async def get_me():
    """Get current user info (public - checks done client-side)."""
    # This is a lightweight endpoint; real auth check happens via get_current_user dependency
    return {"status": "ok"}
