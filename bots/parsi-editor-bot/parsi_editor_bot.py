# ==============================
# 📬 Telegram: @Abolfazl_rwm — ⚠️ استفاده، ویرایش و بازنشر فقط با ذکر منبع مجاز است؛ حذف این اعتبار اجازه نمی‌شود.
# Use, edit and redistribute only with attribution to @Abolfazl_rwm.
# ==============================

# ══════════════════════════════════════════════════════════
#   ✦  Parsi Editor Bot  —  Start
#   ✦  Creator : @ShahghaIab
# ══════════════════════════════════════════════════════════

import asyncio
import sqlite3
import io
import os
import traceback
from datetime import date, datetime
import pytz

from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw, ImageFont
import img2pdf
try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton, InputMediaPhoto
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, ContextTypes, filters
)
from telegram.constants import ParseMode
from telegram.request import HTTPXRequest

BOT_TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID   = 0
DB_NAME    = "parsi_editor.db"
TEHRAN_TZ  = pytz.timezone("Asia/Tehran")

BOT_USERNAME = "YOUR_BOT_USERNAME"

FONTS = {
    "fa_bold":        "/usr/share/fonts/truetype/farsiweb/nazlib.ttf",
    "fa_regular":     "/usr/share/fonts/truetype/farsiweb/nazli.ttf",
    "fa_oblique":     "/usr/share/fonts/truetype/farsiweb/titr.ttf",
    "classic":        "/usr/share/fonts/opentype/fonts-hosny-amiri/Amiri-Bold.ttf",
    "en_modern":      "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
    "en_formal":      "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "en_elegant":     "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf",
}

FONT_DISPLAY = {
    "fa_bold":    "🅰️ فارسی - ضخیم و واضح",
    "fa_regular": "🔤 فارسی - نازک و ساده",
    "fa_oblique": "✒️ فارسی - ضخیم و کج",
    "classic":    "📜 کلاسیک (فارسی+انگلیسی)",
    "en_modern":  "🌟 انگلیسی - مدرن (Poppins)",
    "en_formal":  "📋 انگلیسی - رسمی (Liberation)",
    "en_elegant": "💎 انگلیسی - ظریف (Carlito)",
}

(
    WAITING_IMAGE_UPSCALE,
    WAITING_IMAGE_RESIZE_SELECT,
    WAITING_IMAGE_RESIZE_CUSTOM,
    WAITING_IMAGE_FILTER_SELECT,
    WAITING_IMAGE_TO_PDF,
    WAITING_IMAGE_FORMAT_SELECT,
    WAITING_IMAGE_FORMAT_UPLOAD,
    WAITING_IMAGE_ROTATE_SELECT,
    WAITING_IMAGE_ROTATE_UPLOAD,
    WAITING_IMAGE_ROTATE_CUSTOM,
    WAITING_IMAGE_BG_REMOVE,
    WAITING_IMAGE_WATERMARK,
    WAITING_WATERMARK_TEXT,
    WAITING_WATERMARK_FONT,
    WAITING_WATERMARK_POSITION,
    WAITING_IMAGE_WATERMARK_UPLOAD,
    WAITING_IMAGE_WATERMARK_LOGO,
    WAITING_WATERMARK_LOGO_POSITION,
    WAITING_BROADCAST,
    WAITING_FORWARD_MESSAGE,
    WAITING_BLOCK_USER,
    WAITING_UNBLOCK_USER,
    WAITING_START_TEXT,
    WAITING_CHANNEL_ID,
    WAITING_REPORT_CHANNEL_ID,
    WAITING_SUPPORT_MESSAGE,
    WAITING_SUPPORT_REPLY,
    WAITING_PDF_IMAGES,
) = range(28)


def to_jalali(dt: datetime) -> str:
    try:
        import jdatetime
        jdt = jdatetime.datetime.fromgregorian(datetime=dt, locale="fa")
        return jdt.strftime("%Y/%m/%d %H:%M")
    except ImportError:
        return dt.strftime("%Y/%m/%d %H:%M")

def tehran_now_dt() -> datetime:
    return datetime.now(TEHRAN_TZ)

def tehran_now() -> str:
    return tehran_now_dt().strftime("%Y/%m/%d - %H:%M:%S")

def tehran_jalali_now() -> str:
    return to_jalali(tehran_now_dt())


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            first_name  TEXT,
            username    TEXT,
            join_date   TEXT,
            last_active TEXT,
            is_blocked  INTEGER DEFAULT 0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS edits (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id   INTEGER,
            edit_type TEXT,
            edit_date TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key   TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS support_tickets (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER,
            message_id  INTEGER,
            status      TEXT DEFAULT 'open',
            created_at  TEXT
        )
    """)
    defaults = {
        "bot_status":        "on",
        "upscale_status":    "on",
        "resize_status":     "on",
        "filter_status":     "on",
        "pdf_status":        "on",
        "format_status":     "on",
        "rotate_status":     "on",
        "bg_remove_status":  "on",
        "watermark_status":  "on",
        "force_join_channel": "",
        "report_channel":    "",
        "start_text": "🎨 به پارسی ادیتور خوش اومدی!\n\nاینجا می‌تونی عکس‌هاتو به شکل حرفه‌ای ویرایش کنی.\n\nاز منوی پایین یه گزینه انتخاب کن 👇",
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()
    conn.close()

def get_setting(key):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT value FROM settings WHERE key=?", (key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None

def set_setting(key, value):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def register_user(user_id, first_name, username) -> bool:
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    today = date.today().isoformat()
    now   = datetime.now().isoformat(timespec="seconds")
    c.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    existing = c.fetchone()
    is_new = existing is None
    c.execute("""
        INSERT OR IGNORE INTO users (user_id, first_name, username, join_date, last_active)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, first_name, username, today, now))
    if not is_new:
        c.execute("UPDATE users SET last_active=?, first_name=?, username=? WHERE user_id=?",
                  (now, first_name, username, user_id))
    conn.commit()
    conn.close()
    return is_new

def is_blocked(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT is_blocked FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return bool(row and row[0])

def block_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE users SET is_blocked=1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

def unblock_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE users SET is_blocked=0 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

def log_edit(user_id, edit_type):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now().isoformat(timespec="seconds")
    c.execute("INSERT INTO edits (user_id, edit_type, edit_date) VALUES (?, ?, ?)",
              (user_id, edit_type, now))
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    today = date.today().isoformat()
    c.execute("SELECT COUNT(*) FROM users"); total_users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM users WHERE is_blocked=1"); blocked = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM users WHERE join_date=?", (today,)); today_users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM edits WHERE edit_date LIKE ?", (today + "%",)); today_edits = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM edits"); total_edits = c.fetchone()[0]
    conn.close()
    return total_users, blocked, today_users, today_edits, total_edits

def get_all_users():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT user_id FROM users WHERE is_blocked=0")
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]

def user_exists(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row is not None

def get_user_info(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT first_name, username, join_date, last_active FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    today = date.today().isoformat()
    c.execute("SELECT COUNT(*) FROM edits WHERE user_id=?", (user_id,)); total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM edits WHERE user_id=? AND edit_date LIKE ?", (user_id, today+"%")); today_c = c.fetchone()[0]
    conn.close()
    return row, total, today_c

def save_ticket(user_id, message_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now().isoformat(timespec="seconds")
    c.execute("INSERT INTO support_tickets (user_id, message_id, created_at) VALUES (?, ?, ?)",
              (user_id, message_id, now))
    conn.commit()
    conn.close()


def open_image_hq(buf):
    img = Image.open(buf)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")
    return img, img.mode

def save_image_hq(img, fmt="PNG"):
    out = io.BytesIO()
    fmt = fmt.upper()
    if fmt == "JPG":
        fmt = "JPEG"
    if fmt == "JPEG":
        if img.mode == "RGBA":
            img = img.convert("RGB")
        img.save(out, format="JPEG", quality=97, subsampling=0)
    elif fmt == "PNG":
        img.save(out, format="PNG", compress_level=1)
    elif fmt == "WEBP":
        img.save(out, format="WEBP", quality=95, method=6)
    elif fmt == "BMP":
        img.save(out, format="BMP")
    elif fmt == "TIFF":
        img.save(out, format="TIFF")
    else:
        img.save(out, format="PNG", compress_level=1)
    out.seek(0)
    return out

def enhance_image_quality(img: Image.Image) -> Image.Image:
    """
    افزایش کیفیت خیلی محافظه‌کارانه.
    فقط وضوح و کنتراست ملایم — بدون تار کردن، بدون هاله، بدون بزرگ‌نمایی اجباری.
    (حرکت سریع / motion blur با روش کلاسیک قابل ترمیم کامل نیست.)
    """
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")

    has_alpha = img.mode == "RGBA"
    alpha_channel = None
    if has_alpha:
        alpha_channel = img.split()[-1]
        img = img.convert("RGB")

    w, h = img.size
    max_side = max(w, h)

    if CV2_AVAILABLE:
        arr = np.array(img)
        bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

        if max_side < 320:
            bgr = cv2.resize(
                bgr, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4
            )
            h, w = bgr.shape[:2]
            max_side = max(w, h)

        blurred = cv2.GaussianBlur(bgr, (0, 0), sigmaX=0.7)
        if max_side >= 1400:
            amount = 0.30
        elif max_side >= 800:
            amount = 0.40
        else:
            amount = 0.50
        sharpened = cv2.addWeighted(bgr, 1.0 + amount, blurred, -amount, 0)

        lab = cv2.cvtColor(sharpened, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(8, 8))
        l = clahe.apply(l)
        lab = cv2.merge([l, a, b])
        final = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        final = np.clip(final, 0, 255).astype(np.uint8)

        result = Image.fromarray(cv2.cvtColor(final, cv2.COLOR_BGR2RGB))

    else:
        if max_side < 320:
            img = img.resize((w * 2, h * 2), Image.LANCZOS)
            w, h = img.size
            max_side = max(w, h)

        img = ImageEnhance.Contrast(img).enhance(1.06)
        img = ImageEnhance.Sharpness(img).enhance(1.15)

        if max_side >= 1200:
            img = img.filter(ImageFilter.UnsharpMask(radius=0.7, percent=40, threshold=4))
        elif max_side >= 700:
            img = img.filter(ImageFilter.UnsharpMask(radius=0.9, percent=55, threshold=3))
        else:
            img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=70, threshold=2))

        result = img

    if has_alpha and alpha_channel is not None:
        if result.size != alpha_channel.size:
            alpha_channel = alpha_channel.resize(result.size, Image.LANCZOS)
        result = result.convert("RGBA")
        result.putalpha(alpha_channel)

    return result

def load_font(font_key: str, size: int) -> ImageFont.FreeTypeFont:
    """بارگذاری فونت با fallback"""
    path = FONTS.get(font_key, FONTS["fa_bold"])
    try:
        return ImageFont.truetype(path, size)
    except:
        try:
            return ImageFont.truetype(FONTS["fa_bold"], size)
        except:
            return ImageFont.load_default()

def apply_watermark(
    img: Image.Image,
    text: str,
    position: str,
    opacity: int = 180,
    font_key: str = "fa_bold",
    color_scheme: str = "white"
) -> Image.Image:
    """
    واترمارک متنی حرفه‌ای با فونت قابل انتخاب
    color_scheme: white | gold | black | auto
    """
    if img.mode == "RGBA":
        base = img.copy()
    else:
        base = img.convert("RGBA")

    w, h = base.size

    font_size = max(int(min(w, h) * 0.055), 24)
    font = load_font(font_key, font_size)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    padding = max(int(min(w, h) * 0.025), 15)
    positions = {
        "top_left":     (padding, padding),
        "top_right":    (w - text_w - padding, padding),
        "center":       ((w - text_w) // 2, (h - text_h) // 2),
        "bottom_left":  (padding, h - text_h - padding),
        "bottom_right": (w - text_w - padding, h - text_h - padding),
    }
    pos = positions.get(position, positions["bottom_right"])

    if color_scheme == "gold":
        text_color   = (255, 215, 0, opacity)
        shadow_color = (100, 70, 0, int(opacity * 0.6))
    elif color_scheme == "black":
        text_color   = (0, 0, 0, opacity)
        shadow_color = (200, 200, 200, int(opacity * 0.5))
    elif color_scheme == "auto":
        region = base.crop((
            max(0, pos[0] - 10), max(0, pos[1] - 10),
            min(w, pos[0] + text_w + 10), min(h, pos[1] + text_h + 10)
        )).convert("L")
        avg_brightness = sum(region.getdata()) / (region.width * region.height) if region.width > 0 else 128
        if avg_brightness > 128:
            text_color   = (20, 20, 20, opacity)
            shadow_color = (200, 200, 200, int(opacity * 0.5))
        else:
            text_color   = (255, 255, 255, opacity)
            shadow_color = (0, 0, 0, int(opacity * 0.6))
    else:
        text_color   = (255, 255, 255, opacity)
        shadow_color = (0, 0, 0, int(opacity * 0.6))

    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, 3), (3, 0)]:
        draw.text((pos[0] + dx, pos[1] + dy), text, font=font, fill=shadow_color)

    draw.text(pos, text, font=font, fill=text_color)

    result = Image.alpha_composite(base, overlay)
    if img.mode == "RGB":
        result = result.convert("RGB")
    return result


