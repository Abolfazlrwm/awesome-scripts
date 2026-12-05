# ==============================
# 📬 Telegram: @Abolfazl_rwm — ⚠️ استفاده، ویرایش و بازنشر فقط با ذکر منبع مجاز است؛ حذف این اعتبار اجازه نمی‌شود.
# Use, edit and redistribute only with attribution to @Abolfazl_rwm.
# ==============================

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup
from telebot import types
import requests
import telebot
import sqlite3
import html
import json
import os
import re
import urllib3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

#============================================#
#         ربات ایمیل موقت حرفه‌ای          #
#============================================#
# Developer @MansourDev
#=============  تنظیمات اولیه =============
TOKEN = '000000' #توکن ربات
CHANNEL_USERNAME = 'VeriaTeam'   # یوزر کانال بدون @
ADMIN_IDS = [5413202242, 0]     # آیدی عددی ادمین‌ها
API_URL = "https://zecora0.serv00.net/fake.php"

bot = telebot.TeleBot(TOKEN)

# تنظیم سشن برای درخواست‌های سریعتر
session = requests.Session()
retry = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retry, pool_connections=20, pool_maxsize=20)
session.mount('http://', adapter)
session.mount('https://', adapter)

#=============  دیتابیس کانال‌ها =============
conn = sqlite3.connect('channels.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, channel_name TEXT, invite_link TEXT)''')

#=============  ذخیره اطلاعات کاربران =============
user_tokens = {}
current_messages = {}
current_message_index = {}

if not os.path.exists('data'):
    os.makedirs('data')

if not os.path.exists('data/data.json'):
    with open('data/data.json', 'w') as f:
        json.dump({}, f)

with open('data/data.json', 'r') as f:
    try:
        user_tokens = json.load(f)
    except:
        user_tokens = {}

#=============  توابع کمکی =============

def call_api(endpoint, params=None, token=None):
    if params is None:
        params = {}
    url = f"{API_URL}?mail={endpoint}"
    if token:
        params['token'] = token
    if params:
        url += '&' + '&'.join([f"{k}={v}" for k, v in params.items()])
    try:
        response = session.get(url, verify=False, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {'success': False, 'error': f'خطا در ارتباط با سرور: {response.status_code}'}
    except Exception as e:
        return {'success': False, 'error': f'خطا در اتصال به سرور: {str(e)}'}

def save_data():
    with open('data/data.json', 'w') as f:
        json.dump(user_tokens, f)

def format_file_size(bytes):
    if bytes == 0:
        return "0 B"
    sizes = ['B', 'KB', 'MB', 'GB']
    i = 0
    while bytes >= 1024 and i < len(sizes) - 1:
        bytes /= 1024.0
        i += 1
    return f"{round(bytes, 2)} {sizes[i]}"

#=============  بررسی عضویت =============

def is_user_member(user_id):
    channels = cursor.execute("SELECT channel_name, invite_link FROM channels").fetchall()
    for ch_name, invite_link in channels:
        try:
            status = bot.get_chat_member(chat_id=ch_name, user_id=user_id).status
            if status not in ["member", "administrator", "creator"]:
                return False, invite_link
        except:
            continue
    return True, None

def send_subscription_request(msg, invite_link):
    name = msg.from_user.first_name
    if invite_link:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("عضویت در کانال", url=f"{invite_link}"))
        bot.reply_to(
            msg,
            f"""
⚠️ کاربر گرامی {name}

برای استفاده از ربات ابتدا باید در کانال ما عضو شوید

🔗 لینک عضویت: {invite_link}

بعد از عضویت، دوباره /start رو بفرستید.
""",
            disable_web_page_preview=True,
            reply_markup=markup
        )

def send_subscription_request_callback(call, invite_link):
    name = call.from_user.first_name
    if invite_link:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("عضویت در کانال", url=f"{invite_link}"))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"""
⚠️ کاربر گرامی {name}

برای استفاده از ربات ابتدا باید در کانال ما عضو شوید

🔗 لینک عضویت: {invite_link}

بعد از عضویت، دوباره /start رو بفرستید.
""",
            disable_web_page_preview=True,
            reply_markup=markup
        )
        bot.clear_step_handler(call.message)

#=============  نمایش پیام‌ها =============

