import html
import re
import core as C
from pyrogram.types import InlineKeyboardButton as B
from . import agroup, xpdb
DENY = "⛔ فقط ادمین اصلی می‌تواند این را تغییر دهد"

def esc(s):
    return html.escape(str(s), quote=False)

def is_main():
    return C.CUR.get() == C.ADMIN_ID

def label(u):
    rec = xpdb.user_get(u) or {}
    name = rec.get("name") or ""
    un = f" @{rec['un']}" if rec.get("un") else ""
    return f"<code>{u}</code>" + (f" {esc(name)}{esc(un)}" if name else "")

def v_adm(rest, p):
    env = [u for u in C.ADMIN_IDS[1:]]
    panel = list(C.D["cfg"]["admins"])
    lines = [f"👑 ادمین اصلی: {label(C.ADMIN_ID)} (غیرقابل حذف)"]
    lines.append("🔒 از فایل .env: " + ("، ".join(label(u) for u in env) if env else "—"))
    lines.append("🧩 از پنل: " + ("، ".join(label(u) for u in panel) if panel else "—"))
    txt = ("👮 <b>مدیریت ادمین‌ها</b>\n\n" + "\n".join(lines) +
           "\n\nادمین‌ها از دو منبع ادغام می‌شوند: <code>ADMIN_ID=123,456</code> در فایل .env (اولین آیدی ادمین اصلی است) و افزودن از همین پنل. "
           "ادمین‌های .env فقط از طریق فایل .env حذف می‌شوند.\nفقط ادمین اصلی می‌تواند ادمین اضافه یا حذف کند.")
    rows = [[B("➕ افزودن ادمین", callback_data="a:admadd")]]
    rows += [[B(f"❌ {u}", callback_data=f"a:admrm:{u}")] for u in panel[:20]]
    rows.append([C.BK("a:set")])
    return txt, C.KB(rows)

def v_admadd(rest, p):
    return ("➕ <b>افزودن ادمین</b>\n\nآیدی عددی یا یوزرنیم را بفرستید؛ چند مورد را با فاصله یا خط جدید جدا کنید. "
            "کاربر باید قبلاً ربات را /start کرده باشد.", C.KB([[C.BK("a:adm")]]))

def v_admrm(rest, p):
    u = int(rest) if rest.isdigit() else 0
    if u not in C.D["cfg"]["admins"]:
        return v_adm("", 0)
    return (f"⚠️ <b>حذف ادمین</b>\n\n{label(u)}\nاز لیست ادمین‌ها حذف شود؟",
            C.KB([[B("✅ بله", callback_data=f"a:admx:{u}"), B("❌ خیر", callback_data="a:adm")]]))

def v_set(rest, p):
    on = C.demo_on()
    txt = ("⚙️ <b>تنظیمات</b>\n\n🧪 <b>حالت تست ربات (Demo)</b>: " + ("روشن ✅" if on else "خاموش ❌") +
           "\nروشن: هر کاربر غیرادمین با /start فقط می‌تواند همه‌ی بخش‌ها، منوها و دکمه‌ها را ببیند (بدون هیچ تغییری). "
           "گیت‌ها مانع مشاهده نمی‌شوند و هیچ داده‌ای نوشته نمی‌شود. داده‌های واقعی کاربران نمایش داده نمی‌شود.\nفقط ادمین اصلی می‌تواند آن را تغییر دهد.")
    rows = [[B(f"🧪 حالت تست ربات: {'روشن' if on else 'خاموش'}", callback_data="a:demot")],
            [B("👮 مدیریت ادمین‌ها", callback_data="a:adm")], [C.BK("a:menu")]]
    return txt, C.KB(rows)

def v_democ(rest, p):
    return ("⚠️ <b>روشن کردن حالت تست</b>\n\nبا روشن‌شدن، همه‌ی کاربران غیرادمین (حتی کاربران فعلی) فقط حالت مشاهده خواهند داشت و "
            "نمی‌توانند از ربات استفاده یا خرید کنند. محاسبه‌ی xp🔮 تا زمان خاموش‌شدن این حالت متوقف می‌شود. یوزرباتِ فعالِ کاربران همچنان کار می‌کند.\n\nروشن شود؟",
            C.KB([[B("✅ بله، روشن شود", callback_data="a:demox"), B("❌ خیر", callback_data="a:set")]]))

