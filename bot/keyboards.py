"""
Telegram Bot - Inline Keyboard Layouts
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_platform_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for selecting platform."""
    keyboard = [
        [
            InlineKeyboardButton("🐦 Twitter", callback_data="platform:twitter"),
            InlineKeyboardButton("💼 LinkedIn", callback_data="platform:linkedin"),
        ],
        [
            InlineKeyboardButton("📸 Instagram", callback_data="platform:instagram"),
            InlineKeyboardButton("🎵 TikTok", callback_data="platform:tiktok"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_content_type_keyboard() -> InlineKeyboardMarkup:
    """Keyboard for selecting content type."""
    keyboard = [
        [
            InlineKeyboardButton("📝 Text", callback_data="type:text"),
            InlineKeyboardButton("🖼️ Image", callback_data="type:image"),
        ],
        [
            InlineKeyboardButton("🎬 Video", callback_data="type:video"),
            InlineKeyboardButton("📚 Carousel", callback_data="type:carousel"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_approval_keyboard(content_id: str) -> InlineKeyboardMarkup:
    """Keyboard for approving/rejecting generated content."""
    keyboard = [
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"approve:{content_id}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject:{content_id}"),
        ],
        [
            InlineKeyboardButton("✏️ Edit Caption", callback_data=f"edit:{content_id}"),
            InlineKeyboardButton("🔄 Regenerate", callback_data=f"regen:{content_id}"),
        ],
        [
            InlineKeyboardButton("📅 Schedule", callback_data=f"schedule:{content_id}"),
            InlineKeyboardButton("🚀 Publish Now", callback_data=f"publish:{content_id}"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_confirm_publish_keyboard(content_id: str) -> InlineKeyboardMarkup:
    """Confirmation keyboard before publishing."""
    keyboard = [
        [
            InlineKeyboardButton("✅ Yes, Publish", callback_data=f"confirm_pub:{content_id}"),
            InlineKeyboardButton("🔙 Back", callback_data=f"back:{content_id}"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_schedule_keyboard(content_id: str) -> InlineKeyboardMarkup:
    """Keyboard for scheduling options."""
    keyboard = [
        [
            InlineKeyboardButton("⏰ In 1 hour", callback_data=f"sched_1h:{content_id}"),
            InlineKeyboardButton("⏰ In 3 hours", callback_data=f"sched_3h:{content_id}"),
        ],
        [
            InlineKeyboardButton("📅 Tomorrow 9 AM", callback_data=f"sched_tom:{content_id}"),
            InlineKeyboardButton("📅 Custom", callback_data=f"sched_custom:{content_id}"),
        ],
        [
            InlineKeyboardButton("🔙 Back", callback_data=f"back:{content_id}"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)
