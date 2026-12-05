import core as C
from pyrogram import StopPropagation, filters
from pyrogram.types import InlineKeyboardButton as B
from . import engine, presence, secretary, store, util
TOOLS = {
    "clock": ("⏰", "ساعت کنار اسم"),
    "emoji": ("💎", "ایموجی پرمیوم"),
    "react": ("❤️", "ریکشن خودکار"),
    "bold": ("🅱️", "فرمت بلد"),
    "code": ("💻", "فرمت کد"),
    "quote": ("💬", "فرمت کوت"),
    "link": ("🔗", "فرمت هایپرلینک"),
    "lp": ("🖼", "پیش‌نمایش لینک"),
    "online": ("🟢", "آنلاین دائمی"),
    "act": ("🎭", "اکشن‌ها"),
    "leave": ("🚪", "لفت"),
    "sec": ("🤖", "منشی خودکار"),
    "fwd": ("📨", "فوروارد کانال به کانال"),
    "banner": ("📢", "ارسال بنر"),
    "json": ("🧾", "جیسون"),
    "queue": ("📋", "صف‌ها"),
}
FMT = ("bold", "code", "quote", "link", "lp")
ROWS = [("online", "act"), ("leave", "sec"), ("fwd", "banner"), ("json", "queue")]
SHORT = {"online": "آنلاین", "act": "اکشن‌ها", "leave": "لفت", "sec": "منشی", "fwd": "فوروارد",
         "banner": "بنر", "json": "جیسون", "queue": "صف‌ها"}

def uid():
    return C.CUR.get()

def sec_state():
    return secretary.SEC.get(uid()) or secretary.load(uid())

def word(v):
    return "روشن" if v else "خاموش"

def is_on(tool):
    u, S = uid(), C.S()
    if tool == "clock":
        return bool(S["clock"]["on"])
    if tool in ("emoji", "react"):
        return bool(S[tool]["on"])
    if tool in ("bold", "code", "quote", "link", "lp"):
        return bool(S["fmt"][tool])
    if tool == "online":
        return bool(store.kget(u, "online", False))
    if tool == "sec":
        return bool(sec_state()["on"])
    if tool == "queue":
        return None
    return bool(util.feat_on(u, tool))

def label(tool):
    ic = TOOLS[tool][0]
    if tool == "queue":
        n = len(engine.uid_jobs(uid()))
        return f"{ic} {SHORT[tool]}" + (f" ({n})" if n else "")
    return f"{ic} {SHORT[tool]}"

def rows_main():
    return [[B(label(t), callback_data=f"m:tl_{t}") for t in r] for r in ROWS]

def line_main():
    n = len(engine.uid_jobs(uid()))
    return (f"🟢 آنلاین دائمی: {C.tick(is_on('online'))} | 🤖 منشی: {C.tick(is_on('sec'))}"
            + (f" | 📋 صف فعال: {n}" if n else ""))

def code(*cmds):
    return "\n".join(f"<code>{c}</code>" for c in cmds)

