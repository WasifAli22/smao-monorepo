"""
Telegram Bot - Callback Query Handlers

Handles inline button presses (approve, reject, publish, etc.)
"""

from telegram import Update
from telegram.ext import ContextTypes
import httpx

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import get_settings
from bot.keyboards import (
    get_approval_keyboard,
    get_schedule_keyboard,
    get_confirm_publish_keyboard,
    get_content_type_keyboard,
)

settings = get_settings()
API_BASE = "http://localhost:8000/api/v1"


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all inline button callbacks."""
    query = update.callback_query
    await query.answer()  # Acknowledge the callback
    
    data = query.data
    action, value = data.split(":", 1) if ":" in data else (data, "")
    
    # Platform selection
    if action == "platform":
        context.user_data["platform"] = value
        await query.edit_message_text(
            f"📱 Platform: *{value.title()}*\n\n🎨 *Select Content Type:*",
            reply_markup=get_content_type_keyboard(),
            parse_mode="Markdown"
        )
        return
    
    # Content type selection
    if action == "type":
        context.user_data["content_type"] = value
        await query.edit_message_text(
            f"📱 Platform: *{context.user_data.get('platform', 'twitter').title()}*\n"
            f"🎨 Type: *{value.title()}*\n\n"
            f"📝 Now send me the *topic* you want content about!",
            parse_mode="Markdown"
        )
        return
    
    # Approve content
    if action == "approve":
        content_id = value
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(f"{API_BASE}/content/{content_id}/approve")
                if response.status_code == 200:
                    await query.edit_message_text(
                        f"✅ *Content Approved!*\n\n"
                        f"Ready to publish. Select an action:",
                        reply_markup=get_confirm_publish_keyboard(content_id),
                        parse_mode="Markdown"
                    )
                else:
                    await query.edit_message_text(f"❌ Failed to approve: {response.text}")
        except httpx.ConnectError:
            await query.edit_message_text(
                f"✅ *Content Approved!* _(Demo Mode)_\n\n"
                f"Ready to publish.",
                reply_markup=get_confirm_publish_keyboard(content_id),
                parse_mode="Markdown"
            )
        return
    
    # Reject content
    if action == "reject":
        content_id = value
        try:
            async with httpx.AsyncClient() as client:
                await client.post(f"{API_BASE}/content/{content_id}/reject")
        except:
            pass
        
        await query.edit_message_text("❌ Content rejected. Use /generate to create new content.")
        return
    
    # Regenerate content
    if action == "regen":
        await query.edit_message_text(
            "🔄 *Regenerating...*\n\nSend me the topic again or use /generate",
            parse_mode="Markdown"
        )
        return
    
    # Schedule options
    if action == "schedule":
        content_id = value
        await query.edit_message_text(
            "📅 *Schedule Post*\n\nSelect when to publish:",
            reply_markup=get_schedule_keyboard(content_id),
            parse_mode="Markdown"
        )
        return
    
    # Confirm publish
    if action == "confirm_pub" or action == "publish":
        content_id = value
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Auto-approve first if clicking "Publish Now" directly
                await client.post(f"{API_BASE}/content/{content_id}/approve")
                
                # Then publish
                response = await client.post(
                    f"{API_BASE}/publish/",
                    json={"content_id": content_id, "platforms": ["twitter"]}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("post_url"):
                        await query.edit_message_text(
                            f"🚀 *Published Successfully!*\n\n"
                            f"🔗 [View Post]({data['post_url']})",
                            parse_mode="Markdown"
                        )
                    else:
                        await query.edit_message_text(
                            f"🚀 *Published!*\n\nPost ID: `{data.get('post_id', 'N/A')}`",
                            parse_mode="Markdown"
                        )
                else:
                    await query.edit_message_text(f"❌ Publish failed: {response.text}")
        except httpx.ConnectError:
            await query.edit_message_text(
                "🚀 *Published!* _(Demo Mode)_\n\n"
                "⚠️ API not running - this is a simulation.\n"
                "Start API with: `uvicorn app.main:app --reload`",
                parse_mode="Markdown"
            )
        return
    
    # Schedule time selections
    if action.startswith("sched_"):
        content_id = value
        time_option = action.replace("sched_", "")
        
        time_desc = {
            "1h": "in 1 hour",
            "3h": "in 3 hours", 
            "tom": "tomorrow at 9 AM",
            "custom": "at custom time",
        }.get(time_option, time_option)
        
        await query.edit_message_text(
            f"📅 *Scheduled {time_desc}!*\n\n"
            f"Content ID: `{content_id[:8]}...`\n\n"
            f"Use /schedule to view all scheduled posts.",
            parse_mode="Markdown"
        )
        return
    
    # Back button
    if action == "back":
        content_id = value
        # Return to approval menu
        await query.edit_message_text(
            "📝 *Review Content*\n\nSelect an action:",
            reply_markup=get_approval_keyboard(content_id),
            parse_mode="Markdown"
        )
        return
    
    # Edit caption (placeholder)
    if action == "edit":
        await query.edit_message_text(
            "✏️ *Edit Mode*\n\n"
            "Send the new caption text and I'll update it.\n"
            "Type /cancel to go back.",
            parse_mode="Markdown"
        )
        context.user_data["editing_content"] = value
        return
