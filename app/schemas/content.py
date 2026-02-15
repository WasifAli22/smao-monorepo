"""
Content Generation Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


class Platform(str, Enum):
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"


class ContentType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    CAROUSEL = "carousel"


class ContentStatus(str, Enum):
    DRAFT = "draft"
    GENERATED = "generated"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    PUBLISHED = "published"
    FAILED = "failed"


# Request Schemas
class GenerateContentRequest(BaseModel):
    """Request to generate new content."""
    topic: str = Field(..., min_length=3, max_length=500)
    platform: Platform = Platform.TWITTER
    content_type: ContentType = ContentType.IMAGE
    tone: Optional[str] = Field(default="professional")
    additional_context: Optional[str] = None


class PublishRequest(BaseModel):
    """Request to publish content."""
    content_id: str
    platforms: List[Platform] = [Platform.TWITTER]
    schedule_time: Optional[datetime] = None


# Response Schemas
class ImageAsset(BaseModel):
    """Generated image asset."""
    prompt: str
    url: Optional[str] = None
    status: str = "pending"


class VideoAsset(BaseModel):
    """Generated video asset."""
    script: dict
    url: Optional[str] = None
    status: str = "pending"


class ContentResponse(BaseModel):
    """Generated content response."""
    content_id: str
    status: ContentStatus
    platform: Platform
    content_type: ContentType
    
    # Generated content
    caption: str
    hashtags: List[str] = []
    
    # Assets
    image: Optional[ImageAsset] = None
    video: Optional[VideoAsset] = None
    
    # Metadata
    created_at: datetime
    thought_process: Optional[str] = None


class PublishResponse(BaseModel):
    """Publishing response."""
    content_id: str
    platform: Platform
    status: str
    post_id: Optional[str] = None
    post_url: Optional[str] = None
    published_at: Optional[datetime] = None
    error: Optional[str] = None
