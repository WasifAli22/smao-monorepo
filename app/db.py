"""
SMAO Database - Neon PostgreSQL Storage

Persistent cloud storage using Neon (free tier).
Stores OAuth tokens, scheduled posts, and app settings.
"""

import psycopg2
import psycopg2.extras
import json
import os
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()


def _get_database_url() -> str:
    """Get the Neon database URL from environment."""
    url = os.getenv("DATABASE_URL", "")
    if not url:
        raise RuntimeError(
            "DATABASE_URL not set! Add your Neon connection string to .env\n"
            "Example: DATABASE_URL=postgresql://user:pass@ep-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require"
        )
    return url


def _get_conn():
    """Get a database connection."""
    conn = psycopg2.connect(_get_database_url())
    conn.autocommit = True
    return conn


def init_db():
    """Create tables if they don't exist. Called on app startup."""
    conn = _get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tokens (
                platform TEXT PRIMARY KEY,
                access_token TEXT NOT NULL,
                person_id TEXT,
                expires_at TIMESTAMPTZ,
                extra_data JSONB,
                updated_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scheduled_posts (
                id TEXT PRIMARY KEY,
                content_id TEXT NOT NULL,
                platform TEXT NOT NULL,
                post_text TEXT,
                schedule_time TIMESTAMPTZ NOT NULL,
                status TEXT DEFAULT 'scheduled',
                post_url TEXT,
                error TEXT,
                created_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                hashed_password TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        print("💾 Neon PostgreSQL connected & tables ready")
    finally:
        conn.close()


# ===== Token Storage =====

def save_token(platform: str, access_token: str, person_id: str = None,
               expires_in: int = None, extra: dict = None):
    """Save an OAuth token for a platform."""
    conn = _get_conn()
    try:
        cur = conn.cursor()
        expires_at = None
        if expires_in:
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
        
        cur.execute("""
            INSERT INTO tokens (platform, access_token, person_id, expires_at, extra_data, updated_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON CONFLICT (platform) DO UPDATE SET
                access_token = EXCLUDED.access_token,
                person_id = EXCLUDED.person_id,
                expires_at = EXCLUDED.expires_at,
                extra_data = EXCLUDED.extra_data,
                updated_at = NOW()
        """, (platform, access_token, person_id, expires_at,
              json.dumps(extra) if extra else None))
        
        print(f"💾 Saved {platform} token to Neon DB")
    finally:
        conn.close()


def get_token(platform: str) -> Optional[Dict[str, Any]]:
    """Get a stored token for a platform."""
    conn = _get_conn()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM tokens WHERE platform = %s", (platform,))
        row = cur.fetchone()
        
        if row:
            return {
                "access_token": row["access_token"],
                "person_id": row["person_id"],
                "expires_at": row["expires_at"].isoformat() if row["expires_at"] else None,
                "extra_data": row["extra_data"],
                "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
            }
        return None
    finally:
        conn.close()


def delete_token(platform: str):
    """Delete a stored token."""
    conn = _get_conn()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM tokens WHERE platform = %s", (platform,))
    finally:
        conn.close()


def is_connected(platform: str) -> bool:
    """Check if a platform has a valid token."""
    token = get_token(platform)
    if not token:
        return False
    
    if token.get("expires_at"):
        try:
            expires = datetime.fromisoformat(token["expires_at"])
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=timezone.utc)
            if expires <= datetime.now(timezone.utc):
                return False
        except:
            pass
    
    return bool(token.get("access_token"))


# ===== Settings Storage =====

def save_setting(key: str, value: str):
    """Save an app setting."""
    conn = _get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO settings (key, value, updated_at) VALUES (%s, %s, NOW())
            ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW()
        """, (key, value))
    finally:
        conn.close()


def get_setting(key: str, default: str = None) -> Optional[str]:
    """Get a saved setting."""
    conn = _get_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT value FROM settings WHERE key = %s", (key,))
        row = cur.fetchone()
        return row[0] if row else default
    finally:
        conn.close()
