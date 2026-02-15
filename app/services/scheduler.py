"""
SMAO Post Scheduler Service

Lightweight in-process scheduler using asyncio.
Stores scheduled posts in memory and publishes them at the scheduled time.
No external dependencies (no Redis, no Celery).
"""

import asyncio
from datetime import datetime, timezone
from typing import Dict, Optional
from dataclasses import dataclass, field
import uuid


@dataclass
class ScheduledPost:
    """A post scheduled for future publishing."""
    id: str
    content_id: str
    platform: str
    schedule_time: datetime
    status: str = "scheduled"  # scheduled, publishing, published, failed
    post_url: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            "id": self.id,
            "content_id": self.content_id,
            "platform": self.platform,
            "schedule_time": self.schedule_time.isoformat(),
            "status": self.status,
            "post_url": self.post_url,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
        }


class PostScheduler:
    """
    Async post scheduler that checks for due posts every 30 seconds.
    """
    
    def __init__(self):
        self.scheduled_posts: Dict[str, ScheduledPost] = {}
        self._task: Optional[asyncio.Task] = None
        self._running = False
    
    def start(self):
        """Start the scheduler background loop."""
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._scheduler_loop())
            print("⏰ Post Scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        self._running = False
        if self._task:
            self._task.cancel()
            print("⏰ Post Scheduler stopped")
    
    def schedule(self, content_id: str, platform: str, schedule_time: datetime) -> ScheduledPost:
        """
        Schedule a post for future publishing.
        
        Args:
            content_id: The content to publish
            platform: Target platform (twitter, linkedin)
            schedule_time: When to publish
            
        Returns:
            ScheduledPost object
        """
        post = ScheduledPost(
            id=f"sched_{uuid.uuid4().hex[:8]}",
            content_id=content_id,
            platform=platform,
            schedule_time=schedule_time,
        )
        self.scheduled_posts[post.id] = post
        
        # Calculate time until publish
        now = datetime.now(timezone.utc)
        if schedule_time.tzinfo is None:
            schedule_time = schedule_time.replace(tzinfo=timezone.utc)
        delta = schedule_time - now
        minutes = max(0, int(delta.total_seconds() / 60))
        
        print(f"⏰ Scheduled post {post.id} for {schedule_time.isoformat()} ({minutes}min from now)")
        return post
    
    def cancel(self, schedule_id: str) -> bool:
        """Cancel a scheduled post."""
        if schedule_id in self.scheduled_posts:
            post = self.scheduled_posts[schedule_id]
            if post.status == "scheduled":
                post.status = "cancelled"
                print(f"⏰ Cancelled scheduled post {schedule_id}")
                return True
        return False
    
    def get_all(self):
        """Get all scheduled posts."""
        return [p.to_dict() for p in self.scheduled_posts.values()]
    
    def get_pending(self):
        """Get pending scheduled posts."""
        return [p.to_dict() for p in self.scheduled_posts.values() if p.status == "scheduled"]
    
    async def _scheduler_loop(self):
        """Background loop that checks for due posts every 30 seconds."""
        while self._running:
            try:
                await self._check_due_posts()
                await asyncio.sleep(30)  # Check every 30 seconds
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"⏰ Scheduler error: {e}")
                await asyncio.sleep(30)
    
    async def _check_due_posts(self):
        """Check and publish any posts that are due."""
        now = datetime.now(timezone.utc)
        
        for post in list(self.scheduled_posts.values()):
            if post.status != "scheduled":
                continue
            
            # Handle timezone-naive datetimes
            sched_time = post.schedule_time
            if sched_time.tzinfo is None:
                sched_time = sched_time.replace(tzinfo=timezone.utc)
            
            if sched_time <= now:
                await self._publish_post(post)
    
    async def _publish_post(self, post: ScheduledPost):
        """Actually publish a scheduled post."""
        print(f"⏰ Publishing scheduled post {post.id} to {post.platform}...")
        post.status = "publishing"
        
        try:
            # Import here to avoid circular imports
            from app.api.routes.content import content_store
            from app.schemas.content import ContentStatus
            
            content = content_store.get(post.content_id)
            if not content:
                post.status = "failed"
                post.error = "Content not found (may have expired)"
                print(f"   ❌ Content {post.content_id} not found")
                return
            
            # Auto-approve if needed
            if content.status != ContentStatus.APPROVED:
                content.status = ContentStatus.APPROVED
            
            post_text = f"{content.caption}\n\n{' '.join(content.hashtags)}"
            
            if post.platform == "linkedin":
                from app.adapters.linkedin import LinkedInAdapter
                from app import db
                
                adapter = LinkedInAdapter()
                linkedin_token = db.get_token("linkedin")
                if linkedin_token:
                    adapter._access_token = linkedin_token["access_token"]
                    adapter._person_id = linkedin_token["person_id"]
                
                result = await adapter.publish(text=post_text)
            else:
                from app.adapters.twitter import TwitterAdapter
                adapter = TwitterAdapter()
                result = await adapter.publish(
                    text=post_text,
                    media_url=content.image.url if content.image else None,
                )
            
            if result.get("status") == "not_connected":
                post.status = "failed"
                post.error = result.get("error", "Platform not connected")
            else:
                post.status = "published"
                post.post_url = result.get("post_url")
                content.status = ContentStatus.PUBLISHED
                print(f"   ✅ Published! URL: {post.post_url}")
                
        except Exception as e:
            post.status = "failed"
            post.error = str(e)
            print(f"   ❌ Publish failed: {e}")


# Global scheduler instance
scheduler = PostScheduler()
