import asyncio
import logging
import os
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config.settings import Settings
from database.repository import Repository
from keyboards.inline import (
    get_admin_dashboard_keyboard,
    get_admin_users_pagination_keyboard,
    get_user_manage_keyboard,
    get_broadcast_target_keyboard,
    get_broadcast_confirm_keyboard,
    get_admin_back_keyboard,
    get_emoji_list_keyboard,
    get_emoji_detail_keyboard,
    get_emoji_back_keyboard,
    get_admin_force_join_keyboard,
    get_force_join_channel_manage_keyboard,
)
from utils.helpers import escape_html
from utils.emojis import (
    get_emoji_manager,
    scan_and_store,
    extract_custom_emoji,
    extract_sticker_emoji,
    EMOJIS_PER_ROW,
    GRID_ROWS,
)

logger = logging.getLogger(__name__)

router = Router(name="admin_router")
# Admin router operates in private chat only
router.message.filter(F.chat.type == "private")
router.callback_query.filter(F.message.chat.type == "private")


class AdminStates(StatesGroup):
    waiting_for_search_query = State()
    waiting_for_direct_msg = State()
    waiting_for_broadcast_content = State()
    waiting_for_emoji_replacement = State()
    waiting_for_emoji_search = State()
    waiting_for_fj_id = State()
    waiting_for_fj_title = State()
    waiting_for_fj_link = State()


def is_admin(user_id: int, settings: Settings) -> bool:
    """Checks whether the given Telegram user ID is authorized as bot admin."""
    return user_id in settings.admin_ids


async def build_dashboard_text(settings: Settings) -> str:
    return (
        f"<b>👑 پنل مدیریت ربات {escape_html(settings.developer_team)}</b>\n\n"
        "<b>به کنترل پنل اصلی ربات خوش آمدید. از طریق دکمه‌های زیر می‌توانید آمار، کاربران و ارسال همگانی را مدیریت کنید.</b>"
    )


async def build_stats_text(repo: Repository, settings: Settings) -> str:
    stats = await repo.get_system_stats()

    # Calculate SQLite database file size
    db_size_kb = 0
    if os.path.exists(settings.database_path):
        db_size_kb = round(os.path.getsize(settings.database_path) / 1024, 1)

    return (
        "<b>📊 آمار و ارقام جامع سیستم:</b>\n\n"
        f"👥 <b>کل کاربران:</b> {stats['total_users']:,} نفر\n"
        f"🚫 <b>کاربران مسدود:</b> {stats['blocked_users']:,} نفر\n"
        f"👥 <b>کل گروه‌ها:</b> {stats['total_groups']:,} گروه\n"
        f"🟢 <b>گروه‌های فعال:</b> {stats['active_groups']:,} گروه\n\n"
        f"🔎 <b>کل جستجوها:</b> {stats['total_requests']:,} درخواست\n"
        f"✅ <b>درخواست‌های موفق:</b> {stats['successful_requests']:,}\n"
        f"📈 <b>نرخ موفقیت:</b> {stats['success_rate']}%\n\n"
        f"💾 <b>آهنگ‌های کش‌شده:</b> {stats['cached_tracks']:,} قطعه\n"
        f"🗄 <b>حجم پایگاه داده:</b> {db_size_kb} KB\n"
        f"⚙️ <b>وضعیت سرور:</b> آنلاین و فعال 🚀"
    )


# ---------------- COMMANDS ----------------

@router.message(Command("admin", "panel", ignore_case=True))
async def cmd_admin_panel(message: Message, settings: Settings, state: FSMContext):
    """Opens admin dashboard."""
    user_id = message.from_user.id if message.from_user else 0
    if not is_admin(user_id, settings):
        await message.answer("<b>⛔ دسترسی به پنل مدیریت فقط مخصوص مدیران ربات است.</b>", parse_mode="HTML")
        return

    await state.clear()
    # Clean up admin command message to keep chat tidy
    try:
        await message.delete()
    except Exception:
        pass

    text = await build_dashboard_text(settings)
    await message.answer(text, reply_markup=get_admin_dashboard_keyboard(), parse_mode="HTML")


@router.message(Command("cancel", ignore_case=True))
async def cmd_admin_cancel(message: Message, state: FSMContext):
    """Cancels any active admin state."""
    current_state = await state.get_state()
    if current_state:
        await state.clear()
        await message.answer("✅ عملیات لغو شد.", parse_mode="HTML")
    else:
        await message.answer("هیچ عملیات فعالی در جریان نیست.", parse_mode="HTML")


