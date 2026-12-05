import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config.settings import get_settings
from database.database import Database
from database.repository import Repository
from services.gfw_api import GFwMusicClient
from services.audio_downloader import AudioDownloader
from services.query_parser import MusicQueryParser
from middlewares.db import DependencyInjectionMiddleware
from middlewares.throttling import ThrottlingMiddleware
from handlers import (
    private_router,
    group_router,
    group_admin_router,
    events_router,
    admin_router,
    inline_router,
)
from utils.logger import setup_logger
from utils.emojis import init_emojis, scan_and_store, AiogramEmojiMiddleware

logger = logging.getLogger(__name__)


async def main():
    settings = get_settings()

    setup_logger(
        bot_token=settings.bot_token,
        api_key=settings.gfw_api_key,
        log_level=logging.INFO,
    )

    logger.info("Starting %s by %s...", settings.bot_username, settings.developer_team)

    db = Database(settings.database_path)
    db_conn = await db.connect()
    repo = Repository(db_conn)

    emoji_manager = init_emojis(repo)
    await emoji_manager.load_map()

    gfw_client = GFwMusicClient(settings)
    downloader = AudioDownloader(settings)
    query_parser = MusicQueryParser(bot_username=settings.bot_username)

    downloader.cleanup_all_temp_files()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    bot.session.middleware(AiogramEmojiMiddleware())

    dp = Dispatcher()

    di_middleware = DependencyInjectionMiddleware(
        repo=repo,
        gfw_client=gfw_client,
        downloader=downloader,
        query_parser=query_parser,
        settings=settings,
    )
    dp.message.outer_middleware(di_middleware)
    dp.callback_query.outer_middleware(di_middleware)
    dp.my_chat_member.outer_middleware(di_middleware)
    dp.inline_query.outer_middleware(di_middleware)

    dp.message.middleware(ThrottlingMiddleware(settings))

    dp.include_router(events_router)
    dp.include_router(admin_router)
    dp.include_router(group_admin_router)
    dp.include_router(private_router)
    dp.include_router(group_router)
    dp.include_router(inline_router)

    async def on_startup():
        try:
            bot_info = await bot.get_me()
            logger.info("Bot authenticated: @%s (ID: %d)", bot_info.username, bot_info.id)
            if bot_info.username:
                settings.bot_username = bot_info.username
        except Exception as e:
            logger.error("Auth error: %s", e)

        asyncio.create_task(scan_and_store(repo))

    async def on_shutdown():
        logger.info("Shutting down bot...")
        await gfw_client.close()
        await downloader.close()
        await db.close()
        downloader.cleanup_all_temp_files()
        logger.info("Cleanup done.")

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
    except Exception as e:
        logger.warning("Could not delete webhook: %s", e)

    logger.info("Bot is polling...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await on_shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Stopped.")
