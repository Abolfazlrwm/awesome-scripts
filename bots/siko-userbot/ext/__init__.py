import core as C
from pyrogram import filters

def install():
    from . import access, admins, agroup, ai, ai_admin, demo, engine, forward, jsondump, leave, panel, phone, picker, presence, price, secretary, store, xp, xpdb
    store.startup()
    price.startup()
    ai.startup()
    xpdb.init()
    access.install()
    panel.install()
    ai.install()
    ai_admin.install()
    phone.install()
    xp.install()
    agroup.install()
    admins.install()
    demo.install()
    C.add_commands({
        "آنلاین": presence.cmd_online, "اکشن": presence.cmd_action,
        "لفت": leave.cmd_leave, "منشی": secretary.cmd_secretary,
        "فوروارد": forward.cmd_fwd, "بنر": forward.cmd_banner,
        "جیسون": jsondump.cmd_json, "صف": engine.cmd_queue,
        "قیمت": price.cmd_price, "تتر": price.cmd_tether, "دیباگ قیمت": price.cmd_debug,
        "چت": ai.cmd_chat, "ترجمه": ai.cmd_translate, "مدل": ai.cmd_model,
        "منشی ai": ai.cmd_sec_ai, "منشی AI": ai.cmd_sec_ai, "منشی هوشمند": ai.cmd_sec_ai, "منشی توقف": ai.cmd_sec_stop,
    })
    C.HOOKS["ready"] += [engine.on_ready, presence.on_ready]
    C.HOOKS["stop"] += [engine.on_stop, presence.on_stop, secretary.on_stop, price.on_stop, ai.on_stop]
    C.HOOKS["erase"] += [engine.on_erase, secretary.on_erase, price.on_erase, ai.on_erase]
    C.USER_HANDLERS = C.USER_HANDLERS + (
        (secretary.on_incoming,
         filters.incoming & filters.text & ~filters.via_bot & (filters.private | filters.group), 2),
        (price.on_incoming,
         filters.incoming & filters.text & ~filters.via_bot & (filters.private | filters.group), 3),
        (ai.sec_on_incoming,
         filters.incoming & filters.text & ~filters.via_bot & (filters.private | filters.group), 4),
        (ai.sec_on_outgoing, filters.me & ~filters.via_bot & (filters.private | filters.group), 5),
    )
