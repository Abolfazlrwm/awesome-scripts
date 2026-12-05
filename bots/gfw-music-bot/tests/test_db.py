import pytest
import aiosqlite
from database.database import Database
from database.repository import Repository
from database.models import CachedTrackRecord


@pytest.mark.asyncio
async def test_repository_lifecycle():
    # Use in-memory SQLite database
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row

    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()

    repo = Repository(conn)

    # 1. User operations
    u = await repo.upsert_user(user_id=1001, username="test_user", first_name="Ali", last_name=None)
    assert u.user_id == 1001
    assert u.username == "test_user"

    fetched_u = await repo.get_user(1001)
    assert fetched_u is not None
    assert fetched_u.first_name == "Ali"

    # 2. Group operations
    g = await repo.register_or_update_group(
        chat_id=-100123456789,
        title="Music Group",
        username="music_group_chat",
        added_by_user_id=1001,
        bot_status="administrator"
    )
    assert g.chat_id == -100123456789
    assert g.is_enabled is True
    assert g.bot_status == "administrator"

    groups = await repo.get_groups_by_adder(1001)
    assert len(groups) == 1
    assert groups[0].title == "Music Group"

    # Toggle enabled
    await repo.set_group_enabled(-100123456789, False)
    g_updated = await repo.get_group(-100123456789)
    assert g_updated.is_enabled is False

    # 3. Group settings
    settings = await repo.get_group_settings(-100123456789)
    assert settings.auto_delete_delay == 15
    assert settings.only_admins is False

    await repo.update_group_settings(-100123456789, auto_delete_delay=30, only_admins=True)
    settings_updated = await repo.get_group_settings(-100123456789)
    assert settings_updated.auto_delete_delay == 30
    assert settings_updated.only_admins is True

    # 4. Cache operations
    track = CachedTrackRecord(
        query="parvaz",
        track_id="t123",
        title="Parvaz",
        artist="Amir Tataloo",
        duration=392,
        file_name="Parvaz.mp3",
        mime_type="audio/mpeg",
        download_url="https://api.gfwdev.ir/music/download/t123",
        created_at=""
    )
    await repo.save_cached_track("parvaz", track)

    cached = await repo.get_cached_track("parvaz", max_age_hours=24)
    assert cached is not None
    assert cached.track_id == "t123"
    assert cached.title == "Parvaz"

    # 5. Audit logs
    await repo.log_request(user_id=1001, chat_id=-100123456789, query="parvaz", success=True)
    async with conn.execute("SELECT count(*) as cnt FROM request_logs") as c:
        row = await c.fetchone()
        assert row["cnt"] == 1

    # 6. Delete group
    await repo.delete_group(-100123456789)
    assert await repo.get_group(-100123456789) is None

    # 7. Admin & Stats
    stats = await repo.get_system_stats()
    assert stats["total_users"] == 1
    assert stats["total_requests"] == 1
    assert stats["successful_requests"] == 1
    assert stats["success_rate"] == 100.0

    # 8. User blocking & searching
    assert await repo.is_user_blocked(1001) is False
    await repo.set_user_block_status(1001, is_blocked=True)
    assert await repo.is_user_blocked(1001) is True

    search_res = await repo.search_users("test_user")
    assert len(search_res) == 1
    assert search_res[0].user_id == 1001

    recipients = await repo.get_broadcast_recipients("users")
    # 1001 is blocked, so should not be in active recipients
    assert 1001 not in recipients

    await repo.set_user_block_status(1001, is_blocked=False)
    recipients2 = await repo.get_broadcast_recipients("users")
    assert 1001 in recipients2

    await conn.close()


@pytest.mark.asyncio
async def test_telegram_file_id_cache():
    import aiosqlite
    from database.database import Database
    from database.repository import Repository

    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row

    db = Database(":memory:")
    db._connection = conn
    await db.init_tables()

    repo = Repository(conn)

    # Initially None
    fid = await repo.get_track_file_id("track_123")
    assert fid is None

    # Save file_id
    await repo.save_track_file_id("track_123", "CQACAgQAAxkBAAE...")
    fid = await repo.get_track_file_id("track_123")
    assert fid == "CQACAgQAAxkBAAE..."

    await conn.close()
