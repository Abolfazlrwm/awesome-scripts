"""🤖 مدیریت هوش مصنوعی (فقط ادمین، داخل ربات مدیریت).

Plugs into the existing admin framework (C.ADMIN_VIEWS / ADMIN_CBS / ADMIN_INPUTS / ADMIN_ROWS).
Every handler re-checks the admin identity on the server side; hiding buttons is never the only protection.
"""
import html
import re
import time
from typing import Optional
import core as C
from aisvc import adapters, crypto, limiter, service
from aisvc import db as aidb
from aisvc.limiter import LIMIT_FIELDS, REGISTRY, Limits
from aisvc.safety import BAD_URL, mask_key, validate_base_url
from pyrogram.types import InlineKeyboardButton as B
from . import ai as aiglue
from . import util
PS = 5
FLASH = {"t": "", "at": 0.0}
FILT = {}

def esc(s) -> str:
    return html.escape(str(s), quote=False)

def is_admin() -> bool:
    return C.is_admin(C.CUR.get()) or C.DEMO.get()

def flash(text: str) -> None:
    FLASH["t"], FLASH["at"] = text, time.monotonic()

def banner() -> str:
    return (FLASH["t"] + "\n\n") if FLASH["t"] and time.monotonic() - FLASH["at"] < 30 else ""

def denied():
    return "⛔ فقط ادمین.", C.KB([[B("🔙", callback_data="a:menu")]])

def back(to: str = "ai") -> list:
    return [B("🔙 بازگشت", callback_data=f"a:{to}")]

def cap(n, unit: str = "") -> str:
    return "نامحدود" if not n else f"{n:,}{unit}"