@router.message(Command("stats", ignore_case=True))
async def cmd_admin_stats(message: Message, repo: Repository, settings: Settings):
    """Direct /stats command for bot admins."""
    user_id = message.from_user.id if message.from_user else 0
    if not is_admin(user_id, settings):
        await message.answer("<b>⛔ مشاهده آمار سیستم فقط مخصوص مدیران ربات است.</b>", parse_mode="HTML")
        return

    try:
        await message.delete()
    except Exception:
        pass

    text = await build_stats_text(repo, settings)
    await message.answer(text, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")


@router.message(Command("broadcast", ignore_case=True))
async def cmd_admin_broadcast(message: Message, settings: Settings, state: FSMContext):
    """Direct /broadcast command."""
    user_id = message.from_user.id if message.from_user else 0
    if not is_admin(user_id, settings):
        await message.answer("<b>⛔ ارسال همگانی فقط مخصوص مدیران ربات است.</b>", parse_mode="HTML")
        return

    await state.clear()
    try:
        await message.delete()
    except Exception:
        pass

    await message.answer(
        "<b>📢 انتخاب مقصد ارسال پیام همگانی:</b>\n<b>لطفاً جامعه هدف را مشخص کنید:</b>",
        reply_markup=get_broadcast_target_keyboard(),
        parse_mode="HTML",
    )


@router.message(Command("block", ignore_case=True))
async def cmd_admin_block(message: Message, repo: Repository, settings: Settings):
    """Quick block command: /block <user_id>"""
    user_id = message.from_user.id if message.from_user else 0
    if not is_admin(user_id, settings):
        return

    args = message.text.split()
    if len(args) < 2 or not args[1].isdigit():
        await message.answer("⚠️ فرمت صحیح: <code>/block 12345678</code>", parse_mode="HTML")
        return

    target_id = int(args[1])
    await repo.set_user_block_status(target_id, is_blocked=True)
    await message.answer(f"🚫 کاربر <code>{target_id}</code> با موفقیت مسدود شد.", parse_mode="HTML")


@router.message(Command("unblock", ignore_case=True))
async def cmd_admin_unblock(message: Message, repo: Repository, settings: Settings):
    """Quick unblock command: /unblock <user_id>"""
    user_id = message.from_user.id if message.from_user else 0
    if not is_admin(user_id, settings):
        return

    args = message.text.split()
    if len(args) < 2 or not args[1].isdigit():
        await message.answer("⚠️ فرمت صحیح: <code>/unblock 12345678</code>", parse_mode="HTML")
        return

    target_id = int(args[1])
    await repo.set_user_block_status(target_id, is_blocked=False)
    await message.answer(f"🟢 کاربر <code>{target_id}</code> رفع مسدودیت شد.", parse_mode="HTML")


@router.message(Command("msg", ignore_case=True))
async def cmd_admin_direct_msg(message: Message, bot: Bot, settings: Settings):
    """Direct message command: /msg <user_id> <text>"""
    user_id = message.from_user.id if message.from_user else 0
    if not is_admin(user_id, settings):
        return

    parts = message.text.split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        await message.answer("⚠️ فرمت صحیح:\n<code>/msg 12345678 سلام کاربر گرامی</code>", parse_mode="HTML")
        return

    target_id = int(parts[1])
    content = parts[2]
    try:
        await bot.send_message(
            chat_id=target_id,
            text=f"📩 <b>پیام از طرف مدیریت ربات:</b>\n\n{escape_html(content)}",
            parse_mode="HTML"
        )
        await message.answer(f"✅ پیام به کاربر <code>{target_id}</code> ارسال شد.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ خطا در ارسال پیام به کاربر: {e}", parse_mode="HTML")


# ---------------- CALLBACKS ----------------

@router.callback_query(F.data == "admin_dashboard")
async def cb_admin_dashboard(callback: CallbackQuery, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return
    await state.clear()
    text = await build_dashboard_text(settings)
    try:
        await callback.message.edit_text(text, reply_markup=get_admin_dashboard_keyboard(), parse_mode="HTML")
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data == "admin_stats")
async def cb_admin_stats(callback: CallbackQuery, repo: Repository, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return
    text = await build_stats_text(repo, settings)
    try:
        await callback.message.edit_text(text, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data == "admin_refresh")
async def cb_admin_refresh(callback: CallbackQuery, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return
    text = await build_dashboard_text(settings)
    try:
        await callback.message.edit_text(text, reply_markup=get_admin_dashboard_keyboard(), parse_mode="HTML")
    except Exception:
        pass
    await callback.answer("پنل به‌روزرسانی شد 🔄")


@router.callback_query(F.data == "admin_close")
async def cb_admin_close(callback: CallbackQuery, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer("پنل مدیریت بسته شد.")


# ---------------- USERS PAGINATION & MANAGEMENT ----------------

@router.callback_query(F.data.startswith("admin_users:"))
async def cb_admin_users(callback: CallbackQuery, repo: Repository, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return

    page = int(callback.data.split(":")[1])
    limit = 8
    total_users = await repo.count_users()
    total_pages = max(1, (total_users + limit - 1) // limit)
    page = max(0, min(page, total_pages - 1))

    users = await repo.get_users_page(limit=limit, offset=page * limit)

    text = (
        f"<b>👥 لیست کاربران ربات (کل: {total_users:,} نفر):</b>\n"
        "جهت مشاهده اطلاعات و عملیات روی هر کاربر، روی نام آن کلیک کنید:"
    )
    keyboard = get_admin_users_pagination_keyboard(users, page, total_pages)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data.startswith("admin_view_user:"))
async def cb_admin_view_user(callback: CallbackQuery, repo: Repository, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return

    target_id = int(callback.data.split(":")[1])
    user = await repo.get_user(target_id)
    if not user:
        await callback.answer("کاربر یافت نشد!", show_alert=True)
        return

    status_str = "🔴 مسدود" if user.is_blocked else "🟢 فعال"
    username_str = f"@{user.username}" if user.username else "ندارد"
    fullname = f"{user.first_name or ''} {user.last_name or ''}".strip() or "نامشخص"

    card_text = (
        f"<b>👤 مشخصات کاربر:</b>\n\n"
        f"🆔 شناسه: <code>{user.user_id}</code>\n"
        f"👤 نام: {escape_html(fullname)}\n"
        f"🌐 نام کاربری: {username_str}\n"
        f"🚦 وضعیت: {status_str}\n"
        f"📅 تاریخ ثبت: {user.created_at[:16]}"
    )
    keyboard = get_user_manage_keyboard(user.user_id, user.is_blocked)
    try:
        await callback.message.edit_text(card_text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data.startswith("admin_block:"))
async def cb_admin_block_user(callback: CallbackQuery, repo: Repository, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return

    target_id = int(callback.data.split(":")[1])
    await repo.set_user_block_status(target_id, is_blocked=True)
    await callback.answer(f"کاربر {target_id} مسدود شد 🚫", show_alert=True)

    # Refresh card
    user = await repo.get_user(target_id)
    if user:
        status_str = "🔴 مسدود"
        username_str = f"@{user.username}" if user.username else "ندارد"
        fullname = f"{user.first_name or ''} {user.last_name or ''}".strip() or "نامشخص"
        card_text = (
            f"<b>👤 مشخصات کاربر:</b>\n\n"
            f"🆔 شناسه: <code>{user.user_id}</code>\n"
            f"👤 نام: {escape_html(fullname)}\n"
            f"🌐 نام کاربری: {username_str}\n"
            f"🚦 وضعیت: {status_str}\n"
            f"📅 تاریخ ثبت: {user.created_at[:16]}"
        )
        await callback.message.edit_text(card_text, reply_markup=get_user_manage_keyboard(user.user_id, True), parse_mode="HTML")


@router.callback_query(F.data.startswith("admin_unblock:"))
async def cb_admin_unblock_user(callback: CallbackQuery, repo: Repository, settings: Settings):
    if not is_admin(callback.from_user.id, settings):
        return

    target_id = int(callback.data.split(":")[1])
    await repo.set_user_block_status(target_id, is_blocked=False)
    await callback.answer(f"کاربر {target_id} رفع مسدودیت شد 🟢", show_alert=True)

    # Refresh card
    user = await repo.get_user(target_id)
    if user:
        status_str = "🟢 فعال"
        username_str = f"@{user.username}" if user.username else "ندارد"
        fullname = f"{user.first_name or ''} {user.last_name or ''}".strip() or "نامشخص"
        card_text = (
            f"<b>👤 مشخصات کاربر:</b>\n\n"
            f"🆔 شناسه: <code>{user.user_id}</code>\n"
            f"👤 نام: {escape_html(fullname)}\n"
            f"🌐 نام کاربری: {username_str}\n"
            f"🚦 وضعیت: {status_str}\n"
            f"📅 تاریخ ثبت: {user.created_at[:16]}"
        )
        await callback.message.edit_text(card_text, reply_markup=get_user_manage_keyboard(user.user_id, False), parse_mode="HTML")


# ---------------- USER SEARCH ----------------

@router.callback_query(F.data == "admin_search_user")
async def cb_admin_search_prompt(callback: CallbackQuery, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    await state.set_state(AdminStates.waiting_for_search_query)
    await state.update_data(panel_msg_id=callback.message.message_id)

    prompt = (
        "<b>🔎 جستجوی کاربر:</b>\n\n"
        "لطفاً شناسه عددی (User ID) یا نام کاربری (Username) یا نام کاربر را ارسال کنید:"
    )
    await callback.message.edit_text(prompt, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(AdminStates.waiting_for_search_query)
async def process_user_search(message: Message, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(message.from_user.id, settings):
        return

    query = message.text.strip()
    data = await state.get_data()
    panel_msg_id = data.get("panel_msg_id")

    # Clean up admin's input message
    try:
        await message.delete()
    except Exception:
        pass

    users = await repo.search_users(query, limit=10)
    await state.clear()

    if not users:
        text = f"❌ هیچ کاربری مطابق با «<b>{escape_html(query)}</b>» یافت نشد."
        keyboard = get_admin_back_keyboard()
    else:
        text = f"🔎 نتایج جستجو برای «<b>{escape_html(query)}</b>» ({len(users)} مورد):"
        keyboard = get_admin_users_pagination_keyboard(users, 0, 1)

    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


# ---------------- DIRECT MESSAGE TO USER ----------------

@router.callback_query(F.data.startswith("admin_msg_user:"))
async def cb_admin_msg_prompt(callback: CallbackQuery, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    target_id = int(callback.data.split(":")[1])
    await state.set_state(AdminStates.waiting_for_direct_msg)
    await state.update_data(target_user_id=target_id, panel_msg_id=callback.message.message_id)

    prompt = (
        f"<b>✉️ ارسال پیام به کاربر <code>{target_id}</code>:</b>\n\n"
        "متن پیام خود را تایپ و ارسال کنید:"
    )
    await callback.message.edit_text(prompt, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(AdminStates.waiting_for_direct_msg)
async def process_direct_msg(message: Message, bot: Bot, settings: Settings, state: FSMContext):
    if not is_admin(message.from_user.id, settings):
        return

    content = message.text.strip()
    data = await state.get_data()
    target_id = data.get("target_user_id")
    panel_msg_id = data.get("panel_msg_id")

    try:
        await message.delete()
    except Exception:
        pass

    await state.clear()

    try:
        await bot.send_message(
            chat_id=target_id,
            text=f"📩 <b>پیام از طرف مدیریت ربات:</b>\n\n{escape_html(content)}",
            parse_mode="HTML"
        )
        res_text = f"✅ پیام شما با موفقیت برای کاربر <code>{target_id}</code> ارسال شد."
    except Exception as e:
        res_text = f"❌ ارسال پیام به کاربر <code>{target_id}</code> ناموفق بود:\n{e}"

    if panel_msg_id:
        try:
            await bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=res_text,
                reply_markup=get_admin_back_keyboard(),
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(res_text, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")


# ---------------- BROADCAST ----------------

@router.callback_query(F.data == "admin_bc_menu")
async def cb_admin_bc_menu(callback: CallbackQuery, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    await state.clear()
    prompt = "<b>📢 ارسال پیام همگانی:</b>\nلطفاً جامعه هدف دریافت‌کنندگان را مشخص کنید:"
    await callback.message.edit_text(prompt, reply_markup=get_broadcast_target_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("admin_bc_target:"))
async def cb_admin_bc_target(callback: CallbackQuery, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    target = callback.data.split(":")[1]
    await state.set_state(AdminStates.waiting_for_broadcast_content)
    await state.update_data(bc_target=target, panel_msg_id=callback.message.message_id)

    target_label = "تمامی کاربران پیوی" if target == "users" else "تمامی گروه‌های فعال"
    prompt = (
        f"<b>📢 ارسال همگانی به «{target_label}»:</b>\n\n"
        "متن اطلاعیه خود را بفرستید (از فرمت‌های متنی تلگرام نیز می‌توانید استفاده کنید):"
    )
    await callback.message.edit_text(prompt, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(AdminStates.waiting_for_broadcast_content)
async def process_broadcast_content(message: Message, settings: Settings, state: FSMContext):
    if not is_admin(message.from_user.id, settings):
        return

    text = message.text or message.caption or ""
    data = await state.get_data()
    panel_msg_id = data.get("panel_msg_id")

    try:
        await message.delete()
    except Exception:
        pass

    await state.update_data(bc_text=text)

    preview_text = (
        "<b>📢 پیش‌نمایش پیام همگانی:</b>\n"
        "------------------------------------\n"
        f"{text}\n"
        "------------------------------------\n\n"
        "آیا این پیام به تمام مخاطبان ارسال شود؟"
    )

    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=preview_text,
                reply_markup=get_broadcast_confirm_keyboard(),
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(preview_text, reply_markup=get_broadcast_confirm_keyboard(), parse_mode="HTML")


@router.callback_query(F.data == "admin_bc_confirm")
async def cb_admin_bc_confirm(callback: CallbackQuery, repo: Repository, bot: Bot, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    data = await state.get_data()
    target = data.get("bc_target", "users")
    content = data.get("bc_text", "")
    await state.clear()

    recipients = await repo.get_broadcast_recipients(target)
    if not recipients:
        await callback.message.edit_text("❌ هیچ مخاطبی جهت ارسال همگانی یافت نشد.", reply_markup=get_admin_back_keyboard(), parse_mode="HTML")
        await callback.answer()
        return

    status_msg = await callback.message.edit_text(
        f"⏳ در حال ارسال همگانی به {len(recipients):,} مخاطب...\nلطفاً صبور باشید.",
        parse_mode="HTML"
    )

    sent = 0
    failed = 0
    for chat_id in recipients:
        try:
            await bot.send_message(chat_id=chat_id, text=content, parse_mode="HTML")
            sent += 1
            await asyncio.sleep(0.05)  # Telegram broadcast anti-flood interval
        except Exception:
            failed += 1

    summary = (
        "<b>✅ ارسال همگانی با موفقیت به پایان رسید!</b>\n\n"
        f"📊 کل مخاطبان: {len(recipients):,}\n"
        f"✔️ ارسال موفق: {sent:,}\n"
        f"❌ ناموفق / بلاک: {failed:,}"
    )
    await callback.message.edit_text(summary, reply_markup=get_admin_back_keyboard(), parse_mode="HTML")
    await callback.answer("ارسال همگانی تکمیل شد!")


# ---------------- EMOJI / ICON MANAGEMENT ----------------

async def _find_token_page(repo: Repository, token: str, fallback: int = 0) -> int:
    """Finds the grid page index containing the given emoji token."""
    slots = await repo.get_all_emoji_slots()
    per_page = EMOJIS_PER_ROW * GRID_ROWS
    for idx, slot in enumerate(slots):
        if slot["token"] == token:
            return idx // per_page
    return fallback


async def _parse_emoji_callback_page_and_token(
    raw_data: str,
    prefix: str,
    repo: Repository,
    state: FSMContext,
) -> tuple[int, str]:
    """Parses `<prefix>:<page>:<token>` or legacy `<prefix>:<token>` safely."""
    rest = raw_data[len(prefix) + 1:]
    parts = rest.split(":", 1)
    if len(parts) == 2 and parts[0].isdigit():
        return int(parts[0]), parts[1]

    token = rest
    data = await state.get_data()
    if isinstance(data.get("emoji_page"), int):
        return data["emoji_page"], token
    return await _find_token_page(repo, token, fallback=0), token


async def _render_emoji_grid(message: Message, repo: Repository, state: FSMContext, page: int = 0):
    """Renders the emoji management grid on the specified page and remembers page in FSM state."""
    slots = await repo.get_all_emoji_slots()
    if not slots:
        await scan_and_store(repo)
        slots = await repo.get_all_emoji_slots()

    manager = get_emoji_manager()
    if manager:
        await manager.load_map(force=True)

    per_page = EMOJIS_PER_ROW * GRID_ROWS
    total_pages = max(1, (len(slots) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))

    await state.clear()
    await state.update_data(emoji_page=page)

    mapped_count = len(manager.get_map()) if manager else 0
    text = (
        "<b>🎭 مدیریت آیکون‌ها و ایموجی‌های ربات</b>\n\n"
        f"📊 کل آیکون‌های یافت‌شده در سورس: <code>{len(slots)}</code> عدد\n"
        f"🎨 آیکون‌های شخصی‌سازی‌شده: <code>{mapped_count}</code> عدد\n\n"
        "💡 <i>روی هر آیکون کلیک کنید تا آن را با ایموجی دلخواه، استیکر یا <b>ایموجی‌های متحرک تلگرام پریمیوم</b> جایگزین کنید:</i>"
    )
    keyboard = get_emoji_list_keyboard(slots, page, total_pages, manager)
    try:
        await message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass


@router.callback_query(F.data.startswith("admin_emojis:") | F.data.startswith("em_pg:"))
async def cb_admin_emojis(callback: CallbackQuery, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    raw_page = callback.data.split(":", 1)[1]
    page = int(raw_page) if raw_page.lstrip("-").isdigit() else 0
    await _render_emoji_grid(callback.message, repo, state, page)
    await callback.answer()


@router.callback_query(F.data == "em_noop")
async def cb_emoji_noop(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(F.data.startswith("em_view:"))
async def cb_emoji_view(callback: CallbackQuery, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    page, token = await _parse_emoji_callback_page_and_token(callback.data, "em_view", repo, state)
    slot = await repo.get_emoji_slot(token) or {"uses": 1, "sample": "", "locations": []}
    manager = get_emoji_manager()
    if manager:
        await manager.load_map(force=True)

    raw_mapping = manager.get_map().get(token) if manager else None
    has_mapping = raw_mapping is not None
    cid, plain = manager.split_custom(raw_mapping) if (manager and raw_mapping) else (None, token)

    if cid:
        current_preview = f'<tg-emoji emoji-id="{cid}">{plain}</tg-emoji> <i>(پریمیوم)</i>'
    elif has_mapping:
        current_preview = f"{plain} <i>(سفارشی)</i>"
    else:
        current_preview = f"{token} <i>(پیش‌فرض سورس)</i>"

    locs = slot.get("locations") or []
    locs_str = "\n".join(f"  • <code>{escape_html(loc)}</code>" for loc in locs[:4]) or "  • <i>تعریف در کدهای ربات</i>"

    text = (
        "<b>🎭 تنظیم و تغییر آیکون</b>\n\n"
        f"🔹 <b>آیکون پیش‌فرض:</b> {escape_html(token)}\n"
        f"🔸 <b>وضعیت نمایشی فعلی:</b> {current_preview}\n"
        f"📈 <b>تعداد تکرار در ربات:</b> {slot.get('uses', 1)} بار\n"
        f"📍 <b>محل استفاده در کد:</b>\n{locs_str}\n\n"
        "✍️ <b>دستورالعمل جایگزینی:</b>\n"
        "هم‌اکنون می‌توانید یک <b>ایموجی دلخواه</b>، یک <b>استیکر</b> یا یک <b>ایموجی متحرک تلگرام پریمیوم</b> به همین چت ارسال کنید تا فوراً در تمام دکمه‌ها و پیام‌های ربات جایگزین شود:"
    )

    await state.set_state(AdminStates.waiting_for_emoji_replacement)
    await state.update_data(target_token=token, emoji_page=page, panel_msg_id=callback.message.message_id)

    keyboard = get_emoji_detail_keyboard(token, page, has_mapping)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data.startswith("em_reset:"))
async def cb_emoji_reset(callback: CallbackQuery, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    page, token = await _parse_emoji_callback_page_and_token(callback.data, "em_reset", repo, state)
    manager = get_emoji_manager()
    if manager:
        await manager.reset_mapping(token)

    await callback.answer("↩️ آیکون با موفقیت به حالت پیش‌فرض بازگشت.", show_alert=True)
    await _render_emoji_grid(callback.message, repo, state, page)


@router.callback_query((F.data == "em_scan") | F.data.startswith("em_scan:"))
async def cb_emoji_scan(callback: CallbackQuery, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    page = 0
    if ":" in callback.data:
        raw_page = callback.data.split(":", 1)[1]
        if raw_page.isdigit():
            page = int(raw_page)

    count = await scan_and_store(repo)
    manager = get_emoji_manager()
    if manager:
        await manager.load_map(force=True)

    await callback.answer(f"✅ اسکن پایان یافت! {count} آیکون شناسایی و ثبت شد.", show_alert=True)
    await _render_emoji_grid(callback.message, repo, state, page)


@router.callback_query((F.data == "em_search") | F.data.startswith("em_search:"))
async def cb_emoji_search(callback: CallbackQuery, settings: Settings, state: FSMContext):
    if not is_admin(callback.from_user.id, settings):
        return

    data = await state.get_data()
    page = data.get("emoji_page", 0)
    if ":" in callback.data:
        raw_page = callback.data.split(":", 1)[1]
        if raw_page.isdigit():
            page = int(raw_page)

    await state.set_state(AdminStates.waiting_for_emoji_search)
    await state.update_data(panel_msg_id=callback.message.message_id, emoji_page=page)

    text = (
        "<b>🔍 جستجوی سریع آیکون:</b>\n\n"
        "لطفاً ایموجی یا کاراکتر مورد نظر خود را ارسال کنید تا در سورس ربات پیدا شود:"
    )
    await callback.message.edit_text(text, reply_markup=get_emoji_back_keyboard(page), parse_mode="HTML")
    await callback.answer()


@router.message(AdminStates.waiting_for_emoji_replacement)
async def process_emoji_replacement(message: Message, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(message.from_user.id, settings):
        return

    data = await state.get_data()
    token = data.get("target_token")
    panel_msg_id = data.get("panel_msg_id")
    emoji_page = data.get("emoji_page")

    # Clean up admin message
    try:
        await message.delete()
    except Exception:
        pass

    if not token:
        await state.clear()
        return

    if not isinstance(emoji_page, int):
        emoji_page = await _find_token_page(repo, token, fallback=0)

    manager = get_emoji_manager()
    cid, c_ph = extract_custom_emoji(message)
    sticker = getattr(message, "sticker", None)

    if cid:
        new_val = f"custom_emoji:{cid}:{c_ph or '⭐'}"
        await manager.set_mapping(token, new_val)
        res_text = (
            "✅ <b>آیکون با موفقیت تغییر کرد!</b>\n\n"
            f"🔹 کاراکتر اصلی: {escape_html(token)}\n"
            f"🔸 آیکون جدید: <tg-emoji emoji-id=\"{cid}\">{c_ph or '⭐'}</tg-emoji> <i>(ایموجی پریمیوم)</i>\n\n"
            "از هم‌اکنون این آیکون در تمام بخش‌ها، پیام‌ها و دکمه‌های ربات اعمال شده است."
        )
    elif sticker is not None:
        stick_id, stick_ph = extract_sticker_emoji(sticker)
        if stick_id:
            new_val = f"custom_emoji:{stick_id}:{stick_ph or '⭐'}"
            await manager.set_mapping(token, new_val)
            res_text = (
                "✅ <b>آیکون با موفقیت به استیکر پریمیوم تغییر کرد!</b>\n\n"
                f"🔹 کاراکتر اصلی: {escape_html(token)}\n"
                f"🔸 آیکون جدید: <tg-emoji emoji-id=\"{stick_id}\">{stick_ph or '⭐'}</tg-emoji>\n\n"
                "تغییرات به صورت آنی در کل ربات اعمال شد."
            )
        elif stick_ph:
            await manager.set_mapping(token, stick_ph)
            res_text = f"✅ آیکون {escape_html(token)} با موفقیت به <b>{stick_ph}</b> تغییر یافت."
        else:
            res_text = "❌ استیکر ارسالی معتبر نیست. لطفاً یک ایموجی یا استیکر پریمیوم بفرستید."
    elif message.text:
        plain_t = message.text.strip()
        await manager.set_mapping(token, plain_t)
        res_text = (
            "✅ <b>آیکون با موفقیت جایگزین شد!</b>\n\n"
            f"🔹 کاراکتر اصلی: {escape_html(token)}\n"
            f"🔸 آیکون جدید: <b>{escape_html(plain_t)}</b>\n\n"
            "تغییرات در تمام دکمه‌ها و پیام‌های ربات فعال شد."
        )
    else:
        res_text = "❌ ورودی نامعتبر بود. لطفاً فقط ایموجی، استیکر یا ایموجی پریمیوم ارسال کنید."

    await state.clear()
    await state.update_data(emoji_page=emoji_page)
    keyboard = get_emoji_back_keyboard(emoji_page)

    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=res_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(res_text, reply_markup=keyboard, parse_mode="HTML")


@router.message(AdminStates.waiting_for_emoji_search)
async def process_emoji_search(message: Message, repo: Repository, settings: Settings, state: FSMContext):
    if not is_admin(message.from_user.id, settings):
        return

    query = (message.text or "").strip()
    data = await state.get_data()
    panel_msg_id = data.get("panel_msg_id")
    emoji_page = data.get("emoji_page", 0)

    try:
        await message.delete()
    except Exception:
        pass

    await state.clear()
    await state.update_data(emoji_page=emoji_page)
    slots = await repo.get_all_emoji_slots()
    manager = get_emoji_manager()

    per_page = EMOJIS_PER_ROW * GRID_ROWS
    token_to_page = {s["token"]: idx // per_page for idx, s in enumerate(slots)}

    matches = [
        s for s in slots
        if s["token"] == query or (manager and manager.display(s["token"]) == query)
    ]

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

    if not matches:
        text = f"❌ آیکون «<b>{escape_html(query)}</b>» در کدهای ربات پیدا نشد."
        keyboard = get_emoji_back_keyboard(emoji_page)
    else:
        text = f"✅ تعداد <code>{len(matches)}</code> مورد برای «<b>{escape_html(query)}</b>» یافت شد:"
        buttons = []
        for s in matches[:20]:
            cur = manager.display(s["token"]) if manager else s["token"]
            target_page = token_to_page.get(s["token"], emoji_page)
            cb = f"em_view:{target_page}:{s['token']}"
            if len(cb.encode("utf-8")) > 64:
                cb = f"em_view:{s['token']}"
            buttons.append([
                InlineKeyboardButton(
                    text=f"{cur}   ({s['uses']} بار استفاده)",
                    callback_data=cb,
                    style="primary"
                )
            ])
        buttons.append([InlineKeyboardButton(text="🔙 بازگشت به لیست آیکون‌ها", callback_data=f"em_pg:{emoji_page}", style="danger")])
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


# ---------------- FORCE JOIN MANAGEMENT ----------------

@router.callback_query(F.data == "admin_force_join")
async def cb_admin_force_join(callback: CallbackQuery, repo: Repository, state: FSMContext):
    await state.clear()
    channels = await repo.get_force_join_channels(active_only=False)
    text = (
        "<b>📢 مدیریت قفل کانال‌ها (جوین اجباری)</b>\n\n"
        "در این بخش می‌توانید کانال‌ها یا گروه‌هایی که کاربران قبل از استفاده از ربات باید در آن‌ها عضو شوند را تعیین کنید.\n\n"
        f"تعداد کل کانال‌ها: <b>{len(channels)}</b> عدد\n\n"
        "<i>برای ویرایش یا حذف هر کانال، روی دکمه آن کلیک کنید:</i>"
    )
    keyboard = get_admin_force_join_keyboard(channels)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "add_fj_channel")
async def cb_add_fj_channel(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.waiting_for_fj_id)
    await state.update_data(panel_msg_id=callback.message.message_id)
    text = (
        "<b>➕ افزودن کانال یا گروه جدید (مرحله ۱ از ۳)</b>\n\n"
        "لطفاً <b>آیدی عددی</b> یا <b>یوزرنیم کانال</b> را ارسال کنید:\n"
        "مثال: <code>@MyChannel</code> یا <code>-100123456789</code>\n\n"
        "⚠️ <b>توجه مهم:</b> ربات حتماً باید در کانال شما <b>ادمین</b> باشد تا بتواند عضویت کاربران را بررسی کند."
    )
    keyboard = get_admin_back_keyboard("admin_force_join", "🔙 انصراف و بازگشت")
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.message(AdminStates.waiting_for_fj_id)
async def msg_fj_id(message: Message, state: FSMContext, settings: Settings, repo: Repository):
    try:
        await message.delete()
    except Exception:
        pass

    raw_id = message.text.strip()
    data = await state.get_data()
    panel_msg_id = data.get("panel_msg_id")

    if raw_id.startswith("/"):
        await state.clear()
        if raw_id.lower().startswith(("/admin", "/panel")):
            await cmd_admin_panel(message, settings, state)
            return
        elif raw_id.lower().startswith("/cancel"):
            channels = await repo.get_force_join_channels(active_only=False)
            text = (
                "<b>📢 مدیریت قفل کانال‌ها (جوین اجباری)</b>\n\n"
                "در این بخش می‌توانید کانال‌ها یا گروه‌هایی که کاربران قبل از استفاده از ربات باید در آن‌ها عضو شوند را تعیین کنید.\n\n"
                f"تعداد کل کانال‌ها: <b>{len(channels)}</b> عدد\n\n"
                "<i>برای ویرایش یا حذف هر کانال، روی دکمه آن کلیک کنید:</i>"
            )
            keyboard = get_admin_force_join_keyboard(channels)
            if panel_msg_id:
                try:
                    await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=panel_msg_id,
                        text=text,
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                    return
                except Exception:
                    pass
            await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
            return
        return

    if not (raw_id.startswith("@") or raw_id.startswith("-") or raw_id.isdigit()):
        err_text = (
            "<b>❌ فرمت آیدی نامعتبر است!</b>\n\n"
            "لطفاً <b>یوزرنیم با @</b> یا <b>آیدی عددی</b> ارسال کنید:\n"
            "مثال: <code>@MyChannel</code> یا <code>-100123456789</code>\n\n"
            "<i>(برای انصراف دکمه زیر را لمس کنید یا /cancel را ارسال نمایید)</i>"
        )
        keyboard = get_admin_back_keyboard("admin_force_join", "🔙 انصراف و بازگشت")
        if panel_msg_id:
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=panel_msg_id,
                    text=err_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                return
            except Exception:
                pass
        await message.answer(err_text, reply_markup=keyboard, parse_mode="HTML")
        return

    await state.update_data(channel_id=raw_id)
    await state.set_state(AdminStates.waiting_for_fj_title)

    step2_text = (
        f"📌 <b>آیدی شناسه:</b> <code>{escape_html(raw_id)}</code>\n\n"
        "<b>➕ عنوان کانال (مرحله ۲ از ۳):</b>\n"
        "لطفاً نام یا عنوانی که روی دکمه شیشه‌ای برای کاربران نمایش داده می‌شود را وارد کنید:\n"
        "مثال: <code>کانال رسمی موزیک</code>"
    )
    keyboard = get_admin_back_keyboard("admin_force_join", "🔙 انصراف و بازگشت")
    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=step2_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(step2_text, reply_markup=keyboard, parse_mode="HTML")


@router.message(AdminStates.waiting_for_fj_title)
async def msg_fj_title(message: Message, state: FSMContext, settings: Settings, repo: Repository):
    try:
        await message.delete()
    except Exception:
        pass

    title = message.text.strip()
    data = await state.get_data()
    panel_msg_id = data.get("panel_msg_id")

    if title.startswith("/"):
        await state.clear()
        if title.lower().startswith(("/admin", "/panel")):
            await cmd_admin_panel(message, settings, state)
            return
        elif title.lower().startswith("/cancel"):
            channels = await repo.get_force_join_channels(active_only=False)
            text = (
                "<b>📢 مدیریت قفل کانال‌ها (جوین اجباری)</b>\n\n"
                "در این بخش می‌توانید کانال‌ها یا گروه‌هایی که کاربران قبل از استفاده از ربات باید در آن‌ها عضو شوند را تعیین کنید.\n\n"
                f"تعداد کل کانال‌ها: <b>{len(channels)}</b> عدد\n\n"
                "<i>برای ویرایش یا حذف هر کانال، روی دکمه آن کلیک کنید:</i>"
            )
            keyboard = get_admin_force_join_keyboard(channels)
            if panel_msg_id:
                try:
                    await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=panel_msg_id,
                        text=text,
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                    return
                except Exception:
                    pass
            await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
            return
        return

    if not title:
        err_text = "<b>❌ عنوان نمی‌تواند خالی باشد!</b>\nلطفاً عنوانی برای دکمه ارسال کنید:"
        keyboard = get_admin_back_keyboard("admin_force_join", "🔙 انصراف و بازگشت")
        if panel_msg_id:
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=panel_msg_id,
                    text=err_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                return
            except Exception:
                pass
        await message.answer(err_text, reply_markup=keyboard, parse_mode="HTML")
        return

    await state.update_data(title=title)
    await state.set_state(AdminStates.waiting_for_fj_link)

    step3_text = (
        f"📌 <b>عنوان انتخابی:</b> {escape_html(title)}\n\n"
        "<b>➕ لینک ورود به کانال (مرحله ۳ از ۳):</b>\n"
        "لطفاً لینک عمومی یا لینک دعوت کانال را ارسال کنید:\n"
        "مثال: <code>https://t.me/MyChannel</code> یا <code>https://t.me/+InviteLink</code>"
    )
    keyboard = get_admin_back_keyboard("admin_force_join", "🔙 انصراف و بازگشت")
    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=step3_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(step3_text, reply_markup=keyboard, parse_mode="HTML")


@router.message(AdminStates.waiting_for_fj_link)
async def msg_fj_link(message: Message, state: FSMContext, repo: Repository, settings: Settings):
    try:
        await message.delete()
    except Exception:
        pass

    link = message.text.strip()
    data = await state.get_data()
    panel_msg_id = data.get("panel_msg_id")

    if link.startswith("/"):
        await state.clear()
        if link.lower().startswith(("/admin", "/panel")):
            await cmd_admin_panel(message, settings, state)
            return
        elif link.lower().startswith("/cancel"):
            channels = await repo.get_force_join_channels(active_only=False)
            text = (
                "<b>📢 مدیریت قفل کانال‌ها (جوین اجباری)</b>\n\n"
                "در این بخش می‌توانید کانال‌ها یا گروه‌هایی که کاربران قبل از استفاده از ربات باید در آن‌ها عضو شوند را تعیین کنید.\n\n"
                f"تعداد کل کانال‌ها: <b>{len(channels)}</b> عدد\n\n"
                "<i>برای ویرایش یا حذف هر کانال، روی دکمه آن کلیک کنید:</i>"
            )
            keyboard = get_admin_force_join_keyboard(channels)
            if panel_msg_id:
                try:
                    await message.bot.edit_message_text(
                        chat_id=message.chat.id,
                        message_id=panel_msg_id,
                        text=text,
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                    return
                except Exception:
                    pass
            await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
            return
        return

    if not (link.startswith("http://") or link.startswith("https://") or link.startswith("t.me/")):
        err_text = (
            "<b>❌ لینک نامعتبر است!</b>\n\n"
            "لطفاً لینک عمومی یا لینک دعوت معتبر تلگرام ارسال کنید:\n"
            "مثال: <code>https://t.me/MyChannel</code> یا <code>https://t.me/+InviteLink</code>"
        )
        keyboard = get_admin_back_keyboard("admin_force_join", "🔙 انصراف و بازگشت")
        if panel_msg_id:
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=panel_msg_id,
                    text=err_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                return
            except Exception:
                pass
        await message.answer(err_text, reply_markup=keyboard, parse_mode="HTML")
        return

    if not link.startswith("http"):
        link = f"https://{link}"

    channel_id = data.get("channel_id")
    title = data.get("title")

    await state.clear()
    await repo.add_force_join_channel(channel_id=channel_id, title=title, link=link)

    channels = await repo.get_force_join_channels(active_only=False)
    success_text = (
        f"<b>✅ کانال «{escape_html(title)}» با موفقیت اضافه و فعال شد!</b>\n\n"
        "<b>📢 مدیریت قفل کانال‌ها (جوین اجباری)</b>\n\n"
        f"تعداد کل کانال‌ها: <b>{len(channels)}</b> عدد\n\n"
        "<i>برای ویرایش یا حذف هر کانال، روی دکمه آن کلیک کنید:</i>"
    )
    keyboard = get_admin_force_join_keyboard(channels)

    if panel_msg_id:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=panel_msg_id,
                text=success_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
        except Exception:
            pass

    await message.answer(success_text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data.startswith("manage_fj:"))
async def cb_manage_fj(callback: CallbackQuery, repo: Repository):
    ch_id = int(callback.data.split(":")[1])
    channel = await repo.get_force_join_channel(ch_id)
    if not channel:
        await callback.answer("کانال یافت نشد!", show_alert=True)
        return

    status_str = "🟢 فعال" if channel.is_active else "🔴 غیرفعال"
    text = (
        f"<b>⚙️ مدیریت کانال جوین اجباری:</b>\n\n"
        f"📌 <b>عنوان:</b> {escape_html(channel.title)}\n"
        f"🆔 <b>شناسه / یوزرنیم:</b> <code>{escape_html(channel.channel_id)}</code>\n"
        f"🔗 <b>لینک:</b> {escape_html(channel.link)}\n"
        f"📶 <b>وضعیت:</b> {status_str}\n\n"
        "برای تغییر وضعیت یا حذف روی گزینه‌های زیر کلیک کنید:"
    )
    keyboard = get_force_join_channel_manage_keyboard(channel)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("toggle_fj:"))
async def cb_toggle_fj(callback: CallbackQuery, repo: Repository):
    ch_id = int(callback.data.split(":")[1])
    new_status = await repo.toggle_force_join_channel(ch_id)
    channel = await repo.get_force_join_channel(ch_id)
    if not channel:
        await callback.answer()
        return

    status_str = "🟢 فعال" if new_status else "🔴 غیرفعال"
    text = (
        f"<b>⚙️ مدیریت کانال جوین اجباری:</b>\n\n"
        f"📌 <b>عنوان:</b> {escape_html(channel.title)}\n"
        f"🆔 <b>شناسه / یوزرنیم:</b> <code>{escape_html(channel.channel_id)}</code>\n"
        f"🔗 <b>لینک:</b> {escape_html(channel.link)}\n"
        f"📶 <b>وضعیت:</b> {status_str}\n\n"
        "برای تغییر وضعیت یا حذف روی گزینه‌های زیر کلیک کنید:"
    )
    keyboard = get_force_join_channel_manage_keyboard(channel)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer(f"وضعیت به {status_str} تغییر یافت.")


@router.callback_query(F.data.startswith("del_fj:"))
async def cb_del_fj(callback: CallbackQuery, repo: Repository):
    ch_id = int(callback.data.split(":")[1])
    await repo.delete_force_join_channel(ch_id)
    await callback.answer("کانال با موفقیت حذف شد.", show_alert=True)
    channels = await repo.get_force_join_channels(active_only=False)
    text = (
        "<b>📢 مدیریت قفل کانال‌ها (جوین اجباری)</b>\n\n"
        "در این بخش می‌توانید کانال‌ها یا گروه‌هایی که کاربران قبل از استفاده از ربات باید در آن‌ها عضو شوند را تعیین کنید.\n\n"
        f"تعداد کل کانال‌ها: <b>{len(channels)}</b> عدد\n\n"
        "<i>برای ویرایش یا حذف هر کانال، روی دکمه آن کلیک کنید:</i>"
    )
    keyboard = get_admin_force_join_keyboard(channels)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")


