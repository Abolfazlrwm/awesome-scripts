import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import CommandStart, Command

from config.settings import Settings
from database.repository import Repository
from services.gfw_api import GFwMusicClient, GFwNotFoundError, GFwTimeoutError, GFwAPIError, GFwAuthError, MusicTrack
from services.audio_downloader import AudioDownloader, AudioDownloadError
from services.query_parser import MusicQueryParser
from keyboards.inline import (
    get_start_keyboard,
    get_groups_list_keyboard,
    get_song_selection_keyboard,
    get_force_join_keyboard,
)
from services.force_join import check_user_subscriptions
from utils.helpers import (
    build_welcome_text,
    build_not_found_text,
    build_audio_caption,
    build_help_text,
    LoadingAnimation,
)

logger = logging.getLogger(__name__)

router = Router(name="private_router")
# Filter all messages to private chat only
router.message.filter(F.chat.type == "private")
router.callback_query.filter(F.message.chat.type == "private")


@router.message(CommandStart())
async def handle_start(
    message: Message,
    repo: Repository,
    settings: Settings
):
    """
    Handles /start command in private chat.
    Registers user and displays the welcome message and inline keyboard.
    """
    user = message.from_user
    user_name = None
    if user:
        if await repo.is_user_blocked(user.id):
            await message.answer("<b>⛔ دسترسی شما به ربات مسدود شده است.</b>", parse_mode="HTML")
            return
        user_name = user.first_name
        await repo.upsert_user(
            user_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
        )

        unjoined = await check_user_subscriptions(user.id, message.bot, repo)
        if unjoined:
            text = (
                "<b>⚠️ کاربر گرامی، جهت استفاده از ربات لطفاً ابتدا در کانال‌های زیر عضو شوید:</b>\n\n"
                "<b>پس از عضویت، روی دکمه «عضو شدم / بررسی عضویت» کلیک کنید.</b>"
            )
            await message.answer(text, reply_markup=get_force_join_keyboard(unjoined), parse_mode="HTML")
            return

    text = build_welcome_text(user_name)
    keyboard = get_start_keyboard(settings.bot_username)
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.message(Command("help", ignore_case=True))
async def handle_help(message: Message, settings: Settings):
    """
    Handles /help command in private chat.
    """
    text = build_help_text(settings.bot_username)
    keyboard = get_start_keyboard(settings.bot_username)
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "back_to_start")
async def cb_back_to_start(callback: CallbackQuery, settings: Settings):
    user_name = callback.from_user.first_name if callback.from_user else None
    text = build_welcome_text(user_name)
    keyboard = get_start_keyboard(settings.bot_username)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "bot_help")
async def cb_bot_help(callback: CallbackQuery, settings: Settings):
    text = build_help_text(settings.bot_username)
    keyboard = get_start_keyboard(settings.bot_username)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "cancel_search")