def body(tool):
    S = C.S()
    if tool == "clock":
        return (f"ساعت (با فونت انتخابی) کنار نام اکانت شما قرار می‌گیرد و خودکار به‌روز می‌شود؛ با خاموش‌کردن، نام اصلی برمی‌گردد.\n\n"
                f"🔤 فونت فعلی: {S['clock']['font']}",
                code(".ساعت روشن", ".ساعت خاموش", ".لیست فونت", ".فونت 3"))
    if tool == "emoji":
        return ("ایموجی‌های ثبت‌شده در پیام‌های شما خودکار با ایموجی پرمیوم جایگزین می‌شوند (از طریق ربات هلپر، بدون نیاز به Premium).\n\n"
                f"📦 ایموجی‌های ثبت‌شده: {len(S['emoji']['map'])}",
                code(".ایموجی افزودن", ".ایموجی تنظیم 😂", ".ایموجی حذف 😂", ".ایموجی لیست", ".ایموجی پاکسازی",
                     ".ایموجی روشن", ".ایموجی خاموش") + "\nℹ️ ریپلای روی پیامی که ایموجی پرمیوم دارد (یا فوروارد آن به ربات).")
    if tool == "react":
        return ("به پیام‌های کاربران انتخاب‌شده خودکار ریکشن می‌دهد.\n\n"
                f"👥 کاربران ثبت‌شده: {len(S['react']['users'])}",
                code(".ریکشن 😍", ".ریکشن 😍 @username", ".ریکشن حذف", ".ریکشن لیست", ".ریکشن پاکسازی",
                     ".ریکشن روشن", ".ریکشن خاموش") + "\nℹ️ <code>.ریکشن 😍</code> را روی پیام کاربر ریپلای کنید.")
    if tool == "bold":
        return ("همه‌ی پیام‌های شما به‌صورت بلد (ضخیم) فرستاده می‌شود.", code(".فرمت بلد روشن", ".فرمت بلد خاموش"))
    if tool == "code":
        return ("پیام‌ها داخل بلاک کد فرستاده می‌شوند.\nℹ️ «کد» با بقیه‌ی فرمت‌ها و ایموجی پرمیوم ترکیب نمی‌شود.",
                code(".فرمت کد روشن", ".فرمت کد خاموش"))
    if tool == "quote":
        return ("پیام‌ها به‌صورت نقل‌قول (کوت) فرستاده می‌شوند.", code(".فرمت کوت روشن", ".فرمت کوت خاموش"))
    if tool == "link":
        url = S["fmt"]["url"]
        return ("همه‌ی پیام‌های شما به لینک تنظیم‌شده هایپرلینک می‌شوند (هر لینکی: https، www، t.me، tg://، mailto و ...).\n\n"
                "🔗 لینک فعلی: " + (f"<code>{C.html.escape(url)}</code>" if url else "—") + "\nℹ️ قبل از روشن‌کردن، لینک را ست کنید.",
                code(".فرمت هایپرلینک @username", ".فرمت هایپرلینک روشن", ".فرمت هایپرلینک خاموش"))
    if tool == "lp":
        return ("کارت پیش‌نمایش لینک در پیام‌های هایپرلینک‌شده نمایش داده می‌شود.",
                code(".فرمت پیش‌نمایش روشن", ".فرمت پیش‌نمایش خاموش", ".فرمت وضعیت", ".فرمت ریست"))
    if tool == "online":
        return ("اکانت شما حتی وقتی اپ تلگرام روی گوشی بسته است برای همه آنلاین دیده می‌شود (ارسال دوره‌ای وضعیت با فاصله‌ی "
                "رندوم؛ ارسال پیام و اکشن‌ها وضعیت را خراب نمی‌کنند).\n\n"
                "⚠️ اگر «آخرین بازدید» را مخفی کرده باشید، دیگران فقط «اخیراً» می‌بینند نه آنلاین.\n"
                "⚠️ تا وقتی یک سشن آنلاین است، نوتیفیکیشن گوشی ممکن است دیرتر برسد یا بی‌صدا شود.",
                code(".آنلاین روشن", ".آنلاین خاموش"))
    if tool == "act":
        names = "، ".join(presence.avail())
        return ("نمایش اکشن چت (تایپ، ضبط ویس، ارسال عکس و ...) در PV و گروه؛ هر چند ثانیه تکرار می‌شود تا مدت تعیین‌شده تمام شود "
                "یا توقفش بدهید.\n\n<b>نوع‌ها:</b> " + names,
                code(".اکشن تایپ 90", ".اکشن لیست", ".اکشن وضعیت", ".اکشن مدت 120", ".اکشن توقف", ".اکشن توقف همه")
                + "\nℹ️ مدت به ثانیه یا مثل <code>5m</code> / <code>1h</code>.")
    if tool == "leave":
        return ("لیست همه‌ی گروه‌ها و کانال‌های اکانت با دکمه‌ی شیشه‌ای و صفحه‌بندی جدا. گروه‌ها/کانال‌ها را ☑️/⬜️ انتخاب کنید "
                "(یا «همه‌ی این لیست» / «انتخاب همه») و «شروع» بزنید؛ با دکمه‌ی «🚪 لفت» کنار هر چت هم می‌توانید همان چت را "
                "فوری و با تأیید لفت بدهید، یا «لفت همه» برای گروه‌ها/کانال‌ها. صف‌ها رندوم ۱ تا ۲۰ دقیقه است (مورد اول فوری). "
                "چت‌هایی که مالکشان هستید قابل انتخاب نیستند.", code(".لفت"))
    if tool == "sec":
        st = sec_state()
        return ("به پیام‌هایی که دقیقاً با «سوال» ثبت‌شده مطابقت دارند (با نرمال‌سازی فاصله، ی/ي، ک/ك و حروف) سریع جواب می‌دهد؛ "
                "در گروه به‌صورت ریپلای. جواب به ربات‌ها و پیام‌های خودتان داده نمی‌شود و کول‌داون ضداسپم دارد.\n\n"
                f"📦 جفت‌های ثبت‌شده: {len(st['q'])}",
                code(".منشی افزودن سلام:سلام عزیز", ".منشی حذف سلام", ".منشی لیست", ".منشی پاکسازی", ".منشی روشن",
                     ".منشی خاموش", ".منشی پیوی روشن", ".منشی گروه خاموش"))
    if tool in ("fwd", "banner"):
        u = uid()
        opts = (f"\n\n🙈 حذف کپشن مدیا: {word(bool(store.kget(u, 'caps', False)))}"
                f"\n🏷 بج فوروارد: {word(bool(store.kget(u, 'badge', False)))}"
                "\nℹ️ با بج روشن، حذف کپشن اعمال نمی‌شود. تنظیم کپشن و بج بین فوروارد و بنر مشترک است.")
        if tool == "fwd":
            return ("N پیام آخر کانال/گروه مبدأ را به‌ترتیب قدیم به جدید، آلبوم‌ها سالم و پیش‌فرض بدون بج فوروارد، با صف رندوم "
                    "(پیش‌فرض ۱ تا ۲۰ دقیقه) به مقصد می‌فرستد. ادمین‌بودن شما در مقصد و محدودیت فوروارد مبدأ قبل از شروع بررسی می‌شود."
                    + opts, code(".فوروارد @مبدأ:@مقصد:20", ".فوروارد کپشن روشن", ".فوروارد کپشن خاموش",
                                 ".فوروارد بج روشن", ".فوروارد بج خاموش", ".فوروارد بازه 1 20"))
        return ("روی یک پیام (یا آلبوم) ریپلای کنید و گروه‌ها/کانال‌ها را با دکمه‌ی شیشه‌ای انتخاب کنید "
                "(تکی، چندتایی یا همه)؛ با صف رندوم و بدون بج فوروارد ارسال می‌شود. چت‌های محدود (اسلو مود، بن، بسته) رد می‌شوند "
                "و علتشان در گزارش می‌آید." + opts,
                code(".بنر", ".بنر کپشن روشن", ".بنر کپشن خاموش", ".بنر بج روشن", ".بنر بج خاموش", ".صف بازه بنر 1 20"))
    if tool == "json":
        return ("اطلاعات کامل پیام ریپلای‌شده را به‌صورت JSON در بلاک کد نشان می‌دهد؛ اگر طولانی باشد به‌صورت فایل می‌فرستد.",
                code(".جیسون") + "\nℹ️ روی یک پیام ریپلای کنید.")
    jobs = engine.uid_jobs(uid())
    stat = f"\n\n📋 صف فعال: {len(jobs)}" if jobs else "\n\nℹ️ صف فعالی ندارید."
    return ("مدیریت صف‌های لفت، فوروارد و بنر: وضعیت، لغو، اتمام فوری و تنظیم بازه‌ی تأخیر رندوم." + stat,
            code(".صف وضعیت", ".صف لغو [شناسه|همه]", ".صف تمام [شناسه|همه]", ".صف بازه فوروارد 1 20", ".صف بازه بنر 1 20"))

