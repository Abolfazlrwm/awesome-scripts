"""
Central Emoji Registry & Global Replacement Map for GFw Music Bot.

- SCANNER: scans every .py file of the project and registers EVERY emoji used
  anywhere (buttons, texts, comments, keyboards) into the `emoji_slots` table
  with sample usage + location info.
- GLOBAL MAP: admin can replace any scanned emoji with another emoji or Telegram Premium custom emoji;
  the mapping (emoji_map in system_settings) is applied to ALL outgoing Telegram messages and buttons
  through an Aiogram 3 BaseRequestMiddleware.
"""

import json
import logging
import os
import re
from typing import Optional, Tuple, List, Dict, Any

from aiogram import Bot
from aiogram.client.default import Default
from aiogram.client.session.middlewares.base import BaseRequestMiddleware
from aiogram.methods.base import TelegramMethod, Response, TelegramType
from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup

logger = logging.getLogger(__name__)

EMOJIS_PER_ROW = 5
GRID_ROWS = 4
CUSTOM_PREFIX = "custom_emoji:"

# ---------------- Scanner ----------------
_BASE = (
    "[‼⁉™ℹ↔-↪⌚-⌛⌨⏏"
    "⏩-⏺Ⓜ▪-◾☀-➿⤴⤵"
    "⬀-⭕〰〽㊗㊙"
    "🀄🃏"
    "🅰-🉑"
    "🌀-🫿"
    "🰀-🿽"
    "]"
)
TOKEN_RE = re.compile(
    "(?:(?:" + _BASE + ")️?(?:‍(?:" + _BASE + ")️?)*)"
)

SKIP_DIRS = {"__pycache__", ".git", "venv", ".venv", "node_modules", "data", "tests"}


def scan_project(root: Optional[str] = None) -> List[Dict[str, Any]]:
    """Scan .py files and return [{token, uses, sample, locations}] sorted by uses desc."""
    if root is None:
        # Project root
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    found = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                with open(fp, encoding="utf-8", errors="ignore") as f:
                    for lineno, line in enumerate(f, 1):
                        for m in TOKEN_RE.findall(line):
                            e = found.setdefault(m, {"token": m, "uses": 0, "sample": "", "locations": []})
                            e["uses"] += 1
                            rel = os.path.relpath(fp, root).replace("\\", "/")
                            loc = f"{rel}:{lineno}"
                            if len(e["locations"]) < 6:
                                e["locations"].append(loc)
                            if not e["sample"]:
                                s = line.strip().replace("\n", " ")
                                e["sample"] = (s[:80] + "…") if len(s) > 80 else s
            except OSError:
                continue
    return sorted(found.values(), key=lambda x: -x["uses"])


async def scan_and_store(repo, root: Optional[str] = None) -> int:
    """Full scan + refresh emoji_slots. Preserves active mappings."""
    rows = scan_project(root)
    try:
        raw = await repo.get_setting("emoji_map", "{}") or "{}"
        mapping = json.loads(raw) if isinstance(raw, str) else {}
    except Exception:
        mapping = {}

    mapped_tokens = set(mapping.keys())
    to_keep = {}
    for tid in list(mapped_tokens):
        try:
            got = await repo.get_emoji_slot(tid)
        except Exception:
            got = None
        if got:
            to_keep[tid] = got

    await repo.replace_emoji_slots(rows)

    # Reinsert kept original tokens so the selection is not lost
    for tid, row in to_keep.items():
        try:
            existing = await repo.get_emoji_slot(tid)
            if not existing:
                await repo.replace_emoji_slots([row])
        except Exception:
            pass

    logger.info("Emoji scan complete: %d distinct emojis registered", len(rows))
    return len(rows)


# ---------------- Premium (custom) emoji extraction ----------------

def extract_sticker_emoji(sticker: Any) -> Tuple[Optional[str], Optional[str]]:
    """Return (custom_emoji_id, emoji_char) for a sticker message."""
    try:
        if sticker is None:
            return None, None
        cid = "".join(ch for ch in str(getattr(sticker, "custom_emoji_id", "") or "") if ch.isdigit())
        ph = getattr(sticker, "emoji", "") or ""
        if cid:
            return cid, ph
        if ph:
            return None, ph
    except Exception:
        pass
    return None, None