async def cb_cancel_search(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer("جستجو لغو شد.")


@router.callback_query(F.data == "check_force_join")
async def cb_check_force_join(callback: CallbackQuery, repo: Repository, settings: Settings):
    unjoined = await check_user_subscriptions(callback.from_user.id, callback.bot, repo)
    if unjoined:
        await callback.answer("❌ هنوز در تمام کانال‌ها عضو نشده‌اید!", show_alert=True)
        try:
            await callback.message.edit_reply_markup(reply_markup=get_force_join_keyboard(unjoined))
        except Exception:
            pass
        return

    await callback.answer("✅ عضویت شما با موفقیت تأیید شد!", show_alert=False)
    user_name = callback.from_user.first_name if callback.from_user else None
    text = build_welcome_text(user_name)
    keyboard = get_start_keyboard(settings.bot_username)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.message(F.text)
async def handle_private_search(
    message: Message,
    repo: Repository,
    gfw_client: GFwMusicClient,
    downloader: AudioDownloader,
    query_parser: MusicQueryParser,
    settings: Settings
):
    """
    Handles music search requests in private chat.
    """
    raw_query = message.text.strip()
    user_id = message.from_user.id if message.from_user else 0

    # Sanitize search query by stripping Persian filler prefixes (e.g. 'اهنگ', 'آهنگ', etc.)
    cleaned = query_parser.clean_query(raw_query)
    query = cleaned if len(cleaned) >= 2 else raw_query

    if user_id:
        if await repo.is_user_blocked(user_id):
            await message.answer("<b>⛔ دسترسی شما به ربات مسدود شده است.</b>", parse_mode="HTML")
            return

        unjoined = await check_user_subscriptions(user_id, message.bot, repo)
        if unjoined:
            text = (
                "<b>⚠️ کاربر گرامی، جهت استفاده از ربات لطفاً ابتدا در کانال‌های زیر عضو شوید:</b>\n\n"
                "<b>پس از عضویت، روی دکمه «عضو شدم / بررسی عضویت» کلیک کنید.</b>"
            )
            await message.answer(text, reply_markup=get_force_join_keyboard(unjoined), parse_mode="HTML")
            return

    # Ignore slash commands not caught earlier
    if query.startswith("/"):
        return

    # Check length
    if len(query) < 2:
        await message.answer(
            "<b>🎵 عبارت جستجو کوتاه است!</b>\n<b>لطفاً حداقل ۲ حرف وارد کنید.</b>",
            parse_mode="HTML"
        )
        return

    # 1. Send temporary search status message with animated dots
    status_msg = await message.answer("<b>🔎 در حال جستجوی آهنگ...</b>", parse_mode="HTML")
    anim = LoadingAnimation(status_msg, base_text="<b>🔎 در حال جستجوی آهنگ</b>")
    anim.start()

    track: MusicTrack | None = None
    tracks_list: list[MusicTrack] = []

    try:
        # 2. Check SQLite cache first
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
            logger.info("Retrieved track from database cache for query: '%s'", query)
        else:
            try:
                tracks_list = await gfw_client.search(query)
                if len(tracks_list) == 1:
                    track = tracks_list[0]
                elif len(tracks_list) > 1:
                    await anim.stop()
                    # If multiple tracks returned, allow selection
                    tracks_data = [
                        {"id": t.id, "title": t.title, "artist": t.artist}
                        for t in tracks_list
                    ]
                    await status_msg.edit_text(
                        f"<b>🎵 چند آهنگ برای «{query}» یافت شد:</b>\n<b>لطفاً آهنگ مورد نظر خود را انتخاب کنید:</b>",
                        reply_markup=get_song_selection_keyboard(tracks_data),
                        parse_mode="HTML"
                    )
                    return
            except GFwNotFoundError:
                await anim.stop()
                await repo.log_request(user_id=user_id, chat_id=message.chat.id, query=query, success=False)
                await status_msg.edit_text(build_not_found_text(), parse_mode="HTML")
                return
            except GFwAuthError:
                await anim.stop()
                logger.error("API Auth Error encountered!")
                await status_msg.edit_text(
                    "<b>⚠️ متأسفانه اتصال به وب‌سرویس موزیک با خطا مواجه شد. لطفاً به پشتیبانی اطلاع دهید.</b>",
                    parse_mode="HTML"
                )
                return
            except GFwTimeoutError:
                await anim.stop()
                await status_msg.edit_text(
                    "<b>⏱ متأسفانه سرور جستجوی موزیک پاسخی نداد. لطفاً لحظاتی دیگر تلاش کنید.</b>",
                    parse_mode="HTML"
                )
                return
            except GFwAPIError as e:
                await anim.stop()
                logger.error("GFw API Error: %s", e)
                await status_msg.edit_text(
                    "<b>❌ خطایی در جستجوی آهنگ رخ داد. لطفاً دوباره تلاش کنید.</b>",
                    parse_mode="HTML"
                )
                return
            except Exception as e:
                await anim.stop()
                logger.exception("Unexpected error in private search: %s", e)
                await status_msg.edit_text(
                    "<b>❌ متأسفانه مشکلی پیش آمد. لطفاً مجدداً امتحان کنید.</b>",
                    parse_mode="HTML"
                )
                return

        if not track:
            await anim.stop()
            await status_msg.edit_text(build_not_found_text(), parse_mode="HTML")
            return

        # 3. Send audio (fast path with cached file_id, or download streaming)
        try:
            caption = build_audio_caption(track, settings.bot_username)

            # FAST PATH: Instant delivery if telegram_file_id is cached
            cached_file_id = await repo.get_track_file_id(track.id)
            if cached_file_id:
                logger.info("Instant delivery using cached telegram_file_id for track %s", track.id)
                await message.answer_audio(
                    audio=cached_file_id,
                    caption=caption,
                    title=track.clean_title,
                    performer=track.clean_artist,
                    duration=track.duration if track.duration > 0 else None,
                    parse_mode="HTML",
                )
            else:
                # FIRST-TIME DOWNLOAD: stream and save telegram_file_id
                async with downloader.get_temp_file(track.stream_url, filename_hint=track.file_name) as temp_file_path:
                    audio_input = FSInputFile(temp_file_path, filename=track.file_name)
                    sent_msg = await message.answer_audio(
                        audio=audio_input,
                        caption=caption,
                        title=track.clean_title,
                        performer=track.clean_artist,
                        duration=track.duration if track.duration > 0 else None,
                        parse_mode="HTML",
                    )
                    if sent_msg and sent_msg.audio and sent_msg.audio.file_id:
                        await repo.save_track_file_id(track.id, sent_msg.audio.file_id)

            # 4. Stop animation and delete temporary status message
            await anim.stop()
            try:
                await status_msg.delete()
            except Exception:
                pass

            # 5. Save to cache & audit log
            from database.models import CachedTrackRecord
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
            await repo.log_request(user_id=user_id, chat_id=message.chat.id, query=query, success=True)

        except AudioDownloadError as e:
            await anim.stop()
            logger.error("Failed to download/stream audio: %s", e)
            await status_msg.edit_text(
                "<b>❌ خطا در دریافت فایل صوتی از سرور. لطفاً مجدداً تلاش کنید.</b>",
                parse_mode="HTML"
            )
        except Exception as e:
            await anim.stop()
            logger.exception("Failed to send audio to user: %s", e)
            await status_msg.edit_text(
                "<b>❌ خطا در ارسال فایل صوتی. لطفاً بعداً تلاش کنید.</b>",
                parse_mode="HTML"
            )
    finally:
        await anim.stop()


@router.callback_query(F.data.startswith("select_track:"))
async def handle_track_selected(
    callback: CallbackQuery,
    repo: Repository,
    gfw_client: GFwMusicClient,
    downloader: AudioDownloader,
    settings: Settings
):
    """
    Handles user clicking on a specific track from search results.
    """
    track_id = callback.data.split(":", 1)[1]
    stream_url = gfw_client.get_stream_url(track_id)

    await callback.message.edit_text("<b>⏳ در حال دریافت و ارسال فایل آهنگ...</b>", parse_mode="HTML")

    try:
        dummy_track = MusicTrack(
            id=track_id,
            title="آهنگ انتخابی",
            artist="GFw Music",
            duration=0,
            file_name=f"{track_id}.mp3",
            mime_type="audio/mpeg",
            download_url=None,
            stream_url=stream_url,
        )

        async with downloader.get_temp_file(stream_url, filename_hint=f"{track_id}.mp3") as temp_file_path:
            audio_input = FSInputFile(temp_file_path, filename=f"{track_id}.mp3")
            caption = build_audio_caption(dummy_track, settings.bot_username)
            await callback.message.answer_audio(
                audio=audio_input,
                caption=caption,
                parse_mode="HTML"
            )

        await callback.message.delete()
        await callback.answer()
    except Exception as e:
        logger.exception("Error handling selected track: %s", e)
        await callback.message.edit_text("<b>❌ خطا در دریافت این آهنگ.</b>", parse_mode="HTML")
        await callback.answer("خطا در دریافت آهنگ", show_alert=True)
