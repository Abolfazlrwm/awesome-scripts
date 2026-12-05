from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from config.settings import Settings
from database.repository import Repository
from services.gfw_api import GFwMusicClient
from services.audio_downloader import AudioDownloader
from services.query_parser import MusicQueryParser


class DependencyInjectionMiddleware(BaseMiddleware):

    def __init__(
        self,
        repo: Repository,
        gfw_client: GFwMusicClient,
        downloader: AudioDownloader,
        query_parser: MusicQueryParser,
        settings: Settings,
    ):
        super().__init__()
        self.repo = repo
        self.gfw_client = gfw_client
        self.downloader = downloader
        self.query_parser = query_parser
        self.settings = settings

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        data["repo"] = self.repo
        data["gfw_client"] = self.gfw_client
        data["downloader"] = self.downloader
        data["query_parser"] = self.query_parser
        data["settings"] = self.settings
        return await handler(event, data)
