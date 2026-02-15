"""
LinkedIn Platform Adapter

Handles posting to LinkedIn using OAuth 2.0 and the LinkedIn API v2.
Uses the Community Management API for creating posts.
"""

import httpx
from typing import Optional
from urllib.parse import urlencode


class LinkedInAdapter:
    """
    LinkedIn API adapter using REST API v2.
    
    Supports:
    - Text posts (shares)
    - Image uploads (future)
    - OAuth 2.0 authorization flow
    """
    
    # LinkedIn OAuth endpoints
    AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
    TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
    API_BASE = "https://api.linkedin.com/v2"
    
    # Required scopes for posting
    SCOPES = ["openid", "profile", "w_member_social"]
    
    def __init__(self):
        from app.config import Settings
        self.settings = Settings()
        self._access_token = self.settings.linkedin_access_token
        self._person_id = self.settings.linkedin_person_id
    
    @property
    def is_connected(self) -> bool:
        """Check if LinkedIn is connected."""
        return bool(self._access_token)
    
    def get_auth_url(self, redirect_uri: str) -> str:
        """
        Generate LinkedIn OAuth authorization URL.
        
        User clicks this URL, logs in to LinkedIn, and authorizes the app.
        LinkedIn then redirects back to redirect_uri with an auth code.
        """
        params = {
            "response_type": "code",
            "client_id": self.settings.linkedin_client_id,
            "redirect_uri": redirect_uri,
            "scope": " ".join(self.SCOPES),
            "state": "smao_linkedin_auth",
        }
        return f"{self.AUTH_URL}?{urlencode(params)}"
    
    async def exchange_code(self, code: str, redirect_uri: str) -> dict:
        """
        Exchange authorization code for access token.
        
        Args:
            code: Authorization code from LinkedIn callback
            redirect_uri: Must match the one used in auth URL
            
        Returns:
            dict with access_token, expires_in
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.TOKEN_URL,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "client_id": self.settings.linkedin_client_id,
                    "client_secret": self.settings.linkedin_client_secret,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            
            if response.status_code != 200:
                print(f"❌ LinkedIn token exchange failed: {response.text}")
                raise Exception(f"Token exchange failed: {response.text}")
            
            data = response.json()
            self._access_token = data["access_token"]
            
            # Get user profile to get person ID
            await self._fetch_profile()
            
            return {
                "access_token": data["access_token"],
                "expires_in": data.get("expires_in", 5184000),  # ~60 days
                "person_id": self._person_id,
            }
    
    async def _fetch_profile(self):
        """Fetch LinkedIn user profile to get person URN."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.linkedin.com/v2/userinfo",
                headers={"Authorization": f"Bearer {self._access_token}"},
            )
            
            if response.status_code == 200:
                data = response.json()
                self._person_id = data.get("sub", "")
                print(f"✅ LinkedIn profile: {data.get('name', 'Unknown')}")
                print(f"   Person ID: {self._person_id}")
            else:
                print(f"❌ Failed to fetch LinkedIn profile: {response.text}")
    
    async def publish(
        self,
        text: str,
        media_url: Optional[str] = None,
    ) -> dict:
        """
        Publish a post to LinkedIn.
        
        Args:
            text: Post content
            media_url: URL of image to attach (future)
            
        Returns:
            dict with post_id and post_url
        """
        print(f"💼 LinkedIn Publishing Debug:")
        print(f"   Access Token: {'✓ set' if self._access_token else '✗ missing'}")
        print(f"   Person ID: {'✓ ' + self._person_id if self._person_id else '✗ missing'}")
        
        if not self._access_token or not self._person_id:
            print("   ⚠️ Not connected - need to authorize first")
            return {
                "post_id": None,
                "post_url": None,
                "status": "not_connected",
                "error": "LinkedIn not connected. Click 'Connect LinkedIn' in the dashboard.",
            }
        
        # Create post using LinkedIn API v2
        post_data = {
            "author": f"urn:li:person:{self._person_id}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text
                    },
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            }
        }
        
        try:
            async with httpx.AsyncClient() as client:
                print(f"   📤 Posting to LinkedIn...")
                response = await client.post(
                    f"{self.API_BASE}/ugcPosts",
                    json=post_data,
                    headers={
                        "Authorization": f"Bearer {self._access_token}",
                        "Content-Type": "application/json",
                        "X-Restli-Protocol-Version": "2.0.0",
                    },
                )
                
                if response.status_code == 201:
                    data = response.json()
                    post_id = data.get("id", "")
                    # Extract the share ID for URL
                    share_id = post_id.split(":")[-1] if post_id else ""
                    post_url = f"https://www.linkedin.com/feed/update/{post_id}/"
                    
                    print(f"   ✅ Posted! ID: {post_id}")
                    return {
                        "post_id": post_id,
                        "post_url": post_url,
                        "status": "published",
                    }
                else:
                    error_msg = response.text
                    print(f"   ❌ LinkedIn error ({response.status_code}): {error_msg}")
                    raise Exception(f"LinkedIn publish failed ({response.status_code}): {error_msg}")
                    
        except httpx.HTTPError as e:
            print(f"   ❌ Network error: {e}")
            raise Exception(f"LinkedIn network error: {e}")
