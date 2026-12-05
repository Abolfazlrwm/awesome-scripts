import io
import json
from datetime import datetime
from enum import Enum
import core as C
from pyrogram.enums import ParseMode
from . import util
HEAVY = {"file_reference", "thumbs", "thumbnails", "strippedthumb", "stripped_thumb"}

def ser(o, d=0, seen=None):
    if o is None or isinstance(o, (bool, int, float, str)):
        return o
    if isinstance(o, (bytes, bytearray)):
        return f"<bytes:{len(o)}>"
    if isinstance(o, datetime):
        return o.isoformat()
    if isinstance(o, Enum):
        return o.name
    if d > 14:
        return "<...>"
    if isinstance(o, (list, tuple, set)):
        return [ser(x, d + 1, seen) for x in list(o)[:300]]
    if isinstance(o, dict):
        return {str(k): ser(v, d + 1, seen) for k, v in o.items()}
    if hasattr(o, "__dict__"):
        seen = seen if seen is not None else set()
        if id(o) in seen:
            return "<recursion>"
        seen.add(id(o))
        out = {"_": type(o).__name__}
        for k, v in vars(o).items():
            if k.startswith("_") or v is None:
                continue
            if k in HEAVY:
                out[k] = f"<{len(v)} items>" if isinstance(v, (list, tuple)) else "<omitted>"
            else:
                out[k] = ser(v, d + 1, seen)
        seen.discard(id(o))
        return out
    return str(o)

async def cmd_json(m, a):
    if await util.toggle(m, a, "json", "🧾 جیسون"):
        return
    if not await util.gate(m, "json", "🧾 جیسون", "جیسون"):
        return
    r = await util.get_reply(m)
    if not r:
        return await C.reply(m, "❌ روی یک پیام ریپلای کنید: <code>.جیسون</code>", ttl=20)
    js = json.dumps(ser(r), ensure_ascii=False, indent=2, default=str)
    text = "<pre><code class=\"language-json\">" + C.html.escape(js, quote=False) + "</code></pre>"
    if len(text) <= 3900:
        return await C.reply(m, text, ttl=120)
    bio = io.BytesIO(js.encode("utf-8"))
    bio.name = f"message_{r.id}.json"
    kw = {"message_thread_id": m.message_thread_id} if getattr(m, "message_thread_id", None) else {}
    ok = await C.rpc(C.U().send_document, m.chat.id, bio, file_name=bio.name, caption="🧾 JSON پیام",
                     parse_mode=ParseMode.HTML, reply_to_message_id=r.id, **kw)
    await C.reply(m, "📄 خروجی طولانی بود؛ به صورت فایل ارسال شد." if ok is not C.ERR else "❌ ارسال فایل ناموفق بود.", ttl=10)
