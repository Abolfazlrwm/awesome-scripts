import logging
from typing import List
from aiogram import Router
from aiogram.types import InlineQuery, InlineQueryResultAudio, InlineQueryResultArticle, InputTextMessageContent

from config.settings import Settings
from database.repository import Repository
from services.gfw_api import GFwMusicClient, GFwNotFoundError, GFwTimeoutError, GFwAPIError, MusicTrack
from services.force_join import check_user_subscriptions
from utils.helpers import build_audio_caption, escape_html

logger = logging.getLogger(__name__)

router = Router(name="inline_router")


@router.inline_query()
async def handle_inline_query(
    inline_query: InlineQuery,
    repo: Repository,
    gfw_client: GFwMusicClient,
    settings: Settings,
):
    """
    Handles inline queries from any chat:
    e.g. @GFwMusicBot Shadmehr
    Returns audio tracks directly in Telegram.
    """
    query = inline_query.query.strip()
    user_id = inline_query.from_user.id

    # 1. Check if user is blocked
    if await repo.is_user_blocked(user_id):
        await inline_query.answer(
            results=[],
            switch_pm_text="⛔ دسترسی شما به ربات مسدود شده است",
            switch_pm_parameter="blocked",
            cache_time=5,
            is_personal=True,
        )
        return

    # Check force join
    unjoined = await check_user_subscriptions(user_id, inline_query.bot, repo)
    if unjoined:
        await inline_query.answer(
            results=[],
            switch_pm_text="⚠️ ابتدا باید در کانال‌های ربات عضو شوید",
            switch_pm_parameter="force_join",
            cache_time=5,
            is_personal=True,
        )
        return

    # 2. If query is empty or too short
    if len(query) < 2:
        await inline_query.answer(
            results=[],
            switch_pm_text="🎵 نام آهنگ یا خواننده را تایپ کنید...",
            switch_pm_parameter="inline_search",
            cache_time=10,
            is_personal=True,
        )
        return

    # 3. Check cache or search GFw API
    tracks: List[MusicTrack] = []
    try:
        cached = await repo.get_cached_track(query, max_age_hours=settings.cache_ttl_hours)
        if cached:
            tracks = [
                MusicTrack(
                    id=cached.track_id,
                    title=cached.title,
                    artist=cached.artist,
                    duration=cached.duration,
                    file_name=cached.file_name,
                    mime_type=cached.mime_type,
                    download_url=cached.download_url,
                    stream_url=gfw_client.get_stream_url(cached.track_id),
                )
            ]
        else:
            tracks = await gfw_client.search(query)
            if tracks:
                from database.models import CachedTrackRecord
                first = tracks[0]
                await repo.save_cached_track(
                    query=query,
                    track=CachedTrackRecord(
                        query=query.strip().lower(),
                        track_id=first.id,
                        title=first.title,
                        artist=first.artist,
                        duration=first.duration,
                        file_name=first.file_name,
                        mime_type=first.mime_type,
                        download_url=first.download_url,
                        created_at="",
                    ),
                )
        await repo.log_request(user_id=user_id, chat_id=0, query=query, success=bool(tracks))
    except GFwNotFoundError:
        await repo.log_request(user_id=user_id, chat_id=0, query=query, success=False)
        await inline_query.answer(
            results=[],
            switch_pm_text=f"❌ آهنگی برای «{query[:20]}» یافت نشد",
            switch_pm_parameter="not_found",
            cache_time=30,
        )
        return
    except (GFwTimeoutError, GFwAPIError, Exception) as e:
        logger.error("Inline search error for query '%s': %s", query, e)
        await inline_query.answer(
            results=[],
            switch_pm_text="⚠️ خطا در ارتباط با سرور موزیک",
            switch_pm_parameter="api_error",
            cache_time=5,
        )
        return

    # 4. Build inline results
    results = []
    for idx, t in enumerate(tracks[:15]):
        caption = build_audio_caption(t, settings.bot_username)
        # We use stream_url directly; fallback to download_url if present
        audio_target_url = t.download_url if t.download_url else t.stream_url

        audio_res = InlineQueryResultAudio(
            id=f"{t.id}_{idx}",
            audio_url=audio_target_url,
            title=t.clean_title,
            performer=t.clean_artist,
            audio_duration=t.duration if t.duration > 0 else None,
            caption=caption,
            parse_mode="HTML",
        )
        results.append(audio_res)

    await inline_query.answer(
        results=results,
        cache_time=300,
        is_personal=False,
    )
