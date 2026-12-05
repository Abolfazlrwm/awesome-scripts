import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, BaseFilter
from aiogram.enums import ChatMemberStatus

from config.settings import Settings
from database.repository import Repository
from keyboards.inline import (
    get_groups_list_keyboard,
    get_group_manage_keyboard,
    get_group_chat_settings_keyboard,
    get_group_welcome_keyboard,
)

logger = logging.getLogger(__name__)

router = Router(name="group_admin_router")


# ---------------- PM GROUP MANAGEMENT ----------------

@router.message(Command("groups", ignore_case=True), F.chat.type == "private")
async def cmd_user_groups(message: Message, repo: Repository):
    """
    Displays the list of groups added by the user.
    """
    user_id = message.from_user.id
    groups = await repo.get_groups_by_adder(user_id)

    if not groups:
        text = (
            "<b>👥 شما هنوز هیچ گروهی ثبت نکرده‌اید!</b>\n\n"
            "برای اضافه کردن ربات به گروه، از دکمه «افزودن ربات به گروه» در منوی اصلی استفاده کنید."
        )
        await message.answer(text, parse_mode="HTML")
        return

    text = (
        "<b>👥 لیست گروه‌های شما در GFw Music:</b>\n\n"
        "برای مشاهده وضعیت و تغییر تنظیمات هر گروه، روی نام آن کلیک کنید:"
    )
    keyboard = get_groups_list_keyboard(groups)
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "user_groups_list", F.message.chat.type == "private")
async def cb_user_groups_list(callback: CallbackQuery, repo: Repository):
    user_id = callback.from_user.id
    groups = await repo.get_groups_by_adder(user_id)

    if not groups:
        text = (
            "<b>👥 شما هنوز هیچ گروهی ثبت نکرده‌اید!</b>\n\n"
            "برای اضافه کردن ربات به گروه، از دکمه «افزودن ربات به گروه» در منوی اصلی استفاده کنید."
        )
        try:
            await callback.message.edit_text(text, parse_mode="HTML")
        except Exception:
            await callback.message.answer(text, parse_mode="HTML")
        await callback.answer()
        return

    text = (
        "<b>👥 لیست گروه‌های شما در GFw Music:</b>\n\n"
        "برای مشاهده وضعیت و تغییر تنظیمات هر گروه، روی نام آن کلیک کنید:"
    )
    keyboard = get_groups_list_keyboard(groups)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("manage_group:"), F.message.chat.type == "private")
async def cb_manage_group(callback: CallbackQuery, repo: Repository):
    chat_id = int(callback.data.split(":")[1])
    group = await repo.get_group(chat_id)

    if not group:
        await callback.answer("گروه یافت نشد.", show_alert=True)
        return

    settings = await repo.get_group_settings(chat_id)

    status_str = "🟢 فعال" if group.is_enabled else "🔴 غیرفعال"
    admins_str = "🔒 فقط مدیران" if settings.only_admins else "🔓 همه اعضا"
    auto_del_str = f"{settings.auto_delete_delay} ثانیه" if settings.auto_delete_delay > 0 else "خاموش"

    text = (
        f"<b>⚙️ تنظیمات و وضعیت گروه:</b>\n"
        f"📌 نام گروه: <b>{group.title}</b>\n"
        f"🆔 شناسه: <code>{group.chat_id}</code>\n"
        f"📶 وضعیت ربات: {status_str}\n"
        f"👥 سطح دسترسی درخواست: {admins_str}\n"
        f"⏱ حذف خودکار خطاها: {auto_del_str}\n\n"
        "<b>تنظیمات مورد نظر خود را با دکمه‌های زیر تغییر دهید:</b>"
    )

    keyboard = get_group_manage_keyboard(group, settings)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("grp_toggle:"), F.message.chat.type == "private")
async def cb_grp_toggle(callback: CallbackQuery, repo: Repository):
    _, chat_id_str, val_str = callback.data.split(":")
    chat_id = int(chat_id_str)
    new_state = bool(int(val_str))

    await repo.set_group_enabled(chat_id, new_state)
    await callback.answer(f"وضعیت ربات {'فعال' if new_state else 'غیرفعال'} شد.")
    # Refresh panel
    await cb_manage_group(callback, repo)