def apply_logo_watermark(
    img: Image.Image,
    logo_bytes: bytes,
    position: str,
    opacity: int = 200,
    scale: float = 0.18
) -> Image.Image:
    """
    واترمارک تصویری (لوگو) حرفه‌ای با شفافیت و موقعیت قابل تنظیم
    scale: نسبت اندازه لوگو به عکس اصلی (0.1 تا 0.3)
    """
    if img.mode == "RGBA":
        base = img.copy()
    else:
        base = img.convert("RGBA")

    w, h = base.size

    logo_buf = io.BytesIO(logo_bytes)
    logo = Image.open(logo_buf).convert("RGBA")

    logo_max = int(min(w, h) * scale)
    lw, lh = logo.size
    ratio = min(logo_max / lw, logo_max / lh)
    new_lw = max(int(lw * ratio), 20)
    new_lh = max(int(lh * ratio), 20)
    logo = logo.resize((new_lw, new_lh), Image.LANCZOS)

    if opacity < 255:
        r, g, b, a = logo.split()
        a = a.point(lambda x: int(x * opacity / 255))
        logo = Image.merge("RGBA", (r, g, b, a))

    padding = max(int(min(w, h) * 0.02), 10)
    positions = {
        "top_left":     (padding, padding),
        "top_right":    (w - new_lw - padding, padding),
        "center":       ((w - new_lw) // 2, (h - new_lh) // 2),
        "bottom_left":  (padding, h - new_lh - padding),
        "bottom_right": (w - new_lw - padding, h - new_lh - padding),
    }
    pos = positions.get(position, positions["bottom_right"])

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    overlay.paste(logo, pos, logo)

    result = Image.alpha_composite(base, overlay)
    if img.mode == "RGB":
        result = result.convert("RGB")
    return result


def remove_background_advanced(img: Image.Image) -> Image.Image:
    try:
        from rembg import remove as rembg_remove
        original_size = img.size
        result = rembg_remove(img)
        if result.size != original_size:
            result = result.resize(original_size, Image.LANCZOS)
        return result
    except ImportError:
        pass
    except Exception as e:
        print(f"[rembg error] {e}")
    return remove_background_smart(img)

def remove_background_smart(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    width, height = img.size
    data = list(img.getdata())
    edge_pixels = []
    sample_size = min(20, width // 10, height // 10)
    sample_size = max(sample_size, 3)
    for x in range(0, min(sample_size, width)):
        for y in [0, height - 1]:
            edge_pixels.append(data[y * width + x][:3])
    for y in range(0, min(sample_size, height)):
        for x in [0, width - 1]:
            edge_pixels.append(data[y * width + x][:3])
    if not edge_pixels:
        edge_pixels = [data[0][:3]]
    bg_r = sum(c[0] for c in edge_pixels) // len(edge_pixels)
    bg_g = sum(c[1] for c in edge_pixels) // len(edge_pixels)
    bg_b = sum(c[2] for c in edge_pixels) // len(edge_pixels)
    variance = sum(
        abs(c[0] - bg_r) + abs(c[1] - bg_g) + abs(c[2] - bg_b)
        for c in edge_pixels
    ) / len(edge_pixels)
    base_threshold = max(30, min(60, int(variance * 1.5)))
    new_data = []
    for r, g, b, a in data:
        diff = (abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)) / 3
        if diff < base_threshold * 0.4:
            new_data.append((r, g, b, 0))
        elif diff < base_threshold:
            alpha = int(((diff - base_threshold * 0.4) / (base_threshold * 0.6)) * 255)
            new_data.append((r, g, b, alpha))
        else:
            new_data.append((r, g, b, 255))
    result = Image.new("RGBA", (width, height))
    result.putdata(new_data)
    return result


def user_caption(label: str) -> str:
    return f"{label}\n\n🤖 @{BOT_USERNAME}"

def report_caption_text(edit_type_label: str, user, bot_username: str) -> str:
    username_str = f"@{user.username}" if user.username else "ندارد"
    return (
        f"🖼 <b>{edit_type_label}</b>\n\n"
        f"🆔 آیدی: <code>{user.id}</code>\n"
        f"👤 نام: {user.full_name}\n"
        f"📝 یوزرنیم: {username_str}\n\n"
        f"⏰ {tehran_now()}\n\n"
        f"🤖 @{bot_username}"
    )

def new_user_report_text(user) -> str:
    username_str = f"@{user.username}" if user.username else "ندارد"
    jalali_time  = tehran_jalali_now()
    return (
        f"📥 <b>کاربر جدید به ربات پیوست</b>\n\n"
        f"👤 نام: {user.first_name}\n"
        f"🆔 شناسه: <code>{user.id}</code>\n"
        f"📱 یوزرنیم: {username_str}\n"
        f"📅 تاریخ: {jalali_time}"
    )

async def send_report(context, user, edit_type_label, file_buf, filename):
    channel = get_setting("report_channel")
    if not channel:
        return
    try:
        file_buf.seek(0)
        bot_me = await context.bot.get_me()
        caption = report_caption_text(edit_type_label, user, bot_me.username)
        await context.bot.send_document(
            channel, file_buf, filename=filename, caption=caption,
            parse_mode=ParseMode.HTML
        )
    except Exception as e:
        print(f"[Report Error] {e}")

async def send_new_user_report(context: ContextTypes.DEFAULT_TYPE, user):
    channel = get_setting("report_channel")
    if not channel:
        return
    try:
        text = new_user_report_text(user)
        await context.bot.send_message(channel, text, parse_mode=ParseMode.HTML)
    except Exception as e:
        print(f"[New User Report Error] {e}")

async def check_access(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    msg  = update.message or (update.callback_query.message if update.callback_query else None)
    if get_setting("bot_status") == "off":
        if msg: await msg.reply_text("🔴 ربات فعلاً خاموشه. بعداً سر بزن!")
        return False
    if is_blocked(user.id):
        if msg: await msg.reply_text("🚫 حسابت مسدود شده و نمی‌تونی از ربات استفاده کنی.")
        return False
    channel = get_setting("force_join_channel")
    if channel:
        try:
            member = await context.bot.get_chat_member(channel, user.id)
            if member.status in ("left", "kicked"):
                raise Exception("not member")
        except:
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("📢 عضویت در کانال", url=f"https://t.me/{channel.lstrip('@')}")],
                [InlineKeyboardButton("✅ عضو شدم، بررسی کن!", callback_data="check_join", style="success")]
            ])
            if msg:
                await msg.reply_text(
                    "⚠️ برای استفاده از پارسی ادیتور باید اول عضو کانال ما بشی 👇",
                    reply_markup=kb
                )
            return False
    return True


def main_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("🖼 ویرایش عکس", style="success"), KeyboardButton("👤 اطلاعات حساب", style="success")],
        [KeyboardButton("ℹ️ راهنما و قوانین", style="danger"), KeyboardButton("🎫 پشتیبانی", style="danger")]
    ], resize_keyboard=True)

def admin_keyboard():
    return ReplyKeyboardMarkup([
        [KeyboardButton("📊 آمار سیستم", style="success"), KeyboardButton("📢 ارسال همگانی", style="danger")],
        [KeyboardButton("🚫 مسدود / رفع مسدود", style="success"), KeyboardButton("🔄 وضعیت بخش‌ها", style="danger")],
        [KeyboardButton("📝 متن استارت", style="success"), KeyboardButton("📣 جوین اجباری", style="danger")],
        [KeyboardButton("📡 کانال گزارشات", style="success"), KeyboardButton("🔙 منوی کاربری", style="danger")]
    ], resize_keyboard=True)

def edit_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✨ افزایش کیفیت",    callback_data="edit_upscale", style="success"),
         InlineKeyboardButton("📐 تغییر سایز",       callback_data="edit_resize", style="success")],
        [InlineKeyboardButton("🎨 فیلتر و افکت",    callback_data="edit_filter", style="success"),
         InlineKeyboardButton("📄 تبدیل به PDF",     callback_data="edit_pdf", style="success")],
        [InlineKeyboardButton("🔄 تغییر فرمت",      callback_data="edit_format", style="success"),
         InlineKeyboardButton("↩️ چرخش عکس",        callback_data="edit_rotate", style="success")],
        [InlineKeyboardButton("🪄 حذف پس‌زمینه",    callback_data="edit_bg_remove", style="success"),
         InlineKeyboardButton("💧 واترمارک",         callback_data="edit_watermark", style="success")],
        [InlineKeyboardButton("❌ انصراف",            callback_data="cancel_edit", style="danger")]
    ])