def display_message(chat_id, message_id, current_index, total_messages, message, email):
    body_text = html.unescape(message.get('body_text', 'بدون محتوا'))
    from_email = html.unescape(message.get('from', 'فرستنده ناشناس'))
    subject = html.unescape(message.get('subject', 'بدون موضوع'))
    to_email = message.get('to', email)
    created_at = message.get('created_at', 'نامشخص')
    
    attachments_text = ""
    if message.get('attachments'):
        attachments_text = "\nپیوست‌ها:\n"
        for attachment in message['attachments']:
            attachment_name = html.unescape(attachment.get('name', 'فایل بدون نام'))
            attachment_size = format_file_size(attachment.get('size', 0))
            attachments_text += f"{attachment_name} - {attachment_size}\n"
    
    navigation_buttons = []
    if total_messages > 1:
        if current_index > 0:
            navigation_buttons.append(InlineKeyboardButton('قبلی', callback_data=f'prevmsg:{current_index}'))
        navigation_buttons.append(InlineKeyboardButton(f'{current_index + 1}/{total_messages}', callback_data='none'))
        if current_index < total_messages - 1:
            navigation_buttons.append(InlineKeyboardButton('بعدی', callback_data=f'nextmsg:{current_index}'))
    
    keyboard = []
    if navigation_buttons:
        keyboard.append(navigation_buttons)
    keyboard.append([InlineKeyboardButton('بروزرسانی', callback_data=f'refresh:{email}')])
    keyboard.append([InlineKeyboardButton('بازگشت به منو', callback_data='back_to_start')])
    
    message_text = f"""
پیام {current_index + 1} از {total_messages}
====================================
از: {from_email}
به: {to_email}
زمان: {created_at}
موضوع: {subject}
متن پیام:
{body_text}
{attachments_text}
"""
    markup = InlineKeyboardMarkup(keyboard)
    bot.edit_message_text(message_text, chat_id, message_id, reply_markup=markup)

#=============  دستورات ربات =============

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request(message, invite_link)
        return

    chat_id = message.chat.id
    if str(chat_id) not in user_tokens:
        res = call_api('token')
        if res.get('success'):
            user_tokens[str(chat_id)] = res['token']
            save_data()

    first_name = message.from_user.first_name
    user_mention = f"[{first_name}](tg://user?id={message.from_user.id})"

    txt = f"""
به ربات ایمیل موقت خوش اومدی {user_mention}

قابلیت‌های ربات:
- ساخت ایمیل تصادفی
- ساخت ایمیل دلخواه با دامنه‌های متنوع
- دریافت و مشاهده پیام‌ها
- حذف ایمیل‌های اضافی

کاملا رایگان و بدون محدودیت
    """
    
    markup = InlineKeyboardMarkup()
    btn_random = InlineKeyboardButton("ایمیل تصادفی", callback_data='rndemail')
    btn_custom = InlineKeyboardButton("ایمیل دلخواه", callback_data='specifemail')
    btn_list = InlineKeyboardButton("لیست ایمیل‌ها", callback_data='myemail')
    btn_delete_all = InlineKeyboardButton("حذف همه ایمیل‌ها", callback_data='deleteall1')
    btn_channel = InlineKeyboardButton("کانال ربات", url=f"https://t.me/{CHANNEL_USERNAME}")
    
    markup.add(btn_random, btn_custom)
    markup.add(btn_list)
    markup.add(btn_delete_all)
    markup.add(btn_channel)

    bot.reply_to(message, txt, reply_markup=markup, parse_mode='Markdown')
# Developer @MansourDev
#=============  پنل مدیریت =============

@bot.message_handler(commands=['admin'])
def admin_command(message):
    user_id = message.from_user.id
    
    if user_id not in ADMIN_IDS:
        bot.reply_to(message, "❌ شما دسترسی به این بخش ندارید", parse_mode='Markdown')
        return
    
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request(message, invite_link)
        return
    
    markup = InlineKeyboardMarkup(row_width=2)
    user = bot.get_chat(user_id)
    user_link = f"[{user.first_name}](tg://user?id={user_id})"

    btn_add = InlineKeyboardButton("افزودن کانال", callback_data='add_channel')
    btn_remove = InlineKeyboardButton("حذف کانال", callback_data='remove_channel')
    btn_list = InlineKeyboardButton("لیست کانال‌ها", callback_data='show_channels')
    btn_delete_all = InlineKeyboardButton("حذف همه کانال‌ها", callback_data='delete_all_channels')
    markup.add(btn_list)
    markup.add(btn_add, btn_remove)
    markup.add(btn_delete_all)

    bot.reply_to(
        message,
        f"👑 پنل مدیریت\n\nسلام {user_link} عزیز\nبه پنل خودت خوش اومدی",
        reply_markup=markup,
        parse_mode='Markdown'
    )

