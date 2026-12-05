import asyncio
import re
import secrets
import time
import core as C
from pyrogram import StopPropagation, filters
from pyrogram.types import InlineKeyboardButton as B
from pyrogram.types import InlineQueryResultArticle, InputTextMessageContent
from . import engine, store, util
UIS = {}
APPS = {}
LOCKS = {}
KN = {"g": ("📂", "گروه‌ها"), "c": ("📣", "کانال‌ها")}

def register(name, icon, title, multi, start, one=None, info=None, hint="", leave=False):
    """multi: ☑️/⬜️ selection lists (like the banner). leave=True marks a leave-style app: chats you own can never
    be selected (shown as 👑), every row also gets a quick "🚪 لفت" button (needs `one`), and the home page keeps
    the "leave all groups / channels" buttons next to the selection controls."""
    APPS[name] = dict(icon=icon, title=title, multi=multi, start=start, one=one, info=info, hint=hint, leave=leave)

def gen(uid):
    return store.kget(uid, "idx_gen", 0)

async def ensure_index(uid, force=False):
    if not force and gen(uid) and time.time() - store.kget(uid, "idx_ts", 0) < 600:
        return
    lock = LOCKS.setdefault(uid, asyncio.Lock())
    async with lock:
        if not force and gen(uid) and time.time() - store.kget(uid, "idx_ts", 0) < 600:
            return
        cl, seq, buf = C.UC[uid], {"g": 0, "c": 0}, []
        g = max(int(time.time()), gen(uid) + 1)
        store.q("DELETE FROM chats WHERE uid=? AND gen=?", uid, g)

        def flush():
            con = store.con()
            con.execute("BEGIN")
            try:
                con.executemany("INSERT INTO chats VALUES(?,?,?,?,?,?,?)", buf)
                con.execute("COMMIT")
            except Exception:
                con.execute("ROLLBACK")
                raise
            buf.clear()
        try:
            async for d in cl.get_dialogs():
                ch = d.chat
                k = util.kind_of(ch)
                if not k:
                    continue
                buf.append((uid, g, k, seq[k], ch.id, (ch.title or str(ch.id))[:60], 1 if getattr(ch, "is_creator", False) else 0))
                seq[k] += 1
                if len(buf) >= 300:
                    flush()
            if buf:
                flush()
        except BaseException:
            store.q("DELETE FROM chats WHERE uid=? AND gen=?", uid, g)
            raise
        store.kset(uid, "idx_gen", g)
        store.kset(uid, "idx_ts", time.time())
        store.q("DELETE FROM chats WHERE uid=? AND gen!=?", uid, g)

def forget(uid, cid):
    store.q("DELETE FROM chats WHERE uid=? AND cid=?", uid, cid)

def kcount(uid):
    return dict(store.q("SELECT kind, COUNT(*) FROM chats WHERE uid=? AND gen=? GROUP BY kind", uid, gen(uid)).fetchall())

def nsel(ui):
    r = store.one("SELECT COUNT(*) FROM sel s JOIN chats c ON c.cid=s.cid WHERE s.sid=? AND c.uid=? AND c.gen=?",
                  ui["sid"], ui["uid"], gen(ui["uid"]))
    return r[0]

def sel_items(ui):
    return [(str(c), t) for c, t in store.q(
        "SELECT c.cid,c.t FROM sel s JOIN chats c ON c.cid=s.cid WHERE s.sid=? AND c.uid=? AND c.gen=? ORDER BY c.kind,c.seq",
        ui["sid"], ui["uid"], gen(ui["uid"])).fetchall()]

def drop(sid):
    UIS.pop(sid, None)
    store.q("DELETE FROM sel WHERE sid=?", sid)

def new_ui(uid, app, ctx):
    now = time.time()
    for s in [s for s, u in UIS.items() if now - u["ts"] > 3600]:
        drop(s)
    sid = secrets.token_hex(3)
    UIS[sid] = dict(sid=sid, uid=uid, app=app, ctx=ctx or {}, page=("h",), ts=now, imid=None)
    return sid