@router.callback_query(F.data.startswith("grp_admins:"), F.message.chat.type == "private")
async def cb_grp_admins(callback: CallbackQuery, repo: Repository):
    _, chat_id_str, val_str = callback.data.split(":")
    chat_id = int(chat_id_str)
    new_state = bool(int(val_str))

    await repo.update_group_settings(chat_id, only_admins=new_state)
    await callback.answer("تنظیمات دسترسی با موفقیت ذخیره شد.")
    await cb_manage_group(callback, repo)


@router.callback_query(F.data.startswith("grp_autodel:"), F.message.chat.type == "private")
async def cb_grp_autodel(callback: CallbackQuery, repo: Repository):
    chat_id = int(callback.data.split(":")[1])
    current_settings = await repo.get_group_settings(chat_id)

    # Cycle delays: 15s -> 30s -> 60s -> 0 (off) -> 15s
    delays = [15, 30, 60, 0]
    try:
        idx = delays.index(current_settings.auto_delete_delay)
        next_delay = delays[(idx + 1) % len(delays)]
    except ValueError:
        next_delay = 15

    await repo.update_group_settings(chat_id, auto_delete_delay=next_delay)
    await callback.answer(f"زمان حذف خودکار: {next_delay} ثانیه")
    await cb_manage_group(callback, repo)


@router.callback_query(F.data.startswith("grp_delete:"), F.message.chat.type == "private")
async def cb_grp_delete(callback: CallbackQuery, repo: Repository):
    chat_id = int(callback.data.split(":")[1])
    await repo.delete_group(chat_id)
    await callback.answer("گروه از لیست مدیریت شما حذف شد.", show_alert=True)
    await cb_user_groups_list(callback, repo)


# ---------------- IN-GROUP COMMAND & USERNAME SETTINGS ----------------

@router.message(Command("start", ignore_case=True), F.chat.type.in_({"group", "supergroup"}))
async def cmd_group_start(message: Message, repo: Repository):
    """
    Handles /start in groups (e.g. when added via deep link or user sends /start@GFwMusicBot).
    Registers the group and sends the welcome message with toggle and settings buttons.
    """
    chat_id = message.chat.id
    user = message.from_user

    # Register or update group
    group = await repo.register_or_update_group(
        chat_id=chat_id,
        title=message.chat.title or "گروه",
        username=message.chat.username,
        added_by_user_id=user.id if user else None,
        bot_status="member",
    )

    welcome_text = (
        "<b>🎵 ربات GFw Music با موفقیت فعال شد!</b>\n\n"
        "از این پس می‌توانید آهنگ‌های دلخواه خود را مستقیماً در این گروه درخواست دهید.\n\n"
        "<blockquote>💡 برای درخواست کافیست نام آهنگ یا خواننده را ارسال کنید (مثال: <code>آهنگ پرواز</code>).</blockquote>"
    )

    keyboard = get_group_welcome_keyboard(chat_id, is_enabled=group.is_enabled)
    await message.reply(welcome_text, reply_markup=keyboard, parse_mode="HTML")


