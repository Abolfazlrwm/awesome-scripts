import pytest
import aiosqlite
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.methods import EditMessageText
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage

from database.database import Database
from database.repository import Repository
from keyboards.inline import get_emoji_list_keyboard, get_emoji_detail_keyboard
from handlers.admin import _parse_emoji_callback_page_and_token, _find_token_page
from utils.emojis import (
    scan_project,
    EmojiManager,
    init_emojis,
    fix_html,
    fix_plain,
    fix_button_text,
    extract_sticker_emoji,
    extract_custom_emoji,
    _resolve_parse_mode,
)


def test_scan_project():
    scanned = scan_project()
    assert len(scanned) > 0
    tokens = [s["token"] for s in scanned]
    # In GFw Music Bot, we have 🎵, ➕, 🎤, 🤖, etc.
    assert any(t in tokens for t in ["🎵", "➕", "🎤", "🤖"])


@pytest.mark.asyncio
async def test_emoji_manager_and_repo():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row

    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()

    repo = Repository(conn)
    manager = init_emojis(repo)

    # Initially empty map
    m = await manager.load_map()
    assert m == {}

    # Set plain replacement
    await manager.set_mapping("🎵", "🎶")
    assert manager.display("🎵") == "🎶"
    assert manager.render("🎵") == "🎶"

    # Set premium replacement
    await manager.set_mapping("➕", "custom_emoji:543219876:➕")
    assert manager.display("➕") == "➕"
    assert manager.render("➕") == '<tg-emoji emoji-id="543219876">➕</tg-emoji>'

    # Test fix_html
    html_text = "<b>🎵 پخش آهنگ ➕</b>"
    replaced_html = fix_html(html_text)
    assert "🎶 پخش آهنگ" in replaced_html
    assert '<tg-emoji emoji-id="543219876">➕</tg-emoji>' in replaced_html

    # Test fix_button_text
    btn_text = "➕ افزودن به گروه"
    new_btn_text, icon_id = fix_button_text(btn_text)
    assert icon_id == "543219876"
    assert "افزودن به گروه" in new_btn_text

    # Test reset
    await manager.reset_mapping("🎵")
    assert manager.display("🎵") == "🎵"

    # Test slot storage
    rows = [{"token": "🎵", "uses": 10, "sample": "test", "locations": ["main.py:1"]}]
    await repo.replace_emoji_slots(rows)
    slot = await repo.get_emoji_slot("🎵")
    assert slot is not None
    assert slot["uses"] == 10

    await conn.close()


def test_extract_sticker_emoji():
    class DummySticker:
        custom_emoji_id = "987654321"
        emoji = "🔥"

    cid, ph = extract_sticker_emoji(DummySticker())
    assert cid == "987654321"
    assert ph == "🔥"


@pytest.mark.asyncio
async def test_fix_html_preserves_code_tags():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row
    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()

    repo = Repository(conn)
    manager = init_emojis(repo)
    await manager.set_mapping("🎵", "custom_emoji:555666777:🎵")

    raw_html = "<b>🎵 موزیک</b> <code>🎵</code>"
    out = fix_html(raw_html)
    assert '<b><tg-emoji emoji-id="555666777">🎵</tg-emoji> موزیک</b>' in out
    assert "<code>🎵</code>" in out

    await conn.close()


def test_resolve_parse_mode_default():
    from aiogram.methods import AnswerCallbackQuery
    bot = Bot(
        token="123456:FAKE_TOKEN_FOR_TESTING_PURPOSES_ONLY_00",
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    method = EditMessageText(chat_id=1, message_id=2, text="hello")
    assert _resolve_parse_mode(bot, method) == "HTML"

    acq = AnswerCallbackQuery(callback_query_id="1", text="✅ تایید")
    assert _resolve_parse_mode(bot, acq) is None

    # Test fix_plain strips <tg-emoji> and other html
    raw_toast = '<tg-emoji emoji-id="5938109560249127910">✔</tg-emoji> <b>عضویت شما</b> با موفقیت تایید شد!'
    plain_toast = fix_plain(raw_toast)
    assert "<tg-emoji" not in plain_toast
    assert "<b>" not in plain_toast
    assert "✔ عضویت شما با موفقیت تایید شد!" in plain_toast


@pytest.mark.asyncio
async def test_emoji_pagination_back_preserves_page():
    # Generate 45 dummy emoji slots -> 3 pages (20, 20, 5)
    sample_tokens = [chr(0x1F600 + i) for i in range(45)]
    slots = [{"token": t, "uses": 50 - i} for i, t in enumerate(sample_tokens)]

    # Page 2 (third page, indices 40..44)
    grid_kb = get_emoji_list_keyboard(slots, page=2, total_pages=3)
    first_btn = grid_kb.inline_keyboard[0][0]
    assert first_btn.callback_data == f"em_view:2:{sample_tokens[40]}"

    # Detail keyboard on page 2 should return to page 2 on back and reset
    detail_kb = get_emoji_detail_keyboard(sample_tokens[40], page=2, has_mapping=True)
    cbs = [btn.callback_data for row in detail_kb.inline_keyboard for btn in row]
    assert f"em_reset:2:{sample_tokens[40]}" in cbs
    assert "em_pg:2" in cbs

    # Verify callback parser preserves page 2 and falls back to token page if omitted
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row
    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()
    repo = Repository(conn)
    await repo.replace_emoji_slots(slots)

    storage = MemoryStorage()
    state = FSMContext(storage=storage, key=StorageKey(bot_id=1, chat_id=1, user_id=1))

    page, tok = await _parse_emoji_callback_page_and_token(
        f"em_view:2:{sample_tokens[42]}", "em_view", repo, state
    )
    assert page == 2
    assert tok == sample_tokens[42]

    # Legacy callback without page falls back to slot's real page
    page_fallback, tok_fallback = await _parse_emoji_callback_page_and_token(
        f"em_view:{sample_tokens[42]}", "em_view", repo, state
    )
    assert page_fallback == 2
    assert tok_fallback == sample_tokens[42]

    assert await _find_token_page(repo, sample_tokens[25]) == 1

    await conn.close()