def render(sid):
    ui = UIS[sid]
    app, uid, pg = APPS[ui["app"]], ui["uid"], ui["page"]
    ic, g, cn = app["icon"], gen(ui["uid"]), kcount(ui["uid"])
    X = lambda op: f"x:{sid}:{op}"
    if pg[0] == "h":
        L = [f"{ic} <b>{app['title']}</b>", "", f"📂 گروه‌ها: {cn.get('g', 0)}", f"📣 کانال‌ها: {cn.get('c', 0)}"]
        rows = [[B("📂 گروه‌ها", callback_data=X("l:g:0")), B("📣 کانال‌ها", callback_data=X("l:c:0"))]]
        if app["multi"]:
            L.append(f"✅ انتخاب‌شده: {nsel(ui)}")
            rows += [[B("✅ انتخاب همه", callback_data=X("A")), B("🧹 پاک‌کردن انتخاب", callback_data=X("N"))],
                     [B(f"🚀 شروع ({nsel(ui)})", callback_data=X("go"))]]
        if app["leave"] or not app["multi"]:
            rows.append([B("🚪 لفت همه‌ی گروه‌ها", callback_data=X("L:g")), B("🚪 لفت همه‌ی کانال‌ها", callback_data=X("L:c"))])
        if app["hint"]:
            L += ["", app["hint"]]
        rows.append([B("🔄 بروزرسانی لیست", callback_data=X("rl")), B("❌ بستن", callback_data=X("x"))])
        return "\n".join(L), C.KB(rows)
    if pg[0] == "l":
        k, p = pg[1], pg[2]
        n = cn.get(k, 0)
        p, nav = C.pager(n, p, f"x:{sid}:l:{k}")
        ui["page"] = ("l", k, p)
        rows_db = store.q("SELECT cid,t,own FROM chats WHERE uid=? AND gen=? AND kind=? ORDER BY seq LIMIT ? OFFSET ?",
                          uid, g, k, C.PAGE, p * C.PAGE).fetchall()
        sel = set()
        if app["multi"] and rows_db:
            sel = {r[0] for r in store.q("SELECT cid FROM sel WHERE sid=? AND cid IN (%s)" % ",".join("?" * len(rows_db)),
                                         sid, *[r[0] for r in rows_db]).fetchall()}
        rows = []
        for cid, t, own in rows_db:
            if app["multi"] and app["leave"] and own:
                rows.append([B("👑 " + t[:34], callback_data=X(f"t:{k}:{p}:{cid}"))])
            elif app["multi"]:
                row = [B(("☑️ " if cid in sel else "⬜️ ") + t[:30 if app["one"] else 34], callback_data=X(f"t:{k}:{p}:{cid}"))]
                if app["one"]:
                    row.append(B("🚪 لفت", callback_data=X(f"o:{k}:{p}:{cid}")))
                rows.append(row)
            else:
                rows.append([B(("👑 " if own else "") + t[:36], callback_data=X(f"o:{k}:{p}:{cid}"))])
        if n:
            rows.append(nav)
        if app["multi"]:
            rows.append([B("✅ همه‌ی این لیست", callback_data=X(f"a:{k}")), B("⬜️ هیچ‌کدام", callback_data=X(f"n:{k}"))])
        rows.append([B("🔙 بازگشت", callback_data=X("h"))])
        txt = f"{ic} <b>{app['title']} — {KN[k][1]}</b> ({n})"
        if app["multi"]:
            txt += f"\n✅ انتخاب‌شده: {nsel(ui)}"
            if app["leave"]:
                txt += "\n👑 = مالک (قابل انتخاب نیست) | «🚪 لفت» = لفت فوری همان چت با تأیید"
        else:
            txt += "\n👑 = مالک (لفت ممکن نیست)\nروی چت بزنید تا تأیید لفت باز شود."
        return txt if n else txt + "\n\nℹ️ چتی پیدا نشد.", C.KB(rows)
    if pg[0] == "o":
        k, p, cid = pg[1], pg[2], pg[3]
        r = store.one("SELECT t,own FROM chats WHERE uid=? AND gen=? AND cid=?", uid, g, cid)
        if not r:
            return "ℹ️ این چت دیگر در لیست نیست.", C.KB([[B("🔙 بازگشت", callback_data=X(f"l:{k}:{p}"))]])
        rows = [] if r[1] else [[B("✅ بله، لفت بده", callback_data=X(f"y:{k}:{p}:{cid}"))]]
        rows.append([B("🔙 خیر", callback_data=X(f"l:{k}:{p}"))])
        txt = f"🚪 <b>تأیید لفت</b>\n\nاز «{C.html.escape(r[0])}» لفت می‌دهید؟"
        return txt + ("\n\n👑 مالک این چت هستید؛ لفت ممکن نیست." if r[1] else ""), C.KB(rows)
    if pg[0] == "L":
        k = pg[1]
        lo, hi = 60, 1200
        txt = (f"🚪 <b>لفت همه‌ی {KN[k][1]}</b>\n\n📊 تعداد: {cn.get(k, 0)}\n"
               f"⏱ صف رندوم: بین {lo // 60} تا {hi // 60} دقیقه (مورد اول فوری)\n"
               f"👑 چت‌هایی که مالکشان هستید رد می‌شوند.\n\n⚠️ برگشت‌پذیر نیست؛ هر لحظه می‌توانید صف را لغو کنید.")
        return txt, C.KB([[B("✅ تأیید و شروع", callback_data=X(f"ok:{k}"))], [B("🔙 بازگشت", callback_data=X("h"))]])
    if pg[0] == "go":
        txt = f"{ic} <b>تأیید {app['title']}</b>\n\n📊 مقصد: {nsel(ui)} چت\n" + (app["info"](ui) if app["info"] else "")
        return txt, C.KB([[B("✅ تأیید و شروع", callback_data=X("ok"))], [B("🔙 بازگشت", callback_data=X("h"))]])
    return "❌", None

