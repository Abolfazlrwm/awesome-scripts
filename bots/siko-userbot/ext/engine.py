import asyncio
import html
import json
import random
import time
import core as C
from pyrogram import StopPropagation, filters
from pyrogram.types import InlineKeyboardButton as B
from . import store, util
HANDLERS = {}
LABEL = {"leave": ("🚪", "لفت"), "fwd": ("📨", "فوروارد"), "banner": ("📢", "بنر")}
RUN = {}
LASTPUSH = {}
COLS = ("id", "uid", "kind", "st", "p", "lo", "hi", "hist", "nxt", "t0", "t1", "fast", "tgt")

def job(jid):
    r = store.one("SELECT " + ",".join(COLS) + " FROM job WHERE id=?", jid)
    if not r:
        return None
    j = dict(zip(COLS, r))
    for k in ("p", "hist", "tgt"):
        j[k] = json.loads(j[k] or "{}")
    return j

def counts(jid):
    return dict(store.q("SELECT st, COUNT(*) FROM item WHERE job=? GROUP BY st", jid).fetchall())

def active(uid, kind):
    r = store.one("SELECT id FROM job WHERE uid=? AND kind=? AND st='run'", uid, kind)
    return r[0] if r else None

def uid_jobs(uid):
    return [r[0] for r in store.q("SELECT id FROM job WHERE uid=? AND st='run' ORDER BY id", uid).fetchall()]

def gen_delay(lo, hi, hist):
    span = hi - lo
    if span <= 0:
        return lo
    last = hist.get("d", [])
    d, b = lo, 0
    for _ in range(40):
        b = random.choice([x for x in (0, 1, 2) if x != hist.get("b", -1)])
        d = lo + span * (b + random.random()) / 3
        if all(abs(d - x) >= span * 0.08 for x in last):
            break
    hist["d"] = (last + [d])[-2:]
    hist["b"] = b
    return d

