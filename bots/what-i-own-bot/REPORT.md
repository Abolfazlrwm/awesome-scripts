# Replica report — @WhatIOwnBot

Explored: 2026-11-13, 17:05–17:16 Tehran, Telegram Web A + Web K, user's account.
Built: 2026-11-13, from SNAPSHOT.md only. Verified: py_compile OK,
test_smoke.py 26/26 checks passed (aiogram 3.31.0).

## Correction to the pre-exploration note
Before exploring, the user was told a normal Bot API bot "cannot enumerate
the chats a user owns/admins" and that part would have to be a stub.
Exploration proved that framing wrong: this bot's whole trick IS a standard
Bot API feature — request-chat buttons (KeyboardButtonRequestChat). The
Telegram client does the filtering locally on the user's own device, so the
replica is fully functional, not a stub. Nothing in the replica is faked:
no hardcoded chat lists; every user's picker shows their own chats.

## What matches the original exactly
- Bot profile texts (name + about) — settable via BotFather, see README.
- /start welcome text, verbatim, with the tginfo.me link preview enabled.
- Reply keyboard: same 4 labels, same order, one button per row, no inline
  buttons anywhere.
- Button criteria:
  * admin buttons → user_administrator_rights object present, no specific
    right required (any admin qualifies);
  * "my …" buttons → chat_is_created = true (owner only);
  * channel buttons → chat_is_channel = true; group buttons → false.
- Silence on everything except /start: random text, /help and /settings
  were all ignored by the original, and the replica has no handler for them.

## The user's own lists, as seen in the exploration (2026-11-13)
- Admin channels: 3 — SERVIXA | سرویسکا (@cooper_member), Emoji free /
  ایموجی رایگان (@emoji_free_ir), Iran server (@iranserver_white).
- Owned channels: 1 — Iran server (@iranserver_white).
- Admin groups (Web A, filtered picker): 1 — آپدیت ربات (@jdjwockeji).
- Owned groups: 0.
- Web K's group picker showed all 12 groups the account belongs to
  (unfiltered) — that is a client difference, not a bot list; the filtered
  Web A count (1) is the admin one. A-vs-K discrepancy noted, unresolved.

## One deviation — deliberate, and in the user's favour
The original did NOT reply to any of the 4 chats shared with it during the
exploration (each waited 10+ minutes; /start answered instantly in the same
session). Its welcome text promises "the bot will send its name", so the
replica implements that promised step: on chat_shared it sends the chat's
name, linked when the chat has a public username (title/username are
requested with the button via request_title/request_username, with a
getChat fallback for public chats). If a future live test shows the
original replying with a different exact format on a native client, this
handler is the single place to adjust.

## Honest limits
- A bot cannot create an openable link for a private chat it is not a
  member of; for those it can only send the name (the original's own
  welcome already warns some chats "won't be possible" to return to).
- Picker filtering is done by each Telegram client, so exact picker
  behaviour can differ slightly between clients (seen: Web A vs Web K).
- The replica was verified offline (compile + keyboard/text smoke test).
  It has NOT been run live on a bot token yet — no token was given for it
  in this task. Give Wally a test bot and it can be launched the same way
  as the previous replicas (background VM run, not persistent; a server
  deploy is the permanent option).
