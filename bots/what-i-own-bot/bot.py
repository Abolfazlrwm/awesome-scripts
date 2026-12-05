#!/usr/bin/env python3
"""
From-scratch replica of @WhatIOwnBot ("What Chats Do I Own?").

Built only from the exploration snapshot in SNAPSHOT.md (2026-11-13).

How the original works — and this replica too:
  The whole bot is Telegram's native "request chat" feature (Bot API
  KeyboardButtonRequestChat). /start sends one welcome text plus a reply
  keyboard with 4 request-chat buttons. When a button is tapped, the user's
  own Telegram CLIENT filters their chats locally (channel/group x
  admin/owner, including chats they already left) and shows a picker.
  Picking a chat sends the bot a `chat_shared` service message; the bot
  then sends back the chat's name (as a clickable link when it has a
  public username), exactly as the welcome text promises.

  The bot never enumerates anyone's chats itself — that is done by the
  client — so there is no database, no admin panel and nothing else.

Faithful behaviours copied from the snapshot:
  * /start is the ONLY command/input with a text reply.
  * Random text, /help, /settings ... get NO reply (the original is silent).
  * No inline buttons anywhere; reply keyboard only, 4 buttons, 1 per row.

One documented deviation:
  * In the 2026-11-13 Web exploration the original did NOT answer any of
    the 4 shared chats (its chat_shared handler appeared broken in that
    session). This replica implements the promised behaviour: on
    chat_shared it sends the chat's name/link. See REPORT.md.

Token: read from the BOT_TOKEN environment variable only. Never hardcode it.
Run:   BOT_TOKEN=... python3 bot.py
"""

import asyncio
import html
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    ChatAdministratorRights,
    KeyboardButton,
    KeyboardButtonRequestChat,
    Message,
    ReplyKeyboardMarkup,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("whatiown-replica")

# ---------------------------------------------------------------------------
# Texts — verbatim from the snapshot (SNAPSHOT.md)
# ---------------------------------------------------------------------------

WELCOME_TEXT = (
    "The bot helps you view channels and groups where you are the owner or an administrator, "
    "even if you have already left them. \n"
    "Learn more: https://tginfo.me/how-to-find-my-chats-en. \n"
    "\n"
    "1. Select the chat type (channel or group) using the buttons. \n"
    "\n"
    "2. Click on the desired chat — the bot will send its name.\n"
    "\n"
    "3. Click on the name to open the chat.\n"
    "\n"
    "If the chat doesn't open, it means the Telegram server is unable to display it, "
    "and returning to it won't be possible.\n"
    "\n"
    "The bot was created as part of the @tginfo project."
)

# BotFather "about" text shown in the original's profile ("What can this bot do?").
BOT_ABOUT_TEXT = (
    "The bot helps you view channels and groups where you are the owner or an administrator, "
    "even if you have already left them. The bot was created as part of the @tginfoen project."
)

BTN_ADMIN_CHANNELS = "List of channels where I am an admin"
BTN_ADMIN_GROUPS = "List of group chats where I am an admin"
BTN_MY_CHANNELS = "List of my channels"
BTN_MY_GROUPS = "List of my group chats"

# Request IDs — echoed back in the ChatShared object. Unique per button.
REQ_ADMIN_CHANNELS = 1
REQ_ADMIN_GROUPS = 2
REQ_MY_CHANNELS = 3
REQ_MY_GROUPS = 4

# "Any administrator" filter: the rights object is present (so the client only
# offers chats where the user IS an administrator) but every specific right is
# False, so no particular permission is required beyond being an admin.
# This matches the pickers seen in the snapshot ("You must be the administrator…"
# with no narrower restriction).
ANY_ADMIN_RIGHTS = ChatAdministratorRights(
    is_anonymous=False,
    can_manage_chat=False,
    can_delete_messages=False,
    can_manage_video_chats=False,
    can_restrict_members=False,
    can_promote_members=False,
    can_change_info=False,
    can_invite_users=False,
    can_post_stories=False,
    can_edit_stories=False,
    can_delete_stories=False,
    can_post_messages=False,
    can_edit_messages=False,
    can_pin_messages=False,
    can_manage_topics=False,
    can_send_welcome_messages=False,
)