def create(uid, kind, params, items, lo, hi, tgt):
    c = store.con()
    c.execute("BEGIN")
    try:
        cur = c.execute(
            "INSERT INTO job(uid,kind,st,p,lo,hi,hist,nxt,t0,fast,tgt) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (uid, kind, "run", json.dumps(params, ensure_ascii=False), lo, hi, "{}", 0, time.time(), 0, json.dumps(tgt)))
        jid = cur.lastrowid
        c.executemany("INSERT INTO item VALUES(?,?,?,?,?,?)", [(jid, i, r, t, "p", "") for i, (r, t) in enumerate(items)])
        c.execute("COMMIT")
    except Exception:
        c.execute("ROLLBACK")
        raise
    return jid

def start(jid):
    t = C.spawn(worker(jid))
    RUN[jid] = t
    t.add_done_callback(lambda _: RUN.pop(jid, None) if RUN.get(jid) is t else None)

def kb(jid):
    return C.KB([[B("🛑 لغو", callback_data=f"q:{jid}:c"), B("⚡ اتمام فوری", callback_data=f"q:{jid}:f")],
                 [B("🔄 بروزرسانی", callback_data=f"q:{jid}:r")]])

def progress(j):
    c = counts(j["id"])
    tot, rem = sum(c.values()), c.get("p", 0)
    ic, nm = LABEL[j["kind"]]
    L = [f"{ic} <b>صف {nm}</b> — در حال اجرا", "",
         f"✅ موفق: {c.get('o', 0)} | ❌ ناموفق: {c.get('f', 0)} | ⏭ ردشده: {c.get('s', 0)}",
         f"📊 پیشرفت: {tot - rem}/{tot}", f"⏳ باقی‌مانده: {rem}"]
    if rem:
        nxt = max(0, j["nxt"] - time.time())
        avg = 3.5 if j["fast"] else (j["lo"] + j["hi"]) / 2
        L.append(f"⏱ مورد بعدی: حدود {util.fmt_dur(nxt)} دیگر | کل تقریبی: {util.fmt_dur(nxt + max(0, rem - 1) * avg)}")
    if j["fast"]:
        L.append("⚡ حالت اتمام فوری فعال است")
    if "m" in j["tgt"]:
        L.append("\nℹ️ <code>.صف لغو</code> | <code>.صف تمام</code> | <code>.صف وضعیت</code>")
    return "\n".join(L)

def report(j):
    c = counts(j["id"])
    tot = sum(c.values())
    ic, nm = LABEL[j["kind"]]
    L = [f"📋 <b>گزارش نهایی {nm}</b>" + (" (لغوشده)" if j["st"] == "cancel" else ""), "",
         f"📊 کل: {tot}", f"✅ موفق: {c.get('o', 0)}", f"❌ ناموفق: {c.get('f', 0)}", f"⏭ ردشده: {c.get('s', 0)}"]
    if c.get("p"):
        L.append(f"⏹ انجام‌نشده: {c['p']}")
    L.append(f"⏱ مدت: {util.fmt_dur((j['t1'] or time.time()) - j['t0'])}")
    out = "\n".join(L)
    for st, title in (("f", "❌ <b>ناموفق:</b>"), ("s", "⏭ <b>ردشده:</b>")):
        rows = store.q("SELECT t,note FROM item WHERE job=? AND st=? ORDER BY seq LIMIT 40", j["id"], st).fetchall()
        if not rows:
            continue
        block, size = [title], len(out) + len(title) + 2
        for t, n in rows:
            line = f"• {html.escape(t or '')[:40]} — {html.escape(n or '')}"
            if size + len(line) > 3800:
                block.append("• …")
                break
            block.append(line)
            size += len(line) + 1
        extra = c.get(st, 0) - len(rows)
        if extra > 0:
            block.append(f"… و {extra} مورد دیگر")
        out += "\n\n" + "\n".join(block)
    return out

async def edit_inline(imid, text, kbd):
    for kw in (C.lp_kw(False), {}):
        try:
            await C.bot.edit_inline_text(imid, text, parse_mode=C.ParseMode.HTML, reply_markup=kbd, **kw)
            return True
        except TypeError:
            continue
        except C.MessageNotModified:
            return True
        except C.FloodWait as e:
            await asyncio.sleep(min(e.value, 30) + 1)
            return True
        except Exception as e:
            C.log.warning("inline edit failed: %s", e)
            return C.ERR
    return C.ERR

async def push(jid, force=False, final=False):
    now = time.time()
    if not force and now - LASTPUSH.get(jid, 0) < 15:
        return
    LASTPUSH[jid] = now
    j = job(jid)
    if not j:
        return
    text = report(j) if final else progress(j)
    tgt = j["tgt"]
    if "m" in tgt:
        cl = C.UC.get(j["uid"])
        if cl:
            await C.rpc(cl.edit_message_text, tgt["m"][0], tgt["m"][1], text,
                        parse_mode=C.ParseMode.HTML, **C.lp_kw(False))
    elif "i" in tgt:
        await C.attempt(lambda: C.no_icons(lambda: (text, None if final else kb(jid))), lambda t, k: edit_inline(tgt["i"], t, k))

async def sleep_push(jid, d):
    end = time.time() + d
    while True:
        left = end - time.time()
        if left <= 0:
            return
        await asyncio.sleep(min(left, 300))
        if end - time.time() > 1:
            await push(jid, True)

async def run_item(j, it):
    try:
        return await HANDLERS[j["kind"]](j, it)
    except asyncio.CancelledError:
        raise
    except Exception as e:
        return util.err_kind(e), util.reason(e)

def mark(jid, seq, st, note):
    store.q("UPDATE item SET st=?,note=? WHERE job=? AND seq=?", st, (note or "")[:200], jid, seq)

async def worker(jid):
    j = job(jid)
    if not j:
        return
    C.CUR.set(j["uid"])
    try:
        wait = j["nxt"] - time.time()
        if wait > 0:
            await sleep_push(jid, wait)
        while True:
            j = job(jid)
            if not j or j["st"] != "run":
                return
            r = store.one("SELECT seq,ref,t FROM item WHERE job=? AND st='p' ORDER BY seq LIMIT 1", jid)
            if not r:
                break
            it = {"seq": r[0], "ref": r[1], "t": r[2]}
            t = asyncio.ensure_future(run_item(j, it))
            try:
                st, note = await asyncio.shield(t)
            except asyncio.CancelledError:
                try:
                    st, note = await asyncio.wait_for(t, 30)
                    mark(jid, it["seq"], st, note)
                except BaseException:
                    pass
                raise
            mark(jid, it["seq"], st, note)
            if not store.one("SELECT 1 FROM item WHERE job=? AND st='p' LIMIT 1", jid):
                break
            if st == "o":
                d = random.uniform(2.5, 5.5) if j["fast"] else gen_delay(j["lo"], j["hi"], j["hist"])
                store.q("UPDATE job SET hist=?, nxt=? WHERE id=?", json.dumps(j["hist"]), time.time() + d, jid)
                await push(jid)
                await sleep_push(jid, d)
            else:
                await asyncio.sleep(random.uniform(1.5, 4.0))
                await push(jid)
        await finish(jid)
    except asyncio.CancelledError:
        raise
    except Exception:
        C.log.exception("queue worker crashed (job %s)", jid)

async def finish(jid, cancelled=False):
    store.q("UPDATE job SET st=?, t1=? WHERE id=?", "cancel" if cancelled else "done", time.time(), jid)
    await push(jid, True, True)
    store.q("DELETE FROM item WHERE job=?", jid)
    store.q("DELETE FROM job WHERE id=?", jid)
    LASTPUSH.pop(jid, None)

async def _stop_task(jid):
    t = RUN.get(jid)
    if t and t is not asyncio.current_task():
        t.cancel()
        await asyncio.gather(t, return_exceptions=True)

async def cancel(jid):
    store.q("UPDATE job SET st='cancel' WHERE id=?", jid)
    await _stop_task(jid)
    await finish(jid, True)

async def fast(jid):
    store.q("UPDATE job SET fast=1, nxt=0 WHERE id=?", jid)
    await _stop_task(jid)
    start(jid)
    await push(jid, True)

async def on_ready(uid):
    for jid in uid_jobs(uid):
        if jid not in RUN:
            start(jid)

async def on_stop(uid):
    for jid in uid_jobs(uid):
        await _stop_task(jid)

async def on_erase(uid):
    store.purge(uid)

async def on_q(c, q):
    if not (q.data or "").startswith("q:"):
        return
    try:
        _, jid, op = q.data.split(":")
        jid = int(jid)
        j = job(jid)
        if not j or j["uid"] != C.CUR.get() or j["st"] != "run":
            await C.rpc(q.answer, "⏹ این صف دیگر فعال نیست.", show_alert=True)
        elif op == "c":
            await C.rpc(q.answer, "🛑 لغو شد")
            await cancel(jid)
        elif op == "f":
            await C.rpc(q.answer, "⚡ اتمام فوری")
            await fast(jid)
        else:
            await C.rpc(q.answer, "🔄")
            await push(jid, True)
    except StopPropagation:
        raise
    except Exception as e:
        C.log.warning("queue cb: %s", e)
    raise StopPropagation

C.bot.on_callback_query(filters.regex(r"^q:"), group=-50)(on_q)
KINDS = {"فوروارد": "fwd", "بنر": "banner"}

async def set_range(m, kind, w):
    try:
        lo, hi = float(w[0].translate(C.FA_DIGITS)), float(w[1].translate(C.FA_DIGITS))
        if not 0.1 <= lo <= hi <= 180:
            raise ValueError
    except Exception:
        return await C.reply(m, "❌ نمونه: <code>.صف بازه فوروارد 1 20</code> (دقیقه، حداقل 0.1 و حداکثر 180)", ttl=20)
    store.kset(C.CUR.get(), "rng_" + kind, [lo, hi])
    await C.reply(m, f"⏱ بازه‌ی تأخیر {LABEL[kind][1]}: {lo:g} تا {hi:g} دقیقه")

async def cmd_queue(m, a):
    uid, w = C.CUR.get(), a.split()
    sub = w[0] if w else ""
    ids = uid_jobs(uid)
    if sub in ("وضعیت", ""):
        if not ids:
            return await C.reply(m, "ℹ️ صف فعالی ندارید.", ttl=20)
        L = ["📋 <b>صف‌های فعال</b>\n"]
        for jid in ids:
            j, c = job(jid), counts(jid)
            ic, nm = LABEL[j["kind"]]
            L.append(f"{ic} <code>{jid}</code> {nm}: {sum(c.values()) - c.get('p', 0)}/{sum(c.values())} "
                     f"(✅ {c.get('o', 0)} ❌ {c.get('f', 0)} ⏭ {c.get('s', 0)}) ⏱ {util.fmt_dur(max(0, j['nxt'] - time.time()))}")
        return await C.reply(m, "\n".join(L), ttl=40)
    if sub in ("لغو", "تمام"):
        arg = w[1] if len(w) > 1 else ""
        if arg == "همه":
            target = ids
        elif C.to_int(arg) in ids:
            target = [C.to_int(arg)]
        elif not arg and len(ids) == 1:
            target = ids
        else:
            return await C.reply(m, "❌ شناسه را بدهید: <code>.صف لغو 3</code> یا <code>.صف لغو همه</code>"
                                 if ids else "ℹ️ صف فعالی ندارید.", ttl=20)
        for jid in target:
            await (cancel(jid) if sub == "لغو" else fast(jid))
        return await C.reply(m, "🛑 لغو شد." if sub == "لغو" else "⚡ اتمام فوری فعال شد.")
    if sub == "بازه" and len(w) >= 4 and w[1] in KINDS:
        return await set_range(m, KINDS[w[1]], w[2:4])
    await C.reply(m, "📋 <code>.صف وضعیت</code> | <code>.صف لغو [شناسه|همه]</code> | <code>.صف تمام [شناسه|همه]</code>\n"
                     "<code>.صف بازه فوروارد 1 20</code> | <code>.صف بازه بنر 1 20</code> (دقیقه)", ttl=30)