async def handle(q):
    p = q.data.split(":")
    sid, op, ar = p[1], p[2], p[3:]
    ui, uid = UIS.get(sid), C.CUR.get()
    if not ui or ui["uid"] != uid:
        return await C.rpc(q.answer, "⏳ این پنل منقضی شده؛ دستور را دوباره بزنید.", show_alert=True)
    ui["ts"], ui["imid"] = time.time(), q.inline_message_id or ui["imid"]
    app, note = APPS[ui["app"]], ""
    if op in ("l", "o", "L", "go", "rl", "t", "a", "A") or not gen(uid):
        if op == "rl" or not gen(uid):
            await C.rpc(q.answer, "⏳")
            await ensure_index(uid, force=(op == "rl"))
    if op == "h":
        ui["page"] = ("h",)
    elif op == "l":
        ui["page"] = ("l", ar[0], int(ar[1]))
    elif op == "rl":
        ui["page"] = ("h",)
    elif op == "t":
        k, pg, cid = ar[0], int(ar[1]), int(ar[2])
        owned = app["leave"] and (store.one("SELECT own FROM chats WHERE uid=? AND gen=? AND cid=?", uid, gen(uid), cid) or (0,))[0]
        if owned:
            note = "👑 مالک این چت هستید؛ لفت ممکن نیست"
        elif store.one("SELECT 1 FROM sel WHERE sid=? AND cid=?", sid, cid):
            store.q("DELETE FROM sel WHERE sid=? AND cid=?", sid, cid)
        else:
            store.q("INSERT OR IGNORE INTO sel VALUES(?,?)", sid, cid)
        ui["page"] = ("l", k, pg)
    elif op in ("a", "A"):
        ks = [ar[0]] if op == "a" else ["g", "c"]
        for k in ks:
            store.q("INSERT OR IGNORE INTO sel SELECT ?, cid FROM chats WHERE uid=? AND gen=? AND kind=?"
                    + (" AND own=0" if app["leave"] else ""), sid, uid, gen(uid), k)
        ui["page"] = ui["page"] if op == "a" else ("h",)
    elif op in ("n", "N"):
        for k in ([ar[0]] if op == "n" else ["g", "c"]):
            store.q("DELETE FROM sel WHERE sid=? AND cid IN (SELECT cid FROM chats WHERE uid=? AND gen=? AND kind=?)",
                    sid, uid, gen(uid), k)
        ui["page"] = ui["page"] if op == "n" else ("h",)
    elif op == "o":
        ui["page"] = ("o", ar[0], int(ar[1]), int(ar[2]))
    elif op == "y":
        k, pg, cid = ar[0], int(ar[1]), int(ar[2])
        await C.rpc(q.answer, "⏳ در حال لفت...")
        st, nt = await app["one"](ui, cid)
        note = {"o": "✅ لفت شد", "s": "⏭ " + nt, "f": "❌ " + nt}[st]
        ui["page"] = ("l", k, pg)
        await C.put(q, lambda: render(sid))
        return await C.rpc(q.answer, note, show_alert=st != "o")
    elif op == "L":
        ui["page"] = ("L", ar[0])
    elif op == "go":
        if not nsel(ui):
            return await C.rpc(q.answer, "ℹ️ ابتدا چند چت را انتخاب کنید.", show_alert=True)
        ui["page"] = ("go",)
    elif op == "ok":
        if not ui["imid"]:
            return await C.rpc(q.answer, "❌ پیام قابل ویرایش نیست.", show_alert=True)
        jid, msg = await app["start"](ui, ar[0] if ar else None)
        if not jid:
            return await C.rpc(q.answer, "❌ " + msg, show_alert=True)
        drop(sid)
        engine.start(jid)
        await C.rpc(q.answer, "🚀 صف شروع شد")
        return await engine.push(jid, True)
    elif op == "x":
        await C.put(q, C.P("❌ بسته شد."))
        drop(sid)
        return await C.rpc(q.answer)
    await C.show(q, lambda: render(sid), note)

