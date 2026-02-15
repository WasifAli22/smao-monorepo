"""
SMAO Telegram Bot - Main Entry Point

The bot serves as the management interface for SMAO.
Admins can:
- Generate content via /generate command
- Approve/reject content with inline buttons
- View scheduled posts
- Get real-time notifications
"""

import logging
import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)
from telegram.request import HTTPXRequest

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import get_settings
from bot.handlers.commands import (
    start_command,
    help_command,
    generate_command,
    schedule_command,
    status_command,
)
from bot.handlers.callbacks import button_callback

# Setup logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

settings = get_settings()


def create_bot() -> Application:
    """Create and configure the Telegram bot application."""
    
    if not settings.telegram_bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN not configured!")
    
    # Check for proxy settings
    proxy_url = os.environ.get('TELEGRAM_PROXY') or \
                os.environ.get('HTTPS_PROXY') or \
                os.environ.get('ALL_PROXY')
    
    if proxy_url:
        logger.info(f"🔗 Using proxy: {proxy_url}")
    
    # Configure request with longer timeout
    request_kwargs = {
        "connection_pool_size": 8,
        "read_timeout": 60.0,
        "write_timeout": 60.0,
        "connect_timeout": 60.0,
        "pool_timeout": 60.0,
    }
    
    # Add proxy if configured
    if proxy_url:
        request_kwargs["proxy"] = proxy_url
    
    request = HTTPXRequest(**request_kwargs)
    
    # Create application with custom request handler
    app = (
        Application.builder()
        .token(settings.telegram_bot_token)
        .request(request)
        .get_updates_request(request)
        .build()
    )
    
    # Command handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("generate", generate_command))
    app.add_handler(CommandHandler("schedule", schedule_command))
    app.add_handler(CommandHandler("status", status_command))
    
    # Callback handlers (for inline buttons)
    app.add_handler(CallbackQueryHandler(button_callback))
    
    # Message handler for topic input
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))
    
    return app


def is_admin(user_id: int) -> bool:
    """Check if user is an admin (allows all if no admins configured)."""
    return user_id in settings.admin_ids or not settings.admin_ids


async def handle_message(update: Update, context):
    """Handle regular messages - treat as generate request."""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text(
            f"⛔ Unauthorized.\n\n"
            f"Your Telegram ID: `{user_id}`\n\n"
            f"Add this to .env:\n`TELEGRAM_ADMIN_IDS={user_id}`",
            parse_mode="Markdown"
        )
        return
    
    # Treat message as topic for generation
    from bot.handlers.commands import generate_for_topic
    await generate_for_topic(update, context, update.message.text)


def main():
    """Start the bot."""
    logger.info("🤖 Starting SMAO Telegram Bot...")
    
    try:
        app = create_bot()
        logger.info("✅ Bot created, starting polling...")
        app.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True,
        )
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        raise


if __name__ == "__main__":
    main()