def watermark_type_keyboard():
    """انتخاب نوع واترمارک"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✍️ واترمارک متنی",    callback_data="wm_type_text", style="success")],
        [InlineKeyboardButton("🖼 واترمارک تصویری (لوگو)", callback_data="wm_type_logo", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",            callback_data="back_to_edit_menu", style="danger")]
    ])

def watermark_font_keyboard():
    """انتخاب فونت واترمارک"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(FONT_DISPLAY["fa_bold"],    callback_data="wm_font_fa_bold")],
        [InlineKeyboardButton(FONT_DISPLAY["fa_regular"], callback_data="wm_font_fa_regular")],
        [InlineKeyboardButton(FONT_DISPLAY["fa_oblique"], callback_data="wm_font_fa_oblique")],
        [InlineKeyboardButton(FONT_DISPLAY["classic"],    callback_data="wm_font_classic")],
        [InlineKeyboardButton(FONT_DISPLAY["en_modern"],  callback_data="wm_font_en_modern")],
        [InlineKeyboardButton(FONT_DISPLAY["en_formal"],  callback_data="wm_font_en_formal")],
        [InlineKeyboardButton(FONT_DISPLAY["en_elegant"], callback_data="wm_font_en_elegant")],
        [InlineKeyboardButton("🔙 بازگشت",              callback_data="back_to_edit_menu", style="danger")]
    ])

def watermark_color_keyboard():
    """انتخاب رنگ واترمارک"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬜ سفید",        callback_data="wm_color_white", style="success"),
         InlineKeyboardButton("⬛ مشکی",        callback_data="wm_color_black", style="success")],
        [InlineKeyboardButton("🟡 طلایی",       callback_data="wm_color_gold", style="success"),
         InlineKeyboardButton("🎯 خودکار",      callback_data="wm_color_auto", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",      callback_data="back_to_edit_menu", style="danger")]
    ])

def watermark_position_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("↖️ بالا چپ",    callback_data="wm_top_left", style="success"),
         InlineKeyboardButton("↗️ بالا راست",  callback_data="wm_top_right", style="success")],
        [InlineKeyboardButton("🎯 وسط",        callback_data="wm_center", style="success")],
        [InlineKeyboardButton("↙️ پایین چپ",  callback_data="wm_bottom_left", style="success"),
         InlineKeyboardButton("↘️ پایین راست", callback_data="wm_bottom_right", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",    callback_data="back_to_edit_menu", style="danger")]
    ])

def logo_position_keyboard():
    """موقعیت واترمارک تصویری"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("↖️ بالا چپ",    callback_data="logo_pos_top_left", style="success"),
         InlineKeyboardButton("↗️ بالا راست",  callback_data="logo_pos_top_right", style="success")],
        [InlineKeyboardButton("🎯 وسط",        callback_data="logo_pos_center", style="success")],
        [InlineKeyboardButton("↙️ پایین چپ",  callback_data="logo_pos_bottom_left", style="success"),
         InlineKeyboardButton("↘️ پایین راست", callback_data="logo_pos_bottom_right", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",    callback_data="back_to_edit_menu", style="danger")]
    ])

def resize_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📱 1080×1920", callback_data="resize_1080x1920", style="success"),
         InlineKeyboardButton("🖥 1920×1080", callback_data="resize_1920x1080", style="success")],
        [InlineKeyboardButton("📷 800×600",   callback_data="resize_800x600", style="success"),
         InlineKeyboardButton("🖼 512×512",   callback_data="resize_512x512", style="success")],
        [InlineKeyboardButton("📌 256×256",   callback_data="resize_256x256", style="success"),
         InlineKeyboardButton("🔧 سایز دلخواه", callback_data="resize_custom", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",    callback_data="back_to_edit_menu", style="danger")]
    ])

def filter_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⚫ سیاه و سفید",  callback_data="filter_bw", style="success"),
         InlineKeyboardButton("🌅 گرم",           callback_data="filter_warm", style="success")],
        [InlineKeyboardButton("❄️ سرد",           callback_data="filter_cool", style="success"),
         InlineKeyboardButton("✨ شارپ",           callback_data="filter_sharp", style="success")],
        [InlineKeyboardButton("🌫 بلور",           callback_data="filter_blur", style="success"),
         InlineKeyboardButton("🎭 ابرنگاری",       callback_data="filter_emboss", style="success")],
        [InlineKeyboardButton("🌈 افزایش رنگ",    callback_data="filter_saturate", style="success"),
         InlineKeyboardButton("💡 روشن‌تر",        callback_data="filter_bright", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",         callback_data="back_to_edit_menu", style="danger")]
    ])

def format_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🖼 PNG",  callback_data="fmt_PNG", style="success"),
         InlineKeyboardButton("📷 JPEG", callback_data="fmt_JPEG", style="success")],
        [InlineKeyboardButton("🌐 WEBP", callback_data="fmt_WEBP", style="success"),
         InlineKeyboardButton("🗂 BMP",  callback_data="fmt_BMP", style="success")],
        [InlineKeyboardButton("📁 TIFF", callback_data="fmt_TIFF", style="success")],
        [InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_edit_menu", style="danger")]
    ])

def rotate_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("↩️ 90° چپ",   callback_data="rotate_90", style="success"),
         InlineKeyboardButton("↪️ 90° راست",  callback_data="rotate_270", style="success")],
        [InlineKeyboardButton("🔃 180°",      callback_data="rotate_180", style="success"),
         InlineKeyboardButton("🔧 دلخواه",    callback_data="rotate_custom", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",    callback_data="back_to_edit_menu", style="danger")]
    ])

def back_button(cb="back_to_edit_menu"):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data=cb, style="danger")]])

def cancel_button():
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ لغو عملیات", callback_data="cancel_edit", style="danger")]])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user    = update.effective_user
    is_new  = register_user(user.id, user.first_name, user.username)
    if not await check_access(update, context):
        return
    if is_new:
        await send_new_user_report(context, user)
        print(f"[DEBUG] New user report sent for {user.id}")
    else:
        print(f"[DEBUG] Old user: {user.id}")
    start_text = get_setting("start_text")
    keyboard   = admin_keyboard() if user.id == ADMIN_ID else main_keyboard()
    await update.message.reply_text(start_text, reply_markup=keyboard)

async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user    = query.from_user
    channel = get_setting("force_join_channel")
    try:
        member = await context.bot.get_chat_member(channel, user.id)
        if member.status in ("left", "kicked"):
            raise Exception()
        keyboard = admin_keyboard() if user.id == ADMIN_ID else main_keyboard()
        await query.message.edit_text("✅ عضویتت تأیید شد! خوش اومدی به پارسی ادیتور 🎨")
        await query.message.reply_text("از منوی پایین یه گزینه انتخاب کن:", reply_markup=keyboard)
    except:
        await query.answer("❌ هنوز عضو نشدی!", show_alert=True)

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    await update.message.reply_text("🔧 پنل مدیریت پارسی ادیتور:", reply_markup=admin_keyboard())


async def help_and_rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_access(update, context):
        return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 راهنمای بخش‌ها",  callback_data="help_guide", style="success")],
        [InlineKeyboardButton("📋 قوانین استفاده",   callback_data="help_rules", style="success")]
    ])
    await update.message.reply_text(
        "ℹ️ <b>راهنما و قوانین</b>\n\nیکی از گزینه‌های زیر رو انتخاب کن:",
        reply_markup=kb,
        parse_mode=ParseMode.HTML
    )

async def show_help_guide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """راهنما با دکمه‌های اینلاین برای هر بخش"""
    query = update.callback_query
    await query.answer()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("✨ افزایش کیفیت",      callback_data="help_upscale", style="success"),
         InlineKeyboardButton("📐 تغییر سایز",         callback_data="help_resize", style="success")],
        [InlineKeyboardButton("🎨 فیلتر و افکت",      callback_data="help_filter", style="success"),
         InlineKeyboardButton("📄 تبدیل به PDF",       callback_data="help_pdf", style="success")],
        [InlineKeyboardButton("🔄 تغییر فرمت",        callback_data="help_format", style="success"),
         InlineKeyboardButton("↩️ چرخش عکس",          callback_data="help_rotate", style="success")],
        [InlineKeyboardButton("🪄 حذف پس‌زمینه",      callback_data="help_bg_remove", style="success"),
         InlineKeyboardButton("💧 واترمارک",           callback_data="help_watermark", style="success")],
        [InlineKeyboardButton("🔙 بازگشت",             callback_data="back_to_help_menu", style="danger")]
    ])
    await query.edit_message_text(
        "📚 <b>راهنمای بخش‌ها</b>\n\nروی هر بخش بزن تا توضیح کامل ببینی 👇",
        reply_markup=kb,
        parse_mode=ParseMode.HTML
    )

