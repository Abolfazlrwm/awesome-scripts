from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    bot_token: str
    gfw_api_base_url: str = "https://api.gfwdev.ir"
    gfw_api_key: str
    gfw_stream_url_template: str = "{base_url}/music/stream/{track_id}"
    api_timeout: int = 45

    database_path: str = "data/gfw_music.db"
    temp_dir: str = "data/temp"
    cache_ttl_hours: int = 24

    rate_limiting_enabled: bool = True
    rate_limit_delay: float = 1.5
    group_rate_limit_delay: float = 3.0
    max_concurrent_downloads: int = 5

    bot_username: str = "GFwMusicBot"
    developer_team: str = "GFw Team"
    admin_ids_raw: str = Field(default="", alias="ADMIN_IDS")

    @field_validator("gfw_api_base_url")
    @classmethod
    def clean_base_url(cls, v: str) -> str:
        return v.rstrip("/")

    @property
    def admin_ids(self) -> List[int]:
        if not self.admin_ids_raw:
            return []
        ids = []
        for x in self.admin_ids_raw.split(","):
            x = x.strip()
            if x.isdigit():
                ids.append(int(x))
        return ids


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
