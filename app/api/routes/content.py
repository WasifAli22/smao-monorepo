"""
Content Generation API Routes
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
import uuid

from app.schemas.content import (
    GenerateContentRequest,
    ContentResponse,
    ContentStatus,
    ImageAsset,
)
from app.core.orchestrator import SMAOOrchestrator

router = APIRouter()

# In-memory storage (replace with database later)
content_store: dict = {}


@router.post("/generate", response_model=ContentResponse)
async def generate_content(request: GenerateContentRequest):
    """
    Generate social media content based on topic and parameters.
    
    This endpoint triggers the SMAO orchestrator to:
    1. Analyze the topic and platform
    2. Generate caption/copy
    3. Create image prompts (if image type)
    4. Return the content package for review
    """
    orchestrator = SMAOOrchestrator()
    
    try:
        result = await orchestrator.generate(
            topic=request.topic,
            platform=request.platform,
            content_type=request.content_type,
            tone=request.tone,
            context=request.additional_context,
        )
        
        # Store content
        content_id = str(uuid.uuid4())
        content = ContentResponse(
            content_id=content_id,
            status=ContentStatus.PENDING_APPROVAL,
            platform=request.platform,
            content_type=request.content_type,
            caption=result["caption"],
            hashtags=result["hashtags"],
            image=ImageAsset(prompt=result.get("image_prompt", "")) if result.get("image_prompt") else None,
            created_at=datetime.utcnow(),
            thought_process=result.get("thought_process"),
        )
        
        content_store[content_id] = content
        return content
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{content_id}", response_model=ContentResponse)
async def get_content(content_id: str):
    """Get content by ID."""
    if content_id not in content_store:
        raise HTTPException(status_code=404, detail="Content not found")
    return content_store[content_id]


@router.get("/", response_model=list[ContentResponse])
async def list_content():
    """List all generated content."""
    return list(content_store.values())


@router.post("/{content_id}/approve")
async def approve_content(content_id: str):
    """Approve content for publishing."""
    if content_id not in content_store:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content_store[content_id].status = ContentStatus.APPROVED
    return {"message": "Content approved", "content_id": content_id}


@router.post("/{content_id}/reject")
async def reject_content(content_id: str):
    """Reject content."""
    if content_id not in content_store:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content_store[content_id].status = ContentStatus.REJECTED
    return {"message": "Content rejected", "content_id": content_id}


@router.post("/{content_id}/rewrite")
async def rewrite_content(content_id: str, style: str = "storytelling"):
    """
    Rewrite existing content in a different writing style.
    
    Available styles: storytelling, listicle, provocative, educational,
    inspirational, data_driven, conversational, viral
    """
    if content_id not in content_store:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content = content_store[content_id]
    orchestrator = SMAOOrchestrator()
    
    valid_styles = list(orchestrator.REWRITE_STYLES.keys())
    if style not in valid_styles:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid style. Choose from: {', '.join(valid_styles)}"
        )
    
    try:
        result = await orchestrator.rewrite(
            original_caption=content.caption,
            style=style,
            platform=content.platform,
        )
        
        # Create new content entry with rewritten text
        new_id = str(uuid.uuid4())
        new_content = ContentResponse(
            content_id=new_id,
            status=ContentStatus.PENDING_APPROVAL,
            platform=content.platform,
            content_type=content.content_type,
            caption=result["caption"],
            hashtags=result.get("hashtags", content.hashtags),
            image=content.image,
            created_at=datetime.utcnow(),
            thought_process=result.get("thought_process", f"Rewritten in {style} style"),
        )
        
        content_store[new_id] = new_content
        return new_content
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meta/rewrite-styles")
async def get_rewrite_styles():
    """Get available rewrite styles."""
    orchestrator = SMAOOrchestrator()
    return {
        "styles": [
            {"id": k, "name": k.replace("_", " ").title(), "description": v}
            for k, v in orchestrator.REWRITE_STYLES.items()
        ]
    }


@router.get("/meta/trending-topics")
async def get_trending_topics(
    platform: str = "linkedin",
    niche: str = "AI and technology",
):
    """
    Get AI-suggested trending topics for the given platform and niche.
    """
    from app.schemas.content import Platform
    
    try:
        platform_enum = Platform(platform)
    except ValueError:
        platform_enum = Platform.LINKEDIN
    
    orchestrator = SMAOOrchestrator()
    
    try:
        topics = await orchestrator.suggest_trending_topics(
            platform=platform_enum,
            niche=niche,
        )
        return {"topics": topics, "platform": platform, "niche": niche}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