async def help_section_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """توضیح کامل هر بخش"""
    query = update.callback_query
    await query.answer()
    section = query.data.replace("help_", "")

    texts = {
        "upscale": (
            "✨ <b>افزایش کیفیت عکس</b>\n\n"
            "وضوح و کنتراست عکس رو به شکل طبیعی بهتر می‌کنه.\n\n"
            "<b>چی انجام میده؟</b>\n"
            "• شارپ ملایم و کنترل‌شده (بدون هاله)\n"
            "• بهبود کنتراست خیلی ملایم\n"
            "• آپ‌اسکیل فقط برای عکس‌های خیلی کوچک (زیر ۳۲۰px)\n\n"
            "<b>محدودیت:</b>\n"
            "تار شدن ناشی از حرکت سریع (motion blur) با روش کلاسیک کامل ترمیم نمی‌شه.\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. روی «ویرایش عکس» بزن\n"
            "۲. «افزایش کیفیت» رو انتخاب کن\n"
            "۳. عکستو بفرست\n"
            "۴. نتیجه رو دریافت کن!\n\n"
            "<b>💡 نکته:</b> خروجی PNG. بهترین نتیجه روی عکس کمی نرم یا کم‌نور."
        ),
        "resize": (
            "📐 <b>تغییر سایز عکس</b>\n\n"
            "سایز عکس رو دقیقاً به اندازه‌ای که می‌خوای تغییر بده.\n\n"
            "<b>سایزهای آماده:</b>\n"
            "📱 1080×1920 — استوری اینستاگرام\n"
            "🖥 1920×1080 — بک‌گراند دسکتاپ\n"
            "📷 800×600 — وب و بلاگ\n"
            "🖼 512×512 — آیکون و پروفایل\n"
            "📌 256×256 — آیکون کوچک\n\n"
            "<b>سایز دلخواه:</b>\n"
            "می‌تونی هر سایزی بنویسی، مثلاً: <code>1200x800</code>\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. سایز رو از دکمه‌ها انتخاب کن\n"
            "۲. یا «سایز دلخواه» رو بزن و بنویس\n"
            "۳. عکستو بفرست\n\n"
            "<b>💡 نکته:</b> نسبت ابعاد حفظ نمیشه — اگه می‌خوای بدون کشیدگی باشه، سایز متناسب بزن."
        ),
        "filter": (
            "🎨 <b>فیلتر و افکت</b>\n\n"
            "فیلترهای متنوع برای تغییر ظاهر و حس عکس.\n\n"
            "<b>فیلترهای موجود:</b>\n"
            "⚫ <b>سیاه و سفید</b> — کلاسیک و هنری\n"
            "🌅 <b>گرم</b> — رنگ‌های گرم طلایی/قرمز\n"
            "❄️ <b>سرد</b> — رنگ‌های سرد آبی/بنفش\n"
            "✨ <b>شارپ</b> — جزئیات تیزتر و واضح‌تر\n"
            "🌫 <b>بلور</b> — اثر مه‌آلود نرم\n"
            "🎭 <b>ابرنگاری</b> — اثر سه‌بعدی برجسته\n"
            "🌈 <b>افزایش رنگ</b> — رنگ‌ها پررنگ‌تر و زنده‌تر\n"
            "💡 <b>روشن‌تر</b> — عکس روشن‌تر میشه\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. فیلتر مورد نظر رو انتخاب کن\n"
            "۲. عکستو بفرست\n"
            "۳. نتیجه دریافت میشه!"
        ),
        "pdf": (
            "📄 <b>تبدیل عکس به PDF</b>\n\n"
            "چند عکس رو ترکیب کن و یه فایل PDF بساز.\n\n"
            "<b>ویژگی‌ها:</b>\n"
            "• تا ۲۰ عکس در یک PDF\n"
            "• ترتیب ارسال = ترتیب صفحات\n"
            "• کیفیت بالای ۹۵٪ حفظ میشه\n"
            "• فرمت‌های مختلف (JPG, PNG, ...) قبول میشن\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. روی «تبدیل به PDF» بزن\n"
            "۲. عکس‌هاتو یکی یکی به ترتیب بفرست\n"
            "۳. وقتی تموم شد «آماده‌ام» رو بزن\n"
            "۴. PDF آماده دریافت میشه!\n\n"
            "<b>💡 نکته:</b> اگه بخوای صفحه‌بندی خاصی داشته باشه، عکس‌ها رو به ترتیب درست بفرست."
        ),
        "format": (
            "🔄 <b>تغییر فرمت عکس</b>\n\n"
            "فرمت فایل عکس رو تغییر بده.\n\n"
            "<b>فرمت‌های موجود:</b>\n"
            "🖼 <b>PNG</b> — بهترین کیفیت، پشتیبانی از شفافیت، حجم بیشتر\n"
            "📷 <b>JPEG</b> — حجم کم، مناسب برای اشتراک‌گذاری، بدون شفافیت\n"
            "🌐 <b>WEBP</b> — فرمت مدرن گوگل، کیفیت خوب با حجم کم\n"
            "🗂 <b>BMP</b> — فرمت ویندوز، بدون فشرده‌سازی\n"
            "📁 <b>TIFF</b> — حرفه‌ای، مناسب چاپ، حجم زیاد\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. فرمت خروجی رو انتخاب کن\n"
            "۲. عکستو بفرست\n"
            "۳. فایل تبدیل‌شده دریافت میشه!\n\n"
            "<b>💡 کدوم رو انتخاب کنم؟</b>\n"
            "برای اشتراک: JPEG یا WEBP\n"
            "برای کیفیت: PNG یا TIFF\n"
            "برای وب: WEBP"
        ),
        "rotate": (
            "↩️ <b>چرخش عکس</b>\n\n"
            "عکس رو به هر زاویه‌ای بچرخون.\n\n"
            "<b>گزینه‌های آماده:</b>\n"
            "↩️ <b>90° چپ</b> — چرخش به سمت چپ\n"
            "↪️ <b>90° راست</b> — چرخش به سمت راست\n"
            "🔃 <b>180°</b> — برعکس شدن\n\n"
            "<b>زاویه دلخواه:</b>\n"
            "می‌تونی هر عددی بین ۰ تا ۳۶۰ بنویسی.\n"
            "مثلاً <code>45</code> برای چرخش مورب.\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. زاویه رو از دکمه‌ها انتخاب کن\n"
            "۲. یا «دلخواه» رو بزن و عدد بنویس\n"
            "۳. عکستو بفرست\n\n"
            "<b>💡 نکته:</b> وقتی زاویه مورب میزنی، پس‌زمینه سفید اضافه میشه."
        ),
        "bg_remove": (
            "🪄 <b>حذف پس‌زمینه</b>\n\n"
            "پس‌زمینه عکس رو حذف کن و شفاف بگیر.\n\n"
            "<b>ویژگی‌ها:</b>\n"
            "• پشتیبانی از rembg (هوش مصنوعی)\n"
            "• اگه rembg نبود، الگوریتم هوشمند جایگزین\n"
            "• خروجی PNG با کانال آلفا (شفافیت)\n"
            "• کیفیت و سایز اصلی حفظ میشه\n"
            "• شارپ‌شدن خودکار بعد از حذف\n\n"
            "<b>بهترین نتیجه:</b>\n"
            "✓ پس‌زمینه یکرنگ یا ساده\n"
            "✓ تفاوت رنگ واضح بین سوژه و پس‌زمینه\n"
            "✓ عکس با کیفیت و روشنایی مناسب\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. عکستو بفرست\n"
            "۲. نتیجه PNG با شفافیت دریافت میشه!"
        ),
        "watermark": (
            "💧 <b>واترمارک حرفه‌ای</b>\n\n"
            "دو نوع واترمارک داری:\n\n"
            "✍️ <b>واترمارک متنی:</b>\n"
            "• نام، برند یا هر متنی که بخوای\n"
            "• ۷ فونت مختلف (فارسی و انگلیسی)\n"
            "• ۴ رنگ: سفید، مشکی، طلایی، خودکار\n"
            "• ۵ موقعیت روی عکس\n"
            "• سایه چندلایه برای خوانایی بهتر\n\n"
            "🖼 <b>واترمارک تصویری (لوگو):</b>\n"
            "• عکس یا لوگوی خودت رو روی عکس بذار\n"
            "• سایز خودکار متناسب با عکس\n"
            "• شفافیت حرفه‌ای\n"
            "• ۵ موقعیت قابل انتخاب\n\n"
            "<b>نحوه استفاده:</b>\n"
            "۱. نوع واترمارک رو انتخاب کن\n"
            "۲. تنظیمات رو بده (متن/لوگو + موقعیت)\n"
            "۳. عکست رو بفرست\n"
            "۴. نتیجه دریافت میشه!"
        ),
    }

    text = texts.get(section, "❌ بخش پیدا نشد.")
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 بازگشت به راهنما", callback_data="help_guide", style="danger")]
    ])
    await query.edit_message_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)

async def show_help_rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    rules_text = (
        "📋 <b>قوانین استفاده پارسی ادیتور</b>\n\n"
        "<b>1️⃣ محتوای مجاز</b>\n"
        "✓ فقط عکس‌های قانونی بفرست\n"
        "✓ محتوای غیراخلاقی ممنوع است\n"
        "✓ خشونت و محتوای ضد قانونی ممنوع\n"
        "✓ حق کپی‌رایت رو رعایت کن\n\n"
        "<b>2️⃣ محدودیت‌های فنی</b>\n"
        "✓ حداکثر سایز عکس: ۲۰ مگابایت\n"
        "✓ در PDF تا ۲۰ عکس\n"
        "✓ متن واترمارک: حداکثر ۵۰ کاراکتر\n\n"
        "<b>3️⃣ رفتار در ربات</b>\n"
        "✓ اسپم و تکرار ممنوع\n"
        "✓ درخواست غیرقانونی ممنوع\n"
        "✓ مشکلی داری؟ پشتیبانی بزن\n\n"
        "<b>4️⃣ حریم خصوصی</b>\n"
        "✓ عکس‌هات ذخیره نمیشن\n"
        "✓ اطلاعات شخصی محفوظ است\n"
        "✓ آمار کلی (بدون نام) ثبت میشه\n\n"
        "<b>5️⃣ تبعات نقض قوانین</b>\n"
        "⚠️ اول: هشدار\n"
        "⚠️ دوم: محدودیت موقت\n"
        "⚠️ سوم: مسدودیت دائمی\n\n"
        "🙏 <b>ممنون از رعایت قوانین!</b>"
    )
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_help_menu", style="danger")]
    ])
    await query.edit_message_text(rules_text, reply_markup=kb, parse_mode=ParseMode.HTML)

async def back_to_help_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 راهنمای بخش‌ها",  callback_data="help_guide", style="success")],
        [InlineKeyboardButton("📋 قوانین استفاده",   callback_data="help_rules", style="success")]
    ])
    await query.edit_message_text(
        "ℹ️ <b>راهنما و قوانین</b>\n\nیکی از گزینه‌های زیر رو انتخاب کن:",
        reply_markup=kb,
        parse_mode=ParseMode.HTML
    )


async def edit_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_access(update, context):
        return
    await update.message.reply_text(
        "🎨 <b>پارسی ادیتور</b>\n\nکدوم ویرایش رو می‌خوای؟ یه گزینه انتخاب کن:",
        reply_markup=edit_menu_keyboard(),
        parse_mode=ParseMode.HTML
    )


