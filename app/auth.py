"""
SMAO Authentication - JWT-based user auth

Simple but secure auth with bcrypt password hashing and JWT tokens.
"""

import os
from datetime import datetime, timezone, timedelta
from typing import Optional

from jose import jwt, JWTError
# import bcrypt - removed
# Monkeypatch removed

from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app import db


# === Config ===
SECRET_KEY = os.getenv("JWT_SECRET", "smao-super-secret-key-change-in-production-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 72

# Switched to pbkdf2_sha256 to avoid bcrypt Windows issues and 72-byte limit
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
security = HTTPBearer()


# === Password Hashing ===
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# === JWT Tokens ===
def create_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


# === User CRUD ===
def create_user(email: str, name: str, password: str) -> dict:
    """Register a new user. Returns user dict or raises."""
    conn = db._get_conn()
    try:
        cur = conn.cursor()
        # Check if exists
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            raise ValueError("Email already registered")

        hashed = hash_password(password)
        cur.execute(
            "INSERT INTO users (email, name, hashed_password) VALUES (%s, %s, %s) RETURNING id",
            (email, name, hashed),
        )
        user_id = cur.fetchone()[0]
        return {"id": user_id, "email": email, "name": name}
    finally:
        conn.close()


def authenticate_user(email: str, password: str) -> Optional[dict]:
    """Verify credentials. Returns user dict or None."""
    conn = db._get_conn()
    try:
        import psycopg2.extras
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        if not user or not verify_password(password, user["hashed_password"]):
            return None
        return {"id": user["id"], "email": user["email"], "name": user["name"]}
    finally:
        conn.close()


# === Dependency for protected routes ===
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    payload = decode_token(credentials.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    return {"id": payload.get("id"), "email": payload["sub"], "name": payload.get("name", "")}
