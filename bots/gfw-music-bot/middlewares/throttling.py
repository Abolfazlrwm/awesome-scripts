import time
import logging
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message

from config.settings import Settings

logger = logging.getLogger(__name__)


class ThrottlingMiddleware(BaseMiddleware):

    def __init__(self, settings: Settings):
        super().__init__()
        self.settings = settings
        self.user_timestamps: Dict[int, float] = {}
        self.user_warned: Dict[int, float] = {}
        self.group_timestamps: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not self.settings.rate_limiting_enabled:
            return await handler(event, data)

        if not isinstance(event, Message):
            return await handler(event, data)

        current_time = time.time()
        chat_id = event.chat.id
        user_id = event.from_user.id if event.from_user else 0

        # rate limit per user
        if event.chat.type == "private" and user_id:
            last_request = self.user_timestamps.get(user_id, 0.0)
            elapsed = current_time - last_request

            if elapsed < self.settings.rate_limit_delay:
                # User is flooding!
                last_warned = self.user_warned.get(user_id, 0.0)
                if current_time - last_warned > 3.0:
                    self.user_warned[user_id] = current_time
                    try:
                        await event.answer("<b>⚠️ لطفاً کمی صبور باشید و بین درخواست‌ها فاصله بگذارید.</b>", parse_mode="HTML")
                    except Exception:
                        pass
                logger.warning("Throttled user %d in private chat (elapsed: %.2fs)", user_id, elapsed)
                return

            self.user_timestamps[user_id] = current_time

        # cleanup old entries
        if len(self.user_timestamps) > 1000:
            cutoff = current_time - 60
            self.user_timestamps = {k: v for k, v in self.user_timestamps.items() if v > cutoff}
            self.user_warned = {k: v for k, v in self.user_warned.items() if v > cutoff}

        return await handler(event, data)
