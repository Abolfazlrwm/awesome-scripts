"""Model output -> Telegram HTML, long-message splitting, footer, progress frames, image helpers."""
import base64
import html as _html
import re
from typing import List, Optional, Sequence, Tuple
SPLIT_ABOVE = 4000
CHUNK = 3600
PLAIN_MAX = 4096
CHUNK_PAUSE_S = 0.12
TRACKED = ("b", "i", "code", "pre")
_PH_OPEN, _PH_CLOSE = "\ue000", "\ue001"
_PH_RE = re.compile(_PH_OPEN + r"(\d+)" + _PH_CLOSE)

def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def _tags_balanced(h: str) -> bool:
    stack: List[str] = []
    for m in re.finditer(r"<(/?)(b|i|code|pre)>", h):
        if m.group(1):
            if not stack or stack.pop() != m.group(2):
                return False
        else:
            stack.append(m.group(2))
    return not stack

def sanitize(md: str) -> str:
    """Markdown -> Telegram HTML (b, i, code, pre only). Falls back to escaped plain text if tags would be unbalanced."""
    raw = escape((md or "").replace(_PH_OPEN, "").replace(_PH_CLOSE, "").replace("\r\n", "\n"))
    stash: List[str] = []

    def hold(s: str) -> str:
        stash.append(s)
        return f"{_PH_OPEN}{len(stash) - 1}{_PH_CLOSE}"
    t = re.sub(r"```[ \t]*[\w+#.\-]*[ \t]*\n?(.*?)```", lambda m: hold("<pre>" + m.group(1).strip("\n").strip() + "</pre>"),
               raw, flags=re.S)
    t = re.sub(r"`([^`\n]+)`", lambda m: hold("<code>" + m.group(1) + "</code>"), t)
    t = re.sub(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$", r"<b>\1</b>", t)
    t = re.sub(r"(?m)^([ \t]*)[-*][ \t]+", r"\1• ", t)
    t = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w])__(?=\S)(.+?)(?<=\S)__(?![\w])", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![\*\w])", r"<i>\1</i>", t)
    t = re.sub(r"(?<![\w])_(?![\s_])(.+?)(?<![\s_])_(?![\w])", r"<i>\1</i>", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    if not _tags_balanced(t):
        return re.sub(r"\n{3,}", "\n\n", raw).strip()
    return _PH_RE.sub(lambda m: stash[int(m.group(1))], t)

_TAG_RE = re.compile(r"<(/?)([a-zA-Z]+)(?:\s[^>]*)?>")

def _safe_cut(h: str, start: int, cut: int) -> int:
    """Move `cut` back so it is not inside a tag or an entity."""
    lt, gt = h.rfind("<", start, cut), h.rfind(">", start, cut)
    if lt > gt:
        cut = lt
    amp = h.rfind("&", start, cut)
    if amp != -1 and ";" not in h[amp:cut] and re.match(r"&#?\w{1,10};", h[amp:amp + 12]):
        cut = amp
    return cut

def _apply_tags(chunk: str, stack: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
    stack = list(stack)
    for m in _TAG_RE.finditer(chunk):
        name = m.group(2).lower()
        if name not in TRACKED:
            continue
        if m.group(1):
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == name:
                    del stack[i:]
                    break
        else:
            stack.append((name, m.group(0)))
    return stack

def split_message(h: str, limit: int = CHUNK, trigger: int = SPLIT_ABOVE) -> List[str]:
    """Split HTML into chunks of at most `limit` chars (+ closing tags). Prefers the last newline before the
    limit (unless that is before half of it); never cuts a tag/entity; closes open tags at the end of a chunk and
    reopens them at the start of the next."""
    if len(h) <= trigger:
        return [h]
    out: List[str] = []
    pos, stack = 0, []
    n = len(h)
    while pos < n:
        opener = "".join(t[1] for t in stack)
        room = max(200, limit - len(opener) - 40)
        if n - pos <= room:
            cut = n
        else:
            cut = pos + room
            nl = h.rfind("\n", pos, cut)
            if nl != -1 and (nl - pos) >= room / 2:
                cut = nl
            cut = _safe_cut(h, pos, cut)
            if cut <= pos:
                cut = pos + room
        body = h[pos:cut]
        new_stack = _apply_tags(body, stack)
        closer = "".join(f"</{t[0]}>" for t in reversed(new_stack))
        piece = (opener + body + closer)
        if piece.strip():
            out.append(piece)
        stack = new_stack
        pos = cut
        if pos < n and h[pos] == "\n":
            pos += 1
    return out or [""]

def to_plain(h: str) -> str:
    """Tags stripped, entities restored, at most 4096 chars (fallback when sending HTML fails)."""
    return _html.unescape(re.sub(r"<[^>]+>", "", h))[:PLAIN_MAX]

def neutralize_command_prefix(text: str) -> str:
    """Never let model output start like a userbot command ('.cmd') or a bot command ('/cmd')."""
    return re.sub(r"^[\s\u200b-\u200f]*[./\\]+\s*", "", text or "") if re.match(r"^[\s\u200b-\u200f]*[./\\]", text or "") else text

def footer(model_name: Optional[str]) -> str:
    return "🧠 Model: " + escape(model_name or "Unknown")

BARS = ["⬛️⬜️⬜️⬜️⬜️", "🟩⬛️⬜️⬜️⬜️", "🟩🟩⬛️⬜️⬜️", "🟩🟩🟩⬛️⬜️", "🟩🟩🟩🟩⬛️", "🟩🟩🟩🟩🟩"]
PROGRESS_FRAMES = [f"⏳ در حال پردازش\n{b}" for b in BARS]
PROGRESS_EVERY_S = 2.0
PROGRESS_MAX_EDITS = 10
MAX_IMAGE_BYTES = 4_000_000

def pick_photo_size(sizes: Sequence[Tuple[object, int]]):
    """sizes: [(handle, size_bytes)] -> the largest handle with size <= 4,000,000; if all are larger, the smallest."""
    ok = [s for s in sizes if s[1] <= MAX_IMAGE_BYTES]
    if ok:
        return max(ok, key=lambda s: s[1])[0]
    return min(sizes, key=lambda s: s[1])[0] if sizes else None

def mime_from_name(name: Optional[str]) -> str:
    n = (name or "").lower()
    if n.endswith(".png"):
        return "image/png"
    if n.endswith(".webp"):
        return "image/webp"
    return "image/jpeg"

def to_b64(data: bytes) -> str:
    return base64.b64encode(data).decode()

def split_source(text: str, size: int = 1800, max_parts: int = 6) -> Optional[List[str]]:
    """Split a long text at paragraph/line/sentence boundaries into parts of at most `size` chars.
    -> None if it would need more than `max_parts` parts (too long)."""
    text = (text or "").strip()
    if len(text) <= size:
        return [text]
    parts, rest = [], text
    while len(rest) > size:
        cut = -1
        for sep in ("\n\n", "\n", ". ", "؟ ", "! ", "؛ ", "، ", " "):
            i = rest.rfind(sep, 0, size)
            if i >= size // 2:
                cut = i + len(sep)
                break
        if cut <= 0:
            cut = size
        parts.append(rest[:cut].strip())
        rest = rest[cut:].lstrip()
        if len(parts) >= max_parts:
            return None
    if rest:
        parts.append(rest)
    return parts if len(parts) <= max_parts else None
