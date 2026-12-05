import asyncio
import os
import re
from dataclasses import dataclass
from typing import List, Optional
import aiohttp
import logging

from config.settings import Settings

logger = logging.getLogger(__name__)


class GFwAPIError(Exception):
    pass


class GFwAuthError(GFwAPIError):
    pass


class GFwNotFoundError(GFwAPIError):
    pass


class GFwTimeoutError(GFwAPIError):
    pass


@dataclass
class MusicTrack:
    id: str
    title: str
    artist: str
    duration: int
    file_name: str
    mime_type: str
    download_url: Optional[str]
    stream_url: str

    @property
    def clean_title(self) -> str:
        return self.title.strip() if self.title else "Unknown Title"

    @property
    def clean_artist(self) -> str:
        return self.artist.strip() if self.artist else "Unknown Artist"

    @property
    def formatted_duration(self) -> str:
        if not self.duration or self.duration <= 0:
            return ""
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes:02d}:{seconds:02d}"


def mask_sensitive_url(url: str, key_to_mask: str) -> str:
    if not key_to_mask:
        return url
    return url.replace(key_to_mask, "******")


class GFwMusicClient:

    def __init__(self, settings: Settings, session: Optional[aiohttp.ClientSession] = None):
        self.base_url = settings.gfw_api_base_url.rstrip("/")
        self.api_key = settings.gfw_api_key
        self.timeout = aiohttp.ClientTimeout(total=settings.api_timeout)
        self._session = session
        self._own_session = session is None

    async def get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            headers = {
                "User-Agent": "GFwMusicBot/1.0 (+https://t.me/GFwMusicBot)",
                "Accept": "application/json",
            }
            self._session = aiohttp.ClientSession(
                timeout=self.timeout,
                headers=headers
            )
        return self._session

    def get_stream_url(self, track_id: str) -> str:
        return f"{self.base_url}/music/stream/{track_id}"

    async def search(self, query: str) -> List[MusicTrack]:
        clean_q = query.strip()
        if len(clean_q) < 2:
            raise GFwNotFoundError("عبارت جستجو باید حداقل ۲ حرف باشد.")

        session = await self.get_session()
        url = f"{self.base_url}/music/search"
        params = {
            "q": clean_q,
            "api_key": self.api_key
        }

        masked_log_url = f"{url}?q={clean_q}&api_key=******"
        logger.info("Sending GFw Music API search request: %s", masked_log_url)

        max_attempts = 2
        for attempt in range(1, max_attempts + 1):
            try:
                async with session.get(url, params=params) as resp:
                    status_code = resp.status
                    try:
                        data = await resp.json(content_type=None)
                    except Exception:
                        raw_text = await resp.text()
                        logger.error("Failed to parse JSON from GFw API. Status: %s, Body: %s", status_code, raw_text[:200])
                        raise GFwAPIError(f"پاسخ نامعتبر از سرور موزیک (کد {status_code})")

                    # Handle HTTP errors
                    if status_code == 401:
                        logger.error("GFw API License authentication failed (401)")
                        raise GFwAuthError("کلید لایسنس API نامعتبر است یا منقضی شده است.")
                    elif status_code == 404:
                        raise GFwNotFoundError("آهنگی با این مشخصات یافت نشد.")
                    elif status_code == 422:
                        raise GFwNotFoundError("عبارت جستجو معتبر نیست.")
                    elif status_code != 200:
                        logger.error("GFw API error status %s: %s", status_code, data)
                        raise GFwAPIError(f"خطای سرویس موزیک: {status_code}")

                    # Process 200 responses
                    api_status = data.get("status")
                    if api_status == "not_found":
                        raise GFwNotFoundError("آهنگی پیدا نشد.")

                    tracks: List[MusicTrack] = []

                    # Handle multiple tracks if present
                    if "tracks" in data and isinstance(data["tracks"], list):
                        for item in data["tracks"]:
                            t = self._parse_track_item(item)
                            if t:
                                tracks.append(t)

                    # Handle single track if present
                    elif "track" in data and isinstance(data["track"], dict):
                        t = self._parse_track_item(data["track"])
                        if t:
                            tracks.append(t)

                    if not tracks:
                        raise GFwNotFoundError("آهنگی برای این عبارت پیدا نشد.")

                    logger.info("Found %d track(s) for query '%s'", len(tracks), clean_q)
                    return tracks

            except asyncio.TimeoutError:
                if attempt < max_attempts:
                    logger.warning("GFw API search timed out for query '%s' on attempt %d. Retrying...", clean_q, attempt)
                    await asyncio.sleep(1.0)
                    continue
                logger.warning("GFw API search timed out for query '%s' after %d attempts", clean_q, max_attempts)
                raise GFwTimeoutError("زمان پاسخدهی سرور جستجوی موزیک به پایان رسید.")
            except aiohttp.ClientError as e:
                if attempt < max_attempts:
                    logger.warning("GFw API network error on attempt %d: %s. Retrying...", attempt, e)
                    await asyncio.sleep(1.0)
                    continue
                logger.error("Network error connecting to GFw API: %s", str(e))
                raise GFwAPIError("خطا در برقراری ارتباط با سرور جستجوی موزیک.")

    def _parse_track_item(self, item: dict) -> Optional[MusicTrack]:
        track_id = item.get("id")
        if not track_id:
            return None

        title = item.get("title") or "Unknown"
        artist = item.get("artist") or "Unknown"
        duration = int(item.get("duration") or 0)
        file_name = item.get("file_name") or f"{title}.mp3"
        mime_type = item.get("mime_type") or "audio/mpeg"
        download_url = item.get("download_url") or None
        stream_url = self.get_stream_url(track_id)

        return MusicTrack(
            id=str(track_id),
            title=str(title),
            artist=str(artist),
            duration=duration,
            file_name=str(file_name),
            mime_type=str(mime_type),
            download_url=download_url,
            stream_url=stream_url,
        )

    async def close(self):
        if self._own_session and self._session and not self._session.closed:
            await self._session.close()
            logger.info("GFwMusicClient HTTP session closed.")
