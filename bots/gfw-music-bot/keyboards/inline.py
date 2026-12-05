from typing import List, Optional
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.models import GroupRecord, GroupSettingsRecord


def get_start_keyboard(bot_username: str) -> InlineKeyboardMarkup:
    """
    Returns the welcome inline keyboard with 'Add to Group' button styled in primary (blue).
    Requests admin permissions to ensure message access and management rights.
    """
    admin_perms = "change_info+delete_messages+pin_messages+invite_users+manage_video_chats"
    add_to_group_url = f"https://t.me/{bot_username}?startgroup=botstart&admin={admin_perms}"
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➕ افزودن ربات به گروه",
                    url=add_to_group_url,
                    style="primary"
                )
            ]
        ]
    )
    return keyboard


def get_groups_list_keyboard(groups: List[GroupRecord]) -> InlineKeyboardMarkup:
    """
    Lists groups added by the user with primary (blue) and danger (red) back button.
    """
    buttons = []
    for g in groups:
        status_text = "فعال" if g.is_enabled else "غیرفعال"
        buttons.append([
            InlineKeyboardButton(
                text=f"{g.title[:25]} ({status_text})",
                callback_data=f"manage_group:{g.chat_id}",
                style="primary"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="بازگشت به منوی اصلی",
            callback_data="back_to_start",
            style="danger"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_group_manage_keyboard(group: GroupRecord, settings: GroupSettingsRecord) -> InlineKeyboardMarkup:
    """
    Management keyboard for a specific group with primary (blue) and danger (red) buttons.
    """
    toggle_text = "غیرفعال‌سازی در گروه" if group.is_enabled else "فعال‌سازی در گروه"
    toggle_cb = f"grp_toggle:{group.chat_id}:{0 if group.is_enabled else 1}"

    admins_text = "فقط مدیران: فعال" if settings.only_admins else "همه اعضا: مجاز"
    admins_cb = f"grp_admins:{group.chat_id}:{0 if settings.only_admins else 1}"

    auto_del_text = f"حذف خودکار پیام خطا: {settings.auto_delete_delay} ثانیه" if settings.auto_delete_delay > 0 else "حذف خودکار پیام خطا: خاموش"
    auto_del_cb = f"grp_autodel:{group.chat_id}"

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=toggle_text, callback_data=toggle_cb, style="primary")],
            [InlineKeyboardButton(text=admins_text, callback_data=admins_cb, style="primary")],
            [InlineKeyboardButton(text=auto_del_text, callback_data=auto_del_cb, style="primary")],
            [
                InlineKeyboardButton(
                    text="حذف گروه از لیست",
                    callback_data=f"grp_delete:{group.chat_id}",
                    style="danger"
                )
            ],
            [
                InlineKeyboardButton(
                    text="بازگشت به لیست گروه‌ها",
                    callback_data="user_groups_list",
                    style="danger"
                )
            ]
        ]
    )
    return keyboard


def get_group_welcome_keyboard(chat_id: int, is_enabled: bool = True) -> InlineKeyboardMarkup:
    """
    Inline keyboard sent with welcome greeting when bot is added to a group.
    """
    toggle_text = "🔴 خاموش‌سازی ربات" if is_enabled else "🟢 روشن‌سازی ربات"
    toggle_style = "danger" if is_enabled else "primary"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=toggle_text,
                    callback_data=f"grp_chat_toggle:{chat_id}",
                    style=toggle_style
                ),
                InlineKeyboardButton(
                    text="⚙️ تنظیمات گروه",
                    callback_data=f"grp_chat_open_panel:{chat_id}",
                    style="primary"
                )
            ]
        ]
    )


def get_group_chat_settings_keyboard(chat_id: int, is_enabled: bool, only_admins: bool) -> InlineKeyboardMarkup:
    """
    Group in-chat settings keyboard for admins.
    """
    toggle_text = "🔴 خاموش‌سازی ربات" if is_enabled else "🟢 روشن‌سازی ربات"
    toggle_style = "danger" if is_enabled else "primary"

    admin_text = "🔒 فقط مدیران: فعال" if only_admins else "🔓 همه اعضا: مجاز"
    admin_cb = f"grp_chat_admins:{chat_id}"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=toggle_text, callback_data=f"grp_chat_toggle:{chat_id}", style=toggle_style)],
            [InlineKeyboardButton(text=admin_text, callback_data=admin_cb, style="primary")],
            [
                InlineKeyboardButton(text="🔄 به‌روزرسانی", callback_data=f"grp_chat_refresh:{chat_id}", style="primary"),
                InlineKeyboardButton(text="❌ بستن", callback_data=f"grp_chat_close:{chat_id}", style="danger")
            ]
        ]
    )


