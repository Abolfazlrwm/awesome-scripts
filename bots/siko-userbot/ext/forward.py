import json
import secrets
import core as C
from pyrogram import raw
from . import engine, picker, store, util
MAX_N = 500

async def forward_raw(cl, src, ids, dst, hide_caps, badge=False):
    fp, tp = await cl.resolve_peer(src), await cl.resolve_peer(dst)
    kw = {"drop_author": not badge}
    if hide_caps and not badge:
        kw["drop_media_captions"] = True
    try:
        req = raw.functions.messages.ForwardMessages(
            from_peer=fp, id=list(ids), to_peer=tp, random_id=[secrets.randbits(63) for _ in ids], **kw)
    except TypeError:
        raise RuntimeError("drop_media_captions در این نسخه‌ی کتابخانه نیست")
    return await util.call(cl.invoke, req)

async def last_units(cl, chat, n):
    units, gid = [], None
    async for msg in cl.get_chat_history(chat):
        if getattr(msg, "service", None) or getattr(msg, "empty", False):
            continue
        g = getattr(msg, "media_group_id", None)
        if g and g == gid:
            units[-1].append(msg.id)
            continue
        if len(units) >= n:
            break
        units.append([msg.id])
        gid = g
    return [sorted(u) for u in reversed(units)]

async def h_fwd(job, it):
    p = job["p"]
    await forward_raw(C.UC[job["uid"]], p["src"], json.loads(it["ref"]), p["dst"], p["caps"], p.get("badge", False))
    return "o", ""

async def h_banner(job, it):
    p, cl = job["p"], C.UC[job["uid"]]
    cid = int(it["ref"])
    r = await util.post_reason(cl, cid, media=p["media"], slow=True)
    if r:
        return "s", r
    await forward_raw(cl, p["src"], p["ids"], cid, p["caps"], p.get("badge", False))
    return "o", ""

engine.HANDLERS["fwd"] = h_fwd
engine.HANDLERS["banner"] = h_banner
FWD_USAGE = ("📨 <code>.فوروارد @مبدأ:@مقصد:20</code> ← N پیام آخر مبدأ، قدیم به جدید، بدون نام فرستنده\n"
             "<code>.فوروارد کپشن روشن</code> | <code>.فوروارد کپشن خاموش</code> ← حذف کپشن مدیا\n"
             "<code>.فوروارد بج روشن</code> | <code>.فوروارد بج خاموش</code> ← بج فوروارد (پیش‌فرض خاموش)\n"
             "<code>.فوروارد بازه 1 20</code> ← تأخیر رندوم (دقیقه)\n"
             "<code>.فوروارد روشن</code> | <code>.فوروارد خاموش</code>")

async def caps_cmd(m, w, label):
    if len(w) > 1 and (w[1] in C.ON or w[1] in C.OFF):
        v = w[1] in C.ON
        store.kset(C.CUR.get(), "caps", v)
        await C.reply(m, f"🙈 حذف کپشن مدیا ({label}): {C.tick(v)}")
        return True
    return False

async def badge_cmd(m, w, label):
    if len(w) > 1 and (w[1] in C.ON or w[1] in C.OFF):
        v = w[1] in C.ON
        store.kset(C.CUR.get(), "badge", v)
        await C.reply(m, f"🏷 بج فوروارد ({label}): {C.tick(v)}" + ("\nℹ️ با بج روشن، حذف کپشن اعمال نمی‌شود." if v else ""))
        return True
    return False