def pager5(n: int, p: int, pre: str):
    pages = max(1, -(-n // PS))
    p = max(0, min(p, pages - 1))
    nav = ([B("◀️", callback_data=f"{pre}:{p - 1}")] if p else []) + [B(f"{p + 1}/{pages}", callback_data=f"{pre}:{p}")] \
        + ([B("▶️", callback_data=f"{pre}:{p + 1}")] if p < pages - 1 else [])
    return p, nav

def pname(p: dict, n: int = 40) -> str:
    s = p["name"] if len(p["name"]) <= n else p["name"][:n - 1] + "…"
    return s if p["active"] else f"⏸ {s}"

def pkey_masked(p: dict) -> str:
    try:
        return mask_key(crypto.decrypt(p["api_key"]))
    except ValueError:
        return "⚠️ غیرقابل‌رمزگشایی (AI_SECRET/BOT_TOKEN تغییر کرده؟ کلید را دوباره وارد کنید)"

def v_ai(rest, p):
    if not is_admin():
        return denied()
    ps, dl = aidb.provider_list(), aidb.default_list()
    active = sum(1 for x in ps if x["active"])
    queued = sum(g.queued for g in REGISTRY.gates.values())
    text = (f"{banner()}🤖 <b>هوش مصنوعی</b>\n\n🔌 سرویس‌دهنده‌ها: <b>{len(ps)}</b> ({active} فعال)\n"
            f"⭐ مدل‌های پیش‌فرض: <b>{len(dl)}</b>\n🚦 در صف الان: <b>{queued}</b>\n"
            f"سرویس: {C.tick(service.enabled())} | سیستم اعتبار: {C.tick(service.credits_enabled())}")
    rows = [[B("🔌 سرویس‌دهنده‌ها", callback_data="a:aip:0"), B("⭐ مدل‌های پیش‌فرض", callback_data="a:aid")],
            [B("🚦 صف‌ها و محدودیت‌ها", callback_data="a:aiq"), B("👥 کاربران و اعتبار", callback_data="a:aiu")],
            [B("⚙️ تنظیمات کلی", callback_data="a:ais")], back("menu")]
    return text, C.KB(rows)

def v_aip(rest, p):
    if not is_admin():
        return denied()
    ps = aidb.provider_list()
    pg, nav = pager5(len(ps), p, "a:aip")
    rows = [[B(pname(x), callback_data=f"a:aipv:{x['id']}")] for x in ps[pg * PS:(pg + 1) * PS]]
    if len(ps) > PS:
        rows.append(nav)
    rows.append([B("➕ افزودن سرویس‌دهنده", callback_data="a:aia:add")])
    rows.append(back())
    return f"{banner()}🔌 <b>مدیریت سرویس‌دهنده‌ها</b>\n\n" + (f"{len(ps)} مورد (⏸ = غیرفعال)" if ps else "هنوز سرویس‌دهنده‌ای اضافه نشده است."), C.KB(rows)

def _pid(rest) -> Optional[int]:
    t = str(rest).split(":")[0]
    return int(t) if t.isdigit() else None

def v_aipv(rest, p):
    if not is_admin():
        return denied()
    pid = _pid(rest)
    x = aidb.provider_get(pid) if pid else None
    if not x:
        return "❌ سرویس‌دهنده پیدا نشد.", C.KB([back("aip:0")])
    text = (f"{banner()}🔌 <b>{esc(x['name'])}</b>\n\n🌐 <code>{esc(x['base_url'])}</code>\n🔑 <code>{esc(pkey_masked(x))}</code>\n"
            f"🧩 نوع: <b>{esc(x['type'])}</b> | 📦 مدل‌ها: <b>{aidb.models_count(pid)}</b>\n"
            f"وضعیت: {'✅ فعال' if x['active'] else '⏸ غیرفعال'}")
    rows = [[B("⏸ غیرفعال‌سازی" if x["active"] else "▶️ فعال‌سازی", callback_data=f"a:aia:tgl:{pid}"),
             B("🔄 به‌روزرسانی مدل‌ها", callback_data=f"a:aia:ref:{pid}")],
            [B("🧪 تست اتصال", callback_data=f"a:aia:tst:{pid}"), B("🚦 صف و محدودیت", callback_data=f"a:aiqv:{pid}")],
            [B("✏️ نام", callback_data=f"a:aia:edn:{pid}"), B("✏️ آدرس", callback_data=f"a:aia:edu:{pid}"),
             B("✏️ کلید", callback_data=f"a:aia:edk:{pid}")],
            [B(f"🔁 نوع: {x['type']}", callback_data=f"a:aia:typ:{pid}"), B("🗑 حذف", callback_data=f"a:aipd:{pid}")],
            back("aip:0")]
    return text, C.KB(rows)

def v_aipd(rest, p):
    if not is_admin():
        return denied()
    pid = _pid(rest)
    x = aidb.provider_get(pid) if pid else None
    if not x:
        return "❌ سرویس‌دهنده پیدا نشد.", C.KB([back("aip:0")])
    return (f"⚠️ <b>حذف «{esc(x['name'])}»؟</b>\n\nهمه‌ی <b>{aidb.models_count(pid)}</b> مدل این سرویس‌دهنده هم حذف می‌شود "
            "و از لیست مدل‌های پیش‌فرض/انتخاب کاربران بیرون می‌رود."), C.KB(
        [[B("✅ بله، حذف شود", callback_data=f"a:aia:del:{pid}"), B("❌ انصراف", callback_data=f"a:aipv:{pid}")]])

def _fmt_limit(L: Limits, key: str, kind: str) -> str:
    v = getattr(L, key)
    if kind == "bool":
        return "✅" if v else "⛔"
    if kind == "text":
        return str(v)
    return "نامحدود" if (not v and key not in ("reset_hour", "timeout_s", "retry_base_s", "dedupe_s", "retries")) else f"{v:g}"

def v_aipl(rest, p):
    if not is_admin():
        return denied()
    pid = _pid(rest)
    x = aidb.provider_get(pid) if pid else None
    if not x:
        return "❌ سرویس‌دهنده پیدا نشد.", C.KB([back("aiq")])
    L = REGISTRY.get(pid).limits
    rows = [[B(f"{label}: {_fmt_limit(L, key, kind)}", callback_data=f"a:aia:lim:{pid}:{key}")]
            for key, label, kind, _, _ in LIMIT_FIELDS]
    rows.append([B("↩️ بازگشت به پیش‌فرض‌ها", callback_data=f"a:aia:limd:{pid}")])
    rows.append(back(f"aiqv:{pid}"))
    return (f"{banner()}⚙️ <b>محدودیت‌های «{esc(x['name'])}»</b>\n\nروی هر مورد بزنید و عدد جدید را بفرستید "
            "(۰ = نامحدود). تغییرات <b>همین لحظه</b> اعمال می‌شود."), C.KB(rows)

def _stats_text(x: dict) -> str:
    g = REGISTRY.get(x["id"])
    s, L = g.stats(), g.limits
    br = {"closed": "🟢 عادی", "open": f"🔴 قطع موقت ({s['breaker_left_s']:.0f}ث)", "half": "🟡 آزمایشی"}[s["breaker"]]
    c = s["by_class"]
    return (f"🚦 <b>{esc(x['name'])}</b> {'⏸ متوقف' if s['paused'] else '▶️ فعال'}\n"
            f"🔌 مدار: {br}\n📥 در صف: <b>{s['queued']}</b> (ادمین {c[0]} | کاربر {c[1]} | خودکار {c[2]})\n"
            f"⚙️ در حال اجرا: <b>{s['inflight']}</b>/{cap(L.max_inflight)}\n"
            f"⏱ دقیقه: <b>{s['rpm_used']}</b>/{cap(L.rpm)} | 📅 امروز: <b>{s['rpd_used']}</b>/{cap(L.rpd)}\n"
            f"🔤 توکن دقیقه: {s['tpm_used']:,}/{cap(L.tpm)} | امروز: {s['tpd_used']:,}/{cap(L.tpd)}\n"
            f"❗ نرخ خطا: <b>{s['error_rate'] * 100:.0f}%</b> | ⌛ میانگین تاخیر: <b>{s['avg_latency_s']:.1f}s</b>\n"
            f"✅ {s['served']} موفق | ❌ {s['failed']} ناموفق | ریست روزانه: {util.fmt_dur(s['reset_in_s'])} دیگر")

def v_aiq(rest, p):
    if not is_admin():
        return denied()
    ps = aidb.provider_list()
    rows, lines = [], []
    for x in ps:
        g = REGISTRY.get(x["id"])
        s = g.stats()
        flag = "⏸" if s["paused"] else ("🔴" if s["breaker"] == "open" else "🟢")
        rows.append([B(f"{flag} {pname(x, 24)} | صف {s['queued']} | {s['rpm_used']}/{cap(g.limits.rpm)}",
                       callback_data=f"a:aiqv:{x['id']}")])
    rows.append([B("🔃 تازه‌سازی", callback_data="a:aiq")])
    rows.append(back())
    return f"{banner()}🚦 <b>صف‌ها</b>\n\nبرای جزئیات، کنترل و محدودیت‌ها روی سرویس‌دهنده بزنید.\n" + ("" if ps else "\nسرویس‌دهنده‌ای نیست."), C.KB(rows)

def v_aiqv(rest, p):
    if not is_admin():
        return denied()
    pid = _pid(rest)
    x = aidb.provider_get(pid) if pid else None
    if not x:
        return "❌ سرویس‌دهنده پیدا نشد.", C.KB([back("aiq")])
    g = REGISTRY.get(pid)
    rows = [[B("▶️ ادامه‌ی صف" if g.paused else "⏸ توقف صف", callback_data=f"a:aia:pau:{pid}"),
             B("🧹 تخلیه‌ی صف", callback_data=f"a:aia:fl:{pid}")],
            [B("♻️ ریست شمارنده‌ها", callback_data=f"a:aia:rc:{pid}"), B("⚙️ محدودیت‌ها", callback_data=f"a:aipl:{pid}")],
            [B("🔃 تازه‌سازی", callback_data=f"a:aiqv:{pid}"), B("🔌 سرویس‌دهنده", callback_data=f"a:aipv:{pid}")],
            back("aiq")]
    return banner() + _stats_text(x), C.KB(rows)

def v_aid(rest, p):
    if not is_admin():
        return denied()
    dl = aidb.default_list()
    rows = []
    for d in dl:
        mark = ("⭐ " if d["primary"] else "") + ("" if d["provider_active"] else "⏸ ")
        rows.append([B(mark + aidb.model_label(d, 44), callback_data=f"a:aid:noop")])
        rows.append([B("⬆️", callback_data=f"a:aia:dup:{d['id']}"), B("⬇️", callback_data=f"a:aia:ddn:{d['id']}"),
                     B("⭐ اصلی", callback_data=f"a:aia:dpr:{d['id']}"), B("❌ حذف", callback_data=f"a:aia:drm:{d['id']}")])
    rows.append([B("➕ افزودن مدل", callback_data="a:aida")])
    rows.append(back())
    return (f"{banner()}⭐ <b>مدل‌های پیش‌فرض</b>\n\nکاربران فقط از همین لیست انتخاب می‌کنند. ⭐ = مدل اصلی "
            "(برای کسانی که انتخابی ندارند یا مدلشان از دسترس خارج شده).\n" + ("" if dl else "\nلیست خالی است.")), C.KB(rows)

def v_aida(rest, p):
    if not is_admin():
        return denied()
    ps = aidb.provider_list()
    rows = [[B(f"{pname(x, 30)} ({aidb.models_count(x['id'])})", callback_data=f"a:aidm:{x['id']}:0")] for x in ps]
    rows.append(back("aid"))
    return "➕ <b>افزودن مدل پیش‌فرض</b>\n\nسرویس‌دهنده را انتخاب کنید:", C.KB(rows)

def v_aidm(rest, p):
    if not is_admin():
        return denied()
    parts = str(rest).split(":")
    pid = int(parts[0]) if parts and parts[0].isdigit() else 0
    page = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    x = aidb.provider_get(pid)
    if not x:
        return "❌ سرویس‌دهنده پیدا نشد.", C.KB([back("aida")])
    q = FILT.get(pid, "")
    ms = aidb.models_list(pid, q)
    pg, nav = pager5(len(ms), page, f"a:aidm:{pid}")
    rows = []
    for m in ms[pg * PS:(pg + 1) * PS]:
        inl = aidb.default_has(m["id"])
        label = ("✅ " if inl else "➕ ") + m["model_name"]
        rows.append([B(label[:60], callback_data=f"a:aia:dt:{m['id']}:{pid}:{pg}")])
    if ms:
        rows.append(nav)
    rows.append([B("🔎 جستجو", callback_data=f"a:aia:srch:{pid}")] + ([B("✖️ حذف فیلتر", callback_data=f"a:aia:srchx:{pid}")] if q else []))
    rows.append(back("aida"))
    head = f"{banner()}📦 <b>{esc(x['name'])}</b> — {len(ms)} مدل" + (f" (فیلتر: <code>{esc(q)}</code>)" if q else "")
    return head + "\n\nروی مدل بزنید تا به لیست پیش‌فرض اضافه/حذف شود (✅ = در لیست).", C.KB(rows)

def v_aiu(rest, p):
    if not is_admin():
        return denied()
    return (f"{banner()}👥 <b>کاربران و اعتبار</b>\n\nآیدی عددی کاربر را بفرستید تا مدل و اعتبارش را ببینید/تغییر دهید.",
            C.KB([[B("🔎 آیدی کاربر", callback_data="a:aia:uid")], back()]))

def v_aiuv(rest, p):
    if not is_admin():
        return denied()
    t = str(rest).split(":")[0]
    if not t.lstrip("-").isdigit():
        return "❌ آیدی نامعتبر.", C.KB([back("aiu")])
    u = int(t)
    pr = service.profile(u, "ادمین" if C.is_admin(u) else "کاربر")
    row = aidb.user_get(u)
    m = pr["model"]
    src = {"user": "انتخاب کاربر" if not row["admin_set"] else "تنظیم دستی ادمین", "primary": "پیش‌فرض ربات",
           "first_active": "پیش‌فرض ربات", "none": ""}[pr["source"]]
    text = (f"{banner()}👤 <b>{u}</b> ({pr['role']})\n🤖 مدل: <b>{esc(aidb.model_label(m)) if m else '—'}</b>"
            + (f" ({src})" if src else "") + f"\n💳 اعتبار: <b>{row['credits']}</b>"
            + ("" if service.credits_enabled() else " (سیستم اعتبار خاموش است)"))
    rows = [[B("➕ افزودن اعتبار", callback_data=f"a:aia:cr:{u}"), B("🧠 تنظیم مدل", callback_data=f"a:aium:{u}")],
            [B("🔄 حذف انتخاب مدل", callback_data=f"a:aia:uc:{u}")], back("aiu")]
    return text, C.KB(rows)

def v_aium(rest, p):
    """Admin picks ANY model for a user (stage 1: provider, stage 2: model list)."""
    if not is_admin():
        return denied()
    parts = str(rest).split(":")
    u = int(parts[0]) if parts and parts[0].lstrip("-").isdigit() else 0
    if len(parts) < 2:
        rows = [[B(f"{pname(x, 30)} ({aidb.models_count(x['id'])})", callback_data=f"a:aium:{u}:{x['id']}:0")]
                for x in aidb.provider_list() if x["active"]]
        rows.append(back(f"aiuv:{u}"))
        return f"🧠 <b>مدل کاربر {u}</b>\n\nسرویس‌دهنده را انتخاب کنید:", C.KB(rows)
    pid = int(parts[1]) if parts[1].isdigit() else 0
    page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    ms = aidb.models_list(pid, FILT.get(pid, ""))
    pg, nav = pager5(len(ms), page, f"a:aium:{u}:{pid}")
    rows = [[B(m["model_name"][:60], callback_data=f"a:aia:usm:{u}:{m['id']}")] for m in ms[pg * PS:(pg + 1) * PS]]
    if ms:
        rows.append(nav)
    rows.append([B("🔎 جستجو", callback_data=f"a:aia:srch:{pid}")])
    rows.append(back(f"aium:{u}"))
    return f"{banner()}🧠 <b>مدل کاربر {u}</b> — {len(ms)} مدل", C.KB(rows)

SETTINGS = [("enabled", "سرویس هوش مصنوعی", "bool"), ("credits_enabled", "سیستم اعتبار", "bool"),
            ("credits_secretary", "کسر اعتبار از منشی هوشمند", "bool"),
            ("credits_initial", "اعتبار اولیه‌ی کاربر جدید", "int"), ("credits_daily", "سقف اعتبار روزانه (ریست خودکار)", "int")]
_DEF = {"enabled": 1, "credits_enabled": 0, "credits_secretary": 0, "credits_initial": 20, "credits_daily": 50}

def v_ais(rest, p):
    if not is_admin():
        return denied()
    rows = []
    for key, label, kind in SETTINGS:
        v = aidb.setting_int(key, _DEF[key])
        rows.append([B(f"{label}: {C.tick(v == 1) if kind == 'bool' else v}", callback_data=f"a:aia:set:{key}")])
    rows.append(back())
    return (f"{banner()}⚙️ <b>تنظیمات کلی</b>\n\nاعتبار: هر پاسخ موفق ۱ اعتبار کم می‌کند (خطا هزینه ندارد؛ ادمین معاف است). "
            "ریست روزانه یک‌بار در روز اعتبار را تا سقف بالا می‌برد."), C.KB(rows)

PROMPTS = {
    "ai_pname": ("🔌 <b>افزودن سرویس‌دهنده — مرحله ۱ از ۳</b>\n\nنام سرویس‌دهنده را بفرستید (حداکثر ۶۰ نویسه).", "aip:0"),
    "ai_purl": ("🔌 <b>مرحله ۲ از ۳</b>\n\nآدرس پایه (Base URL) را بفرستید.\nبدون اسلش پایانی، مثال: "
                "<code>https://api.groq.com/openai/v1</code>\nفقط https پذیرفته می‌شود.", "aip:0"),
    "ai_pkey": ("🔌 <b>مرحله ۳ از ۳</b>\n\nکلید API را بفرستید.\n🔒 پیام حاوی کلید برای امنیت <b>بلافاصله پس از دریافت حذف می‌شود</b>.", "aip:0"),
    "ai_ename": ("✏️ نام جدید را بفرستید (حداکثر ۶۰ نویسه).", None),
    "ai_eurl": ("✏️ آدرس جدید را بفرستید (بدون اسلش پایانی، فقط https).", None),
    "ai_ekey": ("✏️ کلید جدید را بفرستید.\n🔒 پیام حاوی کلید بلافاصله حذف می‌شود.", None),
    "ai_srch": ("🔎 عبارت جستجو را بفرستید (بخشی از نام مدل). برای حذف فیلتر «-» بفرستید.", None),
    "ai_uid": ("🔎 آیدی عددی کاربر را بفرستید.", "aiu"),
    "ai_cred": ("➕ تعداد اعتبار را بفرستید (عدد ۱ تا ۱٬۰۰۰٬۰۰۰).", None),
    "ai_set": ("✏️ مقدار جدید را بفرستید (عدد).", "ais"),
}

def v_aiw(rest, p):
    if not is_admin():
        return denied()
    st = C.AW.get(C.CUR.get()) or {}
    mode = st.get("mode")
    if mode not in PROMPTS and mode != "ai_lim":
        return "ℹ️ عملیاتی در جریان نیست.", C.KB([back()])
    if mode == "ai_lim":
        key = st["key"]
        _, label, kind, lo, hi = next(f for f in LIMIT_FIELDS if f[0] == key)
        cur = getattr(REGISTRY.get(st["pid"]).limits, key)
        hint = ("منطقه‌ی زمانی: <code>Asia/Tehran</code> یا <code>UTC+3:30</code>" if kind == "text"
                else f"بازه‌ی مجاز: {lo:g} تا {hi:g} (۰ = نامحدود در پارامترهایی که این معنی را دارند)")
        text, cancel = f"⚙️ <b>{esc(label)}</b>\n\nمقدار فعلی: <code>{esc(cur)}</code>\n{hint}\n\nمقدار جدید را بفرستید:", f"aipl:{st['pid']}"
    else:
        text, cancel = PROMPTS[mode]
        cancel = st.get("back") or cancel or "ai"
    return text, C.KB([[B("❌ انصراف", callback_data=f"a:{cancel}")]])

ADMIN_VIEW_FUNCS = {"ai": v_ai, "aip": v_aip, "aipv": v_aipv, "aipd": v_aipd, "aipl": v_aipl, "aiq": v_aiq, "aiqv": v_aiqv,
                    "aid": v_aid, "aida": v_aida, "aidm": v_aidm, "aiu": v_aiu, "aiuv": v_aiuv, "aium": v_aium,
                    "ais": v_ais, "aiw": v_aiw}

def ask(mode: str, back_to: Optional[str] = None, **kw):
    C.AW[C.CUR.get()] = {"mode": mode, "back": back_to, **kw}
    return "aiw", ""

async def cb_aia(q, rest):
    """a:aia:<action>:<args...>  -> (next view, toast)."""
    if not is_admin():
        return "menu", "⛔ فقط ادمین"
    FLASH["t"] = ""
    parts = rest.split(":")
    act, a = parts[0], parts[1:]
    num = lambda i: int(a[i]) if len(a) > i and a[i].lstrip("-").isdigit() else None
    pid = num(0)
    try:
        if act == "add":
            return ask("ai_pname", "aip:0")
        if act == "tgl" and aidb.provider_get(pid):
            x = aidb.provider_get(pid)
            aidb.provider_update(pid, active=not x["active"])
            return f"aipv:{pid}", "✅ فعال شد" if not x["active"] else "⏸ غیرفعال شد"
        if act == "ref":
            await C.rpc(q.answer, "⏳ در حال دریافت مدل‌ها…")
            try:
                n = await service.refresh_models(pid)
                flash(f"✅ لیست مدل‌ها جایگزین شد: <b>{n}</b> مدل")
            except Exception as e:
                flash(f"❌ دریافت مدل‌ها ناموفق بود:\n<code>{esc(service.admin_detail(e, 300))}</code>")
            return f"aipv:{pid}", ""
        if act == "tst":
            await C.rpc(q.answer, "⏳ در حال تست…")
            try:
                lat, snip = await service.test_provider(pid)
                flash(f"✅ اتصال موفق ({lat:.1f}s): <code>{esc(snip)}</code>")
            except Exception as e:
                flash(f"❌ تست ناموفق:\n<code>{esc(service.admin_detail(e, 300))}</code>")
            return f"aipv:{pid}", ""
        if act == "del" and aidb.provider_get(pid):
            service.delete_provider(pid)
            flash("🗑 سرویس‌دهنده و مدل‌هایش حذف شد.")
            return "aip:0", "حذف شد"
        if act in ("edn", "edu", "edk") and aidb.provider_get(pid):
            return ask({"edn": "ai_ename", "edu": "ai_eurl", "edk": "ai_ekey"}[act], f"aipv:{pid}", pid=pid)
        if act == "typ" and aidb.provider_get(pid):
            x = aidb.provider_get(pid)
            kinds = sorted(adapters.ADAPTERS)
            nxt = kinds[(kinds.index(x["type"]) + 1) % len(kinds)] if x["type"] in kinds else kinds[0]
            service.update_provider(pid, type=nxt)
            return f"aipv:{pid}", f"نوع: {nxt}"
        if act == "lim":
            key = a[1] if len(a) > 1 else ""
            f = next((f for f in LIMIT_FIELDS if f[0] == key), None)
            if not f or not aidb.provider_get(pid):
                return "aiq", "نامعتبر"
            if f[2] == "bool":
                REGISTRY.set_limit(pid, key, 0 if getattr(REGISTRY.get(pid).limits, key) else 1)
                return f"aipl:{pid}", "ذخیره شد"
            return ask("ai_lim", f"aipl:{pid}", pid=pid, key=key)
        if act == "limd" and aidb.provider_get(pid):
            aidb.limits_set(pid, {})
            REGISTRY.get(pid).set_limits(Limits())
            return f"aipl:{pid}", "پیش‌فرض‌ها اعمال شد"
        if act in ("pau", "fl", "rc") and aidb.provider_get(pid):
            g = REGISTRY.get(pid)
            if act == "pau":
                g.resume() if g.paused else g.pause()
                msg = "▶️ از سر گرفته شد" if not g.paused else "⏸ متوقف شد"
            elif act == "fl":
                msg = f"🧹 {g.flush()} درخواست از صف حذف شد"
            else:
                g.reset_counters()
                msg = "♻️ شمارنده‌ها ریست شد"
            flash(msg)
            return f"aiqv:{pid}", msg
        if act == "dt":
            mid, ppid, pg = num(0), num(1), num(2) or 0
            if aidb.default_has(mid):
                aidb.default_remove(mid)
            else:
                aidb.default_add(mid)
            return f"aidm:{ppid}:{pg}", "ذخیره شد"
        if act in ("dup", "ddn", "dpr", "drm"):
            if act == "dup":
                aidb.default_move(pid, -1)
            elif act == "ddn":
                aidb.default_move(pid, 1)
            elif act == "dpr":
                aidb.default_set_primary(pid)
            else:
                aidb.default_remove(pid)
            return "aid", "ذخیره شد"
        if act == "srch":
            return ask("ai_srch", f"aidm:{pid}:0", pid=pid)
        if act == "srchx":
            FILT.pop(pid, None)
            return f"aidm:{pid}:0", "فیلتر حذف شد"
        if act == "uid":
            return ask("ai_uid", "aiu")
        if act == "cr":
            return ask("ai_cred", f"aiuv:{pid}", uid=pid)
        if act == "usm":
            u, mid = num(0), num(1)
            mod = aidb.model_get(mid)
            if mod and mod["provider_active"]:
                aidb.user_set_model(u, mid, admin_set=True)
                flash(f"✅ مدل کاربر {u}: {esc(aidb.model_label(mod))}")
            return f"aiuv:{u}", ""
        if act == "uc":
            aidb.user_set_model(pid, None)
            return f"aiuv:{pid}", "انتخاب مدل حذف شد"
        if act == "set":
            key = a[0] if a else ""
            kind = next((k for kk, _, k in SETTINGS if kk == key), None)
            if kind == "bool":
                aidb.setting_set(key, 0 if aidb.setting_int(key, _DEF[key]) else 1)
                return "ais", "ذخیره شد"
            if kind == "int":
                return ask("ai_set", "ais", key=key)
    except Exception as e:
        C.log.exception("ai admin cb")
        flash(f"❌ خطا: <code>{esc(service.admin_detail(e, 200))}</code>")
        return "ai", ""
    return "ai", "نامعتبر"

async def reply_view(m, view: str):
    await C.put(m, lambda: C.admin_view(view))

async def in_pname(m, st, text):
    if not is_admin():
        return
    name = text.strip()
    if not name or len(name) > 60:
        return await C.rpc(m.reply_text, "❌ نام باید بین ۱ تا ۶۰ نویسه باشد. دوباره بفرستید:")
    st.update(mode="ai_purl", name=name)
    await reply_view(m, "aiw")

async def in_purl(m, st, text):
    if not is_admin():
        return
    url = validate_base_url(text)
    if not url:
        return await C.rpc(m.reply_text, f"❌ {BAD_URL}")
    st.update(mode="ai_pkey", url=url)
    await reply_view(m, "aiw")

async def in_pkey(m, st, text):
    """Step 3: the message holding the key is deleted at once; incomplete wizard data cancels the operation."""
    if not is_admin():
        return
    key = text.strip()
    try:
        await C.rpc(m.delete)
    except Exception:
        pass
    C.AW.pop(C.CUR.get(), None)
    name, url = st.get("name"), st.get("url")
    if not (name and url and key):
        return await C.rpc(m.reply_text, "❌ اطلاعات مراحل قبل ناقص است؛ عملیات لغو شد.")
    pid = service.add_provider(name, url, key)
    kind = aidb.provider_get(pid)["type"]
    wait = await C.rpc(m.reply_text, f"⏳ سرویس‌دهنده ذخیره شد (نوع: {kind}). در حال دریافت لیست مدل‌ها…")
    try:
        n = await service.refresh_models(pid)
        flash(f"✅ سرویس‌دهنده اضافه شد و <b>{n}</b> مدل ذخیره شد.")
    except Exception as e:
        flash("⚠️ سرویس‌دهنده اضافه شد ولی دریافت مدل‌ها ناموفق بود (بعداً «به‌روزرسانی مدل‌ها» را بزنید):\n"
              f"<code>{esc(service.admin_detail(e, 300))}</code>")
    await reply_view(m, f"aipv:{pid}")

async def in_ename(m, st, text):
    if not is_admin():
        return
    name = text.strip()
    if not name or len(name) > 60:
        return await C.rpc(m.reply_text, "❌ نام باید بین ۱ تا ۶۰ نویسه باشد.")
    service.update_provider(st["pid"], name=name)
    C.AW.pop(C.CUR.get(), None)
    flash("✅ نام ذخیره شد.")
    await reply_view(m, f"aipv:{st['pid']}")

async def in_eurl(m, st, text):
    if not is_admin():
        return
    url = validate_base_url(text)
    if not url:
        return await C.rpc(m.reply_text, f"❌ {BAD_URL}")
    # امنیت: با تغییر آدرس، کلید قبلی پاک می‌شود تا هرگز به سرور جدید ارسال نشود
    service.update_provider(st["pid"], base_url=url, type=adapters.detect_type(url), api_key="")
    C.AW.pop(C.CUR.get(), None)
    flash("✅ آدرس ذخیره شد و نوع دوباره تشخیص داده شد.\n⚠️ به‌دلیل امنیت، کلید قبلی پاک شد؛ کلید را دوباره وارد کنید.")
    await reply_view(m, f"aipv:{st['pid']}")

async def in_ekey(m, st, text):
    if not is_admin():
        return
    try:
        await C.rpc(m.delete)
    except Exception:
        pass
    key = text.strip()
    C.AW.pop(C.CUR.get(), None)
    if not key:
        return await C.rpc(m.reply_text, "❌ کلید خالی است.")
    service.update_provider(st["pid"], api_key=key)
    flash("✅ کلید ذخیره شد (پیام شما حذف شد).")
    await reply_view(m, f"aipv:{st['pid']}")

async def in_lim(m, st, text):
    if not is_admin():
        return
    val, err = limiter.validate_limit(st["key"], text)
    if err:
        return await C.rpc(m.reply_text, f"❌ {err}")
    REGISTRY.set_limit(st["pid"], st["key"], val)
    C.AW.pop(C.CUR.get(), None)
    flash("✅ ذخیره شد و همین لحظه اعمال شد.")
    await reply_view(m, f"aipl:{st['pid']}")

async def in_srch(m, st, text):
    if not is_admin():
        return
    t = text.strip()
    if t in ("-", "0", ""):
        FILT.pop(st["pid"], None)
    else:
        FILT[st["pid"]] = t[:40]
    C.AW.pop(C.CUR.get(), None)
    await reply_view(m, f"aidm:{st['pid']}:0")

async def in_uid(m, st, text):
    if not is_admin():
        return
    t = text.strip().translate(C.FA_DIGITS)
    if not t.isdigit():
        return await C.rpc(m.reply_text, "❌ آیدی باید عددی باشد.")
    C.AW.pop(C.CUR.get(), None)
    await reply_view(m, f"aiuv:{int(t)}")

async def in_cred(m, st, text):
    if not is_admin():
        return
    t = text.strip().translate(C.FA_DIGITS)
    if not t.isdigit() or not 1 <= int(t) <= 1_000_000:
        return await C.rpc(m.reply_text, "❌ عدد باید بین ۱ تا ۱٬۰۰۰٬۰۰۰ باشد.")
    n, u = int(t), st["uid"]
    total = aidb.credits_add(u, n)
    C.AW.pop(C.CUR.get(), None)
    aiglue.bot_note(u, f"💳 <b>{n}</b> اعتبار به حساب شما اضافه شد. اعتبار فعلی: <b>{total}</b>")
    flash(f"✅ {n} اعتبار اضافه شد و به کاربر اطلاع داده شد.")
    await reply_view(m, f"aiuv:{u}")

async def in_set(m, st, text):
    if not is_admin():
        return
    t = text.strip().translate(C.FA_DIGITS)
    if not t.isdigit() or int(t) > 10_000_000:
        return await C.rpc(m.reply_text, "❌ یک عدد معتبر بفرستید.")
    aidb.setting_set(st["key"], int(t))
    C.AW.pop(C.CUR.get(), None)
    await reply_view(m, "ais")

INPUTS = {"ai_pname": in_pname, "ai_purl": in_purl, "ai_pkey": in_pkey, "ai_ename": in_ename, "ai_eurl": in_eurl,
          "ai_ekey": in_ekey, "ai_lim": in_lim, "ai_srch": in_srch, "ai_uid": in_uid, "ai_cred": in_cred, "ai_set": in_set}

def register_keys():
    C.reg_btn(
        ("a:aip:0", "سرویس‌دهنده‌ها"), ("a:aid", "مدل‌های پیش‌فرض"), ("a:aiq", "صف‌ها و محدودیت‌ها"), ("a:aiu", "کاربران و اعتبار"),
        ("a:ais", "تنظیمات کلی هوش مصنوعی"), ("a:aia:add", "افزودن سرویس‌دهنده"), ("a:aia:tgl", "فعال/غیرفعال سرویس‌دهنده"),
        ("a:aia:ref", "به‌روزرسانی مدل‌ها"), ("a:aia:tst", "تست اتصال"), ("a:aiqv", "صف و محدودیت سرویس‌دهنده"),
        ("a:aia:edn", "ویرایش نام"), ("a:aia:edu", "ویرایش آدرس"), ("a:aia:edk", "ویرایش کلید"), ("a:aia:typ", "نوع سرویس‌دهنده"),
        ("a:aipd", "حذف سرویس‌دهنده"), ("a:aia:del", "تأیید حذف سرویس‌دهنده"), ("a:aia:lim", "تنظیم محدودیت"),
        ("a:aia:limd", "بازگشت به پیش‌فرض محدودیت‌ها"), ("a:aia:pau", "توقف/ادامه‌ی صف"), ("a:aia:fl", "تخلیه‌ی صف"),
        ("a:aia:rc", "ریست شمارنده‌ها"), ("a:aipl", "محدودیت‌های سرویس‌دهنده"), ("a:aida", "افزودن مدل پیش‌فرض"),
        ("a:aia:dup", "بالا بردن مدل"), ("a:aia:ddn", "پایین بردن مدل"), ("a:aia:dpr", "مدل اصلی"), ("a:aia:drm", "حذف مدل پیش‌فرض"),
        ("a:aia:cr", "افزودن اعتبار کاربر"), ("a:aium", "تنظیم مدل کاربر"), ("a:aia:uc", "حذف انتخاب مدل کاربر"),
        ("a:aia:srch", "جستجوی مدل"), ("a:aia:srchx", "حذف فیلتر جستجو"), ("a:aia:uid", "جستجوی کاربر با آیدی"),
        ("a:aia:set:enabled", "سرویس هوش مصنوعی"), ("a:aia:set:credits_enabled", "سیستم اعتبار"),
        ("a:aia:set:credits_initial", "اعتبار اولیه"), ("a:aia:set:credits_daily", "سقف اعتبار روزانه"),
        ("a:aia:set:credits_secretary", "کسر اعتبار از منشی هوشمند"),
    )
    C.KEY_RULES.extend([
        (re.compile(r"a:aia:(tgl|ref|tst|edn|edu|edk|typ|del|limd|pau|fl|rc|dup|ddn|dpr|drm|cr|uc|srch|srchx):.+"), r"a:aia:\1"),
        (re.compile(r"a:aia:lim:.+"), "a:aia:lim"),
        (re.compile(r"a:(aipd|aipl|aiqv|aium):[^:]+"), r"a:\1"),
    ])

def install() -> None:
    register_keys()
    for op, fn in ADMIN_VIEW_FUNCS.items():
        C.ADMIN_VIEWS[op] = fn
    C.ADMIN_CBS["aia"] = cb_aia
    C.ADMIN_INPUTS.update(INPUTS)
    C.ADMIN_ROWS["menu"].append(lambda: [[B("🤖 هوش مصنوعی", callback_data="a:ai")]])
