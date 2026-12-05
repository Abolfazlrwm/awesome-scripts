# Exploration snapshot — @WhatIOwnBot ("What Chats Do I Own?")
Date: 2026-11-13, 17:05–17:16 Tehran (Telegram Web A + Web K, the user's logged-in account)
Method: /start, every keyboard button, picker contents, 4 chat shares, edge-case messages.
No purchase, no payment, no phone number shared.

## Bot profile
- Display name: What Chats Do I Own?
- Username: @WhatIOwnBot
- Bot ID (from Web A URL): 7723301025
- Users shown: 48,518 users
- About / "What can this bot do?" (verbatim):
  "The bot helps you view channels and groups where you are the owner or an administrator, even if you have already left them. The bot was created as part of the @tginfoen project."
- All bot messages in English. No settings / help / about menu, no inline buttons, no command list.

## /start — the ONLY command the bot answers
Sent twice (17:05, 17:07), instant identical reply both times. Verbatim text is kept in
bot.py as WELCOME_TEXT (it is the replica's start message; not re-quoted here in full).
Structure of the welcome:
1. One line: the bot helps you view channels and groups where you are the owner or an
   administrator, even if you have already left them.
2. "Learn more:" + https://tginfo.me/how-to-find-my-chats-en (link preview shown:
   Telegram Info — "How to Find my Groups And Channels", INSTANT VIEW button)
3. Numbered steps 1-3: select chat type with the buttons; click the desired chat and
   the bot will send its name; click the name to open the chat.
4. Note: if the chat doesn't open, the Telegram server is unable to display it and
   returning to it won't be possible.
5. Closing line: created as part of the @tginfo project.

## Buttons — reply keyboard ONLY (no inline buttons)
Four request-chat (KeyboardButtonRequestChat) buttons, one per row, in this order:
1. "List of channels where I am an admin"        — picker note: "You can select a channel where you are an admin."
2. "List of group chats where I am an admin"     — picker note: "You must be the administrator of the group."
3. "List of my channels"                         — picker note: "You must be the owner of the channel."
4. "List of my group chats"                      — picker note: "You must be the owner of the group."

Clicking a button sends NO message to the bot. It opens Telegram's native chat picker
filtered by the button's criteria; picking a chat shows a confirmation dialog
"Are you sure you want to send [chat name] to What Chats Do I Own??" [SEND / CANCEL].
Cancelling returns to the picker; closing the picker sends nothing.
No bot-generated text list, no pagination, no loading / "please wait" text from the bot.

## Picker contents for the user's account (2026-11-13 ~17:05-17:12 Tehran)
- Admin channels — 3 (Web A and Web K agree):
  * SERVIXA | سرویسکا — @cooper_member — 1,403 subscribers at 17:05, 1,401 later (live count moves)
  * Emoji free / ایموجی رایگان — @emoji_free_ir — 181 subscribers
  * Iran server — @iranserver_white — 1,022 subscribers
- Admin groups — Web A (filtered): 1:
  * آپدیت ربات — @jdjwockeji — 11 members; the logged-in user "Project" is listed as admin, owner is COOPER
  Web K's "Choose Groups" listed 12 groups the account belongs to (unfiltered — evidence:
  in Fori Market the user is not an admin, owner is Moein), so K's 12 is NOT the admin list:
  ایران سینتکس | IranSyntax Chat (439), گپ گیفت دونی | خرید استارز (6,746),
  Fori Market | فوری مارکت (6,782), Acc Market (2,360), 𝐆𝐀𝐏𝐒𝐀𝐓𝐎 | گپ ساتو (280),
  گروه نکستارز | nexStarz (5,190), گروه شبکــــه 🌐 (1,806), VPNLabs chat (125),
  ایموجی پریمیوم رایگان (13,213), آپدیت ربات (11),
  گروه تبلیغات آزاد | گپ جفج (14,553), </ گپ سورس کده > (4,409).
  => A=1 is taken as the true filtered admin-group count; A-vs-K discrepancy unresolved.
- Owned channels — 1: Iran server — @iranserver_white — 1,022 subscribers
  (Web K picker starts empty, "No Results / Try searching.", searching "Iran" finds it.)
- Owned groups — 0: Web A "Nothing found"; Web K searches also returned no results.
- The bot itself never prints any count; counts above are picker counts.

## Detail view for a selected chat — NEGATIVE FINDING
The bot NEVER replied to any shared chat in this session. 4 shares, all delivered, none
answered (SERVIXA waited 10+ minutes): SERVIXA 17:05, Emoji free 17:08, Iran server 17:10,
آپدیت ربات 17:11. Each share appears only as a client service message
"You shared [chat name] with What Chats Do I Own?."
So there is NO bot-provided detail message (no ID, no creation date, no status field)
to copy. Clicking the shared name in the client opened each chat normally:
- SERVIXA @cooper_member — 1,401 subscribers, Broadcast composer (user can post = admin)
- Emoji free @emoji_free_ir — 181 subscribers, Broadcast composer
- Iran server @iranserver_white — 1,022 subscribers, Broadcast composer, "Channel created" Oct 19
- آپدیت ربات @jdjwockeji — 11 members, normal Message composer
There are no bot "Back" buttons; navigation is the client's own back/chat list.

## Edge cases — the bot stays silent on everything except /start
- Random text "hello test xyz" (17:14): no reply.
- /help (17:15): no reply.
- /settings (17:15): no reply.
- Repeated button presses / closing pickers: no error, no new bot message.

## Mechanism (how the original actually works)
The four buttons are Telegram's native request-chat buttons (Bot API
KeyboardButtonRequestChat). The Telegram CLIENT filters the user's own chats locally
by the button's criteria (channel vs group × admin vs created-by-me) and shows the
picker — including chats the user has already left. The bot never enumerates chats
itself and never sees chats the user does not pick. When a chat is picked, the bot
receives a chat_shared service message (request_id + chat_id, plus title/username
when requested) and is supposed to send back the chat's name as a link — the step
that did not fire in the Web test session above.