def extract_custom_emoji(message: Any) -> Tuple[Optional[str], Optional[str]]:
    """
    Return (custom_emoji_id, placeholder) for the first custom_emoji entity.
    Entity offsets are UTF-16 code units, so slice UTF-16LE bytes.
    """
    try:
        entities = list(getattr(message, "entities", None) or [])
        text = getattr(message, "text", "") or ""
        raw = text.encode("utf-16-le")
        for ent in entities:
            if getattr(ent, "type", "") == "custom_emoji" and getattr(ent, "custom_emoji_id", None):
                cid = "".join(ch for ch in str(ent.custom_emoji_id) if ch.isdigit())
                if not cid:
                    continue
                try:
                    off = int(getattr(ent, "offset", 0) or 0) * 2
                    ln = int(getattr(ent, "length", 0) or 0) * 2
                    ph = raw[off:off + ln].decode("utf-16-le") if ln > 0 else ""
                except Exception:
                    ph = ""
                return cid, ph
    except Exception:
        pass
    return None, None


TG_EMOJI_RE = re.compile(r'<tg-emoji\s+emoji-id=["\']?(\d+)["\']?>(.*?)</tg-emoji>', re.DOTALL | re.IGNORECASE)
HTML_TAG_RE = re.compile(r'<[^>]+>')


# ---------------- Emoji Manager ----------------

class EmojiManager:
    """DB-backed global emoji map with cached dictionary."""

    def __init__(self, repo):
        self.repo = repo
        self._map: Optional[Dict[str, str]] = None

    async def load_map(self, force: bool = False) -> Dict[str, str]:
        if self._map is None or force:
            raw = await self.repo.get_setting("emoji_map", "{}") or "{}"
            try:
                self._map = json.loads(raw)
            except Exception:
                self._map = {}
        return self._map

    def get_map(self) -> Dict[str, str]:
        """Synchronous map accessor for high-performance request filters."""
        return self._map or {}

    async def set_mapping(self, orig: str, new: str):
        m = await self.load_map()
        if new == orig:
            m.pop(orig, None)
        else:
            m[orig] = new
        await self.repo.set_setting("emoji_map", json.dumps(m, ensure_ascii=False))
        self._map = m

    async def reset_mapping(self, orig: str):
        m = await self.load_map()
        m.pop(orig, None)
        await self.repo.set_setting("emoji_map", json.dumps(m, ensure_ascii=False))
        self._map = m

    @staticmethod
    def split_custom(value: str) -> Tuple[Optional[str], str]:
        """Split a stored mapping into (custom_emoji_id, placeholder)."""
        if isinstance(value, str) and value.startswith(CUSTOM_PREFIX):
            try:
                _, cid, ph = value.split(":", 2)
                cid = "".join(ch for ch in cid if ch.isdigit())
                if cid:
                    return cid, ph
            except ValueError:
                pass
        return None, value

    def display(self, token: str) -> str:
        """Plain-text form for UI."""
        mapping = self.get_map()
        _, plain = self.split_custom(mapping.get(token, token))
        return plain

    def render(self, token: str) -> str:
        """Payload form: <tg-emoji> HTML for premium, plain text otherwise."""
        mapping = self.get_map()
        cid, ph = self.split_custom(mapping.get(token, token))
        if cid:
            return f'<tg-emoji emoji-id="{cid}">{ph}</tg-emoji>'
        return mapping.get(token, token)


_manager: Optional[EmojiManager] = None


def init_emojis(repo) -> EmojiManager:
    global _manager
    _manager = EmojiManager(repo)
    return _manager


def get_emoji_manager() -> Optional[EmojiManager]:
    return _manager


def map_active() -> bool:
    return bool(_manager and _manager.get_map())


_icons_disabled = False


def is_icons_disabled() -> bool:
    return _icons_disabled


def _looks_like_icon_rejection(exc: Exception) -> bool:
    try:
        msg = str(exc).lower()
        return ("custom_emoji" in msg or "icon" in msg) and "bad request" in msg
    except Exception:
        return False


