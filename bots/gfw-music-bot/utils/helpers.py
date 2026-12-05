import html
import asyncio
from typing import Optional
from aiogram.types import Message
from aiogram.exceptions import TelegramRetryAfter, TelegramBadRequest
from services.gfw_api import MusicTrack


def escape_html(text: Optional[str]) -> str:
    """Escapes HTML special characters safely."""
    if not text:
        return ""
    return html.escape(str(text))


def format_duration(seconds: Optional[int]) -> str:
    """Formats duration seconds into mm:ss format."""
    if not seconds or seconds <= 0:
        return ""
    mins = seconds // 60
    secs = seconds % 60
    return f"{mins:02d}:{secs:02d}"


def build_welcome_text(user_name: Optional[str] = None) -> str:
    """Generates the official welcome message for private chat."""
    safe_name = f" {escape_html(user_name)}" if user_name else ""
    return (
        f"<b>👋 سلام{safe_name} عزیز، به GFw Music خوش اومدی!\n\n"
        "🔎 نام آهنگ یا خواننده مورد نظرت رو بفرست تا در سریع‌ترین زمان برات پیدا و ارسال کنم.\n"
        "➕ همچنین می‌تونی من رو به گروه‌هات اضافه کنی تا آهنگ‌های درخواستی اعضا رو همون‌جا دریافت کنی.</b>"
    )


def build_not_found_text() -> str:
    """Generates the official message when no music is found."""
    return (
        "<b>🎵 آهنگی پیدا نشد!</b>\n\n"
        "لطفاً نام آهنگ یا خواننده را بررسی کنید و دوباره تلاش کنید."
    )


def build_audio_caption(track: MusicTrack, bot_username: str) -> str:
    """
    Builds the clean, minimal audio message caption.
    """
    safe_title = escape_html(track.clean_title)
    safe_artist = escape_html(track.clean_artist)
    username = bot_username.lstrip("@")

    caption = (
        f"<b>🎵 {safe_title}</b>\n\n"
        f"🎤 خواننده: {safe_artist}\n\n"
        f"🤖 @{username}"
    )
    return caption


def build_help_text(bot_username: str) -> str:
    """Builds the help guide message."""
    username = bot_username.lstrip("@")
    return (
        f"<b>📖 راهنمای استفاده از ربات GFw Music (@{username})</b>\n\n"
        "<b>در گفتگوی خصوصی (پیوی):</b>\n"
        "• کافیست نام آهنگ، خواننده یا بخشی از متن آن را تایپ و ارسال کنید.\n"
        "• فایل صوتی آهنگ در سریع‌ترین زمان ممکن برای شما ارسال می‌شود.\n\n"
        "<b>در گروه‌های تلگرام:</b>\n"
        "۱. با زدن دکمه <b>«افزودن ربات به گروه»</b> ربات را به گروه خود اضافه کنید.\n"
        "۲. با عباراتی مانند:\n"
        "   - <i>آهنگ پرواز</i>\n"
        "   - <i>آهنگ امیر تتلو</i>\n"
        "   - <i>پرواز امیر تتلو</i>\n"
        "   - <i>یه آهنگ شاد بفرست</i>\n"
        "   یا با منشن کردن ربات آهنگ مورد نظر خود را درخواست دهید.\n\n"
        "👥 برای مدیریت گروه‌های خود می‌توانید از دستور /groups استفاده کنید."
    )


class LoadingAnimation:
    """
    Animates dots on the search status message while music is being fetched:
    '🔎 در حال جستجوی آهنگ.' -> '..' -> '...' -> ''
    Safely respects Telegram flood rate limits and cancellation.
    """

    def __init__(self, message: Message, base_text: str = "🔎 در حال جستجوی آهنگ", interval: float = 1.2):
        self.message = message
        self.base_text = base_text
        self.interval = interval
        self._task: asyncio.Task | None = None
        self._running = False

    async def _animate(self):
        # 1 dot, 2 dots, 3 dots, 0 dots (cycles repeatedly)
        dots = [".", "..", "...", ""]
        idx = 0
        while self._running:
            try:
                await asyncio.sleep(self.interval)
                if not self._running:
                    break
                dot_str = dots[idx % len(dots)]
                idx += 1
                clean_base = self.base_text.replace("<b>", "").replace("</b>", "")
                await self.message.edit_text(f"<b>{clean_base}{dot_str}</b>", parse_mode="HTML")
            except asyncio.CancelledError:
                break
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after + 0.5)
            except TelegramBadRequest:
                # Message text was not modified or already deleted
                pass
            except Exception:
                break

    def start(self):
        self._running = True
        self._task = asyncio.create_task(self._animate())

    async def stop(self):
        self._running = False
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
