import os
import aiosqlite
import logging

logger = logging.getLogger(__name__)


class Database:
    """
    Asynchronous SQLite Database Manager for GFw Music Bot.
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._connection: aiosqlite.Connection | None = None

    async def connect(self) -> aiosqlite.Connection:
        if self._connection is None:
            # Ensure parent directory exists
            os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
            
            self._connection = await aiosqlite.connect(self.db_path)
            self._connection.row_factory = aiosqlite.Row
            
            # Performance & reliability pragmas
            await self._connection.execute("PRAGMA journal_mode=WAL;")
            await self._connection.execute("PRAGMA synchronous=NORMAL;")
            await self._connection.execute("PRAGMA busy_timeout=5000;")
            await self._connection.execute("PRAGMA foreign_keys=ON;")
            
            await self.init_tables()
            # Migration check
            try:
                await self._connection.execute("ALTER TABLE track_cache ADD COLUMN telegram_file_id TEXT;")
            except Exception:
                pass
            logger.info("Database initialized successfully at %s", self.db_path)
        return self._connection

    async def init_tables(self):
        """Create tables and indices if not already present."""
        assert self._connection is not None

        schema = """
        -- Users table
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            is_blocked BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Groups table
        CREATE TABLE IF NOT EXISTS groups (
            chat_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            username TEXT,
            added_by_user_id INTEGER,
            is_enabled BOOLEAN DEFAULT 1,
            bot_status TEXT DEFAULT 'member', -- member, administrator, left, kicked
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Group settings
        CREATE TABLE IF NOT EXISTS group_settings (
            chat_id INTEGER PRIMARY KEY,
            auto_delete_delay INTEGER DEFAULT 15, -- 0 means keep message, otherwise seconds to auto-delete temporary notices
            only_admins BOOLEAN DEFAULT 0,
            show_lyrics_button BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES groups(chat_id) ON DELETE CASCADE
        );

        -- Music search cache
        CREATE TABLE IF NOT EXISTS track_cache (
            query TEXT PRIMARY KEY,
            track_id TEXT NOT NULL,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            duration INTEGER DEFAULT 0,
            file_name TEXT,
            mime_type TEXT DEFAULT 'audio/mpeg',
            download_url TEXT,
            telegram_file_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Global Telegram file_id cache by track_id for instant delivery
        CREATE TABLE IF NOT EXISTS track_files (
            track_id TEXT PRIMARY KEY,
            telegram_file_id TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Request audit logs
        CREATE TABLE IF NOT EXISTS request_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            chat_id INTEGER,
            query TEXT NOT NULL,
            success BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- System settings table (for emoji_map and general configurations)
        CREATE TABLE IF NOT EXISTS system_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Emoji registry table (scanned from source code)
        CREATE TABLE IF NOT EXISTS emoji_slots (
            token TEXT PRIMARY KEY,
            uses INTEGER DEFAULT 1,
            sample TEXT,
            locations TEXT,
            scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- Force join channels/groups table
        CREATE TABLE IF NOT EXISTS force_join_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_groups_added_by ON groups(added_by_user_id);
        CREATE INDEX IF NOT EXISTS idx_groups_status ON groups(bot_status, is_enabled);
        CREATE INDEX IF NOT EXISTS idx_cache_created ON track_cache(created_at);
        CREATE INDEX IF NOT EXISTS idx_logs_user ON request_logs(user_id, created_at);
        """
        await self._connection.executescript(schema)
        await self._connection.commit()

    async def close(self):
        if self._connection:
            await self._connection.close()
            self._connection = None
            logger.info("Database connection closed.")