async def upscale_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("upscale_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    await query.edit_message_text(
        "✨ <b>افزایش کیفیت عکس</b>\n\n"
        "عکستو بفرست تا واضح‌تر و شارپ‌تر بشه 🚀\n\n"
        "⚡ شامل:\n"
        "• شارپ ملایم بدون هاله\n"
        "• بهبود کنتراست طبیعی\n"
        "• آپ‌اسکیل فقط برای عکس خیلی کوچک",
        reply_markup=back_button(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_UPSCALE

async def upscale_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!", reply_markup=back_button())
        return WAITING_IMAGE_UPSCALE
    msg = await update.message.reply_text("⏳ داره پردازش میشه، یه لحظه صبر کن...")
    try:
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()
        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)
        img, _ = open_image_hq(buf)
        img = enhance_image_quality(img)
        out = save_image_hq(img, "PNG")
        log_edit(update.effective_user.id, "upscale")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption("✅ کیفیت عکست بالا رفت!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, "✨ افزایش کیفیت", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    return ConversationHandler.END


async def resize_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("resize_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    await query.edit_message_text(
        "📐 <b>تغییر سایز عکس</b>\n\nسایزی که می‌خوای رو انتخاب کن:",
        reply_markup=resize_keyboard(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_RESIZE_SELECT

async def resize_size_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    size_str = query.data.replace("resize_", "")
    if size_str == "custom":
        await query.edit_message_text(
            "🔧 <b>سایز دلخواه</b>\n\nسایز مورد نظرت رو به این شکل بنویس:\n📝 مثلاً: <code>1200x800</code>",
            reply_markup=back_button(), parse_mode=ParseMode.HTML
        )
        return WAITING_IMAGE_RESIZE_CUSTOM
    w, h = map(int, size_str.split("x"))
    context.user_data["resize_w"] = w
    context.user_data["resize_h"] = h
    await query.edit_message_text(
        f"📐 سایز انتخابی: <b>{w}×{h}</b>\n\nحالا عکستو بفرست 👇",
        reply_markup=back_button(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_RESIZE_SELECT

async def resize_custom_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        parts = update.message.text.lower().replace("×", "x").split("x")
        w, h  = int(parts[0].strip()), int(parts[1].strip())
        context.user_data["resize_w"] = w
        context.user_data["resize_h"] = h
        await update.message.reply_text(
            f"✅ سایز تنظیم شد: <b>{w}×{h}</b>\n\nحالا عکستو بفرست 👇",
            reply_markup=back_button(), parse_mode=ParseMode.HTML
        )
        return WAITING_IMAGE_RESIZE_SELECT
    except:
        await update.message.reply_text("❌ فرمت اشتباهه! مثلاً بنویس: <code>1200x800</code>", parse_mode=ParseMode.HTML)
        return WAITING_IMAGE_RESIZE_CUSTOM

async def resize_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "resize_w" not in context.user_data:
        await update.message.reply_text("❌ اول سایز رو انتخاب کن.")
        return WAITING_IMAGE_RESIZE_SELECT
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_RESIZE_SELECT
    msg = await update.message.reply_text("⏳ داره سایز تغییر میده...")
    try:
        w, h = context.user_data["resize_w"], context.user_data["resize_h"]
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()
        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)
        img, _ = open_image_hq(buf)
        img     = img.resize((w, h), Image.LANCZOS)
        out     = save_image_hq(img, "PNG")
        log_edit(update.effective_user.id, "resize")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption(f"✅ سایز عکست به {w}×{h} تغییر کرد!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, f"📐 تغییر سایز {w}×{h}", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END


async def filter_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("filter_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    await query.edit_message_text(
        "🎨 <b>فیلتر و افکت</b>\n\nکدوم فیلتر رو می‌خوای روی عکست بزنی؟",
        reply_markup=filter_keyboard(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_FILTER_SELECT

async def filter_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    filter_name = query.data.replace("filter_", "")
    filter_labels = {
        "bw": "سیاه و سفید ⚫", "warm": "گرم 🌅", "cool": "سرد ❄️",
        "sharp": "شارپ ✨", "blur": "بلور 🌫", "emboss": "ابرنگاری 🎭",
        "saturate": "افزایش رنگ 🌈", "bright": "روشن‌تر 💡",
    }
    context.user_data["filter"] = filter_name
    await query.edit_message_text(
        f"✅ فیلتر «<b>{filter_labels.get(filter_name, filter_name)}</b>» انتخاب شد\n\nحالا عکستو بفرست 👇",
        reply_markup=back_button(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_FILTER_SELECT

async def filter_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "filter" not in context.user_data:
        await update.message.reply_text("❌ اول یه فیلتر انتخاب کن.")
        return WAITING_IMAGE_FILTER_SELECT
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_FILTER_SELECT
    msg = await update.message.reply_text("⏳ داره فیلتر اعمال میشه...")
    try:
        f = context.user_data["filter"]
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()
        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)
        img, _ = open_image_hq(buf)
        if f == "bw":
            img = ImageOps.grayscale(img).convert("RGB")
        elif f == "warm":
            img = img.convert("RGB")
            r, g, b = img.split()
            r = ImageEnhance.Brightness(r).enhance(1.15)
            b = ImageEnhance.Brightness(b).enhance(0.85)
            img = Image.merge("RGB", (r, g, b))
        elif f == "cool":
            img = img.convert("RGB")
            r, g, b = img.split()
            r = ImageEnhance.Brightness(r).enhance(0.85)
            b = ImageEnhance.Brightness(b).enhance(1.15)
            img = Image.merge("RGB", (r, g, b))
        elif f == "sharp":
            img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=200, threshold=2))
            img = ImageEnhance.Sharpness(img).enhance(2.0)
        elif f == "blur":
            img = img.filter(ImageFilter.GaussianBlur(radius=3))
        elif f == "emboss":
            img = img.convert("RGB").filter(ImageFilter.EMBOSS).convert("RGB")
        elif f == "saturate":
            img = ImageEnhance.Color(img).enhance(2.0)
        elif f == "bright":
            img = ImageEnhance.Brightness(img).enhance(1.3)
        filter_labels = {
            "bw": "سیاه و سفید", "warm": "گرم", "cool": "سرد",
            "sharp": "شارپ", "blur": "بلور", "emboss": "ابرنگاری",
            "saturate": "افزایش رنگ", "bright": "روشن‌تر",
        }
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        out = save_image_hq(img, "PNG")
        log_edit(update.effective_user.id, f"filter_{f}")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption(f"✅ فیلتر «{filter_labels.get(f, f)}» روی عکست اعمال شد!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, f"🎨 فیلتر {filter_labels.get(f, f)}", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END


# ══════════════════════════════════════════════════════════
#   ✦  Parsi Editor Bot  —  Middle
#   ✦  Creator : @ShahghaIab
# ══════════════════════════════════════════════════════════


async def pdf_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("pdf_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    context.user_data["pdf_images"] = []
    await query.edit_message_text(
        "📄 <b>تبدیل عکس به PDF</b>\n\nعکس‌هاتو یکی یکی بفرست (تا ۲۰ تا)\n\nوقتی تموم شد دکمه «آماده‌ام» رو بزن 👇",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ آماده‌ام، بساز PDF!", callback_data="make_pdf", style="success")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_edit_menu", style="danger")]
        ]),
        parse_mode=ParseMode.HTML
    )
    return WAITING_PDF_IMAGES

async def pdf_collect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ فقط عکس بفرست!")
        return WAITING_PDF_IMAGES
    imgs = context.user_data.get("pdf_images", [])
    if len(imgs) >= 20:
        await update.message.reply_text("⚠️ حداکثر ۲۰ تا عکس میشه فرستاد.")
        return WAITING_PDF_IMAGES
    if update.message.document:
        file = await update.message.document.get_file()
    else:
        file = await update.message.photo[-1].get_file()
    buf = io.BytesIO()
    await file.download_to_memory(buf)
    buf.seek(0)
    imgs.append(buf.read())
    context.user_data["pdf_images"] = imgs
    await update.message.reply_text(
        f"✅ عکس {len(imgs)} دریافت شد!\n\nعکس بعدی رو بفرست یا دکمه «آماده‌ام» رو بزن 👇",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ آماده‌ام، بساز PDF!", callback_data="make_pdf", style="success")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_edit_menu", style="danger")]
        ])
    )
    return WAITING_PDF_IMAGES

async def pdf_make(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    imgs = context.user_data.get("pdf_images", [])
    if not imgs:
        await query.answer("❌ هنوز هیچ عکسی نفرستادی!", show_alert=True)
        return WAITING_PDF_IMAGES
    await query.edit_message_text("⏳ داره PDF ساخته میشه...")
    try:
        jpeg_images = []
        for raw in imgs:
            buf = io.BytesIO(raw)
            img = Image.open(buf).convert("RGB")
            jbuf = io.BytesIO()
            img.save(jbuf, format="JPEG", quality=95, subsampling=0)
            jpeg_images.append(jbuf.getvalue())
        pdf_buf = io.BytesIO(img2pdf.convert(jpeg_images))
        pdf_buf.seek(0)
        log_edit(query.from_user.id, "to_pdf")
        await query.message.reply_document(
            pdf_buf, filename="ParsIEditor.pdf",
            caption=user_caption(f"✅ {len(imgs)} تا عکست به PDF تبدیل شد!")
        )
        pdf_buf.seek(0)
        await send_report(context, query.from_user, f"📄 تبدیل {len(imgs)} عکس به PDF", pdf_buf, "ParsIEditor.pdf")
    except Exception as e:
        await query.message.reply_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END


async def format_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("format_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    await query.edit_message_text(
        "🔄 <b>تغییر فرمت عکس</b>\n\nفرمت خروجی که می‌خوای رو انتخاب کن:",
        reply_markup=format_keyboard(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_FORMAT_SELECT

async def format_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    fmt = query.data.replace("fmt_", "")
    context.user_data["output_format"] = fmt
    await query.edit_message_text(
        f"✅ فرمت <b>{fmt}</b> انتخاب شد\n\nحالا عکستو بفرست 👇",
        reply_markup=back_button(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_FORMAT_UPLOAD

async def format_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "output_format" not in context.user_data:
        await update.message.reply_text("❌ اول فرمت رو انتخاب کن.")
        return WAITING_IMAGE_FORMAT_SELECT
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_FORMAT_UPLOAD
    msg = await update.message.reply_text("⏳ داره فرمت تغییر میده...")
    try:
        fmt = context.user_data["output_format"]
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()
        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)
        img, _ = open_image_hq(buf)
        ext = fmt.lower()
        if ext == "jpeg":
            ext = "jpg"
        out = save_image_hq(img, fmt)
        log_edit(update.effective_user.id, f"format_{fmt}")
        await msg.delete()
        await update.message.reply_document(
            out, filename=f"ParsIEditor.{ext}",
            caption=user_caption(f"✅ فرمت عکست به {fmt} تبدیل شد!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, f"🔄 تغییر فرمت به {fmt}", out, f"ParsIEditor.{ext}")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END


async def rotate_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("rotate_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    await query.edit_message_text(
        "↩️ <b>چرخش عکس</b>\n\nزاویه چرخش رو انتخاب کن:",
        reply_markup=rotate_keyboard(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_ROTATE_SELECT

async def rotate_angle_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    angle_str = query.data.replace("rotate_", "")
    if angle_str == "custom":
        await query.edit_message_text(
            "🔧 <b>زاویه دلخواه</b>\n\nیه عدد بین ۰ تا ۳۶۰ بنویس:",
            reply_markup=back_button(), parse_mode=ParseMode.HTML
        )
        return WAITING_IMAGE_ROTATE_CUSTOM
    context.user_data["rotate_angle"] = int(angle_str)
    await query.edit_message_text(
        f"↩️ زاویه <b>{angle_str}°</b> انتخاب شد\n\nحالا عکستو بفرست 👇",
        reply_markup=back_button(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_ROTATE_UPLOAD

async def rotate_custom_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        angle = int(update.message.text.strip()) % 360
        context.user_data["rotate_angle"] = angle
        await update.message.reply_text(
            f"✅ زاویه <b>{angle}°</b> تنظیم شد\n\nحالا عکستو بفرست 👇",
            reply_markup=back_button(), parse_mode=ParseMode.HTML
        )
        return WAITING_IMAGE_ROTATE_UPLOAD
    except:
        await update.message.reply_text("❌ یه عدد معتبر بنویس! مثلاً: <code>45</code>", parse_mode=ParseMode.HTML)
        return WAITING_IMAGE_ROTATE_CUSTOM

async def rotate_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "rotate_angle" not in context.user_data:
        await update.message.reply_text("❌ اول زاویه رو انتخاب کن.")
        return WAITING_IMAGE_ROTATE_UPLOAD
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_ROTATE_UPLOAD
    msg = await update.message.reply_text("⏳ داره می‌چرخه...")
    try:
        angle = context.user_data["rotate_angle"]
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()
        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)
        img, _ = open_image_hq(buf)
        img = img.rotate(-angle, expand=True, resample=Image.BICUBIC)
        out = save_image_hq(img, "PNG")
        log_edit(update.effective_user.id, f"rotate_{angle}")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption(f"✅ عکست {angle}° چرخوندیم!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, f"↩️ چرخش {angle}°", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END


async def bg_remove_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("bg_remove_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    await query.edit_message_text(
        "🪄 <b>حذف پس‌زمینه</b>\n\n"
        "عکستو بفرست تا پس‌زمینه‌اش رو حذف کنیم!\n\n"
        "💡 خروجی PNG با پس‌زمینه شفافه.",
        reply_markup=back_button(), parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_BG_REMOVE

async def bg_remove_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_BG_REMOVE
    msg = await update.message.reply_text("⏳ داره پس‌زمینه حذف میشه، یه لحظه...")
    try:
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()
        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)
        img = Image.open(buf)
        original_size = img.size
        result = remove_background_advanced(img)
        if result.mode == "RGBA":
            r, g, b, a = result.split()
            rgb = Image.merge("RGB", (r, g, b))
            rgb = ImageEnhance.Sharpness(rgb).enhance(1.3)
            rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
            r2, g2, b2 = rgb.split()
            result = Image.merge("RGBA", (r2, g2, b2, a))
        if result.size != original_size:
            result = result.resize(original_size, Image.LANCZOS)
        out = save_image_hq(result, "PNG")
        log_edit(update.effective_user.id, "bg_remove")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption("✅ پس‌زمینه عکست حذف شد!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, "🪄 حذف پس‌زمینه", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    return ConversationHandler.END


async def watermark_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if get_setting("watermark_status") == "off":
        await query.answer("❌ این بخش الان غیرفعاله", show_alert=True)
        return
    context.user_data.clear()
    await query.edit_message_text(
        "💧 <b>واترمارک حرفه‌ای</b>\n\n"
        "نوع واترمارک رو انتخاب کن:\n\n"
        "✍️ <b>متنی</b> — نام، برند یا هر متنی\n"
        "🖼 <b>تصویری</b> — لوگو یا عکس دلخواه",
        reply_markup=watermark_type_keyboard(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_WATERMARK

async def watermark_type_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    wm_type = query.data.replace("wm_type_", "")
    context.user_data["wm_type"] = wm_type

    if wm_type == "text":
        await query.edit_message_text(
            "✍️ <b>واترمارک متنی</b>\n\n"
            "متنی که می‌خوای روی عکس بنویسه رو بفرست:\n\n"
            "💡 مثال: نام برند، @کانال، © همه حقوق محفوظ",
            reply_markup=back_button(),
            parse_mode=ParseMode.HTML
        )
        return WAITING_WATERMARK_TEXT

    else:
        await query.edit_message_text(
            "🖼 <b>واترمارک تصویری</b>\n\n"
            "عکس یا لوگویی که می‌خوای به عنوان واترمارک استفاده بشه رو بفرست:\n\n"
            "💡 بهترین نتیجه: PNG با پس‌زمینه شفاف",
            reply_markup=back_button(),
            parse_mode=ParseMode.HTML
        )
        return WAITING_IMAGE_WATERMARK_LOGO

async def watermark_text_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if len(text) > 50:
        await update.message.reply_text("❌ متن خیلی طولانیه! حداکثر ۵۰ کاراکتر.")
        return WAITING_WATERMARK_TEXT
    context.user_data["watermark_text"] = text
    await update.message.reply_text(
        f"✅ متن: «<b>{text}</b>»\n\n🔤 حالا فونت رو انتخاب کن:",
        reply_markup=watermark_font_keyboard(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_WATERMARK_FONT

async def watermark_font_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    font_key = query.data.replace("wm_font_", "")
    context.user_data["watermark_font"] = font_key
    font_name = FONT_DISPLAY.get(font_key, font_key)
    await query.edit_message_text(
        f"✅ فونت: <b>{font_name}</b>\n\n🎨 حالا رنگ واترمارک رو انتخاب کن:",
        reply_markup=watermark_color_keyboard(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_WATERMARK_FONT

async def watermark_color_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    color = query.data.replace("wm_color_", "")
    context.user_data["watermark_color"] = color
    color_labels = {"white": "⬜ سفید", "black": "⬛ مشکی", "gold": "🟡 طلایی", "auto": "🎯 خودکار"}
    await query.edit_message_text(
        f"✅ رنگ: <b>{color_labels.get(color, color)}</b>\n\n📍 حالا موقعیت رو انتخاب کن:",
        reply_markup=watermark_position_keyboard(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_WATERMARK_POSITION

async def watermark_position_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    position = query.data.replace("wm_", "")
    context.user_data["watermark_position"] = position
    position_labels = {
        "top_left": "↖️ بالا چپ", "top_right": "↗️ بالا راست",
        "center": "🎯 وسط",
        "bottom_left": "↙️ پایین چپ", "bottom_right": "↘️ پایین راست"
    }
    await query.edit_message_text(
        f"✅ موقعیت: <b>{position_labels.get(position, position)}</b>\n\n"
        "📸 حالا عکستو بفرست تا واترمارک بخوره! 👇",
        reply_markup=back_button(),
        parse_mode=ParseMode.HTML
    )
    return WAITING_IMAGE_WATERMARK_UPLOAD

async def watermark_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not all(k in context.user_data for k in ["watermark_text", "watermark_position"]):
        await update.message.reply_text("❌ اول همه تنظیمات رو کامل کن.")
        return WAITING_IMAGE_WATERMARK_UPLOAD
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_WATERMARK_UPLOAD

    msg = await update.message.reply_text("⏳ داره واترمارک اضافه میشه...")
    try:
        text      = context.user_data["watermark_text"]
        position  = context.user_data["watermark_position"]
        font_key  = context.user_data.get("watermark_font", "fa_bold")
        color     = context.user_data.get("watermark_color", "white")

        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()

        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)

        img, _ = open_image_hq(buf)
        img = apply_watermark(img, text, position, opacity=200, font_key=font_key, color_scheme=color)

        out = save_image_hq(img, "PNG")
        log_edit(update.effective_user.id, f"watermark_text_{position}")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption(f"✅ واترمارک «{text}» اضافه شد!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, f"💧 واترمارک متنی: {text}", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END

async def watermark_logo_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس (لوگو) بفرست!")
        return WAITING_IMAGE_WATERMARK_LOGO

    msg = await update.message.reply_text("⏳ لوگو دریافت شد، موقعیت رو انتخاب کن...")
    try:
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()

        buf = io.BytesIO()
        await file.download_to_memory(buf)
        context.user_data["logo_bytes"] = buf.getvalue()

        await msg.delete()
        await update.message.reply_text(
            "✅ لوگو دریافت شد!\n\n📍 موقعیت قرارگیری لوگو روی عکس رو انتخاب کن:",
            reply_markup=logo_position_keyboard(),
            parse_mode=ParseMode.HTML
        )
        return WAITING_WATERMARK_LOGO_POSITION
    except Exception as e:
        await msg.edit_text(f"❌ مشکلی پیش اومد: {e}")
        return WAITING_IMAGE_WATERMARK_LOGO

async def watermark_logo_position_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    position = query.data.replace("logo_pos_", "")
    logo_bytes = context.user_data.get("logo_bytes")

    if not logo_bytes:
        await query.answer("❌ لوگو پیدا نشد، دوباره شروع کن!", show_alert=True)
        return ConversationHandler.END

    position_labels = {
        "top_left": "↖️ بالا چپ", "top_right": "↗️ بالا راست",
        "center": "🎯 وسط",
        "bottom_left": "↙️ پایین چپ", "bottom_right": "↘️ پایین راست"
    }
    await query.edit_message_text(
        f"✅ موقعیت: <b>{position_labels.get(position, position)}</b>\n\n"
        "📸 حالا عکس اصلی که می‌خوای لوگو روش بره رو بفرست 👇",
        reply_markup=back_button(),
        parse_mode=ParseMode.HTML
    )
    context.user_data["logo_position"] = position
    return WAITING_IMAGE_WATERMARK_UPLOAD

async def watermark_final_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo and not update.message.document:
        await update.message.reply_text("❌ یه عکس بفرست!")
        return WAITING_IMAGE_WATERMARK_UPLOAD

    wm_type = context.user_data.get("wm_type", "text")

    if wm_type == "logo":
        return await watermark_logo_process(update, context)
    else:
        return await watermark_process(update, context)

async def watermark_logo_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """پردازش واترمارک لوگو"""
    logo_bytes = context.user_data.get("logo_bytes")
    position   = context.user_data.get("logo_position", "bottom_right")

    msg = await update.message.reply_text("⏳ داره لوگو روی عکس گذاشته میشه...")
    try:
        if update.message.document:
            file = await update.message.document.get_file()
        else:
            file = await update.message.photo[-1].get_file()

        buf = io.BytesIO()
        await file.download_to_memory(buf)
        buf.seek(0)

        img, _ = open_image_hq(buf)
        img = apply_logo_watermark(img, logo_bytes, position, opacity=210, scale=0.18)

        out = save_image_hq(img, "PNG")
        log_edit(update.effective_user.id, f"watermark_logo_{position}")
        await msg.delete()
        await update.message.reply_document(
            out, filename="ParsIEditor.png",
            caption=user_caption("✅ لوگو روی عکست گذاشته شد!")
        )
        out.seek(0)
        await send_report(context, update.effective_user, "🖼 واترمارک لوگو", out, "ParsIEditor.png")
    except Exception as e:
        await msg.edit_text(f"❌ یه مشکلی پیش اومد: {e}")
    context.user_data.clear()
    return ConversationHandler.END


async def account_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_access(update, context):
        return
    user = update.effective_user
    row, total_edits, today_edits = get_user_info(user.id)
    if not row:
        await update.message.reply_text("❌ اطلاعاتی پیدا نشد.")
        return
    first_name, username, join_date, last_active = row
    username_str = f"@{username}" if username else "—"

    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🆔 آیدی",     callback_data="none", style="success"),
            InlineKeyboardButton(str(user.id),   callback_data="none"),
        ],
        [
            InlineKeyboardButton("📛 نام",       callback_data="none", style="success"),
            InlineKeyboardButton(first_name[:20], callback_data="none"),
        ],
        [
            InlineKeyboardButton("📝 یوزرنیم",  callback_data="none", style="success"),
            InlineKeyboardButton(username_str[:20], callback_data="none"),
        ],
        [
            InlineKeyboardButton("📅 عضویت",    callback_data="none", style="success"),
            InlineKeyboardButton(join_date,       callback_data="none"),
        ],
        [
            InlineKeyboardButton("⏱ آخرین فعالیت", callback_data="none", style="success"),
            InlineKeyboardButton(last_active[:16],   callback_data="none"),
        ],
        [
            InlineKeyboardButton("✂️ کل ویرایش‌ها", callback_data="none", style="success"),
            InlineKeyboardButton(str(total_edits),    callback_data="none"),
        ],
        [
            InlineKeyboardButton("📊 ویرایش امروز", callback_data="none", style="success"),
            InlineKeyboardButton(str(today_edits),    callback_data="none"),
        ],
    ])
    await update.message.reply_text(
        "👤 <b>اطلاعات حساب کاربری</b>",
        reply_markup=kb,
        parse_mode=ParseMode.HTML
    )


async def support_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_access(update, context):
        return
    await update.message.reply_text(
        "🎫 <b>پشتیبانی</b>\n\nمشکلت رو یا سوالت رو بنویس، سریع جواب میدیم 👇",
        parse_mode=ParseMode.HTML,
        reply_markup=cancel_button()
    )
    return WAITING_SUPPORT_MESSAGE

async def support_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    username_str = f"@{user.username}" if user.username else "ندارد"
    text = (
        f"🎫 <b>پیام پشتیبانی جدید</b>\n\n"
        f"🆔 آیدی: <code>{user.id}</code>\n"
        f"👤 نام: {user.full_name}\n"
        f"📝 یوزرنیم: {username_str}\n\n"
        f"💬 پیام:\n{update.message.text}\n\n"
        f"⏰ {tehran_now()}"
    )
    reply_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("↩️ پاسخ به کاربر", callback_data=f"reply_{user.id}", style="success")
    ]])
    try:
        await context.bot.send_message(ADMIN_ID, text,
            parse_mode=ParseMode.HTML, reply_markup=reply_kb)
        save_ticket(user.id, update.message.message_id)
        await update.message.reply_text(
            "✅ پیامت فرستاده شد!\n\nبه زودی جواب می‌گیری 🙏",
            reply_markup=main_keyboard()
        )
    except:
        await update.message.reply_text("❌ مشکلی تو ارسال پیش اومد، دوباره امتحان کن.")
    return ConversationHandler.END

async def support_reply_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    query = update.callback_query
    await query.answer()
    target_id = int(query.data.replace("reply_", ""))
    context.user_data["reply_target"] = target_id
    await query.message.reply_text(
        f"↩️ داری به کاربر <code>{target_id}</code> پاسخ میدی\n\nپیامت رو بنویس:",
        parse_mode=ParseMode.HTML,
        reply_markup=cancel_button()
    )
    return WAITING_SUPPORT_REPLY

async def support_reply_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target_id = context.user_data.get("reply_target")
    if not target_id:
        return ConversationHandler.END
    try:
        await context.bot.send_message(
            target_id,
            f"📩 <b>پاسخ پشتیبانی پارسی ادیتور:</b>\n\n{update.message.text}",
            parse_mode=ParseMode.HTML
        )
        await update.message.reply_text(f"✅ پاسخ به کاربر {target_id} فرستاده شد.", reply_markup=admin_keyboard())
    except Exception as e:
        await update.message.reply_text(f"❌ مشکل در ارسال: {e}")
    context.user_data.clear()
    return ConversationHandler.END


async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    total_users, blocked, today_users, today_edits, total_edits = get_stats()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("👥 کل کاربران",    callback_data="none", style="success"),
         InlineKeyboardButton(str(total_users),   callback_data="none")],
        [InlineKeyboardButton("🆕 کاربران امروز", callback_data="none", style="success"),
         InlineKeyboardButton(str(today_users),   callback_data="none")],
        [InlineKeyboardButton("🚫 مسدود شده",     callback_data="none", style="success"),
         InlineKeyboardButton(str(blocked),       callback_data="none")],
        [InlineKeyboardButton("✂️ ادیت امروز",    callback_data="none", style="success"),
         InlineKeyboardButton(str(today_edits),   callback_data="none")],
        [InlineKeyboardButton("📊 کل ادیت‌ها",    callback_data="none", style="success"),
         InlineKeyboardButton(str(total_edits),   callback_data="none")],
        [InlineKeyboardButton("❌ بستن",           callback_data="close_menu", style="danger")]
    ])
    await update.message.reply_text("📊 <b>آمار پارسی ادیتور</b>",
        reply_markup=kb, parse_mode=ParseMode.HTML)

async def broadcast_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 ارسال متن",    callback_data="send_broadcast", style="success")],
        [InlineKeyboardButton("📤 فوروارد پیام", callback_data="forward_broadcast", style="success")],
    ])
    await update.message.reply_text("📢 <b>ارسال همگانی</b>\n\nنوع ارسال رو انتخاب کن:",
        reply_markup=kb, parse_mode=ParseMode.HTML)

async def send_broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("✍️ متن پیام همگانی رو بنویس:", reply_markup=cancel_button())
    return WAITING_BROADCAST

async def broadcast_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = get_all_users()
    sent = failed = 0
    prog = await update.message.reply_text("⏳ داره فرستاده میشه...")
    for uid in users:
        try:
            await context.bot.send_message(uid, update.message.text)
            sent += 1
            await asyncio.sleep(0.05)
        except:
            failed += 1
    await prog.edit_text(f"✅ ارسال تموم شد!\n\n✔️ موفق: {sent}\n❌ ناموفق: {failed}")
    return ConversationHandler.END

async def forward_broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("📤 پیامی که می‌خوای فوروارد بشه رو برام بفرست:", reply_markup=cancel_button())
    return WAITING_FORWARD_MESSAGE

async def forward_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = get_all_users()
    sent = failed = 0
    prog = await update.message.reply_text("⏳ داره فوروارد میشه...")
    for uid in users:
        try:
            await update.message.forward(uid)
            sent += 1
            await asyncio.sleep(0.05)
        except:
            failed += 1
    await prog.edit_text(f"✅ فوروارد تموم شد!\n\n✔️ موفق: {sent}\n❌ ناموفق: {failed}")
    return ConversationHandler.END

async def block_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🚫 مسدود کردن",   callback_data="do_block", style="success")],
        [InlineKeyboardButton("✅ رفع مسدودیت",  callback_data="do_unblock", style="success")],
    ])
    await update.message.reply_text("🚫 <b>مدیریت کاربران</b>\n\nچیکار می‌خوای بکنی؟",
        reply_markup=kb, parse_mode=ParseMode.HTML)

async def block_user_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("🚫 شناسه عددی کاربر مورد نظر رو بنویس:", reply_markup=cancel_button())
    return WAITING_BLOCK_USER

async def block_user_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        uid = int(update.message.text.strip())
        if uid == ADMIN_ID:
            await update.message.reply_text("❌ نمیشه ادمین رو مسدود کرد!")
            return ConversationHandler.END
        if not user_exists(uid):
            await update.message.reply_text("❌ کاربری با این شناسه پیدا نشد.")
            return ConversationHandler.END
        block_user(uid)
        try: await context.bot.send_message(uid, "🚫 دسترسیت به پارسی ادیتور مسدود شد.")
        except: pass
        await update.message.reply_text(f"✅ کاربر {uid} مسدود شد.", reply_markup=admin_keyboard())
    except:
        await update.message.reply_text("❌ شناسه معتبر نیست!")
    return ConversationHandler.END

async def unblock_user_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("✅ شناسه عددی کاربر رو بنویس:", reply_markup=cancel_button())
    return WAITING_UNBLOCK_USER

async def unblock_user_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        uid = int(update.message.text.strip())
        if not user_exists(uid):
            await update.message.reply_text("❌ کاربری با این شناسه پیدا نشد.")
            return ConversationHandler.END
        unblock_user(uid)
        try: await context.bot.send_message(uid, "✅ مسدودیتت در پارسی ادیتور برداشته شد. خوش برگشتی!")
        except: pass
        await update.message.reply_text(f"✅ مسدودیت کاربر {uid} برداشته شد.", reply_markup=admin_keyboard())
    except:
        await update.message.reply_text("❌ شناسه معتبر نیست!")
    return ConversationHandler.END

async def toggle_sections(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    def icon(key): return "🟢" if get_setting(key) == "on" else "🔴"

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{icon('bot_status')} ربات",              callback_data="toggle_bot", style="success"),
         InlineKeyboardButton(f"{icon('upscale_status')} افزایش کیفیت",  callback_data="toggle_upscale", style="success")],
        [InlineKeyboardButton(f"{icon('resize_status')} تغییر سایز",     callback_data="toggle_resize", style="success"),
         InlineKeyboardButton(f"{icon('filter_status')} فیلتر",           callback_data="toggle_filter", style="success")],
        [InlineKeyboardButton(f"{icon('pdf_status')} PDF",                callback_data="toggle_pdf", style="success"),
         InlineKeyboardButton(f"{icon('format_status')} تغییر فرمت",     callback_data="toggle_format", style="success")],
        [InlineKeyboardButton(f"{icon('rotate_status')} چرخش",           callback_data="toggle_rotate", style="success"),
         InlineKeyboardButton(f"{icon('bg_remove_status')} حذف پس‌زمینه", callback_data="toggle_bg_remove", style="success")],
        [InlineKeyboardButton(f"{icon('watermark_status')} واترمارک",    callback_data="toggle_watermark", style="success")],
        [InlineKeyboardButton("❌ بستن", callback_data="close_menu", style="danger")]
    ])
    text = "🔄 <b>وضعیت بخش‌های پارسی ادیتور</b>\n(روی هر دکمه بزن تا تغییر کنه)"
    if update.message:
        await update.message.reply_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)
    else:
        await update.callback_query.edit_message_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)

async def toggle_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key_map = {
        "toggle_bot":       "bot_status",
        "toggle_upscale":   "upscale_status",
        "toggle_resize":    "resize_status",
        "toggle_filter":    "filter_status",
        "toggle_pdf":       "pdf_status",
        "toggle_format":    "format_status",
        "toggle_rotate":    "rotate_status",
        "toggle_bg_remove": "bg_remove_status",
        "toggle_watermark": "watermark_status",
    }
    key = key_map.get(query.data)
    if key:
        current = get_setting(key)
        set_setting(key, "off" if current == "on" else "on")
    await toggle_sections(update, context)

async def set_start_text_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    current = get_setting("start_text")
    await update.message.reply_text(
        f"📝 <b>متن فعلی استارت:</b>\n\n{current}\n\n✍️ متن جدید رو بنویس:",
        parse_mode=ParseMode.HTML,
        reply_markup=cancel_button()
    )
    return WAITING_START_TEXT

async def set_start_text_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    set_setting("start_text", update.message.text)
    await update.message.reply_text("✅ متن استارت با موفقیت تغییر کرد!", reply_markup=admin_keyboard())
    return ConversationHandler.END

async def force_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    current = get_setting("force_join_channel") or "تنظیم نشده"
    await update.message.reply_text(
        f"📣 <b>جوین اجباری</b>\n\nکانال فعلی: {current}\n\n"
        "یوزرنیم یا شناسه کانال رو بنویس:\n📝 مثلاً: <code>@MyChannel</code>\n\n"
        "برای غیرفعال کردن عدد <b>0</b> بفرست.",
        parse_mode=ParseMode.HTML,
        reply_markup=cancel_button()
    )
    return WAITING_CHANNEL_ID

async def force_join_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    val = update.message.text.strip()
    if val == "0":
        set_setting("force_join_channel", "")
        await update.message.reply_text("✅ جوین اجباری غیرفعال شد.", reply_markup=admin_keyboard())
        return ConversationHandler.END
    try:
        await context.bot.get_chat(val)
        set_setting("force_join_channel", val)
        await update.message.reply_text(f"✅ کانال {val} تنظیم شد.", reply_markup=admin_keyboard())
    except:
        await update.message.reply_text("❌ کانال پیدا نشد. مطمئن شو ربات رو ادمین کردی.")
    return ConversationHandler.END

async def report_channel_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    current = get_setting("report_channel") or "تنظیم نشده"
    await update.message.reply_text(
        f"📡 <b>کانال گزارشات</b>\n\nکانال فعلی: {current}\n\n"
        "یوزرنیم یا آیدی کانال رو بنویس:\n📝 مثلاً: <code>@MyLogChannel</code>\n\n"
        "برای غیرفعال کردن عدد <b>0</b> بفرست.",
        parse_mode=ParseMode.HTML,
        reply_markup=cancel_button()
    )
    return WAITING_REPORT_CHANNEL_ID

async def report_channel_process(update: Update, context: ContextTypes.DEFAULT_TYPE):
    val = update.message.text.strip()
    if val == "0":
        set_setting("report_channel", "")
        await update.message.reply_text("✅ کانال گزارشات غیرفعال شد.", reply_markup=admin_keyboard())
        return ConversationHandler.END
    try:
        await context.bot.get_chat(val)
        set_setting("report_channel", val)
        await update.message.reply_text(f"✅ کانال گزارشات {val} تنظیم شد.", reply_markup=admin_keyboard())
    except:
        await update.message.reply_text("❌ کانال پیدا نشد. مطمئن شو ربات رو ادمین کردی.")
    return ConversationHandler.END

async def close_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    try: await query.message.delete()
    except: pass

async def cancel_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    kb = admin_keyboard() if update.effective_user.id == ADMIN_ID else main_keyboard()
    await update.message.reply_text("❌ عملیات لغو شد.", reply_markup=kb)
    return ConversationHandler.END

async def cancel_conv_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    kb = admin_keyboard() if update.effective_user.id == ADMIN_ID else main_keyboard()
    try:
        await query.message.delete()
    except:
        pass
    await query.message.reply_text("❌ عملیات لغو شد.", reply_markup=kb)
    return ConversationHandler.END

async def back_to_edit_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.edit_message_text(
        "🎨 <b>پارسی ادیتور</b>\n\nکدوم ویرایش رو می‌خوای؟",
        reply_markup=edit_menu_keyboard(),
        parse_mode=ParseMode.HTML
    )
    return ConversationHandler.END

async def cancel_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    try: await query.message.delete()
    except: pass
    return ConversationHandler.END


def main():
    init_db()

    request = HTTPXRequest(
        connect_timeout=30,
        read_timeout=60,
        write_timeout=60,
        pool_timeout=30,
    )

    app = Application.builder().token(BOT_TOKEN).request(request).build()


    upscale_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(upscale_start, pattern="^edit_upscale$")],
        states={WAITING_IMAGE_UPSCALE: [
            MessageHandler(filters.PHOTO | filters.Document.IMAGE, upscale_process)
        ]},
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    resize_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(resize_start, pattern="^edit_resize$")],
        states={
            WAITING_IMAGE_RESIZE_SELECT: [
                CallbackQueryHandler(resize_size_selected, pattern="^resize_"),
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, resize_process),
            ],
            WAITING_IMAGE_RESIZE_CUSTOM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, resize_custom_input),
            ],
        },
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    filter_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(filter_start, pattern="^edit_filter$")],
        states={
            WAITING_IMAGE_FILTER_SELECT: [
                CallbackQueryHandler(filter_selected, pattern="^filter_"),
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, filter_process),
            ],
        },
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    pdf_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(pdf_start, pattern="^edit_pdf$")],
        states={
            WAITING_PDF_IMAGES: [
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, pdf_collect),
                CallbackQueryHandler(pdf_make, pattern="^make_pdf$"),
            ]
        },
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    format_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(format_start, pattern="^edit_format$")],
        states={
            WAITING_IMAGE_FORMAT_SELECT: [
                CallbackQueryHandler(format_selected, pattern="^fmt_"),
            ],
            WAITING_IMAGE_FORMAT_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, format_process),
            ],
        },
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    rotate_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(rotate_start, pattern="^edit_rotate$")],
        states={
            WAITING_IMAGE_ROTATE_SELECT: [
                CallbackQueryHandler(rotate_angle_selected, pattern="^rotate_"),
            ],
            WAITING_IMAGE_ROTATE_CUSTOM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, rotate_custom_input),
            ],
            WAITING_IMAGE_ROTATE_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, rotate_process),
            ],
        },
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    bg_remove_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(bg_remove_start, pattern="^edit_bg_remove$")],
        states={WAITING_IMAGE_BG_REMOVE: [
            MessageHandler(filters.PHOTO | filters.Document.IMAGE, bg_remove_process)
        ]},
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    watermark_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(watermark_start, pattern="^edit_watermark$")],
        states={
            WAITING_IMAGE_WATERMARK: [
                CallbackQueryHandler(watermark_type_selected, pattern="^wm_type_"),
            ],
            WAITING_WATERMARK_TEXT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, watermark_text_input),
            ],
            WAITING_WATERMARK_FONT: [
                CallbackQueryHandler(watermark_font_selected, pattern="^wm_font_"),
                CallbackQueryHandler(watermark_color_selected, pattern="^wm_color_"),
            ],
            WAITING_WATERMARK_POSITION: [
                CallbackQueryHandler(watermark_position_selected, pattern="^wm_(top_left|top_right|center|bottom_left|bottom_right)$"),
            ],
            WAITING_IMAGE_WATERMARK_LOGO: [
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, watermark_logo_upload),
            ],
            WAITING_WATERMARK_LOGO_POSITION: [
                CallbackQueryHandler(watermark_logo_position_selected, pattern="^logo_pos_"),
            ],
            WAITING_IMAGE_WATERMARK_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.IMAGE, watermark_final_image),
            ],
        },
        fallbacks=[
            CallbackQueryHandler(back_to_edit_menu, pattern="^back_to_edit_menu$"),
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    broadcast_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(send_broadcast_start, pattern="^send_broadcast$")],
        states={WAITING_BROADCAST: [MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast_send)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    forward_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(forward_broadcast_start, pattern="^forward_broadcast$")],
        states={WAITING_FORWARD_MESSAGE: [MessageHandler(filters.ALL & ~filters.COMMAND, forward_send)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    block_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(block_user_start, pattern="^do_block$")],
        states={WAITING_BLOCK_USER: [MessageHandler(filters.TEXT & ~filters.COMMAND, block_user_process)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    unblock_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(unblock_user_start, pattern="^do_unblock$")],
        states={WAITING_UNBLOCK_USER: [MessageHandler(filters.TEXT & ~filters.COMMAND, unblock_user_process)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    start_text_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📝 متن استارت$"), set_start_text_request)],
        states={WAITING_START_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_start_text_process)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    force_join_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📣 جوین اجباری$"), force_join_request)],
        states={WAITING_CHANNEL_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, force_join_process)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    report_channel_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📡 کانال گزارشات$"), report_channel_request)],
        states={WAITING_REPORT_CHANNEL_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, report_channel_process)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    support_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^🎫 پشتیبانی$"), support_start)],
        states={WAITING_SUPPORT_MESSAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, support_send)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )

    support_reply_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(support_reply_start, pattern="^reply_")],
        states={WAITING_SUPPORT_REPLY: [MessageHandler(filters.TEXT & ~filters.COMMAND, support_reply_send)]},
        fallbacks=[
            CallbackQueryHandler(cancel_conv_callback, pattern="^cancel_edit$"),
            CommandHandler("cancel", cancel_conv),
        ]
    )


    app.add_handler(CommandHandler("start",  start))
    app.add_handler(CommandHandler("admin",  admin_panel))
    app.add_handler(CommandHandler("cancel", cancel_conv))

    app.add_handler(upscale_conv)
    app.add_handler(resize_conv)
    app.add_handler(filter_conv)
    app.add_handler(pdf_conv)
    app.add_handler(format_conv)
    app.add_handler(rotate_conv)
    app.add_handler(bg_remove_conv)
    app.add_handler(watermark_conv)
    app.add_handler(broadcast_conv)
    app.add_handler(forward_conv)
    app.add_handler(block_conv)
    app.add_handler(unblock_conv)
    app.add_handler(start_text_conv)
    app.add_handler(force_join_conv)
    app.add_handler(report_channel_conv)
    app.add_handler(support_conv)
    app.add_handler(support_reply_conv)

    app.add_handler(MessageHandler(filters.Regex("^🖼 ویرایش عکس$"),         edit_menu))
    app.add_handler(MessageHandler(filters.Regex("^👤 اطلاعات حساب$"),       account_info))
    app.add_handler(MessageHandler(filters.Regex("^ℹ️ راهنما و قوانین$"),    help_and_rules))
    app.add_handler(MessageHandler(filters.Regex("^📊 آمار سیستم$"),         show_stats))
    app.add_handler(MessageHandler(filters.Regex("^📢 ارسال همگانی$"),       broadcast_request))
    app.add_handler(MessageHandler(filters.Regex("^🚫 مسدود / رفع مسدود$"), block_menu))
    app.add_handler(MessageHandler(filters.Regex("^🔄 وضعیت بخش‌ها$"),      toggle_sections))
    app.add_handler(MessageHandler(
        filters.Regex("^🔙 منوی کاربری$"),
        lambda u, c: u.message.reply_text("منو:", reply_markup=main_keyboard())
    ))

    app.add_handler(CallbackQueryHandler(check_join_callback,  pattern="^check_join$"))
    app.add_handler(CallbackQueryHandler(back_to_edit_menu,    pattern="^back_to_edit_menu$"))
    app.add_handler(CallbackQueryHandler(back_to_help_menu,    pattern="^back_to_help_menu$"))
    app.add_handler(CallbackQueryHandler(cancel_edit,          pattern="^cancel_edit$"))
    app.add_handler(CallbackQueryHandler(toggle_handler,       pattern="^toggle_"))
    app.add_handler(CallbackQueryHandler(close_menu,           pattern="^close_menu$"))

    app.add_handler(CallbackQueryHandler(show_help_guide,      pattern="^help_guide$"))
    app.add_handler(CallbackQueryHandler(show_help_rules,      pattern="^help_rules$"))
    app.add_handler(CallbackQueryHandler(help_section_detail,  pattern="^help_(upscale|resize|filter|pdf|format|rotate|bg_remove|watermark)$"))

    print("🤖 پارسی ادیتور راه‌اندازی شد...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()


# ══════════════════════════════════════════════════════════
#   ✦  Parsi Editor Bot  —  End
#   ✦  Creator : @ShahghaIab
# ══════════════════════════════════════════════════════════
