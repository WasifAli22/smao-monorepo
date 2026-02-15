"""
Publishing API Routes
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone

from app.schemas.content import PublishRequest, PublishResponse, ContentStatus, Platform
from app.adapters.twitter import TwitterAdapter
from app.adapters.linkedin import LinkedInAdapter
from app.services.scheduler import scheduler
from app import db

router = APIRouter()

# Reference to content store (will be replaced with proper DI)
from app.api.routes.content import content_store


@router.post("/", response_model=PublishResponse)
async def publish_content(request: PublishRequest):
    """
    Publish approved content to social platforms.
    
    If schedule_time is provided, schedules the post for later.
    Otherwise publishes immediately.
    """
    if request.content_id not in content_store:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content = content_store[request.content_id]
    
    if content.status != ContentStatus.APPROVED:
        raise HTTPException(
            status_code=400, 
            detail=f"Content must be approved before publishing. Current status: {content.status}"
        )
    
    platform = request.platforms[0] if request.platforms else content.platform
    platform_str = platform.value if hasattr(platform, 'value') else str(platform)
    
    # Handle scheduling
    if request.schedule_time:
        scheduled = scheduler.schedule(
            content_id=request.content_id,
            platform=platform_str,
            schedule_time=request.schedule_time,
        )
        return PublishResponse(
            content_id=request.content_id,
            platform=Platform(platform_str),
            status="scheduled",
            post_id=scheduled.id,
            published_at=request.schedule_time,
        )
    
    # Publish immediately
    post_text = f"{content.caption}\n\n{' '.join(content.hashtags)}"
    
    try:
        if platform_str == "linkedin":
            adapter = LinkedInAdapter()
            # Read token from persistent database
            linkedin_token = db.get_token("linkedin")
            if linkedin_token:
                adapter._access_token = linkedin_token["access_token"]
                adapter._person_id = linkedin_token["person_id"]
            
            result = await adapter.publish(text=post_text)
            
            if result.get("status") == "not_connected":
                return PublishResponse(
                    content_id=request.content_id,
                    platform=Platform.LINKEDIN,
                    status="failed",
                    error=result.get("error", "LinkedIn not connected"),
                )
        else:
            adapter = TwitterAdapter()
            result = await adapter.publish(
                text=post_text,
                media_url=content.image.url if content.image else None,
            )
        
        content.status = ContentStatus.PUBLISHED
        
        return PublishResponse(
            content_id=request.content_id,
            platform=Platform(platform_str),
            status="published",
            post_id=result.get("post_id"),
            post_url=result.get("post_url"),
            published_at=datetime.now(timezone.utc),
        )
        
    except Exception as e:
        content.status = ContentStatus.FAILED
        return PublishResponse(
            content_id=request.content_id,
            platform=Platform(platform_str),
            status="failed",
            error=str(e),
        )


@router.get("/scheduled")
async def list_scheduled():
    """List all scheduled posts."""
    return {"scheduled": scheduler.get_all()}


@router.get("/scheduled/pending")
async def list_pending():
    """List pending scheduled posts (not yet published)."""
    return {"scheduled": scheduler.get_pending()}


@router.delete("/scheduled/{schedule_id}")
async def cancel_scheduled(schedule_id: str):
    """Cancel a scheduled post."""
    success = scheduler.cancel(schedule_id)
    if not success:
        raise HTTPException(status_code=404, detail="Scheduled post not found or already processed")
    return {"message": "Scheduled post cancelled", "id": schedule_id}
