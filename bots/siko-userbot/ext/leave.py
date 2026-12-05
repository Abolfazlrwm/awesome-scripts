import core as C
from pyrogram import raw
from . import engine, picker, store, util

async def leave_one(cl, uid, cid):
    try:
        ch = await util.call(cl.get_chat, cid)
    except Exception as e:
        if type(e).__name__ in ("PeerIdInvalid", "ChannelPrivate", "ChannelInvalid"):
            picker.forget(uid, cid)
        return util.err_kind(e), util.reason(e)
    if getattr(ch, "is_creator", False):
        return "s", "مالک چت هستید (لفت ممکن نیست)"
    try:
        peer, fallback = await cl.resolve_peer(cid), False
        try:
            await util.call(cl.leave_chat, cid, delete=True)
        except TypeError:
            await util.call(cl.leave_chat, cid)
            fallback = True
        if fallback and type(peer).__name__ == "InputPeerChat":
            try:
                await cl.invoke(raw.functions.messages.DeleteHistory(peer=peer, max_id=0))
            except Exception:
                pass
    except Exception as e:
        return util.err_kind(e), util.reason(e)
    picker.forget(uid, cid)
    return "o", ""

async def h_leave(job, it):
    return await leave_one(C.UC[job["uid"]], job["uid"], int(it["ref"]))

async def one_ui(ui, cid):
    return await leave_one(C.UC[ui["uid"]], ui["uid"], cid)

LO_S, HI_S = 60.0, 1200.0

async def start_leave(ui, k):
    """k = "g" / "c": leave ALL groups / channels. k = None: leave the chats the user selected (☑️) in the picker."""
    uid = ui["uid"]
    if engine.active(uid, "leave"):
        return None, "یک صف لفت فعال دارید (.صف وضعیت)"
    if k in ("g", "c"):
        items = [(str(c), t) for c, t in store.q(
            "SELECT cid,t FROM chats WHERE uid=? AND gen=? AND kind=? ORDER BY seq", uid, picker.gen(uid), k).fetchall()]
        tag, empty = k, "چتی برای لفت نیست"
    else:
        items, tag, empty = picker.sel_items(ui), "sel", "چتی برای لفت انتخاب نشده است"
    if not items:
        return None, empty
    return engine.create(uid, "leave", {"k": tag}, items, LO_S, HI_S, {"i": ui["imid"]}), ""

def leave_info(ui):
    return (f"⏱ صف رندوم: بین {int(LO_S // 60)} تا {int(HI_S // 60)} دقیقه (مورد اول فوری)\n"
            "👑 چت‌هایی که مالکشان هستید قابل انتخاب نیستند.\n\n"
            "⚠️ برگشت‌پذیر نیست؛ هر لحظه می‌توانید صف را لغو کنید.")

engine.HANDLERS["leave"] = h_leave
picker.register("leave", "🚪", "مدیریت لفت", True, start_leave, one=one_ui, info=leave_info, leave=True,
                hint="ℹ️ چندتایی: گروه‌ها/کانال‌ها را ☑️ کنید و «شروع» بزنید؛ یا «🚪 لفت» کنار هر چت؛ یا «لفت همه». صف رندوم 1 تا 20 دقیقه.")

async def cmd_leave(m, a):
    if await util.toggle(m, a, "leave", "🚪 لفت"):
        return
    if not await util.gate(m, "leave", "🚪 لفت", "لفت"):
        return
    await picker.open_ui(m, "leave")
