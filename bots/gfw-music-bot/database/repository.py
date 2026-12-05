from datetime import datetime, timezone
from typing import List, Optional
import logging
import aiosqlite

from .models import (
    UserRecord,
    GroupRecord,
    GroupSettingsRecord,
    CachedTrackRecord,
    ForceJoinChannelRecord,
)

logger = logging.getLogger(__name__)


class Repository:
    """
    Data Access Repository for GFw Music Bot.
    """

    def __init__(self, db_conn: aiosqlite.Connection):
        self.conn = db_conn

    # ---------------- USER OPERATIONS ----------------

    async def upsert_user(
        self,
        user_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
    ) -> UserRecord:
        sql = """
        INSERT INTO users (user_id, username, first_name, last_name, updated_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id) DO UPDATE SET
            username = excluded.username,
            first_name = excluded.first_name,
            last_name = excluded.last_name,
            updated_at = CURRENT_TIMESTAMP
        RETURNING user_id, username, first_name, last_name, is_blocked, created_at, updated_at;
        """
        async with self.conn.execute(sql, (user_id, username, first_name, last_name)) as cursor:
            row = await cursor.fetchone()
            await self.conn.commit()
            return UserRecord(
                user_id=row["user_id"],
                username=row["username"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                is_blocked=bool(row["is_blocked"]),
                created_at=str(row["created_at"]),
                updated_at=str(row["updated_at"]),
            )

    async def get_user(self, user_id: int) -> Optional[UserRecord]:
        sql = "SELECT user_id, username, first_name, last_name, is_blocked, created_at, updated_at FROM users WHERE user_id = ?;"
        async with self.conn.execute(sql, (user_id,)) as cursor:
            row = await cursor.fetchone()
            if not row:
                return None
            return UserRecord(
                user_id=row["user_id"],
                username=row["username"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                is_blocked=bool(row["is_blocked"]),
                created_at=str(row["created_at"]),
                updated_at=str(row["updated_at"]),
            )

    # ---------------- GROUP OPERATIONS ----------------

    async def register_or_update_group(
        self,
        chat_id: int,
        title: str,
        username: Optional[str] = None,
        added_by_user_id: Optional[int] = None,
        bot_status: str = "member",
    ) -> GroupRecord:
        """
        Registers a group or updates its metadata when the bot is added or its status changes.
        """
        sql = """
        INSERT INTO groups (chat_id, title, username, added_by_user_id, is_enabled, bot_status, updated_at)
        VALUES (?, ?, ?, ?, 1, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(chat_id) DO UPDATE SET
            title = excluded.title,
            username = excluded.username,
            added_by_user_id = COALESCE(excluded.added_by_user_id, groups.added_by_user_id),
            bot_status = excluded.bot_status,
            updated_at = CURRENT_TIMESTAMP
        RETURNING chat_id, title, username, added_by_user_id, is_enabled, bot_status, created_at, updated_at;
        """
        async with self.conn.execute(sql, (chat_id, title, username, added_by_user_id, bot_status)) as cursor:
            row = await cursor.fetchone()

        # Ensure default settings exist for this group
        await self.conn.execute(
            """
            INSERT OR IGNORE INTO group_settings (chat_id, auto_delete_delay, only_admins, show_lyrics_button)
            VALUES (?, 15, 0, 0);
            """,
            (chat_id,)
        )
        await self.conn.commit()

        return GroupRecord(
            chat_id=row["chat_id"],
            title=row["title"],
            username=row["username"],
            added_by_user_id=row["added_by_user_id"],
            is_enabled=bool(row["is_enabled"]),
            bot_status=row["bot_status"],
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    async def get_group(self, chat_id: int) -> Optional[GroupRecord]:
        sql = "SELECT chat_id, title, username, added_by_user_id, is_enabled, bot_status, created_at, updated_at FROM groups WHERE chat_id = ?;"
        async with self.conn.execute(sql, (chat_id,)) as cursor:
            row = await cursor.fetchone()
            if not row:
                return None
            return GroupRecord(
                chat_id=row["chat_id"],
                title=row["title"],
                username=row["username"],
                added_by_user_id=row["added_by_user_id"],
                is_enabled=bool(row["is_enabled"]),
                bot_status=row["bot_status"],
                created_at=str(row["created_at"]),
                updated_at=str(row["updated_at"]),
            )

    async def get_groups_by_adder(self, user_id: int) -> List[GroupRecord]:
        sql = """
        SELECT chat_id, title, username, added_by_user_id, is_enabled, bot_status, created_at, updated_at
        FROM groups
        WHERE added_by_user_id = ? AND bot_status IN ('member', 'administrator')
        ORDER BY updated_at DESC;
        """
        async with self.conn.execute(sql, (user_id,)) as cursor:
            rows = await cursor.fetchall()
            return [
                GroupRecord(
                    chat_id=r["chat_id"],
                    title=r["title"],
                    username=r["username"],
                    added_by_user_id=r["added_by_user_id"],
                    is_enabled=bool(r["is_enabled"]),
                    bot_status=r["bot_status"],
                    created_at=str(r["created_at"]),
                    updated_at=str(r["updated_at"]),
                )
                for r in rows
            ]

    async def update_group_status(self, chat_id: int, bot_status: str, is_enabled: Optional[bool] = None):
        if is_enabled is not None:
            sql = "UPDATE groups SET bot_status = ?, is_enabled = ?, updated_at = CURRENT_TIMESTAMP WHERE chat_id = ?;"
            await self.conn.execute(sql, (bot_status, 1 if is_enabled else 0, chat_id))
        else:
            sql = "UPDATE groups SET bot_status = ?, updated_at = CURRENT_TIMESTAMP WHERE chat_id = ?;"
            await self.conn.execute(sql, (bot_status, chat_id))
        await self.conn.commit()

    async def set_group_enabled(self, chat_id: int, is_enabled: bool):
        sql = "UPDATE groups SET is_enabled = ?, updated_at = CURRENT_TIMESTAMP WHERE chat_id = ?;"
        await self.conn.execute(sql, (1 if is_enabled else 0, chat_id))
        await self.conn.commit()

    async def delete_group(self, chat_id: int):
        """Removes a group and its settings from managed list."""
        await self.conn.execute("DELETE FROM group_settings WHERE chat_id = ?;", (chat_id,))
        await self.conn.execute("DELETE FROM groups WHERE chat_id = ?;", (chat_id,))
        await self.conn.commit()

    # ---------------- GROUP SETTINGS OPERATIONS ----------------

    async def get_group_settings(self, chat_id: int) -> GroupSettingsRecord:
        sql = "SELECT chat_id, auto_delete_delay, only_admins, show_lyrics_button, created_at FROM group_settings WHERE chat_id = ?;"
        async with self.conn.execute(sql, (chat_id,)) as cursor:
            row = await cursor.fetchone()
            if not row:
                # Create default
                await self.conn.execute(
                    "INSERT OR IGNORE INTO group_settings (chat_id, auto_delete_delay, only_admins, show_lyrics_button) VALUES (?, 15, 0, 0);",
                    (chat_id,)
                )
                await self.conn.commit()
                return GroupSettingsRecord(
                    chat_id=chat_id,
                    auto_delete_delay=15,
                    only_admins=False,
                    show_lyrics_button=False,
                    created_at=str(datetime.now(timezone.utc)),
                )
            return GroupSettingsRecord(
                chat_id=row["chat_id"],
                auto_delete_delay=row["auto_delete_delay"],
                only_admins=bool(row["only_admins"]),
                show_lyrics_button=bool(row["show_lyrics_button"]),
                created_at=str(row["created_at"]),
            )

    async def update_group_settings(
        self,
        chat_id: int,
        auto_delete_delay: Optional[int] = None,
        only_admins: Optional[bool] = None,
        show_lyrics_button: Optional[bool] = None,
    ):
        current = await self.get_group_settings(chat_id)
        new_delay = auto_delete_delay if auto_delete_delay is not None else current.auto_delete_delay
        new_only_admins = only_admins if only_admins is not None else current.only_admins
        new_lyrics = show_lyrics_button if show_lyrics_button is not None else current.show_lyrics_button

        sql = """
        UPDATE group_settings
        SET auto_delete_delay = ?, only_admins = ?, show_lyrics_button = ?
        WHERE chat_id = ?;
        """
        await self.conn.execute(sql, (new_delay, 1 if new_only_admins else 0, 1 if new_lyrics else 0, chat_id))
        await self.conn.commit()

        # ---------------- TELEGRAM FILE_ID CACHE ----------------

    async def get_track_file_id(self, track_id: str) -> Optional[str]:
        """Returns cached Telegram file_id for instant zero-download delivery."""
        sql = "SELECT telegram_file_id FROM track_files WHERE track_id = ?;"
        async with self.conn.execute(sql, (track_id,)) as cursor:
            row = await cursor.fetchone()
            if row and row["telegram_file_id"]:
                return row["telegram_file_id"]
        return None

    async def save_track_file_id(self, track_id: str, telegram_file_id: str):
        """Saves Telegram file_id mapped to track_id and updates track_cache."""
        sql = """
        INSERT INTO track_files (track_id, telegram_file_id, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(track_id) DO UPDATE SET
            telegram_file_id = excluded.telegram_file_id,
            updated_at = CURRENT_TIMESTAMP;
        """
        await self.conn.execute(sql, (track_id, telegram_file_id))
        await self.conn.execute(
            "UPDATE track_cache SET telegram_file_id = ? WHERE track_id = ?;",
            (telegram_file_id, track_id)
        )
        await self.conn.commit()

    # ---------------- CACHE OPERATIONS ----------------

    async def get_cached_track(self, query: str, max_age_hours: int = 24) -> Optional[CachedTrackRecord]:
        clean_q = query.strip().lower()
        sql = """
        SELECT query, track_id, title, artist, duration, file_name, mime_type, download_url, telegram_file_id, created_at
        FROM track_cache
        WHERE query = ? AND datetime(created_at, '+' || ? || ' hours') >= datetime('now');
        """
        async with self.conn.execute(sql, (clean_q, max_age_hours)) as cursor:
            row = await cursor.fetchone()
            if not row:
                return None
            # Check if telegram_file_id is in track_files if not in row
            file_id = row["telegram_file_id"]
            if not file_id:
                file_id = await self.get_track_file_id(row["track_id"])
            return CachedTrackRecord(
                query=row["query"],
                track_id=row["track_id"],
                title=row["title"],
                artist=row["artist"],
                duration=row["duration"],
                file_name=row["file_name"],
                mime_type=row["mime_type"],
                download_url=row["download_url"],
                created_at=str(row["created_at"]),
                telegram_file_id=file_id,
            )

    async def save_cached_track(self, query: str, track: CachedTrackRecord):
        clean_q = query.strip().lower()
        sql = """
        INSERT INTO track_cache (query, track_id, title, artist, duration, file_name, mime_type, download_url, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(query) DO UPDATE SET
            track_id = excluded.track_id,
            title = excluded.title,
            artist = excluded.artist,
            duration = excluded.duration,
            file_name = excluded.file_name,
            mime_type = excluded.mime_type,
            download_url = excluded.download_url,
            created_at = CURRENT_TIMESTAMP;
        """
        await self.conn.execute(
            sql,
            (
                clean_q,
                track.track_id,
                track.title,
                track.artist,
                track.duration,
                track.file_name,
                track.mime_type,
                track.download_url,
            ),
        )
        await self.conn.commit()

    # ---------------- AUDIT LOGS ----------------

    async def log_request(self, user_id: int, chat_id: int, query: str, success: bool):
        sql = "INSERT INTO request_logs (user_id, chat_id, query, success) VALUES (?, ?, ?, ?);"
        await self.conn.execute(sql, (user_id, chat_id, query, 1 if success else 0))
        await self.conn.commit()

    # ---------------- ADMIN & STATS OPERATIONS ----------------

    async def get_system_stats(self) -> dict:
        """Calculates system-wide statistics for the admin dashboard."""
        stats = {}

        # Users count
        async with self.conn.execute("SELECT COUNT(*) FROM users;") as cur:
            row = await cur.fetchone()
            stats["total_users"] = row[0] if row else 0

        # Blocked users
        async with self.conn.execute("SELECT COUNT(*) FROM users WHERE is_blocked = 1;") as cur:
            row = await cur.fetchone()
            stats["blocked_users"] = row[0] if row else 0

        # Groups count
        async with self.conn.execute("SELECT COUNT(*) FROM groups;") as cur:
            row = await cur.fetchone()
            stats["total_groups"] = row[0] if row else 0

        # Active groups count
        async with self.conn.execute("SELECT COUNT(*) FROM groups WHERE is_enabled = 1;") as cur:
            row = await cur.fetchone()
            stats["active_groups"] = row[0] if row else 0

        # Requests count & success rate
        async with self.conn.execute("SELECT COUNT(*), SUM(success) FROM request_logs;") as cur:
            row = await cur.fetchone()
            total_req = row[0] if row and row[0] else 0
            succ_req = row[1] if row and row[1] else 0
            stats["total_requests"] = total_req
            stats["successful_requests"] = succ_req
            stats["success_rate"] = round((succ_req / total_req * 100), 1) if total_req > 0 else 100.0

        # Cached tracks count
        async with self.conn.execute("SELECT COUNT(*) FROM track_cache;") as cur:
            row = await cur.fetchone()
            stats["cached_tracks"] = row[0] if row else 0

        return stats

    async def get_users_page(self, limit: int = 8, offset: int = 0) -> List[UserRecord]:
        """Returns paginated user list."""
        sql = """
        SELECT user_id, username, first_name, last_name, is_blocked, created_at, updated_at
        FROM users
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?;
        """
        async with self.conn.execute(sql, (limit, offset)) as cursor:
            rows = await cursor.fetchall()
            return [
                UserRecord(
                    user_id=r["user_id"],
                    username=r["username"],
                    first_name=r["first_name"],
                    last_name=r["last_name"],
                    is_blocked=bool(r["is_blocked"]),
                    created_at=str(r["created_at"]),
                    updated_at=str(r["updated_at"]),
                )
                for r in rows
            ]

    async def count_users(self) -> int:
        """Returns total number of registered users."""
        async with self.conn.execute("SELECT COUNT(*) FROM users;") as cur:
            row = await cur.fetchone()
            return row[0] if row else 0

    async def search_users(self, query: str, limit: int = 10) -> List[UserRecord]:
        """Searches users by numeric user_id, username or first_name."""
        q = f"%{query.strip().lstrip('@')}%"
        is_num = query.strip().isdigit()

        if is_num:
            sql = """
            SELECT user_id, username, first_name, last_name, is_blocked, created_at, updated_at
            FROM users
            WHERE user_id = ? OR username LIKE ? OR first_name LIKE ?
            ORDER BY created_at DESC LIMIT ?;
            """
            params = (int(query.strip()), q, q, limit)
        else:
            sql = """
            SELECT user_id, username, first_name, last_name, is_blocked, created_at, updated_at
            FROM users
            WHERE username LIKE ? OR first_name LIKE ?
            ORDER BY created_at DESC LIMIT ?;
            """
            params = (q, q, limit)

        async with self.conn.execute(sql, params) as cursor:
            rows = await cursor.fetchall()
            return [
                UserRecord(
                    user_id=r["user_id"],
                    username=r["username"],
                    first_name=r["first_name"],
                    last_name=r["last_name"],
                    is_blocked=bool(r["is_blocked"]),
                    created_at=str(r["created_at"]),
                    updated_at=str(r["updated_at"]),
                )
                for r in rows
            ]

    async def set_user_block_status(self, user_id: int, is_blocked: bool):
        """Sets blocked status for a user."""
        sql = "UPDATE users SET is_blocked = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?;"
        await self.conn.execute(sql, (1 if is_blocked else 0, user_id))
        await self.conn.commit()

    async def is_user_blocked(self, user_id: int) -> bool:
        """Checks if a user is blocked from using the bot."""
        sql = "SELECT is_blocked FROM users WHERE user_id = ?;"
        async with self.conn.execute(sql, (user_id,)) as cursor:
            row = await cursor.fetchone()
            return bool(row["is_blocked"]) if row else False

    async def get_broadcast_recipients(self, target: str = "users") -> List[int]:
        """
        Returns list of chat IDs for broadcasting.
        target: 'users' (private users not blocked) or 'groups' (enabled groups).
        """
        if target == "groups":
            sql = "SELECT chat_id FROM groups WHERE is_enabled = 1;"
        else:
            sql = "SELECT user_id FROM users WHERE is_blocked = 0;"

        async with self.conn.execute(sql) as cursor:
            rows = await cursor.fetchall()
            return [r[0] for r in rows]

    # ---------------- SYSTEM SETTINGS & EMOJIS ----------------

    async def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Gets a setting value from system_settings."""
        sql = "SELECT setting_value FROM system_settings WHERE setting_key = ?;"
        async with self.conn.execute(sql, (key,)) as cur:
            row = await cur.fetchone()
            return row["setting_value"] if row else default

    async def set_setting(self, key: str, value: str):
        """Sets a setting value in system_settings."""
        sql = """
        INSERT INTO system_settings (setting_key, setting_value, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(setting_key) DO UPDATE SET
            setting_value = excluded.setting_value,
            updated_at = CURRENT_TIMESTAMP;
        """
        await self.conn.execute(sql, (key, value))
        await self.conn.commit()

    async def replace_emoji_slots(self, rows: list) -> int:
        """Refreshes emoji_slots table from a full scan result."""
        import json
        await self.conn.execute("DELETE FROM emoji_slots;")
        insert_data = [
            (
                r["token"],
                int(r.get("uses", 1)),
                str(r.get("sample", "")),
                json.dumps(r.get("locations", []), ensure_ascii=False)
            )
            for r in rows
        ]
        await self.conn.executemany(
            """
            INSERT OR REPLACE INTO emoji_slots (token, uses, sample, locations, scanned_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP);
            """,
            insert_data
        )
        await self.conn.commit()
        return len(rows)

    async def get_all_emoji_slots(self, limit: int = 500) -> list:
        """Returns all scanned emojis ordered by usage count desc."""
        import json
        sql = "SELECT token, uses, sample, locations, scanned_at FROM emoji_slots ORDER BY uses DESC LIMIT ?;"
        async with self.conn.execute(sql, (limit,)) as cur:
            rows = await cur.fetchall()
            result = []
            for r in rows:
                try:
                    locs = json.loads(r["locations"]) if r["locations"] else []
                except Exception:
                    locs = []
                result.append({
                    "token": r["token"],
                    "uses": r["uses"],
                    "sample": r["sample"],
                    "locations": locs,
                    "scanned_at": str(r["scanned_at"]),
                })
            return result

    async def get_emoji_slot(self, token: str) -> Optional[dict]:
        """Gets a single emoji slot by token."""
        import json
        sql = "SELECT token, uses, sample, locations, scanned_at FROM emoji_slots WHERE token = ?;"
        async with self.conn.execute(sql, (token,)) as cur:
            row = await cur.fetchone()
            if not row:
                return None
            try:
                locs = json.loads(row["locations"]) if row["locations"] else []
            except Exception:
                locs = []
            return {
                "token": row["token"],
                "uses": row["uses"],
                "sample": row["sample"],
                "locations": locs,
                "scanned_at": str(row["scanned_at"]),
            }

    async def delete_emoji_slot(self, token: str):
        """Deletes an emoji slot."""
        await self.conn.execute("DELETE FROM emoji_slots WHERE token = ?;", (token,))
        await self.conn.commit()

    # ---------------- FORCE JOIN CHANNELS ----------------

    async def get_force_join_channels(self, active_only: bool = True) -> List[ForceJoinChannelRecord]:
        if active_only:
            sql = "SELECT id, channel_id, title, link, is_active, created_at FROM force_join_channels WHERE is_active = 1 ORDER BY id ASC;"
        else:
            sql = "SELECT id, channel_id, title, link, is_active, created_at FROM force_join_channels ORDER BY id ASC;"
        async with self.conn.execute(sql) as cur:
            rows = await cur.fetchall()
            return [
                ForceJoinChannelRecord(
                    id=r["id"],
                    channel_id=r["channel_id"],
                    title=r["title"],
                    link=r["link"],
                    is_active=bool(r["is_active"]),
                    created_at=str(r["created_at"]),
                )
                for r in rows
            ]

    async def get_force_join_channel(self, channel_db_id: int) -> Optional[ForceJoinChannelRecord]:
        sql = "SELECT id, channel_id, title, link, is_active, created_at FROM force_join_channels WHERE id = ?;"
        async with self.conn.execute(sql, (channel_db_id,)) as cur:
            r = await cur.fetchone()
            if not r:
                return None
            return ForceJoinChannelRecord(
                id=r["id"],
                channel_id=r["channel_id"],
                title=r["title"],
                link=r["link"],
                is_active=bool(r["is_active"]),
                created_at=str(r["created_at"]),
            )

    async def add_force_join_channel(self, channel_id: str, title: str, link: str) -> ForceJoinChannelRecord:
        sql = """
        INSERT INTO force_join_channels (channel_id, title, link, is_active, created_at)
        VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP)
        ON CONFLICT(channel_id) DO UPDATE SET
            title = excluded.title,
            link = excluded.link,
            is_active = 1
        RETURNING id, channel_id, title, link, is_active, created_at;
        """
        async with self.conn.execute(sql, (channel_id, title, link)) as cur:
            r = await cur.fetchone()
            await self.conn.commit()
            return ForceJoinChannelRecord(
                id=r["id"],
                channel_id=r["channel_id"],
                title=r["title"],
                link=r["link"],
                is_active=bool(r["is_active"]),
                created_at=str(r["created_at"]),
            )

    async def delete_force_join_channel(self, channel_db_id: int) -> bool:
        sql = "DELETE FROM force_join_channels WHERE id = ?;"
        async with self.conn.execute(sql, (channel_db_id,)) as cur:
            deleted = cur.rowcount > 0
            await self.conn.commit()
            return deleted

    async def toggle_force_join_channel(self, channel_db_id: int) -> bool:
        sql = "UPDATE force_join_channels SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END WHERE id = ?;"
        await self.conn.execute(sql, (channel_db_id,))
        await self.conn.commit()
        ch = await self.get_force_join_channel(channel_db_id)
        return ch.is_active if ch else False