async def show_group_settings(message: Message, repo: Repository):
    """
    Renders the in-group settings panel for group administrators.
    """
    chat_id = message.chat.id

    # Check if sender is admin
    try:
        member = await message.chat.get_member(message.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            # Silently ignore non-admins to prevent clutter in group
            return
    except Exception:
        return

    group = await repo.get_group(chat_id)
    if not group:
        group = await repo.register_or_update_group(
            chat_id=chat_id,
            title=message.chat.title or "گروه",
            username=message.chat.username,
            added_by_user_id=message.from_user.id,
            bot_status="administrator" if member.status == ChatMemberStatus.ADMINISTRATOR else "member",
        )

    settings = await repo.get_group_settings(chat_id)
    keyboard = get_group_chat_settings_keyboard(chat_id, group.is_enabled, settings.only_admins)

    status_str = "🟢 فعال (روشن)" if group.is_enabled else "🔴 غیرفعال (خاموش)"
    access_str = "🔒 فقط مدیران" if settings.only_admins else "🔓 همه اعضا"

    text = (
        f"<b>⚙️ پنل تنظیمات GFw Music در {message.chat.title}</b>\n\n"
        f"📶 وضعیت ربات: {status_str}\n"
        f"👥 سطح دسترسی درخواست: {access_str}\n\n"
        "<b>برای تغییر روی گزینه‌های زیر کلیک کنید:</b>"
    )
    await message.reply(text, reply_markup=keyboard, parse_mode="HTML")


@router.message(Command("settings", "music_settings", "panel", ignore_case=True), F.chat.type.in_({"group", "supergroup"}))
async def cmd_group_settings(message: Message, repo: Repository):
    """
    Provides in-group settings panel via slash commands.
    """
    await show_group_settings(message, repo)


class GroupSettingsTriggerFilter(BaseFilter):
    async def __call__(self, message: Message, settings: Settings) -> bool:
        if not message.text:
            return False
        text = message.text.strip().lower()
        if text in {"تنظیمات", "تنظیمات ربات"}:
            return True
        return text == f"@{settings.bot_username.lower()}"


@router.message(
    F.chat.type.in_({"group", "supergroup"}),
    GroupSettingsTriggerFilter()
)
async def msg_group_settings_by_id(message: Message, repo: Repository):
    await show_group_settings(message, repo)


@router.message(Command("off", "stop", "disable", "خاموش", ignore_case=True), F.chat.type.in_({"group", "supergroup"}))
async def cmd_group_off(message: Message, repo: Repository):
    """Turns the bot OFF in the group (Admins only)."""
    try:
        member = await message.chat.get_member(message.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            return
    except Exception:
        return

    await repo.set_group_enabled(message.chat.id, False)
    await message.reply(
        "🔴 <b>ربات در این گروه خاموش (غیرفعال) شد.</b>\nدیگر به درخواست‌های آهنگ در این گروه پاسخ نمی‌دهد.",
        parse_mode="HTML"
    )


@router.message(Command("on", "enable", "روشن", ignore_case=True), F.chat.type.in_({"group", "supergroup"}))
async def cmd_group_on(message: Message, repo: Repository):
    """Turns the bot ON in the group (Admins only)."""
    try:
        member = await message.chat.get_member(message.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            return
    except Exception:
        return

    await repo.set_group_enabled(message.chat.id, True)
    await message.reply(
        "🟢 <b>ربات در این گروه روشن (فعال) شد!</b>\nآماده پاسخگویی به درخواست‌های آهنگ است.",
        parse_mode="HTML"
    )


@router.message(Command("status", "وضعیت", ignore_case=True), F.chat.type.in_({"group", "supergroup"}))
async def cmd_group_status(message: Message, repo: Repository):
    """Reports current bot active status in the group."""
    group = await repo.get_group(message.chat.id)
    is_enabled = group.is_enabled if group else True
    status_str = "🟢 فعال (روشن)" if is_enabled else "🔴 غیرفعال (خاموش)"
    await message.reply(f"📶 وضعیت ربات در این گروه: <b>{status_str}</b>", parse_mode="HTML")


@router.callback_query(F.data.startswith("grp_chat_toggle:"), F.message.chat.type.in_({"group", "supergroup"}))
async def cb_group_chat_toggle(callback: CallbackQuery, repo: Repository):
    # Verify admin rights of the clicker
    try:
        member = await callback.message.chat.get_member(callback.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            await callback.answer("⚠️ فقط مدیران گروه می‌توانند تنظیمات ربات را تغییر دهند.", show_alert=True)
            return
    except Exception:
        return

    chat_id = int(callback.data.split(":")[1])
    group = await repo.get_group(chat_id)
    if not group:
        return

    new_state = not group.is_enabled
    await repo.set_group_enabled(chat_id, new_state)

    settings = await repo.get_group_settings(chat_id)
    keyboard = get_group_chat_settings_keyboard(chat_id, new_state, settings.only_admins)

    status_str = "🟢 فعال (روشن)" if new_state else "🔴 غیرفعال (خاموش)"
    access_str = "🔒 فقط مدیران" if settings.only_admins else "🔓 همه اعضا"

    text = (
        f"<b>⚙️ پنل تنظیمات GFw Music در {callback.message.chat.title}</b>\n\n"
        f"📶 وضعیت ربات: {status_str}\n"
        f"👥 سطح دسترسی درخواست: {access_str}\n\n"
        "<b>برای تغییر روی گزینه‌های زیر کلیک کنید:</b>"
    )
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer(f"ربات در گروه {'روشن (فعال)' if new_state else 'خاموش (غیرفعال)'} شد.")


@router.callback_query(F.data.startswith("grp_chat_open_panel:"), F.message.chat.type.in_({"group", "supergroup"}))
async def cb_group_chat_open_panel(callback: CallbackQuery, repo: Repository):
    try:
        member = await callback.message.chat.get_member(callback.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            await callback.answer("⚠️ فقط مدیران گروه می‌توانند تنظیمات ربات را باز کنند.", show_alert=True)
            return
    except Exception:
        return

    chat_id = int(callback.data.split(":")[1])
    group = await repo.get_group(chat_id)
    is_enabled = group.is_enabled if group else True
    settings = await repo.get_group_settings(chat_id)

    status_str = "🟢 فعال (روشن)" if is_enabled else "🔴 غیرفعال (خاموش)"
    access_str = "🔒 فقط مدیران" if settings.only_admins else "🔓 همه اعضا"

    text = (
        f"<b>⚙️ پنل تنظیمات GFw Music در {callback.message.chat.title}</b>\n\n"
        f"📶 وضعیت ربات: {status_str}\n"
        f"👥 سطح دسترسی درخواست: {access_str}\n\n"
        "<b>برای تغییر روی گزینه‌های زیر کلیک کنید:</b>"
    )
    keyboard = get_group_chat_settings_keyboard(chat_id, is_enabled, settings.only_admins)
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data.startswith("grp_chat_admins:"), F.message.chat.type.in_({"group", "supergroup"}))
async def cb_group_chat_admins(callback: CallbackQuery, repo: Repository):
    try:
        member = await callback.message.chat.get_member(callback.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            await callback.answer("⚠️ فقط مدیران گروه می‌توانند این تنظیم را تغییر دهند.", show_alert=True)
            return
    except Exception:
        return

    chat_id = int(callback.data.split(":")[1])
    settings = await repo.get_group_settings(chat_id)
    new_state = not settings.only_admins
    await repo.update_group_settings(chat_id, only_admins=new_state)

    group = await repo.get_group(chat_id)
    is_enabled = group.is_enabled if group else True
    keyboard = get_group_chat_settings_keyboard(chat_id, is_enabled, new_state)

    status_str = "🟢 فعال (روشن)" if is_enabled else "🔴 غیرفعال (خاموش)"
    access_str = "🔒 فقط مدیران" if new_state else "🔓 همه اعضا"

    text = (
        f"<b>⚙️ پنل تنظیمات GFw Music در {callback.message.chat.title}</b>\n\n"
        f"📶 وضعیت ربات: {status_str}\n"
        f"👥 سطح دسترسی درخواست: {access_str}\n\n"
        "<b>برای تغییر روی گزینه‌های زیر کلیک کنید:</b>"
    )
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer(f"دسترسی درخواست موزیک به {'فقط مدیران' if new_state else 'همه اعضا'} تغییر یافت.")


@router.callback_query(F.data.startswith("grp_chat_refresh:"), F.message.chat.type.in_({"group", "supergroup"}))
async def cb_group_chat_refresh(callback: CallbackQuery, repo: Repository):
    chat_id = int(callback.data.split(":")[1])
    group = await repo.get_group(chat_id)
    settings = await repo.get_group_settings(chat_id)

    is_enabled = group.is_enabled if group else True
    keyboard = get_group_chat_settings_keyboard(chat_id, is_enabled, settings.only_admins)

    status_str = "🟢 فعال (روشن)" if is_enabled else "🔴 غیرفعال (خاموش)"
    access_str = "🔒 فقط مدیران" if settings.only_admins else "🔓 همه اعضا"

    text = (
        f"<b>⚙️ پنل تنظیمات GFw Music در {callback.message.chat.title}</b>\n\n"
        f"📶 وضعیت ربات: {status_str}\n"
        f"👥 سطح دسترسی درخواست: {access_str}\n\n"
        "<b>برای تغییر روی گزینه‌های زیر کلیک کنید:</b>"
    )
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
    except Exception:
        pass
    await callback.answer("وضعیت به‌روزرسانی شد.")


@router.callback_query(F.data.startswith("grp_chat_close:"), F.message.chat.type.in_({"group", "supergroup"}))
async def cb_group_chat_close(callback: CallbackQuery):
    try:
        member = await callback.message.chat.get_member(callback.from_user.id)
        if member.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
            await callback.answer("⚠️ فقط مدیران گروه دسترسی دارند.", show_alert=True)
            return
    except Exception:
        return

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer("پنل تنظیمات بسته شد.")