def _build_regex_patterns(m: Dict[str, str]):
    _VS16 = "️"
    _canon = {k: k for k in m.keys()}
    for k in m.keys():
        alt = k[:-len(_VS16)] if k.endswith(_VS16) else k + _VS16
        _canon.setdefault(alt, k)

    _variants = sorted(_canon.keys(), key=len, reverse=True)
    try:
        _tok_re = re.compile("|".join(re.escape(v) for v in _variants))
    except re.error:
        _tok_re = None

    try:
        _btn_re = re.compile(
            r'<tg-emoji\s+emoji-id="(\d+)">(.*?)</tg-emoji>'
            + "|" + "|".join(re.escape(v) for v in _variants),
            re.DOTALL,
        )
    except re.error:
        _btn_re = None

    try:
        # Match <code>...</code>, <pre>...</pre>, and existing <tg-emoji> first so we don't nest <tg-emoji> inside code/pre
        _html_re = re.compile(
            r'(<code\b[^>]*>.*?</code>|<pre\b[^>]*>.*?</pre>)'
            r'|<tg-emoji\s+emoji-id="(\d+)">(.*?)</tg-emoji>'
            + "|" + "|".join(re.escape(v) for v in _variants),
            re.DOTALL | re.IGNORECASE,
        )
    except re.error:
        _html_re = None

    return _canon, _tok_re, _btn_re, _html_re


def fix_plain(s: str) -> str:
    m = _manager.get_map() if _manager else {}
    if not m or not s:
        res = TG_EMOJI_RE.sub(lambda mo: mo.group(2) or "", s) if s else s
        return HTML_TAG_RE.sub("", res)
    _canon, _tok_re, _, _ = _build_regex_patterns(m)
    try:
        s = TG_EMOJI_RE.sub(lambda mo: mo.group(2) or "", s)
        if _tok_re:
            s = _tok_re.sub(lambda mo: _manager.display(_canon.get(mo.group(0), mo.group(0))), s)
        return HTML_TAG_RE.sub("", s)
    except Exception:
        return s


def fix_html(s: str) -> str:
    m = _manager.get_map() if _manager else {}
    if not m or not s:
        return s
    _canon, _, _, _html_re = _build_regex_patterns(m)
    if not _html_re:
        return s
    try:
        def _html_repl(mo):
            if mo.group(1) is not None:
                # <code> or <pre> block: never insert <tg-emoji> inside it
                return mo.group(1)
            if mo.group(2) is not None:
                # Existing <tg-emoji> tag
                return mo.group(0)
            return _manager.render(_canon.get(mo.group(0), mo.group(0)))
        return _html_re.sub(_html_repl, s)
    except Exception:
        return s


def fix_button_text(s: str) -> Tuple[str, Optional[str]]:
    """
    Returns (new_text, icon_id|None) for a button label.
    First premium emoji becomes icon_custom_emoji_id.
    """
    orig = s
    if not s:
        return s, None
    m = _manager.get_map() if _manager else {}

    icon_id = None
    use_icons = bool(_manager) and not _icons_disabled
    _canon, _tok_re, _btn_re, _ = _build_regex_patterns(m) if m else ({}, None, None, None)

    def _btn_repl(mo):
        nonlocal icon_id
        inline_cid = mo.group(1)
        if inline_cid is not None:
            inner = mo.group(2) or ""
            if use_icons and icon_id is None and (inline_cid or "").isdigit():
                icon_id = inline_cid
                return ""
            return inner
        k = mo.group(0)
        if use_icons and icon_id is None and _manager is not None and k in _canon:
            try:
                cid = _manager.split_custom(m[_canon[k]])[0]
            except Exception:
                cid = None
            if cid:
                icon_id = cid
                return ""
        try:
            return _manager.display(_canon.get(k, k)) if _manager else k
        except Exception:
            return k

    try:
        if _btn_re is not None:
            s = _btn_re.sub(_btn_repl, s)
        elif _tok_re is not None:
            s = _tok_re.sub(lambda mo: _manager.display(_canon.get(mo.group(0), mo.group(0))), s)
        else:
            # Handle inline <tg-emoji> even if map is empty
            def _inline_only(mo):
                nonlocal icon_id
                cid = mo.group(1)
                inner = mo.group(2) or ""
                if not _icons_disabled and icon_id is None and cid.isdigit():
                    icon_id = cid
                    return ""
                return inner
            s = TG_EMOJI_RE.sub(_inline_only, s)
    except Exception:
        return fix_plain(orig), None

    s = re.sub(r"\s{2,}", " ", s).strip()
    if not s:
        if icon_id:
            return "\u200c", icon_id
        return fix_plain(orig), None
    return s, icon_id


