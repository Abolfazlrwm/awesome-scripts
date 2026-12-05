import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, FSInputFile
from aiogram.enums import ChatMemberStatus

from config.settings import Settings
from database.repository import Repository
from database.models import CachedTrackRecord
from services.gfw_api import GFwMusicClient, GFwNotFoundError, GFwTimeoutError, GFwAPIError, GFwAuthError, MusicTrack
from services.audio_downloader import AudioDownloader, AudioDownloadError
from services.query_parser import MusicQueryParser
from utils.helpers import build_not_found_text, build_audio_caption, LoadingAnimation

logger = logging.getLogger(__name__)

router = Router(name="group_router")
router.message.filter(F.chat.type.in_({"group", "supergroup"}))

_group_music_timestamps: dict[int, float] = {}


async def delete_after_delay(message: Message, delay_seconds: int):
    if delay_seconds <= 0:
        return
    try:
        await asyncio.sleep(delay_seconds)
        await message.delete()
    except Exception as e:
        logger.debug("Failed to auto-delete message %s: %s", message.message_id, e)


async def is_user_chat_admin(message: Message) -> bool:
    try:
        member = await message.chat.get_member(message.from_user.id)
        return member.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]
    except Exception:
        return False


@router.message(F.text)
async def handle_group_message(
    message: Message,
    repo: Repository,
    gfw_client: GFwMusicClient,
    downloader: AudioDownloader,
    query_parser: MusicQueryParser,
    settings: Settings
):
    text = message.text
    chat_id = message.chat.id
    user_id = message.from_user.id if message.from_user else 0

    # check music intent
    parse_result = query_parser.parse_group_message(text)
    if not parse_result.is_music_request or not parse_result.query:
        # Normal conversation, do not react!
        return

    query = parse_result.query.strip()
    logger.info("Group [%s (%d)] Music Request: '%s' (Original: '%s')", message.chat.title, chat_id, query, text)

    # get or register group
    group = await repo.get_group(chat_id)
    if not group:
        # Group was not registered via my_chat_member (e.g. added before bot started)
        group = await repo.register_or_update_group(
            chat_id=chat_id,
            title=message.chat.title or "Group",
            username=message.chat.username,
            added_by_user_id=None,
            bot_status="member",
        )

    # If the bot is disabled in this group, do not process anything
    if not group.is_enabled:
        return

    # ignore replies to others
    if message.reply_to_message:
        replied_user = message.reply_to_message.from_user
        bot_info = await message.bot.get_me()
        if replied_user and replied_user.id != bot_info.id:
            # User is replying to another person or another bot in the group.
            # Do NOT intercept unless explicitly directed via slash command or @GFwMusicBot mention!
            mention_token = f"@{settings.bot_username.lower()}"
            if not (text.startswith("/") or mention_token in text.lower()):
                return

    # rate limit
    now = asyncio.get_event_loop().time()
    last_music_time = _group_music_timestamps.get(chat_id, 0.0)
    if now - last_music_time < settings.group_rate_limit_delay:
        logger.info("Throttled group %d music request (elapsed: %.2fs)", chat_id, now - last_music_time)
        return
    _group_music_timestamps[chat_id] = now

    # admin check
    group_settings = await repo.get_group_settings(chat_id)
    if group_settings.only_admins:
        is_admin = await is_user_chat_admin(message)
        if not is_admin:
            # Silently ignore non-admin requests when restricted
            logger.info("Ignoring request in group %d: user %d is not admin", chat_id, user_id)
            return

    # status message
    status_msg = await message.reply("<b>🔎 در حال جستجوی آهنگ...</b>", parse_mode="HTML")
    anim = LoadingAnimation(status_msg, base_text="<b>🔎 در حال جستجوی آهنگ</b>")
    anim.start()

    track: MusicTrack | None = None

    try:
        # check cache
        cached = await repo.get_cached_track(query, max_age_hours=settings.cache_ttl_hours)
        if cached:
            track = MusicTrack(
                id=cached.track_id,
                title=cached.title,
                artist=cached.artist,
                duration=cached.duration,
                file_name=cached.file_name,
                mime_type=cached.mime_type,
                download_url=cached.download_url,
                stream_url=gfw_client.get_stream_url(cached.track_id),
            )
            logger.info("Found cached track for group query '%s': %s", query, track.clean_title)
        else:
            try:
                tracks_list = await gfw_client.search(query)
                if tracks_list:
                    track = tracks_list[0]
            except GFwNotFoundError:
                await anim.stop()
                await repo.log_request(user_id=user_id, chat_id=chat_id, query=query, success=False)
                try:
                    await status_msg.edit_text(build_not_found_text(), parse_mode="HTML")
                    if group_settings.auto_delete_delay > 0:
                        asyncio.create_task(delete_after_delay(status_msg, group_settings.auto_delete_delay))
                except Exception:
                    pass
                return
            except (GFwAuthError, GFwTimeoutError, GFwAPIError) as e:
                await anim.stop()
                logger.error("API error in group %d for query '%s': %s", chat_id, query, e)
                try:
                    await status_msg.edit_text("<b>❌ متأسفانه جستجوی آهنگ با خطا مواجه شد.</b>", parse_mode="HTML")
                    if group_settings.auto_delete_delay > 0:
                        asyncio.create_task(delete_after_delay(status_msg, group_settings.auto_delete_delay))
                except Exception:
                    pass
                return
            except Exception as e:
                await anim.stop()
                logger.exception("Unexpected error in group search: %s", e)
                try:
                    await status_msg.delete()
                except Exception:
                    pass
                return

        if not track:
            await anim.stop()
            try:
                await status_msg.edit_text(build_not_found_text(), parse_mode="HTML")
                if group_settings.auto_delete_delay > 0:
                    asyncio.create_task(delete_after_delay(status_msg, group_settings.auto_delete_delay))
            except Exception:
                pass
            return

        # send audio
        try:
            caption = build_audio_caption(track, settings.bot_username)

            # fast path via file_id
            cached_file_id = await repo.get_track_file_id(track.id)
            if cached_file_id:
                logger.info("Instant delivery in group using cached telegram_file_id for track %s", track.id)
                await message.reply_audio(
                    audio=cached_file_id,
                    caption=caption,
                    title=track.clean_title,
                    performer=track.clean_artist,
                    duration=track.duration if track.duration > 0 else None,
                    parse_mode="HTML",
                )
            else:
                # download and cache file_id
                async with downloader.get_temp_file(track.stream_url, filename_hint=track.file_name) as temp_file_path:
                    audio_input = FSInputFile(temp_file_path, filename=track.file_name)
                    sent_msg = await message.reply_audio(
                        audio=audio_input,
                        caption=caption,
                        title=track.clean_title,
                        performer=track.clean_artist,
                        duration=track.duration if track.duration > 0 else None,
                        parse_mode="HTML",
                    )
                    if sent_msg and sent_msg.audio and sent_msg.audio.file_id:
                        await repo.save_track_file_id(track.id, sent_msg.audio.file_id)

            # cleanup status message
            await anim.stop()
            try:
                await status_msg.delete()
            except Exception:
                pass

            # save cache & log
            await repo.save_cached_track(
                query=query,
                track=CachedTrackRecord(
                    query=query.strip().lower(),
                    track_id=track.id,
                    title=track.title,
                    artist=track.artist,
                    duration=track.duration,
                    file_name=track.file_name,
                    mime_type=track.mime_type,
                    download_url=track.download_url,
                    created_at="",
                )
            )
            await repo.log_request(user_id=user_id, chat_id=chat_id, query=query, success=True)

        except AudioDownloadError as e:
            await anim.stop()
            logger.error("Download error in group %d: %s", chat_id, e)
            try:
                await status_msg.edit_text("<b>❌ خطا در دریافت فایل صوتی از سرور.</b>", parse_mode="HTML")
                if group_settings.auto_delete_delay > 0:
                    asyncio.create_task(delete_after_delay(status_msg, group_settings.auto_delete_delay))
            except Exception:
                pass
        except Exception as e:
            await anim.stop()
            logger.exception("Failed to send audio to group %d: %s", chat_id, e)
            try:
                await status_msg.delete()
            except Exception:
                pass
    finally:
        await anim.stop()