async def on_x(c, q):
    if not (q.data or "").startswith("x:"):
        return
    try:
        await handle(q)
    except StopPropagation:
        raise
    except Exception as e:
        C.log.exception("picker cb")
        await C.rpc(q.answer, f"❌ {util.reason(e)}"[:190], show_alert=True)
    raise StopPropagation

async def on_inline(c, q):
    mt = re.fullmatch(r"ui ([0-9a-f]{6})", (q.query or "").strip())
    if not mt:
        return
    ui = UIS.get(mt.group(1))
    if ui and ui["uid"] == C.CUR.get():
        def build():
            text, kbd = C.no_icons(lambda: render(ui["sid"]))
            res = InlineQueryResultArticle(id="ui_" + ui["sid"], title=APPS[ui["app"]]["title"],
                                           input_message_content=InputTextMessageContent(text, parse_mode=C.ParseMode.HTML),
                                           reply_markup=kbd)
            return ([res],)
        await C.attempt(build, lambda r: C.rpc(q.answer, r, cache_time=0, is_personal=True))
    else:
        await C.rpc(q.answer, [], cache_time=0, is_personal=True)
    raise StopPropagation

C.bot.on_callback_query(filters.regex(r"^x:"), group=-50)(on_x)
C.bot.on_inline_query(filters.regex(r"^ui [0-9a-f]{6}$"), group=-50)(on_inline)

async def open_ui(m, app, ctx=None):
    uid = C.CUR.get()
    await C.safe_edit(m, "⏳ در حال دریافت لیست چت‌ها...")
    try:
        await ensure_index(uid)
    except Exception as e:
        return await C.reply(m, f"❌ دریافت لیست ناموفق بود: {util.reason(e)}", ttl=20)
    sid = new_ui(uid, app, ctx)
    if await C.send_inline(m, f"ui {sid}"):
        await C.rpc(m.delete)
    else:
        drop(sid)
        await C.reply(m, "❌ پنل باز نشد. در @BotFather برای ربات <code>/setinline</code> را فعال کنید.", ttl=20)
