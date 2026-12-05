import logging
from typing import List
from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from database.repository import Repository
from database.models import ForceJoinChannelRecord

logger = logging.getLogger(__name__)


async def check_user_subscriptions(user_id: int, bot: Bot, repo: Repository) -> List[ForceJoinChannelRecord]:
    """
    Checks if a user is subscribed to all active forced channels/groups.
    Returns list of unjoined channels (empty list if user is a member of all).
    """
    if not user_id:
        return []

    channels = await repo.get_force_join_channels(active_only=True)
    if not channels:
        return []

    unjoined = []
    for ch in channels:
        try:
            chat_id = int(ch.channel_id) if (ch.channel_id.startswith("-") or ch.channel_id.isdigit()) else ch.channel_id
            member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            if member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
                unjoined.append(ch)
        except Exception as e:
            logger.warning("Could not verify chat member for user %d in %s: %s", user_id, ch.channel_id, e)

    return unjoined