def page(tool):
    ic, title = TOOLS[tool]
    desc, cmds = body(tool)
    on = is_on(tool)
    head = f"{ic} <b>{title}</b>" + ("" if on is None else f" — {C.tick(on)} {word(on)}")
    text = f"{head}\n\n{desc}\n\n<b>دستورات</b>\n{cmds}"
    rows = []
    if on is not None:
        rows.append([B("🔴 خاموش کردن" if on else "🟢 روشن کردن", callback_data=f"tl:{tool}:t")])
    if tool == "clock":
        rows.append([B("🔤 انتخاب فونت", callback_data="m:font")])
    if tool == "sec":
        st = sec_state()
        rows.append([B(f"💬 پیوی: {word(st['pv'])}", callback_data="tl:sec:pv"),
                     B(f"👥 گروه: {word(st['gp'])}", callback_data="tl:sec:gp")])
    if tool in ("fwd", "banner"):
        u = uid()
        rows.append([B(f"🙈 حذف کپشن: {word(bool(store.kget(u, 'caps', False)))}", callback_data=f"tl:{tool}:caps"),
                     B(f"🏷 بج فوروارد: {word(bool(store.kget(u, 'badge', False)))}", callback_data=f"tl:{tool}:badge")])
    rows.append([B("🔙 بازگشت", callback_data="m:fmtb" if tool in FMT else "m:main")])
    return text, C.KB(rows)

