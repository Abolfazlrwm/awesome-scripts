import pytest
import aiosqlite
from unittest.mock import AsyncMock, MagicMock
from aiogram.enums import ChatMemberStatus

from database.database import Database
from database.repository import Repository
from services.force_join import check_user_subscriptions


@pytest.mark.asyncio
async def test_force_join_repository():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row

    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()

    repo = Repository(conn)

    # Initially empty
    channels = await repo.get_force_join_channels(active_only=False)
    assert len(channels) == 0

    # Add channel
    ch1 = await repo.add_force_join_channel("@MyChannel", "کانال موزیک", "https://t.me/MyChannel")
    assert ch1.id is not None
    assert ch1.channel_id == "@MyChannel"
    assert ch1.title == "کانال موزیک"
    assert ch1.is_active is True

    # Add second channel
    ch2 = await repo.add_force_join_channel("-100987654321", "گروه چت", "https://t.me/+InviteLink")
    assert ch2.channel_id == "-100987654321"

    # List all
    channels = await repo.get_force_join_channels(active_only=False)
    assert len(channels) == 2

    # Toggle active
    new_status = await repo.toggle_force_join_channel(ch1.id)
    assert new_status is False

    active_channels = await repo.get_force_join_channels(active_only=True)
    assert len(active_channels) == 1
    assert active_channels[0].id == ch2.id

    # Delete channel
    deleted = await repo.delete_force_join_channel(ch2.id)
    assert deleted is True

    channels_after_del = await repo.get_force_join_channels(active_only=False)
    assert len(channels_after_del) == 1
    assert channels_after_del[0].id == ch1.id


@pytest.mark.asyncio
async def test_check_user_subscriptions_logic():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row

    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()

    repo = Repository(conn)
    await repo.add_force_join_channel("@TestChannel", "تست", "https://t.me/TestChannel")

    bot = AsyncMock()

    # User is member
    member_mock = MagicMock()
    member_mock.status = ChatMemberStatus.MEMBER
    bot.get_chat_member.return_value = member_mock

    unjoined = await check_user_subscriptions(user_id=12345, bot=bot, repo=repo)
    assert len(unjoined) == 0

    # User is left
    left_mock = MagicMock()
    left_mock.status = ChatMemberStatus.LEFT
    bot.get_chat_member.return_value = left_mock

    unjoined = await check_user_subscriptions(user_id=12345, bot=bot, repo=repo)
    assert len(unjoined) == 1
    assert unjoined[0].channel_id == "@TestChannel"


def test_admin_back_keyboard():
    from keyboards.inline import get_admin_back_keyboard
    kb1 = get_admin_back_keyboard()
    assert kb1.inline_keyboard[0][0].callback_data == "admin_dashboard"

    kb2 = get_admin_back_keyboard("admin_force_join", "🔙 بازگشت")
    assert kb2.inline_keyboard[0][0].callback_data == "admin_force_join"
    assert kb2.inline_keyboard[0][0].text == "🔙 بازگشت"

