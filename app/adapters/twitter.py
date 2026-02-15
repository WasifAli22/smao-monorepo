"""
Twitter/X Platform Adapter

Handles posting tweets with media support using Tweepy v2 API.
"""

from typing import Optional
import tweepy


class TwitterAdapter:
    """
    Twitter/X API adapter using Tweepy.
    
    Supports:
    - Text tweets
    - Image uploads
    - Thread creation (future)
    """
    
    def __init__(self):
        # Force fresh settings load (bypass lru_cache)
        from app.config import Settings
        self.settings = Settings()
        self._client = None
        self._auth = None
    
    @property
    def client(self) -> Optional[tweepy.Client]:
        """Lazy-loaded Twitter client."""
        if self._client is None and self.settings.twitter_bearer_token:
            self._client = tweepy.Client(
                bearer_token=self.settings.twitter_bearer_token,
                consumer_key=self.settings.twitter_api_key,
                consumer_secret=self.settings.twitter_api_secret,
                access_token=self.settings.twitter_access_token,
                access_token_secret=self.settings.twitter_access_secret,
            )
        return self._client
    
    @property
    def auth_v1(self) -> Optional[tweepy.API]:
        """V1.1 API for media uploads."""
        if self._auth is None and self.settings.twitter_api_key:
            auth = tweepy.OAuth1UserHandler(
                self.settings.twitter_api_key,
                self.settings.twitter_api_secret,
                self.settings.twitter_access_token,
                self.settings.twitter_access_secret,
            )
            self._auth = tweepy.API(auth)
        return self._auth
    
    async def publish(
        self,
        text: str,
        media_url: Optional[str] = None,
        media_path: Optional[str] = None,
    ) -> dict:
        """
        Publish a tweet.
        
        Args:
            text: Tweet text (max 280 chars)
            media_url: URL of image to download and attach
            media_path: Local path to image file
            
        Returns:
            dict with post_id and post_url
        """
        # Debug: Log credential status
        print(f"🐦 Twitter Publishing Debug:")
        print(f"   API Key: {'✓ ' + self.settings.twitter_api_key[:10] + '...' if self.settings.twitter_api_key else '✗ missing'}")
        print(f"   API Secret: {'✓ set' if self.settings.twitter_api_secret else '✗ missing'}")
        print(f"   Access Token: {'✓ ' + self.settings.twitter_access_token[:15] + '...' if self.settings.twitter_access_token else '✗ missing'}")
        print(f"   Access Secret: {'✓ set' if self.settings.twitter_access_secret else '✗ missing'}")
        print(f"   Bearer Token: {'✓ set' if self.settings.twitter_bearer_token else '✗ missing'}")
        print(f"   Client created: {'✓ yes' if self.client else '✗ no (demo mode)'}")
        
        if not self.client:
            # Demo mode
            print("   ⚠️ Running in DEMO MODE - no actual tweet will be posted")
            return {
                "post_id": "demo_12345",
                "post_url": "https://twitter.com/demo/status/12345",
                "status": "demo_mode",
            }
        
        try:
            media_ids = None
            
            # Upload media if provided
            if media_path and self.auth_v1:
                media = self.auth_v1.media_upload(media_path)
                media_ids = [media.media_id]
            elif media_url:
                # Download image and upload
                # TODO: Implement URL download
                pass
            
            # Post tweet
            print(f"   📤 Posting tweet...")
            response = self.client.create_tweet(
                text=text[:280],  # Ensure within limit
                media_ids=media_ids,
            )
            
            tweet_id = response.data["id"]
            print(f"   ✅ Tweet posted! ID: {tweet_id}")
            
            return {
                "post_id": tweet_id,
                "post_url": f"https://twitter.com/i/status/{tweet_id}",
                "status": "published",
            }
            
        except Exception as e:
            print(f"   ❌ Twitter error: {str(e)}")
            raise Exception(f"Twitter publish failed: {str(e)}")
    
    async def get_trends(self, location_id: int = 1) -> list:
        """
        Get trending topics.
        
        Args:
            location_id: WOEID (1 = worldwide)
            
        Returns:
            List of trending topics
        """
        if not self.auth_v1:
            return []
        
        try:
            trends = self.auth_v1.get_place_trends(location_id)
            return [
                {
                    "name": t["name"],
                    "volume": t.get("tweet_volume"),
                    "url": t["url"],
                }
                for t in trends[0]["trends"][:10]
            ]
        except Exception as e:
            print(f"Failed to get trends: {e}")
            return []