def get_song_selection_keyboard(tracks_info: List[dict]) -> InlineKeyboardMarkup:
    """
    If multiple songs returned, allows user to select with primary (blue) and cancel with danger (red).
    """
    buttons = []
    for item in tracks_info[:5]:  # limit to top 5 tracks
        title = item.get("title", "آهنگ")
        artist = item.get("artist", "")
        track_id = item.get("id")
        btn_text = f"{title} - {artist}"[:38]
        buttons.append([
            InlineKeyboardButton(
                text=btn_text,
                callback_data=f"select_track:{track_id}",
                style="primary"
            )
        ])
    buttons.append([
        InlineKeyboardButton(
            text="انصراف",
            callback_data="cancel_search",
            style="danger"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ---------------- ADMIN PANEL KEYBOARDS ----------------

def get_admin_dashboard_keyboard() -> InlineKeyboardMarkup:
    """Main administrative dashboard keyboard with primary (blue) and danger (red) styling."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 آمار و ارقام کامل", callback_data="admin_stats", style="primary"),
                InlineKeyboardButton(text="👥 مدیریت کاربران", callback_data="admin_users:0", style="primary"),
            ],
            [
                InlineKeyboardButton(text="📢 جوین اجباری", callback_data="admin_force_join", style="primary"),
                InlineKeyboardButton(text="🎭 مدیریت آیکون‌ها", callback_data="admin_emojis:0", style="primary"),
            ],
            [
                InlineKeyboardButton(text="🔎 جستجوی کاربر", callback_data="admin_search_user", style="primary"),
                InlineKeyboardButton(text="📣 ارسال پیام همگانی", callback_data="admin_bc_menu", style="primary"),
            ],
            [
                InlineKeyboardButton(text="🔄 به‌روزرسانی پنل", callback_data="admin_refresh", style="primary"),
                InlineKeyboardButton(text="❌ خروج و بستن", callback_data="admin_close", style="danger"),
            ],
        ]
    )


def get_force_join_keyboard(channels: list) -> InlineKeyboardMarkup:
    buttons = []
    for ch in channels:
        buttons.append([
            InlineKeyboardButton(
                text=f"📢 {ch.title}",
                url=ch.link,
                style="primary"
            )
        ])
    buttons.append([
        InlineKeyboardButton(
            text="✅ عضو شدم / بررسی عضویت",
            callback_data="check_force_join",
            style="primary"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_admin_force_join_keyboard(channels: list) -> InlineKeyboardMarkup:
    buttons = []
    for ch in channels:
        status_icon = "🟢" if ch.is_active else "🔴"
        buttons.append([
            InlineKeyboardButton(
                text=f"{status_icon} {ch.title[:25]}",
                callback_data=f"manage_fj:{ch.id}",
                style="primary"
            )
        ])
    buttons.append([
        InlineKeyboardButton(
            text="➕ افزودن کانال / گروه جدید",
            callback_data="add_fj_channel",
            style="primary"
        )
    ])
    buttons.append([
        InlineKeyboardButton(
            text="🔙 بازگشت به داشبورد",
            callback_data="admin_dashboard",
            style="danger"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_force_join_channel_manage_keyboard(channel) -> InlineKeyboardMarkup:
    toggle_text = "🔴 غیرفعال کردن" if channel.is_active else "🟢 فعال کردن"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=toggle_text, callback_data=f"toggle_fj:{channel.id}", style="primary"),
                InlineKeyboardButton(text="🗑 حذف از لیست", callback_data=f"del_fj:{channel.id}", style="danger"),
            ],
            [
                InlineKeyboardButton(text="🔗 مشاهده لینک کانال", url=channel.link),
            ],
            [
                InlineKeyboardButton(text="🔙 بازگشت به لیست کانال‌ها", callback_data="admin_force_join", style="danger")
            ]
        ]
    )


def get_admin_users_pagination_keyboard(users: list, page: int, total_pages: int) -> InlineKeyboardMarkup:
    """Paginated user list keyboard."""
    buttons = []
    for u in users:
        blocked_badge = "🚫 " if u.is_blocked else ""
        name = u.first_name or u.username or str(u.user_id)
        btn_text = f"{blocked_badge}{name[:20]} ({u.user_id})"
        buttons.append([
            InlineKeyboardButton(
                text=btn_text,
                callback_data=f"admin_view_user:{u.user_id}",
                style="primary"
            )
        ])

    # Navigation row
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton(text="◀️ قبلی", callback_data=f"admin_users:{page - 1}", style="primary"))
    nav_row.append(InlineKeyboardButton(text=f"صفحه {page + 1} از {max(1, total_pages)}", callback_data="noop", style="primary"))
    if page < total_pages - 1:
        nav_row.append(InlineKeyboardButton(text="بعدی ▶️", callback_data=f"admin_users:{page + 1}", style="primary"))
    buttons.append(nav_row)

    buttons.append([
        InlineKeyboardButton(text="🔙 بازگشت به داشبورد", callback_data="admin_dashboard", style="danger")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_user_manage_keyboard(user_id: int, is_blocked: bool) -> InlineKeyboardMarkup:
    """Action buttons for a single user."""
    toggle_block_text = "🟢 رفع مسدودیت کاربر" if is_blocked else "🔴 مسدود کردن کاربر"
    toggle_block_cb = f"admin_unblock:{user_id}" if is_blocked else f"admin_block:{user_id}"
    toggle_style = "primary" if is_blocked else "danger"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=toggle_block_text, callback_data=toggle_block_cb, style=toggle_style)],
            [InlineKeyboardButton(text="✉️ ارسال پیام به کاربر", callback_data=f"admin_msg_user:{user_id}", style="primary")],
            [InlineKeyboardButton(text="🔙 بازگشت به لیست کاربران", callback_data="admin_users:0", style="danger")],
        ]
    )


def get_broadcast_target_keyboard() -> InlineKeyboardMarkup:
    """Keyboard to select target audience for broadcast."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👤 تمام کاربران پیوی", callback_data="admin_bc_target:users", style="primary")],
            [InlineKeyboardButton(text="👥 تمام گروه‌های فعال", callback_data="admin_bc_target:groups", style="primary")],
            [InlineKeyboardButton(text="🔙 انصراف و بازگشت", callback_data="admin_dashboard", style="danger")],
        ]
    )