async def cmd_fwd(m, a):
    uid, w = C.CUR.get(), a.split()
    if await util.toggle(m, a, "fwd", "📨 فوروارد"):
        return
    if w[:1] == ["کپشن"]:
        return await caps_cmd(m, w, "فوروارد/بنر") or await C.reply(m, FWD_USAGE, ttl=40)
    if w[:1] == ["بج"]:
        return await badge_cmd(m, w, "فوروارد/بنر") or await C.reply(m, FWD_USAGE, ttl=40)
    if w[:1] == ["بازه"] and len(w) >= 3:
        return await engine.set_range(m, "fwd", w[1:3])
    parts = util.split_colon(a.translate(C.FA_DIGITS))
    if len(parts) != 3 or C.to_int(parts[2]) is None:
        return await C.reply(m, FWD_USAGE, ttl=40)
    if not await util.gate(m, "fwd", "📨 فوروارد", "فوروارد"):
        return
    if engine.active(uid, "fwd"):
        return await C.reply(m, "⏳ یک صف فوروارد فعال دارید (<code>.صف وضعیت</code>).", ttl=20)
    n, sr, dr = C.to_int(parts[2]), util.parse_ref(parts[0]), util.parse_ref(parts[1])
    if not 1 <= n <= MAX_N or sr is None or dr is None:
        return await C.reply(m, f"❌ آدرس چت یا تعداد نامعتبر است (تعداد 1 تا {MAX_N}).", ttl=20)
    cl = C.U()
    await C.safe_edit(m, "⏳ در حال بررسی...")
    try:
        src, dst = await util.call(cl.get_chat, sr), await util.call(cl.get_chat, dr)
    except Exception as e:
        return await C.reply(m, f"❌ چت پیدا نشد: {util.reason(e)}", ttl=20)
    if src.id == dst.id or not (util.kind_of(src) and util.kind_of(dst)):
        return await C.reply(m, "❌ مبدأ و مقصد باید دو کانال/گروه متفاوت باشند.", ttl=20)
    if getattr(src, "has_protected_content", False):
        return await C.reply(m, "⛔ مبدأ محدودیت فوروارد (noforwards) دارد؛ رد شد.", ttl=30)
    r = await util.post_reason(cl, dst.id, media=True, slow=False)
    if r:
        return await C.reply(m, f"⛔ در مقصد اجازه‌ی ارسال ندارید: {r}", ttl=30)
    try:
        units = await last_units(cl, src.id, n)
    except Exception as e:
        return await C.reply(m, f"❌ خواندن پیام‌های مبدأ ناموفق بود: {util.reason(e)}", ttl=20)
    if not units:
        return await C.reply(m, "❌ پیامی برای فوروارد پیدا نشد.", ttl=20)
    items = [(json.dumps(u), f"#{u[0]}" + (f" (آلبوم {len(u)})" if len(u) > 1 else "")) for u in units]
    lo, hi = util.get_range(uid, "fwd")
    jid = engine.create(uid, "fwd", {"src": src.id, "dst": dst.id, "caps": bool(store.kget(uid, "caps", False)),
                                     "badge": bool(store.kget(uid, "badge", False))},
                        items, lo, hi, {"m": [m.chat.id, m.id]})
    engine.start(jid)
    await engine.push(jid, True)

def banner_info(ui):
    uid, c = ui["uid"], ui["ctx"]
    lo, hi = util.get_range(uid, "banner")
    return (f"📦 پیام: {len(c['ids'])} (آلبوم)" if len(c["ids"]) > 1 else "📦 پیام: 1") + \
        f"\n⏱ صف رندوم: بین {lo / 60:g} تا {hi / 60:g} دقیقه (مورد اول فوری)" \
        f"\n🙈 حذف کپشن مدیا: {C.tick(bool(store.kget(uid, 'caps', False)))}" \
        f"\n🏷 بج فوروارد: {C.tick(bool(store.kget(uid, 'badge', False)))}"

async def start_banner(ui, _):
    uid, c = ui["uid"], ui["ctx"]
    if engine.active(uid, "banner"):
        return None, "یک صف بنر فعال دارید (.صف وضعیت)"
    items = picker.sel_items(ui)
    if not items:
        return None, "چتی انتخاب نشده"
    lo, hi = util.get_range(uid, "banner")
    p = {"src": c["src"], "ids": c["ids"], "media": c["media"], "caps": bool(store.kget(uid, "caps", False)),
         "badge": bool(store.kget(uid, "badge", False))}
    return engine.create(uid, "banner", p, items, lo, hi, {"i": ui["imid"]}), ""

picker.register("banner", "📢", "ارسال بنر", True, start_banner, info=banner_info,
                hint="ℹ️ چت‌ها را انتخاب کنید و «شروع» را بزنید.")

async def cmd_banner(m, a):
    uid, w = C.CUR.get(), a.split()
    if await util.toggle(m, a, "banner", "📢 بنر"):
        return
    if w[:1] == ["کپشن"]:
        return await caps_cmd(m, w, "فوروارد/بنر") or await C.reply(m, "🙈 <code>.بنر کپشن روشن</code> | <code>.بنر کپشن خاموش</code>", ttl=20)
    if w[:1] == ["بج"]:
        return await badge_cmd(m, w, "فوروارد/بنر") or await C.reply(m, "🏷 <code>.بنر بج روشن</code> | <code>.بنر بج خاموش</code>", ttl=20)
    if not await util.gate(m, "banner", "📢 بنر", "بنر"):
        return
    r = await util.get_reply(m)
    if not r:
        return await C.reply(m, "❌ روی پیامی که می‌خواهید بنر شود ریپلای کنید: <code>.بنر</code>", ttl=20)
    if engine.active(uid, "banner"):
        return await C.reply(m, "⏳ یک صف بنر فعال دارید (<code>.صف وضعیت</code>).", ttl=20)
    if getattr(m.chat, "has_protected_content", False) or getattr(r, "has_protected_content", False):
        return await C.reply(m, "⛔ این پیام محدودیت فوروارد (noforwards) دارد؛ رد شد.", ttl=30)
    ids = [r.id]
    if getattr(r, "media_group_id", None):
        grp = await C.rpc(C.U().get_media_group, m.chat.id, r.id)
        if grp is not C.ERR and grp:
            ids = sorted(x.id for x in grp)
    await picker.open_ui(m, "banner", {"src": m.chat.id, "ids": ids, "media": bool(r.media) or len(ids) > 1})