async def cb_demot(q, rest):
    if not is_main():
        return "set", DENY
    if C.demo_on():
        C.D["cfg"]["demo"] = False
        C.save_data()
        agroup.act(C.CUR.get(), "🧪 حالت تست خاموش شد")
        return "set", "🧪 خاموش شد"
    return "democ", ""

async def cb_demox(q, rest):
    if not is_main():
        return "set", DENY
    C.D["cfg"]["demo"] = True
    C.save_data()
    agroup.act(C.CUR.get(), "🧪 حالت تست روشن شد")
    return "set", "🧪 روشن شد"

async def cb_admadd(q, rest):
    if not is_main():
        return "adm", DENY
    C.AW[C.CUR.get()] = {"mode": "adm_add"}
    return "admadd", ""

async def cb_admx(q, rest):
    if not is_main():
        return "adm", DENY
    u = int(rest) if rest.isdigit() else 0
    if u not in C.D["cfg"]["admins"]:
        return "adm", "ℹ️ یافت نشد"
    C.D["cfg"]["admins"].remove(u)
    C.sync_admins()
    C.save_data()
    C.AW.pop(u, None)
    if not C.allowed(u):
        await C.scoped(u, C.stop_session, u)
    agroup.act(C.CUR.get(), "👮 ادمین حذف شد", f"هدف: <code>{u}</code>")
    await C.rpc(C.bot.send_message, u, "ℹ️ دسترسی ادمین شما از ربات برداشته شد.")
    return "adm", "➖ حذف شد"

async def in_adm(m, st, text):
    if not is_main():
        return
    ids, names, bad = C.parse_entries(text)
    for n in names:
        i = await C.lookup(n)
        if i:
            ids.append(i)
        else:
            bad.append("@" + n)
    added, dup, banned = [], [], []
    for i in dict.fromkeys(ids):
        if C.is_admin(i):
            dup.append(str(i))
        elif C.banned(i):
            banned.append(str(i))
        else:
            C.D["cfg"]["admins"].append(i)
            added.append(str(i))
    C.sync_admins()
    C.save_data()
    for i in added:
        await C.rpc(C.bot.send_message, int(i), "👮 شما به‌عنوان ادمین ربات اضافه شدید. برای دسترسی به پنل /start بزنید.")
        agroup.act(C.CUR.get(), "👮 ادمین اضافه شد", f"هدف: <code>{i}</code>")
    out = []
    for title, v in (("✅ اضافه شد", added), ("♻️ از قبل ادمین بود", dup), ("🚫 بن‌شده (ابتدا رفع بن کنید)", banned), ("⚠️ نامعتبر/یافت نشد", bad)):
        if v:
            out.append(f"{title}: " + esc(" ".join(v[:20])))
    C.AW.pop(C.CUR.get(), None)

    def make():
        t, kb = v_adm("", 0)
        return ("\n".join(out) or "ℹ️ تغییری نبود.") + "\n\n" + t, kb
    await C.put(m, make)

def install():
    C.KEY_RULES.append((re.compile(r"a:(admrm|admx):\d+"), r"a:\1"))
    C.reg_btn(("a:demot", "حالت تست ربات"), ("a:demox", "تأیید روشن کردن حالت تست"), ("a:admadd", "افزودن ادمین"),
              ("a:admrm", "حذف ادمین"), ("a:admx", "تأیید حذف ادمین"))
    C.ADMIN_VIEWS.update({"adm": v_adm, "admadd": v_admadd, "admrm": v_admrm, "set": v_set, "democ": v_democ})
    C.ADMIN_CBS.update({"demot": cb_demot, "demox": cb_demox, "admadd": cb_admadd, "admx": cb_admx})
    C.ADMIN_INPUTS["adm_add"] = in_adm
    C.ADMIN_ROWS["menu"].append(lambda: [[B("⚙️ تنظیمات", callback_data="a:set")], [B("👮 ادمین‌ها", callback_data="a:adm")]])
