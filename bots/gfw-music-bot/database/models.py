from dataclasses import dataclass
from typing import Optional


@dataclass
class UserRecord:
    user_id: int
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    is_blocked: bool
    created_at: str
    updated_at: str


@dataclass
class GroupRecord:
    chat_id: int
    title: str
    username: Optional[str]
    added_by_user_id: Optional[int]
    is_enabled: bool
    bot_status: str  # 'member', 'administrator', 'left', 'kicked'
    created_at: str
    updated_at: str


@dataclass
class GroupSettingsRecord:
    chat_id: int
    auto_delete_delay: int  # in seconds, e.g. 15s to auto delete not found/errors, 0 to disable
    only_admins: bool  # True if only group admins can request music
    show_lyrics_button: bool  # Feature toggle
    created_at: str


@dataclass
class CachedTrackRecord:
    query: str
    track_id: str
    title: str
    artist: str
    duration: int
    file_name: str
    mime_type: str
    download_url: Optional[str]
    created_at: str
    telegram_file_id: Optional[str] = None


@dataclass
class ForceJoinChannelRecord:
    id: int
    channel_id: str
    title: str
    link: str
    is_active: bool
    created_at: str