def _request_chat(request_id: int, *, is_channel: bool, admin: bool = False,
                  created: bool = False) -> KeyboardButtonRequestChat:
    """Build one request-chat spec.

    request_title / request_username are asked for so the client sends the
    chat's name and username inside ChatShared — that is what lets the bot
    "send its name" afterwards, even for a chat the bot has never seen and
    the user has already left.
    """
    return KeyboardButtonRequestChat(
        request_id=request_id,
        chat_is_channel=is_channel,
        chat_is_created=True if created else None,
        user_administrator_rights=ANY_ADMIN_RIGHTS if admin else None,
        request_title=True,
        request_username=True,
        request_photo=True,
    )


def main_keyboard() -> ReplyKeyboardMarkup:
    """The original's only keyboard: 4 request-chat buttons, one per row."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(
                text=BTN_ADMIN_CHANNELS,
                request_chat=_request_chat(REQ_ADMIN_CHANNELS, is_channel=True, admin=True),
            )],
            [KeyboardButton(
                text=BTN_ADMIN_GROUPS,
                request_chat=_request_chat(REQ_ADMIN_GROUPS, is_channel=False, admin=True),
            )],
            [KeyboardButton(
                text=BTN_MY_CHANNELS,
                request_chat=_request_chat(REQ_MY_CHANNELS, is_channel=True, created=True),
            )],
            [KeyboardButton(
                text=BTN_MY_GROUPS,
                request_chat=_request_chat(REQ_MY_GROUPS, is_channel=False, created=True),
            )],
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
    )


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------

dp = Dispatcher()


@dp.message(CommandStart())
async def on_start(message: Message) -> None:
    # The original shows the link preview for the tginfo.me article,
    # so web-page preview stays enabled (default).
    await message.answer(WELCOME_TEXT, reply_markup=main_keyboard())


@dp.message(F.chat_shared)
async def on_chat_shared(message: Message, bot: Bot) -> None:
    """User picked a chat in one of the pickers.

    Promised behaviour (welcome steps 2-3): send the chat's name; clicking
    the name opens the chat. With a public username the name is linked to
    https://t.me/<username>. Without one, the plain name is sent — a bot
    cannot mint an openable link for a private chat it is not a member of.
    """
    shared = message.chat_shared
    title = (shared.title or "").strip() if shared else ""
    username = (shared.username or "").strip() if shared else ""

    # Fill gaps from getChat when the client did not send title/username
    # (older clients). Works for public chats; silently skipped otherwise.
    if shared and (not title or not username):
        try:
            chat = await bot.get_chat(shared.chat_id)
            title = title or (chat.title or "")
            username = username or (chat.username or "")
        except Exception as exc:  # bot not a member / private chat / etc.
            log.info("getChat(%s) unavailable: %s", shared.chat_id, exc)

    if username:
        name = html.escape(title or username)
        await message.answer(
            f'<a href="https://t.me/{html.escape(username)}">{name}</a>',
            parse_mode="HTML",
        )
    elif title:
        await message.answer(title)
    else:
        # Nothing usable arrived and getChat could not help: stay silent
        # rather than inventing a name (same failure mode the original
        # showed in the Web session — see REPORT.md).
        log.warning("chat_shared without title/username for chat_id=%s",
                    shared.chat_id if shared else None)


# Everything else — plain text, /help, /settings, stickers, ... — has NO
# handler on purpose: the original bot does not reply to any of it.


async def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("BOT_TOKEN environment variable is not set.")
    bot = Bot(token=token)
    me = await bot.get_me()
    log.info("Starting replica as @%s (id %s)", me.username, me.id)
    await bot.delete_webhook(drop_pending_updates=False)
    await dp.start_polling(bot, allowed_updates=["message"])


if __name__ == "__main__":
    asyncio.run(main())
