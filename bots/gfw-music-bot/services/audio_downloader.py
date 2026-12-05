import asyncio
import os
import uuid
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional
import aiohttp
import aiofiles

from config.settings import Settings

logger = logging.getLogger(__name__)


class AudioDownloadError(Exception):
    pass


class AudioDownloader:

    def __init__(self, settings: Settings, session: Optional[aiohttp.ClientSession] = None):
        self.settings = settings
        self.temp_dir = os.path.abspath(settings.temp_dir)
        self.semaphore = asyncio.Semaphore(settings.max_concurrent_downloads)
        self._session = session
        self._own_session = session is None
        self._ensure_temp_dir()

    def _ensure_temp_dir(self):
        os.makedirs(self.temp_dir, exist_ok=True)

    async def get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=60, sock_read=30)
            self._session = aiohttp.ClientSession(
                timeout=timeout,
                headers={"User-Agent": "GFwMusicBot/1.0"}
            )
        return self._session

    def cleanup_all_temp_files(self):
        try:
            if not os.path.exists(self.temp_dir):
                return
            for fname in os.listdir(self.temp_dir):
                fpath = os.path.join(self.temp_dir, fname)
                if os.path.isfile(fpath):
                    try:
                        os.unlink(fpath)
                    except Exception as e:
                        logger.warning("Could not delete lingering temp file %s: %s", fpath, e)
            logger.info("Temporary audio cache cleaned up.")
        except Exception as e:
            logger.warning("Error cleaning temp directory: %s", e)

    @asynccontextmanager
    async def get_temp_file(self, stream_url: str, filename_hint: str = "track.mp3") -> AsyncGenerator[str, None]:
        async with self.semaphore:
            safe_ext = ".mp3"
            if "." in filename_hint:
                ext = os.path.splitext(filename_hint)[1].lower()
                if ext in [".mp3", ".m4a", ".ogg", ".wav", ".flac"]:
                    safe_ext = ext

            unique_filename = f"track_{uuid.uuid4().hex[:12]}{safe_ext}"
            temp_file_path = os.path.join(self.temp_dir, unique_filename)

            logger.info("Streaming audio from %s to temp file: %s", stream_url, unique_filename)
            session = await self.get_session()

            try:
                async with session.get(stream_url) as resp:
                    if resp.status not in (200, 206):
                        raise AudioDownloadError(f"خطای دانلود از سرور موزیک: وضعیت {resp.status}")

                    total_bytes = 0
                    async with aiofiles.open(temp_file_path, "wb") as f:
                        async for chunk in resp.content.iter_chunked(64 * 1024):
                            if chunk:
                                await f.write(chunk)
                                total_bytes += len(chunk)

                    if total_bytes == 0:
                        raise AudioDownloadError("فایل دریافتی خالی بود.")

                    logger.info("Successfully downloaded track (%d bytes) to %s", total_bytes, unique_filename)

                # Yield file path to caller for Telegram upload
                yield temp_file_path

            except asyncio.TimeoutError:
                logger.error("Timeout streaming audio from %s", stream_url)
                raise AudioDownloadError("زمان دانلود فایل صوتی به پایان رسید.")
            except aiohttp.ClientError as e:
                logger.error("Network error streaming audio from %s: %s", stream_url, e)
                raise AudioDownloadError(f"خطای شبکه در دریافت فایل صوتی: {e}")
            finally:
                # Guaranteed cleanup: delete temporary file from disk
                if os.path.exists(temp_file_path):
                    try:
                        os.unlink(temp_file_path)
                        logger.info("Deleted temporary file: %s", unique_filename)
                    except Exception as e:
                        logger.error("Failed to delete temp file %s: %s", temp_file_path, e)

    async def close(self):
        if self._own_session and self._session and not self._session.closed:
            await self._session.close()
            logger.info("AudioDownloader session closed.")
