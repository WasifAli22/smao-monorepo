"""
OAuth Authentication Routes

Handles OAuth 2.0 flows for LinkedIn and other platforms.
Tokens are persisted in SQLite database.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.adapters.linkedin import LinkedInAdapter
from app import db

router = APIRouter()


@router.get("/linkedin/connect")
async def linkedin_connect(request: Request):
    """
    Start LinkedIn OAuth flow.
    Redirects user to LinkedIn login page.
    """
    adapter = LinkedInAdapter()
    
    if not adapter.settings.linkedin_client_id:
        return HTMLResponse("""
        <html><body style="font-family:system-ui;background:#0a0a0f;color:#f0f0f5;display:flex;align-items:center;justify-content:center;height:100vh;">
        <div style="text-align:center;max-width:500px;">
            <h2>⚠️ LinkedIn App Not Configured</h2>
            <p>Add these to your .env file:</p>
            <code style="background:#1a1a2e;padding:12px;border-radius:8px;display:block;text-align:left;">
            LINKEDIN_CLIENT_ID=your_client_id<br>
            LINKEDIN_CLIENT_SECRET=your_client_secret
            </code>
            <p style="margin-top:16px;color:#888;">
                Get these from <a href="https://developer.linkedin.com/apps" style="color:#6c5ce7;">LinkedIn Developer Portal</a>
            </p>
            <a href="/" style="color:#6c5ce7;margin-top:16px;display:inline-block;">← Back to Dashboard</a>
        </div></body></html>
        """)
    
    redirect_uri = str(request.base_url) + "auth/linkedin/callback"
    auth_url = adapter.get_auth_url(redirect_uri)
    return RedirectResponse(auth_url)


@router.get("/linkedin/callback")
async def linkedin_callback(request: Request, code: str = None, error: str = None, state: str = None):
    """
    LinkedIn OAuth callback.
    Exchange authorization code for access token and persist to DB.
    """
    if error:
        return HTMLResponse(f"""
        <html><body style="font-family:system-ui;background:#0a0a0f;color:#f0f0f5;display:flex;align-items:center;justify-content:center;height:100vh;">
        <div style="text-align:center;">
            <h2>❌ LinkedIn Authorization Failed</h2>
            <p style="color:#ff4757;">{error}</p>
            <a href="/" style="color:#6c5ce7;">← Back to Dashboard</a>
        </div></body></html>
        """)
    
    if not code:
        return HTMLResponse("""
        <html><body style="font-family:system-ui;background:#0a0a0f;color:#f0f0f5;display:flex;align-items:center;justify-content:center;height:100vh;">
        <div style="text-align:center;">
            <h2>❌ No authorization code received</h2>
            <a href="/" style="color:#6c5ce7;">← Back to Dashboard</a>
        </div></body></html>
        """)
    
    try:
        adapter = LinkedInAdapter()
        redirect_uri = str(request.base_url) + "auth/linkedin/callback"
        result = await adapter.exchange_code(code, redirect_uri)
        
        # Save token to database (persistent!)
        db.save_token(
            platform="linkedin",
            access_token=result["access_token"],
            person_id=result["person_id"],
            expires_in=result.get("expires_in", 5184000),
        )
        
        expires_days = result.get('expires_in', 5184000) // 86400
        
        return HTMLResponse(f"""
        <html><body style="font-family:system-ui;background:#0a0a0f;color:#f0f0f5;display:flex;align-items:center;justify-content:center;height:100vh;">
        <div style="text-align:center;">
            <h2>✅ LinkedIn Connected!</h2>
            <p style="color:#00d4aa;">Successfully authorized. You can now publish to LinkedIn.</p>
            <p style="color:#888;">Person ID: {result['person_id']}</p>
            <p style="color:#888;">Token expires in: {expires_days} days</p>
            <p style="color:#00d4aa;font-size:13px;margin-top:8px;">💾 Token saved — you won't need to reconnect after restart!</p>
            <a href="/" style="color:#6c5ce7;margin-top:16px;display:inline-block;font-size:18px;">← Back to Dashboard</a>
        </div></body></html>
        """)
        
    except Exception as e:
        return HTMLResponse(f"""
        <html><body style="font-family:system-ui;background:#0a0a0f;color:#f0f0f5;display:flex;align-items:center;justify-content:center;height:100vh;">
        <div style="text-align:center;">
            <h2>❌ Authorization Error</h2>
            <p style="color:#ff4757;">{str(e)}</p>
            <a href="/" style="color:#6c5ce7;">← Back to Dashboard</a>
        </div></body></html>
        """)


@router.get("/linkedin/status")
async def linkedin_status():
    """Check if LinkedIn is connected (reads from DB)."""
    # Check database first
    token = db.get_token("linkedin")
    if token and token.get("access_token"):
        return {
            "connected": True,
            "person_id": token.get("person_id", ""),
        }
    
    # Fallback: check .env
    from app.config import Settings
    settings = Settings()
    if settings.linkedin_access_token:
        return {
            "connected": True,
            "person_id": settings.linkedin_person_id,
        }
    
    return {"connected": False}


@router.delete("/linkedin/disconnect")
async def linkedin_disconnect():
    """Disconnect LinkedIn (remove stored token)."""
    db.delete_token("linkedin")
    return {"message": "LinkedIn disconnected"}