def get_broadcast_confirm_keyboard() -> InlineKeyboardMarkup:
    """Confirmation before executing broadcast."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ بله، فوراً ارسال شود", callback_data="admin_bc_confirm", style="primary")],
            [InlineKeyboardButton(text="❌ خیر، لغو عملیات", callback_data="admin_dashboard", style="danger")],
        ]
    )


def get_admin_back_keyboard(target: str = "admin_dashboard", text: str = "🔙 بازگشت به داشبورد") -> InlineKeyboardMarkup:
    """Configurable back button (defaults to dashboard)."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=text, callback_data=target, style="danger")]
        ]
    )


# ---------------- EMOJI / ICON MANAGEMENT KEYBOARDS ----------------

def _emoji_cb(prefix: str, page: int, token: str) -> str:
    """Builds page-aware callback_data within Telegram's 64-byte limit."""
    cb = f"{prefix}:{page}:{token}"
    if len(cb.encode("utf-8")) <= 64:
        return cb
    return f"{prefix}:{token}"


def get_emoji_list_keyboard(slots: list, page: int, total_pages: int, emoji_manager=None) -> InlineKeyboardMarkup:
    """5x4 Grid of scanned emojis with current/custom icon status."""
    from utils.emojis import EMOJIS_PER_ROW, GRID_ROWS, is_icons_disabled

    per_page = EMOJIS_PER_ROW * GRID_ROWS
    start = page * per_page
    page_slots = slots[start:start + per_page]

    buttons = []
    row = []
    mapping = emoji_manager.get_map() if emoji_manager else {}
    icons_ok = not is_icons_disabled()

    for s in page_slots:
        token = s["token"]
        current = emoji_manager.display(token) if emoji_manager else token
        is_mapped = token in mapping
        cid, _ = emoji_manager.split_custom(mapping.get(token, token)) if emoji_manager else (None, token)
        style = "primary" if is_mapped else "primary"
        cb_data = _emoji_cb("em_view", page, token)

        if cid and str(cid).isdigit() and icons_ok:
            row.append(
                InlineKeyboardButton(
                    text="\u200c",
                    callback_data=cb_data,
                    style=style,
                    icon_custom_emoji_id=str(cid)
                )
            )
        else:
            row.append(
                InlineKeyboardButton(
                    text=current,
                    callback_data=cb_data,
                    style=style
                )
            )

        if len(row) == EMOJIS_PER_ROW:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️ قبلی", callback_data=f"em_pg:{page - 1}", style="primary"))
    nav.append(InlineKeyboardButton(text=f"{page + 1} از {max(1, total_pages)}", callback_data="em_noop", style="primary"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="بعدی ▶️", callback_data=f"em_pg:{page + 1}", style="primary"))
    if nav:
        buttons.append(nav)

    buttons.append([
        InlineKeyboardButton(text="🔍 جستجوی سریع", callback_data=f"em_search:{page}", style="primary"),
        InlineKeyboardButton(text="🔄 اسکن مجدد سورس", callback_data=f"em_scan:{page}", style="primary"),
    ])
    buttons.append([
        InlineKeyboardButton(text="🔙 بازگشت به داشبورد", callback_data="admin_dashboard", style="danger")
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_emoji_detail_keyboard(token: str, page: int, has_mapping: bool) -> InlineKeyboardMarkup:
    """Detail keyboard for one emoji slot with reset and back options."""
    buttons = []
    if has_mapping:
        buttons.append([InlineKeyboardButton(text="↩️ بازگشت به پیش‌فرض", callback_data=_emoji_cb("em_reset", page, token), style="danger")])
    buttons.append([InlineKeyboardButton(text="🔙 بازگشت به لیست آیکون‌ها", callback_data=f"em_pg:{page}", style="danger")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_emoji_back_keyboard(page: int) -> InlineKeyboardMarkup:
    """Back-to-grid keyboard."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 بازگشت به لیست آیکون‌ها", callback_data=f"em_pg:{page}", style="danger")]
        ]
    )
