#!/usr/bin/env python3
"""Keyboard / text smoke test for the @WhatIOwnBot replica.

Compares the built keyboard, serialized exactly as it would go to the Bot
API, against SNAPSHOT.md: labels, order, one-button-per-row layout, and the
request-chat criteria of each button. Also checks the welcome text's key
lines. Run:  python3 test_smoke.py   (exit code 0 = all checks passed)
"""

import json
import sys

import bot as replica

failures = []


def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL"), "-", name, detail if not cond else "")
    if not cond:
        failures.append(name)


kb = replica.main_keyboard()
dump = kb.model_dump(exclude_none=True)
rows = dump["keyboard"]

check("keyboard has 4 rows", len(rows) == 4, f"got {len(rows)}")
check("one button per row", all(len(r) == 1 for r in rows))

labels = [r[0]["text"] for r in rows]
expected_labels = [
    replica.BTN_ADMIN_CHANNELS,
    replica.BTN_ADMIN_GROUPS,
    replica.BTN_MY_CHANNELS,
    replica.BTN_MY_GROUPS,
]
check("labels + order match snapshot", labels == expected_labels, f"got {labels}")

reqs = [r[0]["request_chat"] for r in rows]

# 1 — admin channels
r = reqs[0]
check("btn1 is channel request", r["chat_is_channel"] is True)
check("btn1 requires admin rights object", "user_administrator_rights" in r)
check("btn1 not owner-only", r.get("chat_is_created") is not True)

# 2 — admin groups
r = reqs[1]
check("btn2 is group request", r["chat_is_channel"] is False)
check("btn2 requires admin rights object", "user_administrator_rights" in r)
check("btn2 not owner-only", r.get("chat_is_created") is not True)

# Admin rights object must require no specific permission (any admin qualifies)
rights = reqs[0]["user_administrator_rights"]
perm_keys = [k for k, v in rights.items() if k != "is_anonymous"]
check("admin filter requires no specific right",
      all(v is False for v in (rights[k] for k in perm_keys)),
      f"got {rights}")

# 3 — my channels (owner)
r = reqs[2]
check("btn3 is channel request", r["chat_is_channel"] is True)
check("btn3 is owner-only (chat_is_created)", r.get("chat_is_created") is True)
check("btn3 has no admin filter", "user_administrator_rights" not in r)

# 4 — my groups (owner)
r = reqs[3]
check("btn4 is group request", r["chat_is_channel"] is False)
check("btn4 is owner-only (chat_is_created)", r.get("chat_is_created") is True)
check("btn4 has no admin filter", "user_administrator_rights" not in r)

# request ids unique — the bot tells the 4 flows apart by them
ids = [r["request_id"] for r in reqs]
check("request_ids unique", len(set(ids)) == 4, f"got {ids}")

# title/username requested so chat_shared carries the name
check("title+username requested on all buttons",
      all(r.get("request_title") is True and r.get("request_username") is True
          for r in reqs))

# Welcome text — key lines from the snapshot
w = replica.WELCOME_TEXT
for needle in [
    "owner or an administrator, even if you have already left them",
    "https://tginfo.me/how-to-find-my-chats-en",
    "1. Select the chat type (channel or group) using the buttons.",
    "2. Click on the desired chat",
    "3. Click on the name to open the chat.",
    "If the chat doesn't open, it means the Telegram server is unable to display it",
    "The bot was created as part of the @tginfo project.",
]:
    check(f"welcome contains: {needle[:45]}...", needle in w)

check("resize_keyboard on", dump.get("resize_keyboard") is True)

print()
print(json.dumps({"buttons": [
    {"text": r[0]["text"], "request_chat": r[0]["request_chat"]} for r in rows
]}, ensure_ascii=False, indent=1))

if failures:
    print(f"\n{len(failures)} CHECK(S) FAILED")
    sys.exit(1)
print("\nALL CHECKS PASSED")