def _resolve_parse_mode(bot: Bot, method: TelegramMethod[Any]) -> Optional[str]:
    # Methods that do not have a parse_mode field in Telegram API (e.g. AnswerCallbackQuery)
    # never support HTML formatting.
    if not hasattr(method, "parse_mode") or type(method).__name__ == "AnswerCallbackQuery":
        return None
    raw_pm = getattr(method, "parse_mode", None)
    if isinstance(raw_pm, Default) or raw_pm is None:
        default_props = getattr(bot, "default", None)
        return getattr(default_props, "parse_mode", None) if default_props else None
    return raw_pm


# ---------------- Aiogram 3 Request Middleware ----------------

class AiogramEmojiMiddleware(BaseRequestMiddleware):
    """
    Aiogram 3 outgoing request middleware that intercepts all TelegramMethod calls
    and applies global emoji replacements to texts, captions, and inline/reply buttons.
    """

    async def __call__(
        self,
        make_request,
        bot: Bot,
        method: TelegramMethod[TelegramType],
    ) -> Response[TelegramType]:
        global _icons_disabled

        if not map_active():
            return await make_request(bot, method)

        # Methods like AnswerCallbackQuery never support HTML
        if type(method).__name__ == "AnswerCallbackQuery" or not hasattr(method, "parse_mode"):
            is_html = False
        else:
            parse_mode = _resolve_parse_mode(bot, method)
            is_html = parse_mode == "HTML"

        # 1. Transform text
        if hasattr(method, "text") and isinstance(method.text, str):
            method.text = fix_html(method.text) if is_html else fix_plain(method.text)

        # 2. Transform caption
        if hasattr(method, "caption") and isinstance(method.caption, str):
            method.caption = fix_html(method.caption) if is_html else fix_plain(method.caption)

        # 3. Transform reply_markup
        markup = getattr(method, "reply_markup", None)
        orig_btn_texts: Dict[int, str] = {}
        if isinstance(markup, InlineKeyboardMarkup) and markup.inline_keyboard:
            for row in markup.inline_keyboard:
                for btn in row:
                    if getattr(btn, "text", None):
                        orig_btn_texts[id(btn)] = btn.text
                        if getattr(btn, "icon_custom_emoji_id", None):
                            # Button already has an explicit icon_custom_emoji_id
                            if _icons_disabled:
                                btn.icon_custom_emoji_id = None
                            if btn.text != "\u200c":
                                btn.text = fix_plain(btn.text)
                        else:
                            new_text, icon_id = fix_button_text(btn.text)
                            btn.text = new_text
                            if icon_id and not _icons_disabled:
                                btn.icon_custom_emoji_id = str(icon_id)
        elif isinstance(markup, ReplyKeyboardMarkup) and markup.keyboard:
            for row in markup.keyboard:
                for btn in row:
                    if getattr(btn, "text", None):
                        btn.text = fix_plain(btn.text)

        # 4. Execute request with retry fallback if custom emojis on buttons are rejected
        try:
            return await make_request(bot, method)
        except Exception as e:
            if not _icons_disabled and _looks_like_icon_rejection(e):
                _icons_disabled = True
                logger.warning("Button icons rejected by Telegram API, falling back without icon_custom_emoji_id")
                if isinstance(markup, InlineKeyboardMarkup) and markup.inline_keyboard:
                    for row in markup.inline_keyboard:
                        for btn in row:
                            btn.icon_custom_emoji_id = None
                            if id(btn) in orig_btn_texts:
                                restored = fix_plain(orig_btn_texts[id(btn)])
                                btn.text = restored if restored and restored != "\u200c" else "⭐"
                return await make_request(bot, method)
            raise