#=============  بازگشت به منو =============

@bot.callback_query_handler(func=lambda call: call.data == 'back_to_start')
def back_to_main(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return
    
    chat_id = call.message.chat.id
    if str(chat_id) not in user_tokens:
        res = call_api('token')
        if res.get('success'):
            user_tokens[str(chat_id)] = res['token']
            save_data()

    first_name = call.from_user.first_name
    user_mention = f"[{first_name}](tg://user?id={call.from_user.id})"

    txt = f"""
به ربات ایمیل موقت خوش اومدی {user_mention}

قابلیت‌های ربات:
- ساخت ایمیل تصادفی
- ساخت ایمیل دلخواه با دامنه‌های متنوع
- دریافت و مشاهده پیام‌ها
- حذف ایمیل‌های اضافی

کاملا رایگان و بدون محدودیت
    """
    
    markup = InlineKeyboardMarkup()
    btn_random = InlineKeyboardButton("ایمیل تصادفی", callback_data='rndemail')
    btn_custom = InlineKeyboardButton("ایمیل دلخواه", callback_data='specifemail')
    btn_list = InlineKeyboardButton("لیست ایمیل‌ها", callback_data='myemail')
    btn_delete_all = InlineKeyboardButton("حذف همه ایمیل‌ها", callback_data='deleteall1')
    btn_channel = InlineKeyboardButton("کانال ربات", url=f"https://t.me/{CHANNEL_USERNAME}")
    
    markup.add(btn_random, btn_custom)
    markup.add(btn_list)
    markup.add(btn_delete_all)
    markup.add(btn_channel)

    bot.edit_message_text(txt, chat_id, call.message.message_id, reply_markup=markup, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == 'back_to_admin')
def back_to_admin(call):
    if call.from_user.id not in ADMIN_IDS:
        return
    
    markup = InlineKeyboardMarkup(row_width=2)
    user = bot.get_chat(call.from_user.id)
    user_link = f"[{user.first_name}](tg://user?id={call.from_user.id})"

    btn_add = InlineKeyboardButton("افزودن کانال", callback_data='add_channel')
    btn_remove = InlineKeyboardButton("حذف کانال", callback_data='remove_channel')
    btn_list = InlineKeyboardButton("لیست کانال‌ها", callback_data='show_channels')
    btn_delete_all = InlineKeyboardButton("حذف همه کانال‌ها", callback_data='delete_all_channels')
    markup.add(btn_list)
    markup.add(btn_add, btn_remove)
    markup.add(btn_delete_all)

    bot.edit_message_text(
        f"👑 پنل مدیریت\n\nسلام {user_link} عزیز\nبه پنل خودت خوش اومدی",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup,
        parse_mode='Markdown'
    )
# Developer @MansourDev
#=============  ایمیل تصادفی =============

@bot.callback_query_handler(func=lambda call: call.data == 'rndemail')
def random_email(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    token = user_tokens.get(str(chat_id))
    res = call_api('random', {}, token)

    if res.get('success'):
        email = res['email']
        markup = InlineKeyboardMarkup()
        btn_get = InlineKeyboardButton("دریافت پیام‌ها", callback_data=f'getemails:{email}')
        btn_delete = InlineKeyboardButton("حذف ایمیل", callback_data=f'confirm_delete:{email}')
        btn_back = InlineKeyboardButton("بازگشت", callback_data='back_to_start')
        markup.add(btn_get, btn_delete)
        markup.add(btn_back)

        txt = f"""
ایمیل تصادفی ساخته شد

📧 {email}

می‌توانید هم اکنون از آن استفاده کنید
پیام‌ها به این ایمیل می‌آید
"""
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=txt,
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_start'))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="❌ خطا در ساخت ایمیل\nلطفاً دوباره تلاش کنید",
            parse_mode='Markdown',
            reply_markup=markup
        )

#=============  ایمیل دلخواه =============

@bot.callback_query_handler(func=lambda call: call.data == 'specifemail')
def custom_email_domain(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    token = user_tokens.get(str(chat_id))
    res = call_api('domains', {}, token)

    if res.get('success') and res.get('domains'):
        markup = InlineKeyboardMarkup(row_width=2)
        buttons = []
        
        for domain in res['domains']:
            buttons.append(InlineKeyboardButton(domain['name'], callback_data=f'domainis:{domain["name"]}'))
        
        for i in range(0, len(buttons), 2):
            if i + 1 < len(buttons):
                markup.add(buttons[i], buttons[i+1])
            else:
                markup.add(buttons[i])
        
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_start'))
        
        bot.edit_message_text(
            "دامنه مورد نظر خود را انتخاب کنید:",
            chat_id=chat_id,
            message_id=call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_start'))
        bot.edit_message_text(
            "❌ خطا در دریافت لیست دامنه‌ها\nلطفاً دوباره تلاش کنید",
            chat_id=chat_id,
            message_id=call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )

@bot.callback_query_handler(func=lambda call: call.data.startswith('domainis:'))
def get_custom_email(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    
    if str(chat_id) not in user_tokens:
        res = call_api('token')
        if res.get('success'):
            user_tokens[str(chat_id)] = res['token']
            save_data()
    
    domain = call.data.split(':', 1)[1]
    user_tokens[f'{chat_id}_domain'] = domain
    save_data()
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("انصراف", callback_data='back_to_start'))
    
    txt = f"""
دامنه انتخاب شد: {domain}

حالا اسم ایمیل را بفرستید
مثال: mymail
"""
    bot.edit_message_text(
        txt,
        chat_id=chat_id,
        message_id=call.message.message_id,
        parse_mode='Markdown',
        reply_markup=markup
    )

#=============  لیست ایمیل‌ها =============

@bot.callback_query_handler(func=lambda call: call.data == 'myemail')
def my_emails(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    token = user_tokens.get(str(chat_id))
    res = call_api('my-emails', {}, token)

    if res.get('success') and res.get('emails'):
        markup = InlineKeyboardMarkup()
        
        for email in res['emails']:
            markup.add(InlineKeyboardButton(email, callback_data=f'selectmail:{email}'))
        
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_start'))
        
        bot.edit_message_text(
            "لیست ایمیل‌های شما:",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_start'))
        bot.edit_message_text(
            "هیچ ایمیلی پیدا نشد\nبا دکمه‌های منوی اصلی ایمیل جدید بسازید",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )

@bot.callback_query_handler(func=lambda call: call.data.startswith('selectmail:'))
def select_email(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    email = call.data.split(':', 1)[1]
    markup = InlineKeyboardMarkup()
    btn_get = InlineKeyboardButton("دریافت پیام‌ها", callback_data=f'getemails:{email}')
    btn_delete = InlineKeyboardButton("حذف ایمیل", callback_data=f'confirm_delete:{email}')
    btn_back = InlineKeyboardButton("بازگشت", callback_data='myemail')
    markup.add(btn_get, btn_delete)
    markup.add(btn_back)
    
    bot.edit_message_text(
        f"ایمیل انتخاب شده:\n{email}\n\nحالا یکی از گزینه‌ها را انتخاب کنید",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='Markdown',
        reply_markup=markup
    )

#=============  دریافت پیام‌ها =============

@bot.callback_query_handler(func=lambda call: call.data.startswith('getemails:'))
def get_emails(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    email = call.data.split(':', 1)[1]
    token = user_tokens.get(str(chat_id))
    
    bot.edit_message_text(
        "در حال دریافت پیام‌ها... لطفاً چند لحظه صبر کنید",
        chat_id,
        call.message.message_id,
        parse_mode='Markdown'
    )
    
    res = call_api('messages', {'email': email}, token)
    
    if res.get('success') and res.get('messages'):
        total = len(res['messages'])
        current_messages[str(chat_id)] = res['messages']
        current_message_index[str(chat_id)] = 0
        
        display_message(
            chat_id,
            call.message.message_id,
            0,
            total,
            res['messages'][0],
            email
        )
    else:
        markup = InlineKeyboardMarkup()
        btn_refresh = InlineKeyboardButton("بروزرسانی", callback_data=f'refresh:{email}')
        btn_back = InlineKeyboardButton("بازگشت", callback_data='myemail')
        markup.add(btn_refresh)
        markup.add(btn_back)
        
        bot.edit_message_text(
            "هیچ پیامی یافت نشد\nهنوز پیامی به این ایمیل نیامده است",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )

@bot.callback_query_handler(func=lambda call: call.data.startswith('refresh:'))
def refresh_emails(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    email = call.data.split(':', 1)[1]
    token = user_tokens.get(str(chat_id))
    
    bot.edit_message_text(
        "در حال بروزرسانی...",
        chat_id,
        call.message.message_id,
        parse_mode='Markdown'
    )
    
    res = call_api('messages', {'email': email}, token)
    
    if res.get('success') and res.get('messages'):
        total = len(res['messages'])
        current_messages[str(chat_id)] = res['messages']
        current_message_index[str(chat_id)] = 0
        
        display_message(
            chat_id,
            call.message.message_id,
            0,
            total,
            res['messages'][0],
            email
        )
    else:
        markup = InlineKeyboardMarkup()
        btn_refresh = InlineKeyboardButton("بروزرسانی", callback_data=f'refresh:{email}')
        btn_back = InlineKeyboardButton("بازگشت", callback_data='myemail')
        markup.add(btn_refresh)
        markup.add(btn_back)
        
        bot.edit_message_text(
            "هنوز پیامی دریافت نشده است\nدوباره تلاش کنید یا بعداً چک کنید",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )
# Developer @MansourDev
#=============  ناوبری پیام‌ها =============

@bot.callback_query_handler(func=lambda call: call.data.startswith('prevmsg:') or call.data.startswith('nextmsg:'))
def navigate_messages(call):
    chat_id = call.message.chat.id
    
    if str(chat_id) in current_messages:
        messages = current_messages[str(chat_id)]
        current_index = current_message_index.get(str(chat_id), 0)
        
        if call.data.startswith('prevmsg:') and current_index > 0:
            current_index -= 1
        elif call.data.startswith('nextmsg:') and current_index < len(messages) - 1:
            current_index += 1
        
        current_message_index[str(chat_id)] = current_index
        email = messages[0].get('to', '')
        
        display_message(
            chat_id,
            call.message.message_id,
            current_index,
            len(messages),
            messages[current_index],
            email
        )

#=============  حذف ایمیل‌ها =============

@bot.callback_query_handler(func=lambda call: call.data == 'deleteall1')
def confirm_delete_all(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    token = user_tokens.get(str(chat_id))
    res = call_api('my-emails', {}, token)
    
    markup = InlineKeyboardMarkup()
    btn_confirm = InlineKeyboardButton("بله، حذف کن", callback_data="deleteall2")
    btn_cancel = InlineKeyboardButton("انصراف", callback_data="back_to_start")
    markup.add(btn_confirm, btn_cancel)
    
    if res.get('success') and res.get('emails'):
        count = len(res['emails'])
        bot.edit_message_text(
            f"⚠️ آیا از حذف همه ایمیل‌ها مطمئن هستید؟\n\nتعداد: {count} عدد\n\nاین کار قابل بازگشت نیست!",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        bot.edit_message_text(
            "هیچ ایمیلی برای حذف وجود ندارد",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )

@bot.callback_query_handler(func=lambda call: call.data == 'deleteall2')
def delete_all_emails(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    token = user_tokens.get(str(chat_id))
    res = call_api('delete-all', {}, token)
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("بازگشت به منو", callback_data='back_to_start'))
    
    if res.get('success'):
        bot.edit_message_text(
            "✅ همه ایمیل‌ها با موفقیت حذف شدند",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        error_msg = res.get('error', 'خطای ناشناخته')
        bot.edit_message_text(
            f"❌ خطا در حذف ایمیل‌ها:\n{error_msg}",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )

@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_delete:'))
def confirm_delete_email(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    email = call.data.split(':', 1)[1]
    markup = InlineKeyboardMarkup()
    btn_confirm = InlineKeyboardButton("بله، حذف کن", callback_data=f'delete:{email}')
    btn_cancel = InlineKeyboardButton("انصراف", callback_data='back_to_start')
    markup.add(btn_confirm, btn_cancel)
    
    bot.edit_message_text(
        f"⚠️ آیا از حذف این ایمیل مطمئن هستید؟\n\n{email}\n\nاین کار قابل بازگشت نیست!",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='Markdown',
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('delete:'))
def delete_email(call):
    user_id = call.from_user.id
    is_member, invite_link = is_user_member(user_id)
    if not is_member:
        send_subscription_request_callback(call, invite_link)
        return

    chat_id = call.message.chat.id
    email = call.data.split(':', 1)[1]
    token = user_tokens.get(str(chat_id))
    res = call_api('delete-email', {'email': email}, token)
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("بازگشت", callback_data='myemail'))
    
    if res.get('success'):
        bot.edit_message_text(
            f"✅ ایمیل با موفقیت حذف شد\n\n{email}",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )
    else:
        error_msg = res.get('error', 'خطای ناشناخته')
        bot.edit_message_text(
            f"❌ خطا در حذف ایمیل:\n{error_msg}",
            chat_id,
            call.message.message_id,
            parse_mode='Markdown',
            reply_markup=markup
        )

#=============  دریافت نام ایمیل دلخواه =============

@bot.message_handler(func=lambda message: True)
def handle_custom_email_name(message):
    chat_id = message.chat.id
    
    if f'{chat_id}_domain' in user_tokens:
        domain = user_tokens[f'{chat_id}_domain']
        email_name = message.text.strip()
        
        # بررسی کاراکترهای غیرمجاز
        if re.search("[\u0600-\u06FF\u2000-\u200F\u2028-\u202F]", email_name):
            bot.send_message(
                chat_id,
                "⚠️ اسم ایمیل نامعتبر است\nفقط از حروف انگلیسی و اعداد استفاده کنید\nمثال: mymail123",
                parse_mode='Markdown',
                reply_to_message_id=message.message_id
            )
            return
        
        token = user_tokens.get(str(chat_id))
        res = call_api('custom', {'name': email_name, 'domain': domain}, token)
        
        # پاک کردن دامنه موقت
        if f'{chat_id}_domain' in user_tokens:
            del user_tokens[f'{chat_id}_domain']
            save_data()
        
        if res.get('success'):
            email = res['email']
            markup = InlineKeyboardMarkup()
            btn_get = InlineKeyboardButton("دریافت پیام‌ها", callback_data=f'getemails:{email}')
            btn_delete = InlineKeyboardButton("حذف ایمیل", callback_data=f'confirm_delete:{email}')
            btn_back = InlineKeyboardButton("بازگشت", callback_data='back_to_start')
            markup.add(btn_get, btn_delete)
            markup.add(btn_back)
            
            txt = f"""
ایمیل دلخواه ساخته شد

📧 {email}

می‌توانید هم اکنون از آن استفاده کنید
پیام‌ها به این ایمیل می‌آید
"""
            bot.send_message(
                chat_id,
                txt,
                parse_mode='Markdown',
                reply_to_message_id=message.message_id,
                reply_markup=markup
            )
        else:
            bot.send_message(
                chat_id,
                "❌ خطا در ساخت ایمیل دلخواه\nلطفاً دوباره تلاش کنید",
                parse_mode='Markdown',
                reply_to_message_id=message.message_id
            )

#=============  مدیریت کانال‌ها =============

@bot.callback_query_handler(func=lambda call: call.data == 'add_channel')
def add_channel_step(call):
    if call.from_user.id not in ADMIN_IDS:
        return
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
    bot.edit_message_text(
        "یوزرنیم کانال را با @ بفرستید\nمثال: @my_channel",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup
    )
    bot.register_next_step_handler(call.message, add_channel)

def add_channel(message):
    channel_name = message.text.strip()
    if not channel_name.startswith('@'):
        channel_name = '@' + channel_name
    
    try:
        chat_info = bot.get_chat(channel_name)
        if chat_info.type not in ['channel', 'supergroup', 'group']:
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
            bot.reply_to(message, "❌ این یوزر متعلق به کانال یا گروه نیست", reply_markup=markup)
            return
        
        admins = bot.get_chat_administrators(channel_name)
        bot_is_admin = any(admin.user.id == bot.get_me().id for admin in admins)
        
        if not bot_is_admin:
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
            bot.reply_to(message, "🚫 ربات باید در کانال ادمین باشد", reply_markup=markup)
            return
        
        cursor.execute("SELECT * FROM channels WHERE channel_name = ?", (channel_name,))
        if cursor.fetchone():
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
            bot.reply_to(message, f"⚠️ کانال از قبل وجود دارد\n{channel_name}", reply_markup=markup)
        else:
            invite_link = bot.export_chat_invite_link(chat_info.id)
            cursor.execute("INSERT INTO channels (channel_name, invite_link) VALUES (?, ?)", (channel_name, invite_link))
            conn.commit()
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
            bot.reply_to(
                message,
                f"✅ کانال با موفقیت اضافه شد\n\n{channel_name}\n{invite_link}",
                reply_markup=markup
            )
    except Exception as e:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
        bot.reply_to(message, f"❌ خطا:\n{str(e)}", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'remove_channel')
def remove_channel_step(call):
    if call.from_user.id not in ADMIN_IDS:
        return
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
    bot.edit_message_text(
        "یوزرنیم کانالی که میخواهید حذف کنید را بفرستید\nمثال: @my_channel",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup
    )
    bot.register_next_step_handler(call.message, remove_channel)

def remove_channel(message):
    channel_name = message.text.strip()
    
    cursor.execute("SELECT * FROM channels WHERE channel_name = ?", (channel_name,))
    if cursor.fetchone():
        cursor.execute("DELETE FROM channels WHERE channel_name = ?", (channel_name,))
        conn.commit()
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
        bot.reply_to(message, f"✅ کانال با موفقیت حذف شد\n{channel_name}", reply_markup=markup)
    else:
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
        bot.reply_to(message, f"❌ کانالی با این مشخصات پیدا نشد\n{channel_name}", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'show_channels')
def show_channels(call):
    if call.from_user.id not in ADMIN_IDS:
        return
    cursor.execute("SELECT channel_name FROM channels")
    channels = cursor.fetchall()
    
    markup = InlineKeyboardMarkup()
    if channels:
        text = "لیست کانال‌های اجباری:\n\n"
        for ch in channels:
            ch_name = ch[0].replace("@", "")
            text += f"🔹 @{ch_name}\n"
            markup.add(InlineKeyboardButton(f"🔹 {ch_name}", url=f"https://t.me/{ch_name}"))
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
    else:
        text = "هیچ کانالی ثبت نشده است"
        markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
    
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'delete_all_channels')
def confirm_delete_all_channels(call):
    if call.from_user.id not in ADMIN_IDS:
        return
    markup = InlineKeyboardMarkup()
    btn_confirm = InlineKeyboardButton("بله، حذف کن", callback_data='confirm_delete_all')
    btn_cancel = InlineKeyboardButton("انصراف", callback_data='back_to_admin')
    markup.add(btn_confirm, btn_cancel)
    
    bot.edit_message_text(
        "⚠️ آیا از حذف همه کانال‌ها مطمئن هستید؟\nاین کار قابل بازگشت نیست!",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup
    )
# Developer @MansourDev
@bot.callback_query_handler(func=lambda call: call.data == 'confirm_delete_all')
def delete_all_channels(call):
    if call.from_user.id not in ADMIN_IDS:
        return
    cursor.execute("SELECT channel_name FROM channels")
    channels = cursor.fetchall()
    
    if channels:
        cursor.execute("DELETE FROM channels")
        conn.commit()
        text = "✅ همه کانال‌ها با موفقیت حذف شدند\n\n"
        for ch in channels:
            text += f"{ch[0]}\n"
    else:
        text = "هیچ کانالی برای حذف وجود نداشت"
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("بازگشت", callback_data='back_to_admin'))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

#=============  استارت ربات =============

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
print("ربات ایمیل موقت با موفقیت استارت خورد")
print(f"ادمین‌ها: {ADMIN_IDS}")

bot.delete_webhook()
bot.infinity_polling()

# Developer @MansourDev