async def toggle(tool):
    u, S = uid(), C.S()
    if tool == "clock":
        await C.set_clock(not S["clock"]["on"])
        return "⏰ " + word(S["clock"]["on"]), False
    if tool in ("emoji", "react"):
        S[tool]["on"] = not S[tool]["on"]
        C.save_data()
        return word(S[tool]["on"]), False
    if tool in ("bold", "code", "quote", "lp", "link"):
        f = S["fmt"]
        if tool == "link" and not f["url"]:
            return "اول لینک را با .فرمت هایپرلینک @username ست کنید", True
        f[tool] = not f[tool]
        C.save_data()
        return word(f[tool]), False
    if tool == "online":
        v = not is_on("online")
        store.kset(u, "online", v)
        if v:
            presence.online_start(u)
        else:
            await presence.online_stop(u)
        return "🟢 روشن شد" if v else "🔴 خاموش شد", False
    if tool == "sec":
        st = sec_state()
        st["on"] = not st["on"]
        store.kset(u, "sec_on", st["on"])
        return "🤖 " + word(st["on"]), False
    v = not util.feat_on(u, tool)
    store.kset(u, "f_" + tool, v)
    if tool == "act" and not v:
        await presence.act_stop(u)
    return "✅ روشن شد" if v else "⛔ خاموش شد", False

async def on_tl(c, q):
    if not (q.data or "").startswith("tl:"):
        return
    try:
        p = q.data.split(":")
        tool, op = p[1], p[2] if len(p) > 2 else ""
        if tool not in TOOLS:
            return await C.rpc(q.answer)
        note = ""
        if op == "t" and tool != "queue":
            note, alert = await toggle(tool)
            if alert:
                return await C.rpc(q.answer, note, show_alert=True)
        elif tool == "sec" and op in ("pv", "gp"):
            st = sec_state()
            st[op] = not st[op]
            store.kset(uid(), "sec_" + op, st[op])
        elif tool in ("fwd", "banner") and op in ("caps", "badge"):
            store.kset(uid(), op, not store.kget(uid(), op, False))
        await C.show(q, lambda: page(tool), note)
    except StopPropagation:
        raise
    except Exception as e:
        C.log.exception("tool panel cb")
        await C.rpc(q.answer, f"خطا: {util.reason(e)}"[:190], show_alert=True)
    raise StopPropagation

C.bot.on_callback_query(filters.regex(r"^tl:"), group=-50)(on_tl)

def install():
    C.PAGES.update({f"tl_{t}": (lambda t=t: page(t)) for t in TOOLS})
    C.PAGES["fmtb"] = C.PAGES["fmt"]
    C.PANEL_ROWS.append(rows_main)
    C.PANEL_LINES.append(line_main)
