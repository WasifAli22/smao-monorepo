"""
Telegram Bot - Command Handlers

Handles all /commands from the Telegram interface.
"""

from telegram import Update
from telegram.ext import ContextTypes
import httpx

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import get_settings
from bot.keyboards import (
    get_platform_keyboard,
    get_content_type_keyboard,
    get_approval_keyboard,
)

settings = get_settings()
API_BASE = "http://localhost:8000/api/v1"


def is_admin(user_id: int) -> bool:
    """Check if user is an admin."""
    return user_id in settings.admin_ids or not settings.admin_ids


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    user = update.effective_user
    
    welcome_message = f"""
🤖 *Welcome to SMAO, {user.first_name}!*

I'm your Social Media Autonomous Orchestrator.
I can help you create and publish content to:
• 🐦 Twitter/X
• 💼 LinkedIn
• 📸 Instagram
• 🎵 TikTok

*Commands:*
/generate - Create new content
/schedule - View scheduled posts
/status - Check system status
/help - Show help

Or just send me a topic and I'll generate content for it!
"""
    
    await update.message.reply_text(
        welcome_message,
        parse_mode="Markdown"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    help_text = """
📚 *SMAO Help*

*Commands:*
`/generate <topic>` - Generate content about a topic
`/generate` - Interactive generation with menus
`/schedule` - View/manage scheduled posts
`/status` - Check API and connections

*Quick Generate:*
Just send any message and I'll create content for it!

*Workflow:*
1️⃣ Enter topic or /generate
2️⃣ Select platform (Twitter, LinkedIn, etc.)
3️⃣ Choose content type (Image, Video, Text)
4️⃣ Review generated content
5️⃣ Approve, Edit, or Regenerate
6️⃣ Publish or Schedule

*Examples:*
• `/generate AI productivity tips`
• `New feature announcement for our API`
• `/generate trending tech topics`
"""
    
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def generate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /generate command."""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Unauthorized")
        return
    
    # Check if topic was provided inline
    if context.args:
        topic = " ".join(context.args)
        await generate_for_topic(update, context, topic)
        return
    
    # Interactive mode - ask for platform first
    await update.message.reply_text(
        "📱 *Select Platform:*",
        reply_markup=get_platform_keyboard(),
        parse_mode="Markdown"
    )
    
    # Store state
    context.user_data["awaiting"] = "topic"


async def generate_for_topic(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    topic: str,
):
    """Generate content for a specific topic."""
    
    # Get platform and type from context or use defaults
    platform = context.user_data.get("platform", "twitter")
    # Default to TEXT for quick text posts
    content_type = context.user_data.get("content_type", "text")
    
    await update.message.reply_text(
        f"🔄 *Generating content...*\n\n"
        f"📌 Topic: _{topic}_\n"
        f"📱 Platform: {platform}\n"
        f"📝 Type: {content_type}",
        parse_mode="Markdown"
    )
    
    try:
        # Call the SMAO API
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{API_BASE}/content/generate",
                json={
                    "topic": topic,
                    "platform": platform,
                    "content_type": content_type,
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                content_id = data["content_id"]
                
                # Format the generated content
                message = f"""
✨ *Content Generated!*

📱 *Platform:* {data['platform']}
🎨 *Type:* {data['content_type']}

📝 *Caption:*
{data['caption']}

🏷️ *Hashtags:*
{' '.join(data['hashtags'])}

"""
                
                if data.get("image") and data["image"].get("prompt"):
                    message += f"🖼️ *Image Prompt:*\n_{data['image']['prompt']}_\n"
                
                if data.get("thought_process"):
                    message += f"\n💭 *Reasoning:*\n_{data['thought_process']}_"
                
                await update.message.reply_text(
                    message,
                    reply_markup=get_approval_keyboard(content_id),
                    parse_mode="Markdown"
                )
                
                # Store content_id for callbacks
                context.user_data["last_content_id"] = content_id
                
            else:
                await update.message.reply_text(
                    f"❌ Generation failed: {response.text}"
                )
                
    except httpx.ConnectError:
        # Demo mode - API not running
        demo_content_id = "demo_123"
        
        message = f"""
✨ *Content Generated!* _(Demo Mode)_

📱 *Platform:* Twitter
🎨 *Type:* Image

📝 *Caption:*
🚀 Transform your workflow with AI! Here's how smart automation is changing the game for developers...

🏷️ *Hashtags:*
#AI #Automation #DevLife #TechInnovation

🖼️ *Image Prompt:*
_A futuristic workspace with holographic displays, sleek minimalist design, soft gradient lighting_

⚠️ _API not running. Start with: `uvicorn app.main:app --reload`_
"""
        
        await update.message.reply_text(
            message,
            reply_markup=get_approval_keyboard(demo_content_id),
            parse_mode="Markdown"
        )


async def schedule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /schedule command - show scheduled posts."""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Unauthorized")
        return
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{API_BASE}/publish/scheduled")
            
            if response.status_code == 200:
                data = response.json()
                
                if not data.get("scheduled"):
                    await update.message.reply_text("📅 No scheduled posts.")
                    return
                
                message = "📅 *Scheduled Posts:*\n\n"
                for post in data["scheduled"]:
                    message += f"• {post['content_id'][:8]}... - {post['scheduled_time']}\n"
                
                await update.message.reply_text(message, parse_mode="Markdown")
            else:
                await update.message.reply_text("❌ Failed to fetch schedule")
                
    except httpx.ConnectError:
        await update.message.reply_text(
            "📅 No scheduled posts.\n\n_⚠️ API not running_",
            parse_mode="Markdown"
        )


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command - check system health."""
    
    status_message = "🔍 *System Status*\n\n"
    
    # Check API
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:8000/health")
            if response.status_code == 200:
                status_message += "✅ API: Online\n"
            else:
                status_message += "⚠️ API: Degraded\n"
    except:
        status_message += "❌ API: Offline\n"
    
    # Check configurations
    status_message += "\n📋 *AI Providers (FREE):*\n"
    status_message += f"• Groq (Llama 3.3): {'✅' if settings.groq_api_key else '❌'}\n"
    status_message += f"• Gemini: {'✅' if settings.gemini_api_key else '❌'}\n"
    status_message += f"• Anthropic: {'✅' if settings.anthropic_api_key else '❌'}\n"
    
    status_message += "\n📱 *Social Platforms:*\n"
    status_message += f"• Twitter: {'✅' if settings.twitter_bearer_token else '❌'}\n"
    
    await update.message.reply_text(status_message, parse_mode="Markdown")
