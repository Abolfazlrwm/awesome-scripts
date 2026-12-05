import logging
from aiogram import Router
from aiogram.types import ChatMemberUpdated
from aiogram.filters import (
    ChatMemberUpdatedFilter,
    KICKED,
    LEFT,
    MEMBER,
    ADMINISTRATOR,
)

from config.settings import Settings
from database.repository import Repository

logger = logging.getLogger(__name__)

router = Router(name="events_router")


@router.my_chat_member(
    ChatMemberUpdatedFilter(
        member_status_changed=(KICKED | LEFT) >> (MEMBER | ADMINISTRATOR)
    )
)
async def bot_added_to_group(
    event: ChatMemberUpdated,
    repo: Repository,
    settings: Settings
):
    chat = event.chat
    adder = event.from_user
    bot_status = str(event.new_chat_member.status)

    logger.info("Bot added to chat [%s (%d)] by user %s (%d) with status %s", chat.title, chat.id, adder.username, adder.id, bot_status)

    # register group
    await repo.register_or_update_group(
        chat_id=chat.id,
        title=chat.title or "گروه",
        username=chat.username,
        added_by_user_id=adder.id if adder else None,
        bot_status=bot_status,
    )

    # welcome message
    welcome_text = (
        "<b>🎵 ربات GFw Music با موفقیت فعال شد!</b>\n\n"
        "<b>از این پس می‌توانید آهنگ‌های دلخواه خود را مستقیماً در این گروه درخواست دهید.</b>\n\n"
        "<blockquote><b>💡 برای درخواست کافیست نام آهنگ یا خواننده را ارسال کنید (مثال: <code>آهنگ پرواز</code>).</b></blockquote>"
    )

    from keyboards.inline import get_group_welcome_keyboard
    keyboard = get_group_welcome_keyboard(chat.id, is_enabled=True)

    try:
        await event.bot.send_message(
            chat_id=chat.id,
            text=welcome_text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    except Exception as e:
        logger.warning("Could not send group greeting to %d: %s", chat.id, e)


@router.my_chat_member(
    ChatMemberUpdatedFilter(
        member_status_changed=(MEMBER | ADMINISTRATOR) >> (KICKED | LEFT)
    )
)
async def bot_removed_from_group(event: ChatMemberUpdated, repo: Repository):
    """
    Triggered when the bot is removed, kicked, or leaves a group.
    Updates the group status in the database.
    """
    chat = event.chat
    new_status = str(event.new_chat_member.status)
    logger.info("Bot removed from chat [%s (%d)], status changed to %s", chat.title, chat.id, new_status)

    await repo.update_group_status(chat_id=chat.id, bot_status=new_status, is_enabled=False)
