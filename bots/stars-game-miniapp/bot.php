<?php

define('BOT_TOKEN', 'توکن ربات اینجا قرار بده');
define('BOT_USERNAME', 'یوزرنیم بدون@');
define('WEBAPP_URL', 'ادرس فایل مینی اپ همان game.php');
define('ADMIN_ID', 0); // ← شناسه عددی ادمین را اینجا بگذارید
define('LOG_CHANNEL_ID', 'کانال سفارشات');

define('MIN_BET_POINTS', 1);
// ★ ثابت‌های بازی دوز ۵×۵
define('TTT_BOARD_SIZE', 5);       // تخته ۵×۵
define('TTT_WIN_LENGTH', 4);       // ۴ مهره برای برد
define('TTT_MOVE_TIMEOUT', 60);    // ۳۰ ثانیه برای هر حرکت
// ★ پاداش دعوت موفق (با شرط عضویت در کانال‌ها + انجام یک تسک)
// پاداش ثابت دعوت حذف شد — حالا 10٪ کمیسیون از واریز در handleSuccessfulPayment پردازش می‌شه
define('REFERRAL_COMMISSION_PERCENT', 10);
define('WITHDRAW_LOCK_HOURS', 24);
// ★ ثابت‌های بازی آرنا (Arena) — چندنفره مشترک
define('ARENA_COUNTDOWN_SEC', 12);   // ثانیه شمارش معکوس برای پیوستن
define('ARENA_PLAYING_SEC', 10);      // ثانیه حرکت توپ
define('ARENA_FINISHED_SEC', 8);      // ثانیه نمایش نتیجه قبل از دور جدید
define('ARENA_MAX_PLAYERS', 8);       // حداکثر بازیکن در هر مسابقه
// ★ ابعاد زمین بازی آرنا (باید با frontend یکسان باشد)
//   ★ مهم: این defines باید قبل از handleApi() در خط ۳۰۸ اجرا شوند.
//   توابع PHP hoist می‌شوند اما define() ها نه — پس باید در بالای فایل باشند.
define('ARENA_W', 900);
define('ARENA_H', 900);
// ★ ثابت‌های بازی انفجار مشترک (Crash Multiplayer) — همه کاربران یک ضریب می‌بینند
define('CRASH_COUNTDOWN_SEC', 6);     // ثانیه شمارش معکوس قبل از شروع دور
define('CRASH_RUNNING_SEC', 14);      // حداکثر ثانیه اجرا (اگر نرسد، در ضریب نقطه انفجار متوقف می‌شود)
define('CRASH_FINISHED_SEC', 5);      // ثانیه نمایش نتیجه قبل از دور جدید
// ★ ثابت‌های بازی گرم یا سرد چندنفره (Hot or Cold Multiplayer)
define('HOTCOLD_COUNTDOWN_SEC', 12);  // ثانیه شمارش معکوس برای پیوستن
define('HOTCOLD_PLAYING_SEC', 7);     // ثانیه حرکت توپ (سرعت ثابت — مثل نمونه حرفه‌ای)
define('HOTCOLD_FINISHED_SEC', 8);    // ثانیه نمایش نتیجه قبل از دور جدید
// ★ ثابت‌های سیستم قرعه‌کشی (Lottery)
define('LOTTERY_TICKET_PRICE', 1);    // قیمت هر بلیت به استارز (ثابت)
define('LOTTERY_TICKET_NUM_MIN', 1000000); // حداقل شماره بلیت ۷ رقمی
define('LOTTERY_TICKET_NUM_MAX', 9999999); // حداکثر شماره بلیت ۷ رقمی
// ========== هدر CORS ==========
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    header('Access-Control-Allow-Origin: *');
    header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type');
    http_response_code(204);
    exit;
}
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST');
header('Access-Control-Allow-Headers: Content-Type');

// ========== دیتابیس SQLite ==========
// ★ کل بخش راه‌اندازی دیتابیس در یک try/catch بزرگ پیچیده شده تا هرگز
//   خطای 500 به کاربر نرسد. اگر دیتابیس قفل شده، خراب است، یا افزونه
//   PDO_SQLITE نصب نیست، یک پاسخ JSON با توضیح خطا برگردانده می‌شود.
$dbFile = __DIR__ . '/explosion_bot.sqlite';
try {
    $db = new PDO('sqlite:' . $dbFile);
    $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    // ★ رفع خطای "database is locked": تعیین زمان انتظار برای قفل نوشتاری
    try { $db->setAttribute(PDO::ATTR_TIMEOUT, 15); } catch (Exception $e) {}
    try { $db->exec("PRAGMA journal_mode=WAL"); } catch (Exception $e) {}
    try { $db->exec("PRAGMA busy_timeout=15000"); } catch (Exception $e) {}
    try { $db->exec("PRAGMA synchronous=NORMAL"); } catch (Exception $e) {}
    try { $db->exec("PRAGMA wal_autocheckpoint=1000"); } catch (Exception $e) {}
    // ★ کاهش تعداد connectionهای همزمان با تنظیم cache_size
    try { $db->exec("PRAGMA cache_size=-2000"); } catch (Exception $e) {}
    // ★ ستون‌های جدید برای تنظیمات پروفایل: نام نمایشی + نمایش عکس
try { $db->exec("ALTER TABLE users ADD COLUMN display_name TEXT DEFAULT ''"); } catch (Exception $e) {}
try { $db->exec("ALTER TABLE users ADD COLUMN show_profile_photo INTEGER DEFAULT 1"); } catch (Exception $e) {}
// ★ ستون جدید برای ذخیره عکس پروفایل کاربر (از initData تلگرام)
try { $db->exec("ALTER TABLE users ADD COLUMN photo_url TEXT DEFAULT ''"); } catch (Exception $e) {}
// ★ اصلاح طول board به ۲۵ کاراکتر (قبلاً ۲۴ بود)
try { $db->exec("UPDATE ttt_games SET board = board || '0' WHERE length(board) = 24 AND status = 'playing'"); } catch (Exception $e) {}
    // همه‌ی CREATE TABLEها در try/catch تا اگر دیتابیس قفل بود 500 ندهد
    try { $db->exec("CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE NOT NULL,
        username TEXT DEFAULT '',
        first_name TEXT DEFAULT '',
        last_name TEXT DEFAULT '',
        balance INTEGER DEFAULT 0,
        is_blocked INTEGER DEFAULT 0,
        ref_code TEXT UNIQUE,
        referred_by INTEGER DEFAULT 0,
        total_wins INTEGER DEFAULT 0,
        total_losses INTEGER DEFAULT 0,
        total_profit INTEGER DEFAULT 0,
        total_games INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    try { $db->exec("CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL,
        amount INTEGER NOT NULL,
        type TEXT NOT NULL,
        description TEXT DEFAULT '',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    try { $db->exec("CREATE TABLE IF NOT EXISTS charge_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL,
        amount INTEGER NOT NULL,
        status TEXT DEFAULT 'pending',
        card_number TEXT DEFAULT '',
        card_holder TEXT DEFAULT '',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    try { $db->exec("CREATE TABLE IF NOT EXISTS user_states (
        telegram_id INTEGER PRIMARY KEY,
        state TEXT NOT NULL,
        data TEXT DEFAULT '',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

   try { $db->exec("CREATE TABLE IF NOT EXISTS gift_codes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    amount INTEGER NOT NULL,
    used_by TEXT DEFAULT '',     
    max_uses INTEGER DEFAULT 1,    /* حداکثر تعداد استفاده (0 = نامحدود) */
    uses_count INTEGER DEFAULT 0,  /* تعداد استفاده‌شده تا کنون */
    is_active INTEGER DEFAULT 1,   /* 1 = فعال، 0 = غیرفعال/حذف‌شده */
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)"); } catch (Exception $e) {}

/* اضافه کردن ستون‌های جدید برای دیتابیس‌های قدیمی */
try { $db->exec("ALTER TABLE gift_codes ADD COLUMN max_uses INTEGER DEFAULT 1"); } catch (Exception $e) {}
try { $db->exec("ALTER TABLE gift_codes ADD COLUMN uses_count INTEGER DEFAULT 0"); } catch (Exception $e) {}
try { $db->exec("ALTER TABLE gift_codes ADD COLUMN is_active INTEGER DEFAULT 1"); } catch (Exception $e) {}

    try { $db->exec("CREATE TABLE IF NOT EXISTS required_channels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        channel_username TEXT NOT NULL UNIQUE,
        channel_title TEXT DEFAULT '',
        is_active INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    // اضافه کردن ستون‌های جدید در صورت عدم وجود
    try { $db->exec("ALTER TABLE users ADD COLUMN total_games INTEGER DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN card_number TEXT DEFAULT ''"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN card_holder TEXT DEFAULT ''"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE users ADD COLUMN is_blocked INTEGER DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN stars_amount INTEGER DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN deposit_type TEXT DEFAULT 'stars'"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN post_link TEXT DEFAULT ''"); } catch (Exception $e) {}
    // ★ ستون‌های جدید برای قفل 24 ساعته برداشت و دلیل رد
    try { $db->exec("ALTER TABLE users ADD COLUMN last_deposit_at DATETIME"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE users ADD COLUMN first_deposit_at DATETIME"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN reject_reason TEXT DEFAULT ''"); } catch (Exception $e) {}
    // ★ ستون گردش مالی (مجموع شرط‌ها) برای رتبه‌بندی و برترین‌ها
    try { $db->exec("ALTER TABLE users ADD COLUMN total_wagered INTEGER DEFAULT 0"); } catch (Exception $e) {}
    // ★ ستون نشان‌دهنده پاداش دعوت داده شده یا نه
    try { $db->exec("ALTER TABLE users ADD COLUMN referral_rewarded INTEGER DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'fa'"); } catch (Exception $e) {}
    // ★ ستون‌های روش برداشت (روش انتخاب‌شده + یوزرنیم برای روش‌های غیر پست‌لینک)
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN withdraw_method TEXT DEFAULT 'post_link'"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE charge_requests ADD COLUMN withdraw_username TEXT DEFAULT ''"); } catch (Exception $e) {}

    // ===== جدول روش‌های برداشت قابل تنظیم توسط ادمین =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS withdraw_methods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL DEFAULT 'username',
        min_stars INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    // ===== جدول اتاق‌های انتظار بازی دوز ۵×۵ (matchmaking) =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS ttt_rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        creator_id INTEGER NOT NULL,
        wager INTEGER NOT NULL,
        status TEXT DEFAULT 'waiting',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    // ===== جدول بازی‌های فعال دوز ۵×۵ =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS ttt_games (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_id INTEGER NOT NULL,
        player1_id INTEGER NOT NULL,
        player2_id INTEGER NOT NULL,
        wager_total INTEGER NOT NULL,
         board TEXT DEFAULT '0000000000000000000000000',  
        current_turn INTEGER DEFAULT 1,
        winner INTEGER DEFAULT 0,
        status TEXT DEFAULT 'playing',
        last_move_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    // ===== ★ جدول مسابقات آرنا (یک مسابقه مشترک برای همه) =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS arena_match (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        status TEXT DEFAULT 'countdown',
        seed INTEGER NOT NULL,
        winner_id INTEGER DEFAULT 0,
        ball_final_x REAL DEFAULT 0,
        ball_final_y REAL DEFAULT 0,
        round_num INTEGER DEFAULT 1,
        countdown_started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        playing_started_at DATETIME,
        finished_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}
    // ★ ستون‌های جدید برای دیتابیس‌های قدیمی
    try { $db->exec("ALTER TABLE arena_match ADD COLUMN ball_final_x REAL DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE arena_match ADD COLUMN ball_final_y REAL DEFAULT 0"); } catch (Exception $e) {}

    // ===== ★ جدول شرط‌های آرنا =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS arena_bets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER NOT NULL,
        telegram_id INTEGER NOT NULL,
        bet INTEGER NOT NULL,
        color_index INTEGER NOT NULL DEFAULT 0,
        name TEXT DEFAULT '',
        joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(match_id, telegram_id)
    )"); } catch (Exception $e) {}

    // ===== ★ جدول مسابقات انفجار (یک مسابقه مشترک برای همه کاربران) =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS crash_match (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        status TEXT DEFAULT 'countdown',
        seed INTEGER NOT NULL,
        crash_point REAL NOT NULL,
        round_num INTEGER DEFAULT 1,
        countdown_started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        running_started_at DATETIME,
        finished_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    // ===== ★ جدول شرط‌های انفجار =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS crash_bets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER NOT NULL,
        telegram_id INTEGER NOT NULL,
        bet INTEGER NOT NULL,
        name TEXT DEFAULT '',
        cashed_out_at REAL DEFAULT 0,
        cashed_out_profit REAL DEFAULT 0,
        joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(match_id, telegram_id)
    )"); } catch (Exception $e) {}

    // ★ ایندکس‌های کارایی برای جداول انفجار (polling سریع‌تر)
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_crash_match_status ON crash_match(status, id DESC)"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_crash_bets_match ON crash_bets(match_id)"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_crash_bets_match_user ON crash_bets(match_id, telegram_id)"); } catch (Exception $e) {}

    // ===== ★ جدول مسابقات گرم یا سرد چندنفره =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS hotcold_match (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        status TEXT DEFAULT 'countdown',
        seed INTEGER NOT NULL,
        winner_team TEXT DEFAULT '',
        round_num INTEGER DEFAULT 1,
        countdown_started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        playing_started_at DATETIME,
        finished_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}

    // ===== ★ جدول شرط‌های گرم یا سرد =====
    // team: 'hot' یا 'cold' — تیم انتخاب‌شده توسط کاربر
    try { $db->exec("CREATE TABLE IF NOT EXISTS hotcold_bets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER NOT NULL,
        telegram_id INTEGER NOT NULL,
        bet INTEGER NOT NULL,
        team TEXT NOT NULL DEFAULT 'hot',
        name TEXT DEFAULT '',
        joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(match_id, telegram_id)
    )"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_hotcold_bets_match ON hotcold_bets(match_id)"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_hotcold_match_status ON hotcold_match(status, id DESC)"); } catch (Exception $e) {}
    // ★ ستون ball_final_x برای ذخیره موقعیت نهایی توپ (درصد 0-100)
    try { $db->exec("ALTER TABLE hotcold_match ADD COLUMN ball_final_x REAL DEFAULT 0"); } catch (Exception $e) {}

    // ===== جدول تعریف تسک‌ها =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        target TEXT NOT NULL,
        title TEXT NOT NULL,
        reward INTEGER NOT NULL,
        max_claims INTEGER DEFAULT 0,
        claims_count INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}
    // ★ ستون‌های جدید برای جداول قدیمی
    try { $db->exec("ALTER TABLE tasks ADD COLUMN max_claims INTEGER DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE tasks ADD COLUMN claims_count INTEGER DEFAULT 0"); } catch (Exception $e) {}
    // ★ ستون is_manual: تسک‌های دستی هرگز به‌صورت خودکار حذف نمی‌شوند
    try { $db->exec("ALTER TABLE tasks ADD COLUMN is_manual INTEGER DEFAULT 0"); } catch (Exception $e) {}

    // ===== جدول تسک‌های انجام‌شده توسط کاربران =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS user_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL,
        task_id INTEGER NOT NULL,
        completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(telegram_id, task_id)
    )"); } catch (Exception $e) {}

    // ===== جدول تنظیمات ربات =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS bot_settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    )"); } catch (Exception $e) {}
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('welcome_bonus', '0')"); } catch (Exception $e) {}
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('stars_to_points', '1')"); } catch (Exception $e) {}
    // ★ مهاجرت: به‌روزرسانی مقادیر قدیمی 500 به 1 (نرخ تبدیل حذف شده، سیستم 1:1 است)
    try { $db->exec("UPDATE bot_settings SET value='1' WHERE key='stars_to_points' AND CAST(value AS INTEGER) != 1"); } catch (Exception $e) {}
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('min_stars_deposit', '5')"); } catch (Exception $e) {}
    // ★ حداقل برداشت به 50 استارز تغییر یافت
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('min_stars_withdraw', '50')"); } catch (Exception $e) {}
    try { $db->exec("UPDATE bot_settings SET value='5' WHERE key='min_stars_deposit' AND CAST(value AS INTEGER) < 5"); } catch (Exception $e) {}
    // ★ مهاجرت: حداقل برداشت قدیمی 5 به 50 ارتقا یافت
    try { $db->exec("UPDATE bot_settings SET value='50' WHERE key='min_stars_withdraw' AND CAST(value AS INTEGER) < 50"); } catch (Exception $e) {}
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('deposit_bonus_percent', '0')"); } catch (Exception $e) {}
    // ★★★ تنظیمات سیستم دعوت دوگانه ★★★
    // referral_mode: 'commission' (کمیسیون از واریز) یا 'per_invite' (هدیه ستاره‌ای به ازای هر دعوت)
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('referral_mode', 'commission')"); } catch (Exception $e) {}
    // referral_per_invite_stars: تعداد ستاره هدیه به ازای هر دعوت موفق (در حالت per_invite)
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('referral_per_invite_stars', '1')"); } catch (Exception $e) {}
    // referral_commission_percent: درصد کمیسیون از واریز دوست (در حالت commission)
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('referral_commission_percent', '10')"); } catch (Exception $e) {}
    // ★ مهاجرت: اگر referral_commission_percent خالی است، از ثابت قدیمی 10 استفاده کن
    try { $db->exec("UPDATE bot_settings SET value='10' WHERE key='referral_commission_percent' AND (value IS NULL OR value='' OR CAST(value AS INTEGER) < 0)"); } catch (Exception $e) {}
    // ★ ستون locked_balance: موجودی قفل‌شده از کدهای هدیه/پاداش/کمیسیون (قبل از بازی کردن قابل برداشت نیست)
    try { $db->exec("ALTER TABLE users ADD COLUMN locked_balance REAL DEFAULT 0"); } catch (Exception $e) {}
    // ★ ستون is_admin: ادمین‌های قابل تنظیم (در کنار ADMIN_ID ثابت)
    try { $db->exec("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0"); } catch (Exception $e) {}
    // ★ ستون risk_level: سطح ریسک کاربر (0=عادی، 1=تحت نظارت، 2=پرخطر، 3=مسدود خودکار)
    try { $db->exec("ALTER TABLE users ADD COLUMN risk_level INTEGER DEFAULT 0"); } catch (Exception $e) {}
    // ★ ستون‌های ضد تقلب: شمارش بازی‌های سریع و زمان آخرین بازی
    try { $db->exec("ALTER TABLE users ADD COLUMN last_game_at DATETIME"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE users ADD COLUMN games_last_hour INTEGER DEFAULT 0"); } catch (Exception $e) {}
    try { $db->exec("ALTER TABLE users ADD COLUMN last_hour_reset DATETIME DEFAULT CURRENT_TIMESTAMP"); } catch (Exception $e) {}

    // ===== ★ جدول کنترل ریسک — ثبت تخلفات و هشدارها =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS risk_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL,
        event_type TEXT NOT NULL,
        severity TEXT DEFAULT 'low',
        description TEXT DEFAULT '',
        auto_detected INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_risk_events_user ON risk_events(telegram_id, id DESC)"); } catch (Exception $e) {}

    // ★ Backfill یک‌باره: محاسبه total_wagered برای کاربران قدیمی
    try {
        $wageredBackfilled = $db->query("SELECT value FROM bot_settings WHERE key='wagered_backfilled'")->fetchColumn();
        if (!$wageredBackfilled) {
            $db->exec("UPDATE users SET total_wagered = COALESCE((
                SELECT SUM(amount) FROM transactions
                WHERE type IN ('win','loss','ttt_win') AND telegram_id = users.telegram_id
            ), 0) WHERE (total_wagered IS NULL OR total_wagered = 0)");
            $db->exec("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('wagered_backfilled', '1')");
        }
    } catch (Exception $e) {}

    // ===== ★ جدول قرعه‌کشی‌ها (Lottery) =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS lotteries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        ticket_count INTEGER NOT NULL,
        tickets_sold INTEGER DEFAULT 0,
        prize_stars INTEGER NOT NULL,
        draw_after_hours INTEGER NOT NULL,
        status TEXT DEFAULT 'active',
        winner_ticket_id INTEGER DEFAULT 0,
        winner_user_id INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        draw_at DATETIME
    )"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_lotteries_status ON lotteries(status, id DESC)"); } catch (Exception $e) {}

    // ===== ★ جدول بلیت‌های قرعه‌کشی =====
    try { $db->exec("CREATE TABLE IF NOT EXISTS lottery_tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lottery_id INTEGER NOT NULL,
        telegram_id INTEGER NOT NULL,
        ticket_number INTEGER NOT NULL,
        purchased_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(lottery_id, ticket_number)
    )"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_lottery_tickets_lottery ON lottery_tickets(lottery_id)"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_lottery_tickets_user ON lottery_tickets(telegram_id)"); } catch (Exception $e) {}

    // ===== ★★★ جدول پاداش نام پروفایل (Profile Username Reward) ★★★
    // کاربر یوزرنیم ربات را در نام نمایشی تلگرام خود قرار می‌دهد
    // هر ۲۴ ساعت یک‌بار می‌تواند ۵ استارز پاداش دریافت کند
    try { $db->exec("CREATE TABLE IF NOT EXISTS profile_username_claims (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL UNIQUE,
        last_claim_at DATETIME,
        claim_count INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_profile_username_claims_user ON profile_username_claims(telegram_id)"); } catch (Exception $e) {}
    // ★ تنظیمات پاداش نام پروفایل
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('profile_username_reward_stars', '5')"); } catch (Exception $e) {}
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('profile_username_cooldown_hours', '24')"); } catch (Exception $e) {}
    try { $db->exec("INSERT OR IGNORE INTO bot_settings (key, value) VALUES ('profile_username_enabled', '1')"); } catch (Exception $e) {}

    // ★★★ جدول بنرهای تبلیغاتی (Ad Banners) ★★★
    // بنرها در بالای صفحه بازی‌ها نمایش داده می‌شوند
    // ادمین از پنل مدیریت تلگرامی عکس + لینک اضافه می‌کند
    // اگر ۲+ بنر فعال باشد، هر ۳ ثانیه یکی نمایش داده می‌شود (در game.php)
    try { $db->exec("CREATE TABLE IF NOT EXISTS banners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image_url TEXT NOT NULL,
        link_url TEXT NOT NULL,
        sort_order INTEGER DEFAULT 0,
        active INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )"); } catch (Exception $e) {}
    try { $db->exec("CREATE INDEX IF NOT EXISTS idx_banners_active ON banners(active, sort_order)"); } catch (Exception $e) {}

} catch (Exception $e) {
    // ★ اگر خود PDO نساخته شد (مثلاً افزونه نصب نیست یا پوشه قابل‌نوشتن نیست)
    //   یک پاسخ JSON مفید برگردان تا 500 خام نمایش داده نشود
    if (isset($_GET['action'])) {
        jsonOut(['ok' => false, 'error' => 'db_connection_failed', 'message' => $e->getMessage()], 500);
    }
    echo json_encode(['ok' => false, 'error' => 'db_connection_failed']);
    exit;
}

// ========== هندلر API (مینی اپ) ==========
if (isset($_GET['action'])) {
    handleApi();
    exit;
}

// ========== وب‌هوک ربات ==========
$input = json_decode(file_get_contents('php://input'), true);
if (!$input) { echo json_encode(['ok' => true]); exit; }

// ترتیب مهم: pre_checkout قبل از message
if (isset($input['pre_checkout_query'])) {
    handlePreCheckout($input['pre_checkout_query']);
} elseif (isset($input['callback_query'])) {
    handleCallback($input['callback_query']);
} elseif (isset($input['message'])) {
    handleMessage($input['message']);
}
echo json_encode(['ok' => true]);
exit;


// ================================================================
//                          توابع کمکی
// ================================================================

function apiRequest($method, $params = []) {
    $url = 'https://api.telegram.org/bot' . BOT_TOKEN . '/' . $method;
    $ch = curl_init();
    curl_setopt_array($ch, [
        CURLOPT_URL => $url,
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => json_encode($params),
        CURLOPT_HTTPHEADER => ['Content-Type: application/json'],
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 10,
    ]);
    $result = curl_exec($ch);
    $err = curl_error($ch);
    curl_close($ch);
    if ($err) return ['ok' => false, 'description' => $err];
    return json_decode($result, true);
}

// ★ ارسال فایل (Document) به چت تلگرام — برای خروجی TXT تاریخچه کاربر
function sendDocument($chat_id, $file_path, $caption = '', $reply_markup = null) {
    $url = 'https://api.telegram.org/bot' . BOT_TOKEN . '/sendDocument';
    $post_fields = [
        'chat_id' => $chat_id,
        'document' => new CURLFile($file_path),
    ];
    if ($caption !== '') $post_fields['caption'] = $caption;
    if ($reply_markup) $post_fields['reply_markup'] = is_string($reply_markup) ? $reply_markup : json_encode($reply_markup);
    $ch = curl_init();
    curl_setopt_array($ch, [
        CURLOPT_URL => $url,
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => $post_fields,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 30,
    ]);
    $result = curl_exec($ch);
    $err = curl_error($ch);
    curl_close($ch);
    if ($err) return ['ok' => false, 'description' => $err];
    return json_decode($result, true);
}

function sendMessage($chat_id, $text, $reply_markup = null) {
    $params = [
        'chat_id' => $chat_id,
        'text' => $text,
        'parse_mode' => 'HTML',
        'disable_web_page_preview' => true,
    ];
    if ($reply_markup) $params['reply_markup'] = $reply_markup;
    return apiRequest('sendMessage', $params);
}

function editMsg($chat_id, $msg_id, $text, $reply_markup = null) {
    $params = [
        'chat_id' => $chat_id,
        'message_id' => $msg_id,
        'text' => $text,
        'parse_mode' => 'HTML',
        'disable_web_page_preview' => true,
    ];
    if ($reply_markup) $params['reply_markup'] = $reply_markup;
    return apiRequest('editMessageText', $params);
}

function answerCB($cb_id, $text = '', $alert = false) {
    return apiRequest('answerCallbackQuery', [
        'callback_query_id' => $cb_id,
        'text' => $text,
        'show_alert' => $alert,
    ]);
}

function ensureUser($tid, $username = '', $fname = '', $lname = '', $photoUrl = '') {
    global $db;
    // ★ Retry برای جلوگیری از database is locked
    $maxRetries = 3;
    for ($retry = 0; $retry < $maxRetries; $retry++) {
        try {
            $stmt = $db->prepare("SELECT * FROM users WHERE telegram_id = ?");
            $stmt->execute([$tid]);
            $user = $stmt->fetch(PDO::FETCH_ASSOC);

            if ($user) {
                // ★ به‌روزرسانی اطلاعات کاربر موجود، شامل عکس پروفایل
                // اگر photoUrl جدید داده شد، ذخیره کن؛ در غیر این‌صورت مقدار قبلی را حفظ کن
                if (!empty($photoUrl)) {
                    $db->prepare("UPDATE users SET username=?, first_name=?, last_name=?, photo_url=? WHERE telegram_id=?")
                        ->execute([$username, $fname, $lname, $photoUrl, $tid]);
                } else {
                    $db->prepare("UPDATE users SET username=?, first_name=?, last_name=? WHERE telegram_id=?")
                        ->execute([$username, $fname, $lname, $tid]);
                }
                $stmt->execute([$tid]);
                return $stmt->fetch(PDO::FETCH_ASSOC);
            }

            $ref_code = (string)$tid;
            $bonus = (float)$db->query("SELECT value FROM bot_settings WHERE key='welcome_bonus'")->fetchColumn();
            if ($bonus < 0) $bonus = 0;
            $db->prepare("INSERT INTO users (telegram_id,username,first_name,last_name,ref_code,balance,locked_balance,photo_url) VALUES (?,?,?,?,?,?,?,?)")
                ->execute([$tid, $username, $fname, $lname, $ref_code, $bonus, $bonus, $photoUrl]);
            if ($bonus > 0) {
                $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'bonus','شارژ اولیه (قفل‌شده — باید بازی شود)')")
                    ->execute([$tid, $bonus]);
            }

            $stmt->execute([$tid]);
            return $stmt->fetch(PDO::FETCH_ASSOC);
        } catch (PDOException $e) {
            $msg = $e->getMessage();
            if (strpos($msg, 'database is locked') !== false && $retry < $maxRetries - 1) {
                usleep(rand(30000, 80000));
                continue;
            }
            throw $e;
        }
    }
    return null;
}

function fmt($n) {
    $n = round((float)$n, 2);
    if ($n == floor($n)) return number_format((int)$n);
    return number_format($n, 2, '.', ',');
}

function isUserBlocked($tid) {
    global $db;
    $s = $db->prepare("SELECT is_blocked FROM users WHERE telegram_id=?");
    $s->execute([$tid]);
    $r = $s->fetchColumn();
    return ($r && (int)$r === 1);
}

// ★ بررسی ادمین بودن کاربر (ثابت ADMIN_ID یا ستون is_admin در دیتابیس)
function isAdminCheck($tid) {
    if (defined('ADMIN_ID') && ADMIN_ID && (int)$tid === (int)ADMIN_ID) return true;
    global $db;
    try {
        $s = $db->prepare("SELECT is_admin FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $r = $s->fetchColumn();
        return ($r && (int)$r === 1);
    } catch (Exception $e) {
        return false;
    }
}

// ★ دریافت موجودی قابل برداشت (موجودی کل - موجودی قفل‌شده)
function getWithdrawableBalance($tid) {
    global $db;
    try {
        $s = $db->prepare("SELECT balance, locked_balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $row = $s->fetch(PDO::FETCH_ASSOC);
        if (!$row) return 0;
        $balance = (float)($row['balance'] ?? 0);
        $locked = (float)($row['locked_balance'] ?? 0);
        return max(0, $balance - $locked);
    } catch (Exception $e) {
        return 0;
    }
}

// ★ کاهش موجودی قفل‌شده هنگام بازی — هر شرط به اندازه مبلغ شرط قفل را باز می‌کند
function reduceLockedBalance($tid, $betAmount) {
    global $db;
    try {
        $s = $db->prepare("SELECT locked_balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $locked = (float)$s->fetchColumn();
        if ($locked <= 0) return;
        $reduce = min($locked, $betAmount);
        $db->prepare("UPDATE users SET locked_balance = locked_balance - ? WHERE telegram_id=? AND locked_balance > 0")
            ->execute([$reduce, $tid]);
    } catch (Exception $e) {}
}

// ★ ثبت رویداد ریسک/تخلف
function logRiskEvent($tid, $eventType, $severity, $description, $autoDetected = 1) {
    global $db;
    try {
        $db->prepare("INSERT INTO risk_events (telegram_id, event_type, severity, description, auto_detected) VALUES (?, ?, ?, ?, ?)")
            ->execute([$tid, $eventType, $severity, $description, $autoDetected]);
    } catch (Exception $e) {}
}

// ★ بررسی ضد تقلب: نرخ بازی بیش از حد، الگوهای مشکوک
// خروجی: ['ok' => true] یا ['ok' => false, 'error' => '...']
function checkAntiCheat($tid, $betAmount, $gameType) {
    global $db;
    // ادمین‌ها از بررسی معافند
    if (isAdminCheck($tid)) return ['ok' => true];

    try {
        $s = $db->prepare("SELECT risk_level, games_last_hour, last_hour_reset, last_game_at FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $u = $s->fetch(PDO::FETCH_ASSOC);
        if (!$u) return ['ok' => true]; // کاربر پیدا نشد → اجازه بده (جای دیگه هندل میشه)

        $riskLevel = (int)($u['risk_level'] ?? 0);
        // اگر risk_level = 3 → مسدود خودکار
        if ($riskLevel >= 3) {
            return ['ok' => false, 'error' => 'account_suspended', 'message' => 'حساب شما به‌دلیل فعالیت مشکوک به‌صورت خودکار مسدود شده است. به پشتیبانی مراجعه کنید.'];
        }

        // ★ بررسی نرخ بازی: بیش از 60 بازی در ساعت = مشکوک
        $gamesLastHour = (int)($u['games_last_hour'] ?? 0);
        $lastHourReset = $u['last_hour_reset'];
        $now = time();
        $resetTs = $lastHourReset ? strtotime($lastHourReset) : 0;
        if ($resetTs && ($now - $resetTs) > 3600) {
            // ریست شمارنده ساعت
            $db->prepare("UPDATE users SET games_last_hour=0, last_hour_reset=CURRENT_TIMESTAMP WHERE telegram_id=?")->execute([$tid]);
            $gamesLastHour = 0;
        }
        if ($gamesLastHour >= 120) {
            // نرخ مشکوک → ثبت رویداد و افزایش risk_level
            logRiskEvent($tid, 'excessive_play_rate', 'high', "بیش از 120 بازی در یک ساعت ($gamesLastHour بازی)", 1);
            $newRisk = min(3, $riskLevel + 1);
            $db->prepare("UPDATE users SET risk_level=? WHERE telegram_id=?")->execute([$newRisk, $tid]);
            if ($newRisk >= 3) {
                $db->prepare("UPDATE users SET is_blocked=1 WHERE telegram_id=?")->execute([$tid]);
                return ['ok' => false, 'error' => 'account_suspended', 'message' => 'حساب شما به‌دلیل فعالیت مشکوک (نرخ بازی بیش از حد) به‌صورت خودکار مسدود شد.'];
            }
            return ['ok' => false, 'error' => 'rate_limited', 'message' => 'نرخ بازی شما بیش از حد مجاز است. کمی صبر کنید و دوباره تلاش کنید.'];
        }

        // ★ ثبت زمان آخرین بازی و افزایش شمارنده
        $db->prepare("UPDATE users SET last_game_at=CURRENT_TIMESTAMP, games_last_hour=games_last_hour+1 WHERE telegram_id=?")
            ->execute([$tid]);

        return ['ok' => true];
    } catch (Exception $e) {
        return ['ok' => true]; // در صورت خطا، اجازه بده
    }
}

// ★ دریافت زبان کاربر ('fa' یا 'en') — پیش‌فرض 'fa'
function getUserLang($tid) {
    global $db;
    if (!$tid) return 'fa';
    try {
        $s = $db->prepare("SELECT lang FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $lang = $s->fetchColumn();
        $lang = trim((string)$lang);
        if (!in_array($lang, ['fa', 'en'], true)) $lang = 'fa';
        return $lang;
    } catch (Exception $e) {
        return 'fa';
    }
}

// ★ ترجمه پیام — بر اساس زبان کاربر، متن فارسی یا انگلیسی برمی‌گرداند
//   استفاده: tMsg($tid, 'متن فارسی', 'English text')
function tMsg($tid, $fa, $en) {
    $lang = getUserLang($tid);
    return ($lang === 'en') ? $en : $fa;
}

// ★ نام نمایشی کاربر — اول نام، سپس یوزرنیم، در نهایت fallback بر اساس زبان
// ★ نام نمایشی کاربر — اول display_name سفارشی، سپس first_name، در نهایت fallback
function getUserDisplayName($tid, $userData, $lang = null) {
    if ($lang === null) $lang = getUserLang($tid);
    // ★ اول display_name سفارشی کاربر
    $displayName = $userData['display_name'] ?? '';
    if (!empty($displayName)) return $displayName;
    $first = $userData['first_name'] ?? '';
    $username = $userData['username'] ?? '';
    if (!empty($first)) return $first;
    if (!empty($username)) return $username;
    return ($lang === 'en') ? ('User ' . $tid) : ('کاربر ' . $tid);
}

// ===== توابع تنظیمات استارز =====
function getStarsToPoints() {
    global $db;
    $r = $db->query("SELECT value FROM bot_settings WHERE key='stars_to_points'")->fetchColumn();
    $v = (int)$r;
    return $v > 0 ? $v : 1;
}

function getMinStarsDeposit() {
    global $db;
    $r = $db->query("SELECT value FROM bot_settings WHERE key='min_stars_deposit'")->fetchColumn();
    $v = (int)$r;
    return $v > 0 ? $v : 1;
}

function getMinStarsWithdraw() {
    global $db;
    $r = $db->query("SELECT value FROM bot_settings WHERE key='min_stars_withdraw'")->fetchColumn();
    $v = (int)$r;
    return $v > 0 ? $v : 1;
}

// ================================================================
//  ★★★ توابع کمکی سیستم دعوت دوگانه ★★★
//  دو روش پاداش دعوت:
//    1. commission: درصدی از واریز دوست دعوت‌شده
//    2. per_invite: هدیه ستاره‌ای ثابت به ازای هر دعوت موفق
//  فقط یک روش همزمان فعال است.
//  شرط اعتبار دعوت: کاربر دعوت‌شده باید در کانال‌های اجباری عضو شده باشد.
//  ستاره‌های دریافتی از دعوت به locked_balance اضافه می‌شوند (قابل برداشت نیستند،
//  فقط با بازی کردن آزاد می‌شوند — مشابه کدهای هدیه).
// ================================================================

// ★ دریافت روش فعال دعوت: 'commission' یا 'per_invite'
function getReferralMode() {
    global $db;
    try {
        $r = $db->query("SELECT value FROM bot_settings WHERE key='referral_mode'")->fetchColumn();
        $v = trim((string)$r);
        if ($v === 'per_invite') return 'per_invite';
        return 'commission';
    } catch (Exception $e) {
        return 'commission';
    }
}

// ★ دریافت تعداد ستاره هدیه به ازای هر دعوت (در حالت per_invite)
function getReferralPerInviteStars() {
    global $db;
    try {
        $r = $db->query("SELECT value FROM bot_settings WHERE key='referral_per_invite_stars'")->fetchColumn();
        $v = (int)$r;
        return $v > 0 ? $v : 1;
    } catch (Exception $e) {
        return 1;
    }
}

// ★ دریافت درصد کمیسیون از واریز دوست (در حالت commission)
function getReferralCommissionPercent() {
    global $db;
    try {
        $r = $db->query("SELECT value FROM bot_settings WHERE key='referral_commission_percent'")->fetchColumn();
        $v = (int)$r;
        return $v > 0 ? $v : 10;
    } catch (Exception $e) {
        return 10;
    }
}

// ===== تابع محاسبه قفل برداشت =====
// منطق:
//   - ادمین (ADMIN_ID): همیشه آزاد، بدون محدودیت
//   - کاربر عادی:
//       • اگر هیچ واریزی ثبت نشده → قفل با دلیل no_deposit
//         (کاربر باید حداقل یک بار واریز کرده باشد تا برداشت فعال شود)
//       • اگر آخرین واریز کمتر از ۲۴ ساعت پیش بوده → قفل با شمارش معکوس (cooldown)
//       • در غیر این صورت → آزاد
// خروجی:
//   ['locked' => false]                                       → آزاد
//   ['locked' => true, 'reason' => 'no_deposit']              → باید اول واریز کنه
//   ['locked' => true, 'seconds_left' => N, 'last_deposit' => '...', 'reason' => 'cooldown']


function checkWithdrawLock($tid) {
    global $db;
    // ★ ادمین از هرگونه محدودیت معاف است
    if (defined('ADMIN_ID') && ADMIN_ID && (int)$tid === (int)ADMIN_ID) {
        return ['locked' => false, 'is_admin' => true];
    }
    $s = $db->prepare("SELECT last_deposit_at, first_deposit_at FROM users WHERE telegram_id=?");
    $s->execute([$tid]);
    $row = $s->fetch(PDO::FETCH_ASSOC);
    if (!$row) return ['locked' => false]; // کاربر وجود نداره → جلوگیری در جای دیگه
    $lastDep = $row['last_deposit_at'] ?? null;
    // ★ اگه هیچ واریزی ثبت نشده → قفل با دلیل no_deposit
    // کاربر باید حداقل یک بار واریز کرده باشد تا برداشت فعال شود
    if (empty($lastDep)) {
        return [
            'locked'       => true,
            'seconds_left' => 0,
            'last_deposit' => null,
            'reason'       => 'no_deposit',
        ];
    }
    $lastTs = strtotime($lastDep);
    if ($lastTs === false) return ['locked' => false];
    $lockSeconds = WITHDRAW_LOCK_HOURS * 3600;
    $elapsed = time() - $lastTs;
    if ($elapsed < $lockSeconds) {
        return [
            'locked'       => true,
            'seconds_left' => $lockSeconds - $elapsed,
            'last_deposit' => $lastDep,
            'reason'       => 'cooldown',
        ];
    }
    return ['locked' => false, 'last_deposit' => $lastDep];
}

// قالب‌بندی زمان باقی‌مانده به صورت خوانا (فارسی)
function formatRemainingTime($seconds) {
    if ($seconds <= 0) return '—';
    $hours = floor($seconds / 3600);
    $minutes = floor(($seconds % 3600) / 60);
    $secs = $seconds % 60;
    if ($hours > 0) {
        return $hours . ' ساعت و ' . $minutes . ' دقیقه';
    }
    if ($minutes > 0) {
        return $minutes . ' دقیقه و ' . $secs . ' ثانیه';
    }
    return $secs . ' ثانیه';
}

// ===== توابع کانال‌های اجباری =====
function getRequiredChannels() {
    global $db;
    $rows = $db->query("SELECT * FROM required_channels WHERE is_active=1 ORDER BY id ASC");
    return $rows->fetchAll(PDO::FETCH_ASSOC);
}

function checkChannelMembership($user_id, $channel_username) {
    $username = ltrim($channel_username, '@');
    $res = apiRequest('getChatMember', [
        'chat_id' => '@' . $username,
        'user_id' => $user_id,
    ]);
    if (!$res['ok']) return false;
    $status = $res['result']['status'] ?? 'left';
    if (in_array($status, ['creator', 'administrator', 'member'], true)) {
        return $res['result'];
    }
    return false;
}

function checkAllRequiredChannels($user_id) {
    $channels = getRequiredChannels();
    $missing = [];
    foreach ($channels as $ch) {
        if (!checkChannelMembership($user_id, $ch['channel_username'])) {
            $missing[] = $ch;
        }
    }
    return [
        'all_joined' => empty($missing),
        'missing'    => $missing,
        'channels'   => $channels,
    ];
}

function channelsKB($channels) {
    $rows = [];
    foreach ($channels as $ch) {
        $username = ltrim($ch['channel_username'], '@');
        $title = !empty($ch['channel_title']) ? $ch['channel_title'] : '@' . $username;
        $rows[] = [[
            'text' => '📢 عضویت در ' . $title,
            'url'  => 'https://t.me/' . $username,
        ]];
    }
    $rows[] = [['text' => '✅ عضو شدم — بررسی مجدد', 'callback_data' => 'check_channels']];
    return json_encode(['inline_keyboard' => $rows], JSON_UNESCAPED_UNICODE);
}

function hasRequiredChannels() {
    global $db;
    $c = $db->query("SELECT COUNT(*) FROM required_channels WHERE is_active=1")->fetchColumn();
    return ((int)$c) > 0;
}

// ★ کیبورد ساده شده — فقط «شروع بازی»
function startKB() {
    return json_encode([
        'inline_keyboard' => [
            [
                [
                    'text' => '🎮 شروع بازی',
                    'web_app' => ['url' => WEBAPP_URL],
                ]
            ]
        ]
    ], JSON_UNESCAPED_UNICODE);
}

function adminKB() {
    return json_encode(['inline_keyboard' => [
        [['text' => '📊 آمار کلی', 'callback_data' => 'admin_stats']],
        [['text' => '🔍 استعلام کاربر', 'callback_data' => 'admin_search']],
        [['text' => '📜 استعلام تاریخچه بازی', 'callback_data' => 'admin_history']],
        [['text' => '🏆 ۱۰ کاربر برتر', 'callback_data' => 'admin_top10']],
        [['text' => '📢 ارسال پیام همگانی', 'callback_data' => 'admin_broadcast']],
        [['text' => '📥 درخواست‌های واریز', 'callback_data' => 'admin_pending']],
        [['text' => '📤 درخواست‌های برداشت', 'callback_data' => 'admin_withdrawals']],
  [['text' => '🎁 مدیریت کدهای هدیه', 'callback_data' => 'admin_gift_codes']],
        [['text' => '👥 مدیریت دعوت‌ها', 'callback_data' => 'admin_referral']],
        [['text' => '💰 تنظیم بونوس خوش‌آمدگویی', 'callback_data' => 'admin_set_bonus']],
        [['text' => '⭐ نرخ تبدیل (غیرفعال)', 'callback_data' => 'admin_set_stars_rate']],
        [['text' => '🚪 مدیریت کانال‌های اجباری', 'callback_data' => 'admin_channels']],
        [['text' => '📝 مدیریت تسک‌ها', 'callback_data' => 'admin_tasks']],
        [['text' => '📤 مدیریت روش‌های برداشت', 'callback_data' => 'admin_withdraw_methods']],
        [['text' => '💎 پاداش درصدی واریز', 'callback_data' => 'admin_deposit_bonus']],
        [['text' => '🎲 مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']],
        [['text' => '📢 مدیریت بنرهای تبلیغاتی', 'callback_data' => 'admin_banners']],
        [['text' => '🛡 کنترل ریسک و ضد تقلب', 'callback_data' => 'admin_risk_control']],
        [['text' => '🗑 صفر کردن موجودی همه کاربران', 'callback_data' => 'admin_reset_all_balances']],
        [['text' => '🏆 ریست برترین‌ها (گردش مالی)', 'callback_data' => 'admin_reset_leaderboard']],
        [['text' => '🔙 بازگشت به منوی اصلی', 'callback_data' => 'back']],
    ]]);
}
function adminRenderGiftCodesList($chat_id, $msg_id, $cb_id) {
    global $db;
    $codes = $db->query("SELECT * FROM gift_codes ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
    $txt = "🎁 <b>مدیریت کدهای هدیه</b>\n\n";
    if (empty($codes)) {
        $txt .= "📭 هیچ کدی ثبت نشده است.\n\n💡 برای ساخت کد جدید، روی دکمه زیر بزنید.";
    } else {
        $txt .= "📋 <b>کدهای موجود:</b>\n\n";
        foreach ($codes as $c) {
            $status = $c['is_active'] ? '🟢' : '🔴';
            $maxU = (int)$c['max_uses'];
            $usesC = (int)$c['uses_count'];
            $limitText = $maxU > 0 ? "$usesC/$maxU نفر" : "$usesC نفر (نامحدود)";
            $txt .= "$status <code>" . htmlspecialchars($c['code']) . "</code>\n";
            $txt .= "   💰 مبلغ: " . fmt($c['amount']) . " استارز\n";
            $txt .= "   👥 استفاده‌شده: $limitText\n";
            $txt .= "──────────────\n";
        }
    }
    $kbRows = [];
    foreach ($codes as $c) {
        $status = $c['is_active'] ? '🟢' : '🔴';
        $usesC = (int)$c['uses_count'];
        $maxU = (int)$c['max_uses'];
        $limitShort = $maxU > 0 ? "$usesC/$maxU" : "$usesC/∞";
        $btnText = $status . " " . $c['code'] . " ($limitShort)";
        $row = [['text' => $btnText, 'callback_data' => 'admin_gift_toggle_' . $c['id']]];
        $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_gift_delete_' . $c['id']];
        $kbRows[] = $row;
    }
    $kbRows[] = [['text' => '➕ ساخت کد جدید', 'callback_data' => 'admin_gift_create']];
    $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
    $kb = json_encode(['inline_keyboard' => $kbRows]);
    if ($cb_id !== null) {
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
    } else {
        editMsg($chat_id, $msg_id, $txt, $kb);
    }
}
// ★ تابع کمکی: رندر لیست تسک‌ها برای پنل ادمین
function adminRenderTasksList($chat_id, $msg_id, $cb_id) {
    global $db;
    $tasks = $db->query("SELECT * FROM tasks ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
    $txt = "📝 <b>مدیریت تسک‌ها</b>\n\n";
    if (empty($tasks)) {
        $txt .= "📭 هیچ تسکی ثبت نشده است.\n\n";
        $txt .= "💡 برای افزودن تسک جدید، روی دکمه زیر بزنید.\n";
        $txt .= "ℹ️ تسک‌های عضویت در کانال‌های اجباری به‌صورت خودکار با پاداش ۵۰ استارز ساخته می‌شوند.";
    } else {
        $txt .= "📋 <b>تسک‌های موجود:</b>\n\n";
        foreach ($tasks as $t) {
            $status = $t['is_active'] ? '🟢' : '🔴';
            $maxC = (int)$t['max_claims'];
            $claimsC = (int)$t['claims_count'];
            $limitText = $maxC > 0 ? " | دریافت: $claimsC/$maxC" : ' | نامحدود';
            $txt .= "$status <b>#{$t['id']}</b> — " . htmlspecialchars($t['title']) . "\n";
            $txt .= "   📢 <code>" . htmlspecialchars($t['target']) . "</code>\n";
            $txt .= "   💰 پاداش: " . fmt($t['reward']) . " استارز$limitText\n";
            $txt .= "──────────────\n";
        }
    }
    $kbRows = [];
    // هر تسک یک ردیف دکمه‌های مدیریت
    foreach ($tasks as $t) {
        $status = $t['is_active'] ? '🟢' : '🔴';
        $maxC = (int)$t['max_claims'];
        $claimsC = (int)$t['claims_count'];
        $btnText = $status . " #" . $t['id'] . " — " . mb_substr($t['title'], 0, 20);
        $row = [['text' => $btnText, 'callback_data' => 'admin_task_toggle_' . $t['id']]];
        // دکمه ریست شمارنده فقط اگر max_claims > 0
        if ($maxC > 0) {
            $row[] = ['text' => "🔄 ریست ($claimsC/$maxC)", 'callback_data' => 'admin_task_reset_claims_' . $t['id']];
        }
        $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_task_delete_' . $t['id']];
        $kbRows[] = $row;
    }
    $kbRows[] = [['text' => '➕ افزودن تسک جدید', 'callback_data' => 'admin_task_add']];
    $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
    $kb = json_encode(['inline_keyboard' => $kbRows]);
    if ($cb_id !== null) {
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
    } else {
        editMsg($chat_id, $msg_id, $txt, $kb);
    }
}

function toJalali($dateStr) {
    if (!$dateStr) return '';
    $dt = new DateTime($dateStr);
    $gy = (int)$dt->format('Y');
    $gm = (int)$dt->format('m');
    $gd = (int)$dt->format('d');
    $g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334];
    $jy = ($gy <= 1600) ? 0 : 979;
    $gy -= ($gy <= 1600) ? 621 : 1600;
    $gy2 = ($gm > 2) ? ($gy + 1) : $gy;
    $days = 365 * $gy + ((int)(($gy2 + 3) / 4)) - ((int)(($gy2 + 99) / 100)) + ((int)(($gy2 + 399) / 400)) - 80 + $gd + $g_d_m[$gm - 1];
    $jy += 33 * ((int)($days / 12053));
    $days %= 12053;
    $jy += 4 * ((int)($days / 1461));
    $days %= 1461;
    if ($days > 365) {
        $jy += (int)(($days - 1) / 365);
        $days = ($days - 1) % 365;
    }
    $jm = ($days < 186) ? 1 + (int)($days / 31) : 7 + (int)(($days - 186) / 30);
    $jd = 1 + $days - (($jm < 7) ? ($jm - 1) * 31 : 186 + ($jm - 7) * 30);
    return $dt->format('H:i') . ' - ' . str_pad($jy, 4, '0', STR_PAD_LEFT) . '/' . str_pad($jm, 2, '0', STR_PAD_LEFT) . '/' . str_pad($jd, 2, '0', STR_PAD_LEFT);
}

// ================================================================
//  ★ تابع تولید فایل TXT تاریخچه کامل کاربر برای ادمین
//    شامل: اطلاعات حساب، واریزها، برداشت‌ها، بازی‌ها، کدهای هدیه،
//          پاداش‌ها، تسک‌ها، کمیسیون‌های دعوت و خلاصه آماری
// ================================================================
function generateUserHistoryTXT($tid) {
    global $db;
    $tid = (int)$tid;
    $out = '';
    $sep = "═══════════════════════════════════════════════════════════\n";

    // ===== اطلاعات حساب کاربری =====
    $uStmt = $db->prepare("SELECT * FROM users WHERE telegram_id=?");
    $uStmt->execute([$tid]);
    $u = $uStmt->fetch(PDO::FETCH_ASSOC);

    $out .= "═══════════════════════════════════════════════════════════\n";
    $out .= "   📜 گزارش کامل تاریخچه کاربر — Stars Bet\n";
    $out .= "═══════════════════════════════════════════════════════════\n";
    $out .= "تاریخ تولید گزارش: " . toJalali(date('Y-m-d H:i:s')) . "\n";
    $out .= $sep;

    if (!$u) {
        $out .= "❌ کاربری با آیدی $tid یافت نشد.\n";
        return $out;
    }

    $out .= "👤 اطلاعات حساب کاربری:\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $out .= "🆔 آیدی تلگرام: " . $u['telegram_id'] . "\n";
    $out .= "📛 نام: " . ($u['first_name'] ?: 'نامشخص') . "\n";
    $out .= "👤 یوزرنیم: @" . ($u['username'] ?: 'ندارد') . "\n";
    $out .= "💰 موجودی فعلی: " . fmt($u['balance']) . " استارز\n";
    $out .= "🎮 کل بازی‌ها: " . (int)($u['total_games'] ?? 0) . "\n";
    $out .= "🏆 برد: " . (int)($u['total_wins'] ?? 0) . " | 💔 باخت: " . (int)($u['total_losses'] ?? 0) . "\n";
    $totalProfit = (float)($u['total_profit'] ?? 0);
    $profitStr = ($totalProfit >= 0 ? '+' : '') . fmt($totalProfit);
    $out .= "📊 سود/زیان کل: " . $profitStr . " استارز\n";
    $out .= "💎 گردش مالی کل: " . fmt($u['total_wagered'] ?? 0) . " استارز\n";
    $out .= "🔒 وضعیت: " . ((int)($u['is_blocked'] ?? 0) === 1 ? '🔴 مسدود' : '🟢 فعال') . "\n";
    $out .= "📅 تاریخ عضویت: " . toJalali($u['created_at']) . "\n";
    if (!empty($u['first_deposit_at'])) {
        $out .= "💳 اولین واریز: " . toJalali($u['first_deposit_at']) . "\n";
    }
    if (!empty($u['last_deposit_at'])) {
        $out .= "💳 آخرین واریز: " . toJalali($u['last_deposit_at']) . "\n";
    }
    if ((int)($u['referred_by'] ?? 0) > 0) {
        $out .= "🎁 معرف: " . $u['referred_by'] . "\n";
    }
    $out .= "🌐 زبان: " . ($u['lang'] ?? 'fa') . "\n";
    $out .= $sep;

    // ===== خلاصه آماری سریع =====
    $out .= "📊 خلاصه آماری:\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $sumDeposit = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='deposit'");
    $sumDeposit->execute([$tid]);
    $out .= "📥 مجموع واریزها: " . fmt($sumDeposit->fetchColumn()) . " استارز\n";

    $stmtWd = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='withdraw'");
    $stmtWd->execute([$tid]);
    $out .= "📤 مجموع برداشت‌ها: " . fmt($stmtWd->fetchColumn()) . " استارز\n";

    $stmtWin = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='win'");
    $stmtWin->execute([$tid]);
    $out .= "🏆 مجموع بردها: " . fmt($stmtWin->fetchColumn()) . " استارز\n";

    $stmtLoss = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='loss'");
    $stmtLoss->execute([$tid]);
    $out .= "💔 مجموع باخت‌ها: " . fmt($stmtLoss->fetchColumn()) . " استارز\n";

    $stmtGift = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='gift_code'");
    $stmtGift->execute([$tid]);
    $out .= "🎁 مجموع کدهای هدیه: " . fmt($stmtGift->fetchColumn()) . " استارز\n";

    $stmtRef = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='referral'");
    $stmtRef->execute([$tid]);
    $out .= "👥 مجموع کمیسیون‌های دعوت: " . fmt($stmtRef->fetchColumn()) . " استارز\n";

    $stmtTask = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='task'");
    $stmtTask->execute([$tid]);
    $out .= "✅ مجموع پاداش تسک‌ها: " . fmt($stmtTask->fetchColumn()) . " استارز\n";

    $stmtBonus = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='bonus'");
    $stmtBonus->execute([$tid]);
    $out .= "💎 مجموع بونوس‌ها: " . fmt($stmtBonus->fetchColumn()) . " استارز\n";
    $out .= $sep;

    // ===== تاریخچه کامل تراکنش‌ها (همه نوع) =====
    $out .= "📋 تاریخچه کامل تراکنش‌ها (جدید به قدیم):\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $txStmt = $db->prepare("SELECT * FROM transactions WHERE telegram_id=? ORDER BY id DESC");
    $txStmt->execute([$tid]);
    $txs = $txStmt->fetchAll(PDO::FETCH_ASSOC);
    if (empty($txs)) {
        $out .= "  ✅ هیچ تراکنشی ثبت نشده است.\n";
    } else {
        $typeIcons = [
            'win' => '🏆 برد',
            'loss' => '💔 باخت',
            'deposit' => '📥 واریز',
            'withdraw' => '📤 برداشت',
            'gift_code' => '🎁 کد هدیه',
            'referral' => '👥 کمیسیون دعوت',
            'task' => '✅ پاداش تسک',
            'bonus' => '💎 بونوس',
            'admin_charge' => '➕ شارژ ادمین',
            'admin_deduct' => '➖ کسر ادمین',
            'admin_set' => '⚙️ تنظیم موجودی',
            'admin_reset' => '🗑 صفرسازی ادمین',
            'refund' => '↩️ بازگشت',
            'ttt_win' => '⭕ برد دوز',
            'ttt_tie' => '🤝 مساوی دوز',
            'arena_win' => '⚔️ برد آرنا',
            'arena_loss' => '⚔️ باخت آرنا',
            'deposit_bonus' => '💎 پاداش واریز',
            'lottery_win' => '🎲 برنده قرعه‌کشی',
            'lottery_ticket' => '🎟 خرید بلیت قرعه‌کشی',
        ];
        $txIdx = 0;
        foreach ($txs as $tx) {
            $txIdx++;
            $typeLabel = $typeIcons[$tx['type']] ?? $tx['type'];
            $sign = in_array($tx['type'], ['loss','withdraw','admin_deduct','admin_reset','lottery_ticket'], true) ? '-' : '+';
            $out .= sprintf("#%d | %s | %s%s استارز\n     📅 %s\n     📝 %s\n",
                $txIdx,
                $typeLabel,
                $sign,
                fmt($tx['amount']),
                toJalali($tx['created_at']),
                $tx['description'] ?: '-'
            );
        }
    }
    $out .= $sep;

    // ===== درخواست‌های واریز و برداشت =====
    $out .= "💳 درخواست‌های واریز و برداشت:\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $crStmt = $db->prepare("SELECT * FROM charge_requests WHERE telegram_id=? ORDER BY id DESC");
    $crStmt->execute([$tid]);
    $crs = $crStmt->fetchAll(PDO::FETCH_ASSOC);
    if (empty($crs)) {
        $out .= "  ✅ هیچ درخواستی ثبت نشده است.\n";
    } else {
        $statusLabels = [
            'pending' => '⏳ در انتظار',
            'pending_receipt' => '⏳ در انتظار رسید',
            'pending_withdraw' => '⏳ در انتظار برداشت',
            'approved' => '✅ تأیید شده',
            'completed' => '✅ تکمیل شده',
            'paid' => '✅ پرداخت شده',
            'rejected' => '❌ رد شده',
            'failed' => '❌ ناموفق',
            'canceled' => '❌ لغو شده',
            'cancelled' => '❌ لغو شده',
        ];
        $crIdx = 0;
        foreach ($crs as $cr) {
            $crIdx++;
            $typeLabel = ($cr['deposit_type'] === 'stars' && (int)$cr['stars_amount'] > 0) ? 'برداشت استارز' : 'واریز';
            $statusLabel = $statusLabels[$cr['status']] ?? $cr['status'];
            $out .= sprintf("#%d | %s | %s\n     ⭐ %d استارز | 💎 %s استارز\n     📅 %s | وضعیت: %s\n",
                $crIdx,
                '⭐ ' . $typeLabel,
                fmt($cr['amount']),
                (int)$cr['stars_amount'],
                fmt($cr['amount']),
                toJalali($cr['created_at']),
                $statusLabel
            );
            if (!empty($cr['post_link'])) {
                $out .= "     🔗 لینک: " . $cr['post_link'] . "\n";
            }
            if (!empty($cr['withdraw_username'])) {
                $out .= "     👤 یوزرنیم: " . $cr['withdraw_username'] . "\n";
            }
            if (!empty($cr['reject_reason'])) {
                $out .= "     ✏️ دلیل رد: " . $cr['reject_reason'] . "\n";
            }
        }
    }
    $out .= $sep;

    // ===== تسک‌های انجام‌شده =====
    $out .= "✅ تسک‌های انجام‌شده:\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $utStmt = $db->prepare("SELECT ut.completed_at, t.title, t.reward, t.target FROM user_tasks ut LEFT JOIN tasks t ON ut.task_id=t.id WHERE ut.telegram_id=? ORDER BY ut.id DESC");
    $utStmt->execute([$tid]);
    $uts = $utStmt->fetchAll(PDO::FETCH_ASSOC);
    if (empty($uts)) {
        $out .= "  ✅ هیچ تسکی انجام نشده است.\n";
    } else {
        $utIdx = 0;
        foreach ($uts as $ut) {
            $utIdx++;
            $out .= sprintf("#%d | %s\n     💰 پاداش: %s استارز | 🎯 هدف: %s\n     📅 %s\n",
                $utIdx,
                $ut['title'] ?: 'نامشخص',
                fmt($ut['reward'] ?? 0),
                $ut['target'] ?: '-',
                toJalali($ut['completed_at'])
            );
        }
    }
    $out .= $sep;

    // ===== بلیت‌های قرعه‌کشی =====
    $out .= "🎟 بلیت‌های قرعه‌کشی:\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $ltStmt = $db->prepare("SELECT lt.ticket_number, lt.purchased_at, l.name, l.prize_stars, l.status, l.winner_ticket_id FROM lottery_tickets lt LEFT JOIN lotteries l ON lt.lottery_id=l.id WHERE lt.telegram_id=? ORDER BY lt.id DESC");
    $ltStmt->execute([$tid]);
    $lts = $ltStmt->fetchAll(PDO::FETCH_ASSOC);
    if (empty($lts)) {
        $out .= "  ✅ هیچ بلیت قرعه‌کشی خریداری نشده است.\n";
    } else {
        $ltIdx = 0;
        foreach ($lts as $lt) {
            $ltIdx++;
            $isWinner = ((int)$lt['winner_ticket_id'] === (int)$lt['ticket_number']);
            $statusText = $lt['status'] === 'active' ? '⏳ در انتظار قرعه‌کشی' : ($isWinner ? '🎉 برنده شده' : '❌ برنده نشده');
            $out .= sprintf("#%d | %s\n     🎟 شماره بلیت: %07d\n     💰 جایزه: %s استارز | وضعیت: %s\n     📅 %s\n",
                $ltIdx,
                $lt['name'] ?: 'نامشخص',
                (int)$lt['ticket_number'],
                fmt($lt['prize_stars'] ?? 0),
                $statusText,
                toJalali($lt['purchased_at'])
            );
        }
    }
    $out .= $sep;

    // ===== کاربران دعوت‌شده (در صورت وجود) =====
    $out .= "👥 کاربران دعوت‌شده توسط این کاربر:\n";
    $out .= "───────────────────────────────────────────────────────\n";
    $refStmt = $db->prepare("SELECT telegram_id, first_name, username, created_at FROM users WHERE referred_by=? ORDER BY id DESC");
    $refStmt->execute([$tid]);
    $refs = $refStmt->fetchAll(PDO::FETCH_ASSOC);
    if (empty($refs)) {
        $out .= "  ✅ هیچ کارری دعوت نشده است.\n";
    } else {
        $out .= "  تعداد کل: " . count($refs) . " نفر\n\n";
        $refIdx = 0;
        foreach ($refs as $r) {
            $refIdx++;
            $out .= sprintf("  #%d | %s (@%s) | آیدی: %s\n     📅 %s\n",
                $refIdx,
                $r['first_name'] ?: 'نامشخص',
                $r['username'] ?: 'ندارد',
                $r['telegram_id'],
                toJalali($r['created_at'])
            );
        }
    }
    $out .= $sep;

    $out .= "\n✅ پایان گزارش — Stars Bet\n";
    return $out;
}

function getStatusKB($status) {
    switch ($status) {
        case 'pending':
        case 'pending_receipt':
        case 'pending_withdraw':
            return ['text' => 'در انتظار بررسی'];
        case 'approved':
        case 'completed':
        case 'paid':
            return ['text' => 'تایید شده'];
        case 'rejected':
        case 'failed':
        case 'canceled':
            return ['text' => 'رد شده'];
        default:
            return ['text' => 'نامشخص'];
    }
}

function jsonOut($data, $code = 200) {
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
    exit;
}

// ================================================================
//  ★★★ توابع کمکی برای جلوگیری از خطای "database is locked" ★★★
//  SQLite فقط یک نویسنده همزمان را پشتیبانی می‌کند. وقتی چندین
//  request همزمان سعی در نوشتن دارند، خطای "database is locked"
//  رخ می‌دهد. این توابع retry logic را اضافه می‌کنند.
// ================================================================

// ★ شروع تراکنش با retry
//   اگر BEGIN IMMEDIATE با "database is locked" شکست بخورد،
//   تا $maxRetries بار با backoff تلاش مجدد می‌کند.
function dbBeginWithRetry($maxRetries = 5) {
    global $db;
    for ($i = 0; $i < $maxRetries; $i++) {
        try {
            $db->exec("BEGIN IMMEDIATE");
            return true;
        } catch (PDOException $e) {
            $msg = $e->getMessage();
            // اگر خطای locked بود، retry کن
            if (strpos($msg, 'database is locked') !== false || strpos($msg, 'HY000') !== false) {
                // backoff تصادفی برای جلوگیری از collision
                usleep(rand(20000, 80000)); // 20-80ms
                continue;
            }
            // خطای دیگر → پرتاب کن
            throw $e;
        }
    }
    // بعد از $maxRetries تلاش، هنوز قفل است
    return false;
}

// ★ امن ROLLBACK — فقط اگر تراکنش فعال است اجرا کن
//   این تابع از خطای "cannot rollback - no transaction is active" جلوگیری می‌کند
function safeRollback() {
    global $db;
    try {
        if ($db->inTransaction()) {
            $db->exec("ROLLBACK");
        }
    } catch (Exception $e) {
        // نادیده بگیر — خطای rollback نباید کرش کنه
    }
}

// ★ اجرای PDOStatement با retry
//   اگر execute با "database is locked" شکست بخورد، retry می‌کند.
//   نکته: این تابع فقط در خارج از تراکنش کار می‌کند (برای statementهای مستقل).
//   داخل تراکنش، retry بی‌معناست چون کل تراکنش باید rollback شود.
function dbExecWithRetry($stmt, $params = [], $maxRetries = 3) {
    global $db;
    for ($i = 0; $i < $maxRetries; $i++) {
        try {
            $stmt->execute($params);
            return true;
        } catch (PDOException $e) {
            $msg = $e->getMessage();
            if (strpos($msg, 'database is locked') !== false && $i < $maxRetries - 1) {
                usleep(rand(20000, 60000));
                continue;
            }
            throw $e;
        }
    }
    return false;
}

// ★ اجرای query با retry (برای statementهای ساده UPDATE/INSERT/DELETE)
function dbExecSqlWithRetry($sql, $maxRetries = 3) {
    global $db;
    for ($i = 0; $i < $maxRetries; $i++) {
        try {
            return $db->exec($sql);
        } catch (PDOException $e) {
            $msg = $e->getMessage();
            if (strpos($msg, 'database is locked') !== false && $i < $maxRetries - 1) {
                usleep(rand(20000, 60000));
                continue;
            }
            throw $e;
        }
    }
    return false;
}

function validateInitData($initData) {
    if (!$initData) return false;
    parse_str($initData, $data);
    $hash = $data['hash'] ?? '';
    unset($data['hash']);
    if (empty($data)) return false;
    ksort($data);
    $checkString = implode("\n", array_map(fn($k) => "$k=$data[$k]", array_keys($data)));
    $secret = hash_hmac('sha256', BOT_TOKEN, 'WebAppData', true);
    $computed = bin2hex(hash_hmac('sha256', $checkString, $secret, true));
    return hash_equals($computed, $hash) ? $data : false;
}


// ================================================================
//                      هندلر API (مینی اپ)
// ================================================================

function handleApi() {
    global $db;
    $action = $_GET['action'];

    // ====== دریافت موجودی ======
    if ($action === 'get_balance') {
        $initData = validateInitData($_GET['init_data'] ?? '');
        if (!$initData) jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        $userJson = json_decode($initData['user'] ?? '{}', true);
        $tid = (int)($userJson['id'] ?? 0);
        if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $bal = $s->fetchColumn();
        jsonOut(['ok' => true, 'balance' => (float)$bal]);
    }

    // ====== init (همراه با stars_to_points) ======
    if ($action === 'init') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);

        if (!$initData) {
            if (isset($_POST['test_id'])) {
                $testBonus = (float)$db->query("SELECT value FROM bot_settings WHERE key='welcome_bonus'")->fetchColumn();
                if ($testBonus < 0) $testBonus = 10;  // ★ حالا استارز، نه امتیاز
                $starsToPoints = 1;
                jsonOut(['ok' => true, 'user' => [
                    'balance' => $testBonus,
                    'telegram_id' => (int)$_POST['test_id'],
                    'stars_to_points' => $starsToPoints,
                ]]);
            }
            jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        }

        $userJson = json_decode($initData['user'] ?? '{}', true);
        $tid = (int)($userJson['id'] ?? 0);
        if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        // ★ photo_url از initData تلگرام (اگر کاربر عکس پروفایل داشته باشد)
        $userPhotoUrl = isset($userJson['photo_url']) ? trim($userJson['photo_url']) : '';
        $user = ensureUser($tid, $userJson['username'] ?? '', $userJson['first_name'] ?? '', $userJson['last_name'] ?? '', $userPhotoUrl);
        $starsToPoints = getStarsToPoints();
        // ★ بازگرداندن زبان ذخیره‌شده کاربر برای همگام‌سازی با مینی‌اپ
        $userLang = $user['lang'] ?? 'fa';
        if (!in_array($userLang, ['fa', 'en'], true)) $userLang = 'fa';
        // ★ موجودی قابل برداشت (کل - قفل‌شده)
        $lockedBal = (float)($user['locked_balance'] ?? 0);
        $withdrawableBal = max(0, (float)$user['balance'] - $lockedBal);
      jsonOut(['ok' => true, 'user' => [
    'balance' => (float)$user['balance'],
    'telegram_id' => $tid,
    'stars_to_points' => $starsToPoints,
    'username' => $user['username'] ?? '',
    'first_name' => $user['first_name'] ?? '',
    'lang' => $userLang,
    'locked_balance' => $lockedBal,
    'withdrawable_balance' => $withdrawableBal,
    // ★ ستون‌های جدید تنظیمات پروفایل
    'display_name' => $user['display_name'] ?? '',
    'show_profile_photo' => (int)($user['show_profile_photo'] ?? 1),
    // ★ عکس پروفایل کاربر فعلی (برای نمایش در پروفایل خودش)
    'photo_url' => $user['photo_url'] ?? '',
]]);
    }

    // ====== ذخیره زبان کاربر (از مینی‌اپ) ======
    if ($action === 'set_lang') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        $lang = trim($_POST['lang'] ?? 'fa');
        if (!in_array($lang, ['fa', 'en'], true)) $lang = 'fa';
        try {
            $db->prepare("UPDATE users SET lang=? WHERE telegram_id=?")->execute([$lang, $tid]);
        } catch (Exception $e) {}
        jsonOut(['ok' => true, 'lang' => $lang]);
    }

    // ====== نتیجه بازی ======
    if ($action === 'game_result') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $type = $_POST['type'] ?? '';
        $amount = (float)($_POST['amount'] ?? 0);
        $profit = (float)($_POST['profit'] ?? 0);
        $multiplier = (float)($_POST['multiplier'] ?? 0);

        if ($amount < MIN_BET_POINTS) {
            jsonOut(['ok' => false, 'error' => 'invalid_bet', 'min_bet' => MIN_BET_POINTS]);
        }

        // ★ بررسی ضد تقلب قبل از ثبت نتیجه
        $antiCheat = checkAntiCheat($tid, $amount, $type);
        if (!$antiCheat['ok']) {
            jsonOut(['ok' => false, 'error' => $antiCheat['error'], 'message' => $antiCheat['message'] ?? '']);
        }

        dbBeginWithRetry();
        $s = $db->prepare("SELECT * FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $user = $s->fetch(PDO::FETCH_ASSOC);
        if (!$user) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'user_not_found']);
        }

        if ($type === 'win') {
            $db->prepare("UPDATE users SET balance=balance+?, total_wins=total_wins+1, total_profit=total_profit+?, total_games=total_games+1, total_wagered=total_wagered+? WHERE telegram_id=?")
                ->execute([$profit, $profit, $amount, $tid]);
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'win','برد: ضریب $multiplier')")
                ->execute([$tid, $profit]);
            // ★ کاهش موجودی قفل‌شده به اندازه مبلغ شرط (وagering)
            $db->prepare("UPDATE users SET locked_balance = MAX(0, locked_balance - ?) WHERE telegram_id=?")
                ->execute([$amount, $tid]);
        } else if ($type === 'loss') {
            $db->prepare("UPDATE users SET balance=balance-?, total_losses=total_losses+1, total_profit=total_profit-?, total_games=total_games+1, total_wagered=total_wagered+? WHERE telegram_id=?")
                ->execute([$amount, $amount, $amount, $tid]);
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'loss','باخت: ضریب $multiplier')")
                ->execute([$tid, $amount]);
            // ★ کاهش موجودی قفل‌شده به اندازه مبلغ شرط (wagering — حتی در باخت هم قفل باز می‌شود)
            $db->prepare("UPDATE users SET locked_balance = MAX(0, locked_balance - ?) WHERE telegram_id=?")
                ->execute([$amount, $tid]);
        }

        $s = $db->prepare("SELECT balance, locked_balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $row = $s->fetch(PDO::FETCH_ASSOC);
        $newBalance = (float)($row['balance'] ?? 0);
        $newLocked = (float)($row['locked_balance'] ?? 0);
        $db->exec("COMMIT");

        jsonOut(['ok' => true, 'user' => ['balance' => $newBalance, 'telegram_id' => $tid, 'locked_balance' => $newLocked, 'withdrawable_balance' => max(0, $newBalance - $newLocked)]]);
    }

    // ============================================================
    //  ★ endpoint: ایجاد لینک فاکتور استارز (برای واریز از داخل مینی‌اپ)
    // ============================================================
    if ($action === 'create_invoice') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $starsAmount = (int)($_POST['stars'] ?? 0);
        $minDep = getMinStarsDeposit();
        if ($starsAmount < $minDep) {
            jsonOut(['ok' => false, 'error' => 'invalid_amount', 'min_stars' => $minDep]);
        }

        // ★ نرخ 1:1 — دیگه ضرب در rate نمی‌شه
        $points = (float)$starsAmount;
        $payload = json_encode([
            'user_id' => $tid,
            'stars'   => $starsAmount,
            'points'  => $points,
            'rate'    => 1,
            'ts'      => time()
        ]);

        // ★ استفاده از createInvoiceLink برای باز شدن در مینی‌اپ
        $res = apiRequest('createInvoiceLink', [
            'title'       => "شارژ {$starsAmount} استارز",
            'description' => "خرید {$starsAmount} ⭐ استارز",
            'payload'     => $payload,
            'currency'    => 'XTR',
            'prices'      => [['label' => 'Stars', 'amount' => $starsAmount]],
        ]);

        if (!$res['ok']) {
            jsonOut(['ok' => false, 'error' => 'invoice_failed', 'description' => $res['description'] ?? '']);
        }
        jsonOut(['ok' => true, 'invoice_link' => $res['result']]);
    }

    // ============================================================
    //  ★ endpoint: ثبت درخواست برداشت استارز (از داخل مینی‌اپ)
    // ============================================================
    if ($action === 'withdraw_request') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        // ★ ادمین از مسدودیت معاف است ولی سایر کاربران چک می‌شن
        $isAdmin = (defined('ADMIN_ID') && ADMIN_ID && $tid === (int)ADMIN_ID);
        if (!$isAdmin && isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $starsAmount = (int)($_POST['stars'] ?? 0);
        $postLink = trim($_POST['post_link'] ?? '');
        $withdrawUsername = trim($_POST['withdraw_username'] ?? '');
        $withdrawMethodId = trim($_POST['withdraw_method_id'] ?? 'post_link');
        $minWd = getMinStarsWithdraw();
        if ($starsAmount < $minWd) {
            jsonOut(['ok' => false, 'error' => 'invalid_amount', 'min_stars' => $minWd]);
        }

        // ★ تعیین روش برداشت و اعتبارسنجی
        $methodName = 'ارسال پست';
        $methodType = 'post_link';
        if ($withdrawMethodId !== 'post_link' && $withdrawMethodId !== '') {
            // بررسی اینکه روش معتبر و فعال است
            $mStmt = $db->prepare("SELECT * FROM withdraw_methods WHERE id=? AND is_active=1");
            $mStmt->execute([(int)$withdrawMethodId]);
            $method = $mStmt->fetch(PDO::FETCH_ASSOC);
            if (!$method) {
                jsonOut(['ok' => false, 'error' => 'invalid_method']);
            }
            // بررسی حداقل استارز برای این روش
            if ($starsAmount < (int)$method['min_stars']) {
                jsonOut(['ok' => false, 'error' => 'method_min_not_met', 'min_stars' => (int)$method['min_stars'], 'method_name' => $method['name']]);
            }
            $methodName = $method['name'];
            $methodType = $method['type'];
        }

        // اعتبارسنجی بر اساس نوع روش
        $storedPostLink = '';
        $storedUsername = '';
        if ($methodType === 'post_link') {
            if (!preg_match('#^https?://t\.me/#i', $postLink)) {
                jsonOut(['ok' => false, 'error' => 'invalid_post_link']);
            }
            $storedPostLink = $postLink;
        } else if ($methodType === 'username') {
            // یوزرنیم باید با @ شروع شود یا حداقل ۵ کاراکتر باشد
            $cleanUsername = ltrim($withdrawUsername, '@');
            $cleanUsername = preg_replace('/\s+/', '', $cleanUsername);
            if (strlen($cleanUsername) < 5) {
                jsonOut(['ok' => false, 'error' => 'invalid_username']);
            }
            $storedUsername = '@' . $cleanUsername;
        }

        // ★ بررسی قفل برداشت (ادمین معاف است)
        if (!$isAdmin) {
            $lockInfo = checkWithdrawLock($tid);
            if ($lockInfo['locked']) {
                if ($lockInfo['reason'] === 'no_deposit') {
                    jsonOut([
                        'ok' => false,
                        'error' => 'withdraw_locked',
                        'reason' => 'no_deposit',
                        'message' => tMsg($tid, 'برای فعال شدن برداشت، ابتدا باید حداقل یک بار استارز واریز کنید', 'To enable withdrawals, you must deposit stars at least once first'),
                    ]);
                } else {
                    jsonOut([
                        'ok' => false,
                        'error' => 'withdraw_locked',
                        'reason' => 'cooldown',
                        'seconds_left' => (int)$lockInfo['seconds_left'],
                        'hours_left' => (int)ceil($lockInfo['seconds_left'] / 3600),
                        'last_deposit' => $lockInfo['last_deposit'],
                        'message' => tMsg($tid, 'برداشت تا ۲۴ ساعت پس از آخرین واریز ممکن نیست', 'Withdrawal is locked for 24 hours after your last deposit'),
                    ]);
                }
            }
        }

        // ★ نرخ 1:1 — دیگه ضرب در rate نمی‌شه
        $pointsNeeded = (float)$starsAmount;

        dbBeginWithRetry();
        try {
            $s = $db->prepare("SELECT balance, locked_balance FROM users WHERE telegram_id=?");
            $s->execute([$tid]);
            $row = $s->fetch(PDO::FETCH_ASSOC);
            $currentBal = (float)($row['balance'] ?? 0);
            $lockedBal = (float)($row['locked_balance'] ?? 0);
            // ★ موجودی قابل برداشت = کل - قفل‌شده
            $withdrawableBal = max(0, $currentBal - $lockedBal);
            if ($pointsNeeded > $withdrawableBal) {
                safeRollback();
                jsonOut([
                    'ok' => false,
                    'error' => 'insufficient_withdrawable_balance',
                    'balance' => $currentBal,
                    'locked_balance' => $lockedBal,
                    'withdrawable_balance' => $withdrawableBal,
                    'message' => tMsg($tid,
                        'موجودی قابل برداشت کافی نیست. موجودی قابل برداشت: ' . fmt($withdrawableBal) . ' استارز (موجودی قفل‌شده از کد هدیه/پاداش: ' . fmt($lockedBal) . ' استارز — برای باز کردن قفل بازی کنید)',
                        'Insufficient withdrawable balance. Withdrawable: ' . fmt($withdrawableBal) . ' stars (locked from gift codes/bonuses: ' . fmt($lockedBal) . ' stars — play to unlock)')
                ]);
            }
            $db->prepare("UPDATE users SET balance=balance-? WHERE telegram_id=?")
                ->execute([$pointsNeeded, $tid]);
            $db->prepare("INSERT INTO charge_requests (telegram_id, amount, status, deposit_type, stars_amount, post_link, withdraw_method, withdraw_username) VALUES (?, ?, 'pending_withdraw', 'stars', ?, ?, ?, ?)")
                ->execute([$tid, $pointsNeeded, $starsAmount, $storedPostLink, $withdrawMethodId, $storedUsername]);
            $reqId = $db->lastInsertId();
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        // اطلاع به ادمین
        $adminTxt = "⭐ <b>درخواست برداشت استارز جدید</b>\n\n"
                  . "👤 کاربر: <code>$tid</code>\n"
                  . "⭐ مقدار: <b>$starsAmount</b> استارز\n"
                  . "💎 استارز: <b>" . fmt($pointsNeeded) . "</b>\n"
                  . "📤 روش: <b>$methodName</b>\n";
        if ($methodType === 'post_link') {
            $adminTxt .= "🔗 لینک پست: <code>" . htmlspecialchars($storedPostLink) . "</code>";
        } else {
            $adminTxt .= "👤 یوزرنیم: <code>" . htmlspecialchars($storedUsername) . "</code>";
        }

        $adminKbRows = [];
        if ($methodType === 'post_link' && !empty($storedPostLink)) {
            $adminKbRows[] = [['text' => '🔗 باز کردن لینک پست', 'url' => $storedPostLink]];
        } else if ($methodType === 'username' && !empty($storedUsername)) {
            $adminKbRows[] = [['text' => '👤 باز کردن چت کاربر', 'url' => 'https://t.me/' . ltrim($storedUsername, '@')]];
        }
        $adminKbRows[] = [
            ['text' => '✅ تایید', 'callback_data' => 'admin_approve_withdraw_' . $reqId],
            ['text' => '❌ رد', 'callback_data' => 'admin_reject_withdraw_' . $reqId]
        ];
        $adminKB = json_encode(['inline_keyboard' => $adminKbRows]);
        @sendMessage(ADMIN_ID, $adminTxt, $adminKB);

        jsonOut(['ok' => true]);
    }

    // ============================================================
    //  ★ endpoint: لیست روش‌های برداشت فعال (برای مینی‌اپ)
    // ============================================================
    if ($action === 'withdraw_methods_list') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $starsAmount = (int)($_POST['stars'] ?? 0);
        $methods = $db->query("SELECT * FROM withdraw_methods WHERE is_active=1 ORDER BY min_stars ASC")->fetchAll(PDO::FETCH_ASSOC);
        $result = [];
        // روش پیش‌فرض «ارسال پست» همیشه موجود است
        $result[] = [
            'id'        => 'post_link',
            'name'      => 'ارسال پست (لینک پست)',
            'type'      => 'post_link',
            'min_stars' => 0,
            'available' => true,
        ];
        foreach ($methods as $m) {
            $minStars = (int)$m['min_stars'];
            $result[] = [
                'id'        => (int)$m['id'],
                'name'      => $m['name'],
                'type'      => $m['type'],
                'min_stars' => $minStars,
                'available' => $starsAmount >= $minStars,
            ];
        }
        jsonOut(['ok' => true, 'methods' => $result]);
    }

    // ============================================================
    //  ★ endpoint: وضعیت قفل برداشت (برای نمایش در صفحه کیف پول)
    // ============================================================
    if ($action === 'withdraw_status') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $lockInfo = checkWithdrawLock($tid);
        $resp = [
            'ok'       => true,
            'locked'   => (bool)($lockInfo['locked'] ?? false),
            'is_admin' => !empty($lockInfo['is_admin']),
        ];
        if (!empty($lockInfo['locked'])) {
            $resp['reason'] = $lockInfo['reason'] ?? 'cooldown';
            // فقط در حالت cooldown اطلاعات زمانی را برگردان
            if ($resp['reason'] === 'cooldown' && isset($lockInfo['seconds_left'])) {
                $resp['seconds_left']   = (int)$lockInfo['seconds_left'];
                $resp['hours_left']     = (int)ceil($lockInfo['seconds_left'] / 3600);
                $resp['remaining_text'] = formatRemainingTime((int)$lockInfo['seconds_left']);
            }
            if (isset($lockInfo['last_deposit'])) {
                $resp['last_deposit'] = $lockInfo['last_deposit'];
            }
        } else {
            if (isset($lockInfo['last_deposit'])) {
                $resp['last_deposit'] = $lockInfo['last_deposit'];
            }
        }
        jsonOut($resp);
    }

    // ============================================================
    //  ★ endpoint: لیست تراکنش‌های کاربر (برای صفحه تراکنش‌ها در مینی‌اپ)
    // ============================================================
    if ($action === 'transactions') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $txs = [];
        // تراکنش‌های بازی و واریز
        $rows = $db->prepare("SELECT amount, type, description, created_at FROM transactions WHERE telegram_id=? ORDER BY id DESC LIMIT 30");
        $rows->execute([$tid]);
        foreach ($rows->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $txs[] = [
                'type'        => $r['type'],
                'amount'      => (float)$r['amount'],
                'description' => $r['description'],
                'created_at'  => $r['created_at'],
                'status'      => null,
            ];
        }
        // درخواست‌های واریز/برداشت استارز
        $rows2 = $db->prepare("SELECT amount, stars_amount, status, deposit_type, created_at, reject_reason FROM charge_requests WHERE telegram_id=? ORDER BY id DESC LIMIT 20");
        $rows2->execute([$tid]);
        foreach ($rows2->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $isWithdraw = ($r['deposit_type'] === 'stars' && (int)$r['stars_amount'] > 0 && in_array($r['status'], ['pending_withdraw','approved','rejected'], true));
            $txs[] = [
                'type'          => $isWithdraw ? 'withdraw' : 'deposit',
                'amount'        => (float)$r['amount'],
                'description'   => (($isWithdraw ? 'برداشت' : 'واریز') . ' ' . (int)$r['stars_amount'] . ' استارز'),
                'created_at'    => $r['created_at'],
                'status'        => $r['status'],
                'reject_reason' => !empty($r['reject_reason']) ? $r['reject_reason'] : null,
            ];
        }

        jsonOut(['ok' => true, 'transactions' => $txs]);
    }

    // ============================================================
    //  ★ endpoint: آمار کاربر (برای صفحه حساب کاربری در مینی‌اپ)
    // ============================================================
    if ($action === 'stats') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $s = $db->prepare("SELECT total_wins, total_losses, total_profit, total_games, balance, username, first_name, total_wagered FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $u = $s->fetch(PDO::FETCH_ASSOC);
        if (!$u) jsonOut(['ok' => false, 'error' => 'user_not_found']);

        // ★ محاسبه رتبه کاربر بر اساس گردش مالی
        $totalWagered = (float)($u['total_wagered'] ?? 0);
        $myRank = 0;
        if ($totalWagered > 0) {
            $rStmt = $db->prepare("SELECT COUNT(*)+1 FROM users WHERE total_wagered > ?");
            $rStmt->execute([$totalWagered]);
            $myRank = (int)$rStmt->fetchColumn();
        }
        // ★ تعداد کل کاربران برای نمایش «رتبه X از Y»
        $totalUsers = (int)$db->query("SELECT COUNT(*) FROM users")->fetchColumn();

        jsonOut(['ok' => true, 'stats' => [
            'wins'           => (int)($u['total_wins'] ?? 0),
            'losses'         => (int)($u['total_losses'] ?? 0),
            'games'          => (int)($u['total_games'] ?? 0),
            'profit'         => (float)($u['total_profit'] ?? 0),
            'balance'        => (float)($u['balance'] ?? 0),
            'total_wagered'  => $totalWagered,
            'rank'           => $myRank,
            'total_users'    => $totalUsers,
        ]]);
    }

    // ============================================================
    //  ★ endpoint: استفاده از کد هدیه (از داخل مینی‌اپ)
    // ============================================================
    if ($action === 'redeem_gift') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $code = strtoupper(trim($_POST['code'] ?? ''));
        if (strlen($code) < 4) jsonOut(['ok' => false, 'error' => 'invalid_code']);

       $gc = $db->prepare("SELECT * FROM gift_codes WHERE code=? AND is_active=1");
 $gc->execute([$code]);
 $gift = $gc->fetch(PDO::FETCH_ASSOC);
if (!$gift) jsonOut(['ok' => false, 'error' => 'invalid_code']);

/* بررسی سقف استفاده */
 $maxUses = (int)$gift['max_uses'];
 $usesCount = (int)$gift['uses_count'];
if ($maxUses > 0 && $usesCount >= $maxUses) {
    jsonOut(['ok' => false, 'error' => 'code_limit_reached', 'message' => tMsg($tid, 'ظرفیت این کد تکمیل شده است', 'This code has reached its usage limit')]);
}

/* بررسی اینکه کاربر قبلاً از این کد استفاده نکرده باشد */
 $usedByArr = array_filter(explode(',', $gift['used_by']));
if (in_array((string)$tid, $usedByArr, true)) {
    jsonOut(['ok' => false, 'error' => 'already_used', 'message' => tMsg($tid, 'شما قبلاً از این کد استفاده کرده‌اید', 'You have already used this code')]);
}

 dbBeginWithRetry();
try {
    /* اضافه کردن کاربر به لیست استفاده‌کنندگان */
    $usedByArr[] = $tid;
    $newUsedBy = implode(',', $usedByArr);
    $db->prepare("UPDATE gift_codes SET used_by=?, uses_count=uses_count+1 WHERE id=?")
        ->execute([$newUsedBy, $gift['id']]);
    // ★ مبلغ کد هدیه به موجودی اضافه می‌شود اما قفل می‌شود (باید بازی شود قبل از برداشت)
    $db->prepare("UPDATE users SET balance=balance+?, locked_balance=locked_balance+? WHERE telegram_id=?")->execute([$gift['amount'], $gift['amount'], $tid]);
    $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'gift_code','کد هدیه: $code (قفل‌شده — باید بازی شود)')")
        ->execute([$tid, $gift['amount']]);
    $s = $db->prepare("SELECT balance, locked_balance FROM users WHERE telegram_id=?");
    $s->execute([$tid]);
    $row = $s->fetch(PDO::FETCH_ASSOC);
    $newBalance = (float)($row['balance'] ?? 0);
    $newLocked = (float)($row['locked_balance'] ?? 0);
    $db->exec("COMMIT");
} catch (Exception $e) {
    safeRollback();
    jsonOut(['ok' => false, 'error' => 'db_error']);
}

jsonOut(['ok' => true, 'amount' => (float)$gift['amount'], 'balance' => $newBalance, 'locked_balance' => $newLocked, 'withdrawable_balance' => max(0, $newBalance - $newLocked)]);
}

    // ============================================================
    //  ★ endpoint: لیست تسک‌های کاربر
    // ============================================================
    if ($action === 'tasks_list') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        // ساخت تسک‌های خودکار از روی کانال‌های اجباری
        $channels = getRequiredChannels();
        $existingChannelTasks = [];
        $rows = $db->query("SELECT id, target FROM tasks WHERE type='channel_join'")->fetchAll(PDO::FETCH_ASSOC);
        foreach ($rows as $r) {
            $existingChannelTasks[$r['target']] = (int)$r['id'];
        }
        foreach ($channels as $ch) {
            $chUser = $ch['channel_username'];
            if (!isset($existingChannelTasks[$chUser])) {
                // ایجاد تسک عضویت در کانال با پاداش پیش‌فرض ۵۰ استارز
                $db->prepare("INSERT INTO tasks (type, target, title, reward, is_active) VALUES ('channel_join', ?, ?, 50, 1)")
                    ->execute([$chUser, 'عضویت در کانال ' . $chUser]);
            }
        }

        // حذف تسک‌های کانال‌هایی که دیگر اجباری نیستند
        // ★ فقط تسک‌های خودکار (is_manual = 0) حذف می‌شوند
        // تسک‌های دستی (is_manual = 1) هرگز به‌صورت خودکار حذف نمی‌شوند — ادمین باید دستی حذف کند
        $activeChannelSet = array_map(fn($c) => $c['channel_username'], $channels);
        foreach ($existingChannelTasks as $target => $tid2) {
            if (!in_array($target, $activeChannelSet, true)) {
                $chkManual = $db->prepare("SELECT is_manual FROM tasks WHERE id=?");
                $chkManual->execute([$tid2]);
                $isManual = (int)$chkManual->fetchColumn();
                // اگر is_manual = 0 (یعنی خودکار ساخته شده) → حذف کن
                if ($isManual === 0) {
                    $db->prepare("DELETE FROM tasks WHERE id=?")->execute([$tid2]);
                }
            }
        }

        // لیست تسک‌های فعال
        $tasks = $db->query("SELECT * FROM tasks WHERE is_active=1 ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $result = [];
        foreach ($tasks as $t) {
           $completed = $db->prepare("SELECT COUNT(*) FROM user_tasks WHERE telegram_id=? AND task_id=?");

            $completed->execute([$tid, $t['id']]);
            $done = (int)$completed->fetchColumn();
            $maxClaims = (int)($t['max_claims'] ?? 0);
            $claimsCount = (int)($t['claims_count'] ?? 0);
            $result[] = [
                'id'            => (int)$t['id'],
                'type'          => $t['type'],
                'target'        => $t['target'],
                'title'         => $t['title'],
                'reward'        => (int)$t['reward'],
                'max_claims'    => $maxClaims,
                'claims_count'  => $claimsCount,
                'completed'     => $done > 0,
            ];
        }
        // تعداد تسک‌های انجام‌شده برای بررسی پاداش دعوت
        $cntStmt = $db->prepare("SELECT COUNT(*) FROM user_tasks WHERE telegram_id=?");
        $cntStmt->execute([$tid]);
        $tasksDone = (int)$cntStmt->fetchColumn();
        jsonOut(['ok' => true, 'tasks' => $result, 'tasks_done' => $tasksDone]);
    }

    // ============================================================
    //  ★ endpoint: انجام تسک (claim)
    // ============================================================
    if ($action === 'tasks_claim') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $taskId = (int)($_POST['task_id'] ?? 0);
        $s = $db->prepare("SELECT * FROM tasks WHERE id=? AND is_active=1");
        $s->execute([$taskId]);
        $task = $s->fetch(PDO::FETCH_ASSOC);
        if (!$task) jsonOut(['ok' => false, 'error' => 'task_not_found']);

        // بررسی اینکه قبلاً انجام شده یا نه
        $chk = $db->prepare("SELECT id FROM user_tasks WHERE telegram_id=? AND task_id=?");
        $chk->execute([$tid, $taskId]);
        if ($chk->fetch()) {
            jsonOut(['ok' => false, 'error' => 'already_completed']);
        }

        // ★ بررسی سقف دریافت (max_claims): اگر max_claims > 0 و claims_count >= max_claims → تسک تمام شده
        $maxClaims = (int)($task['max_claims'] ?? 0);
        $claimsCount = (int)($task['claims_count'] ?? 0);
        if ($maxClaims > 0 && $claimsCount >= $maxClaims) {
            // تسک به سقف رسیده → غیرفعال کن
            $db->prepare("UPDATE tasks SET is_active=0 WHERE id=?")->execute([$taskId]);
            jsonOut(['ok' => false, 'error' => 'task_limit_reached', 'message' => tMsg($tid, 'ظرفیت این تسک تکمیل شده است', 'This task has reached its claim limit')]);
        }

        // برای تسک channel_join: بررسی عضویت در کانال
        if ($task['type'] === 'channel_join') {
            $member = checkChannelMembership($tid, $task['target']);
            if (!$member) {
                jsonOut(['ok' => false, 'error' => 'not_joined', 'message' => tMsg($tid, 'ابتدا در کانال عضو شوید', 'Please join the channel first')]);
            }
        }

        dbBeginWithRetry();
        try {
            $db->prepare("INSERT OR IGNORE INTO user_tasks (telegram_id, task_id) VALUES (?, ?)")
                ->execute([$tid, $taskId]);
            // ★ پاداش تسک به موجودی اضافه می‌شود اما قفل می‌شود (باید بازی شود قبل از برداشت)
            $db->prepare("UPDATE users SET balance=balance+?, locked_balance=locked_balance+? WHERE telegram_id=?")
                ->execute([(int)$task['reward'], (int)$task['reward'], $tid]);
            // ★ افزایش claims_count
            $db->prepare("UPDATE tasks SET claims_count=claims_count+1 WHERE id=?")
                ->execute([$taskId]);
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'task','پاداش تسک: " . $task['title'] . " (قفل‌شده)')")
                ->execute([$tid, (int)$task['reward']]);
            $sBal = $db->prepare("SELECT balance, locked_balance FROM users WHERE telegram_id=?");
            $sBal->execute([$tid]);
            $row = $sBal->fetch(PDO::FETCH_ASSOC);
            $newBalance = (float)($row['balance'] ?? 0);
            $newLocked = (float)($row['locked_balance'] ?? 0);
            // ★ بررسی سقف: اگر claims_count + 1 >= max_claims → تسک را غیرفعال کن
            if ($maxClaims > 0 && ($claimsCount + 1) >= $maxClaims) {
                $db->prepare("UPDATE tasks SET is_active=0 WHERE id=?")->execute([$taskId]);
            }
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        // ★ بررسی پاداش دعوت: اگر کاربر معرف داشت و هنوز پاداش نداده‌ایم و حداقل یک تسک انجام داده
        tryProcessReferralReward($tid);

        jsonOut(['ok' => true, 'reward' => (float)$task['reward'], 'balance' => $newBalance, 'locked_balance' => $newLocked, 'withdrawable_balance' => max(0, $newBalance - $newLocked), 'title' => $task['title']]);
    }

    // ============================================================
    //  ★ endpoint: برترین‌ها (۱۰ کاربر برتر بر اساس گردش مالی)
    // ============================================================
    if ($action === 'leaderboard') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $rows = $db->query("SELECT telegram_id, username, first_name, display_name, total_wagered, photo_url, show_profile_photo FROM users WHERE total_wagered > 0 ORDER BY total_wagered DESC LIMIT 10");
        $topUsers = [];
        $i = 1;
        foreach ($rows->fetchAll(PDO::FETCH_ASSOC) as $u) {
            $displayName = !empty($u['display_name']) ? $u['display_name'] : ($u['first_name'] ?? '');
            $topUsers[] = [
                'rank'          => $i++,
                'telegram_id'   => (int)$u['telegram_id'],
                'username'      => $u['username'] ?? '',
                'first_name'    => $displayName,
                'display_name'  => $u['display_name'] ?? '',
                'total_wagered' => (float)$u['total_wagered'],
                // ★ عکس پروفایل برای نمایش در برترین‌ها
                'show_photo'    => (int)($u['show_profile_photo'] ?? 1),
                'photo_url'     => !empty($u['photo_url']) ? $u['photo_url'] : '',
            ];
        }
        // رتبه خود کاربر
        $myRank = 0;
        $myWagered = 0;
        if ($tid) {
            $sMe = $db->prepare("SELECT total_wagered FROM users WHERE telegram_id=?");
            $sMe->execute([$tid]);
            $myWagered = (float)$sMe->fetchColumn();
            if ($myWagered > 0) {
                $sRank = $db->prepare("SELECT COUNT(*)+1 FROM users WHERE total_wagered > ?");
                $sRank->execute([$myWagered]);
                $myRank = (int)$sRank->fetchColumn();
            }
        }
        jsonOut(['ok' => true, 'top_users' => $topUsers, 'my_rank' => $myRank, 'my_wagered' => $myWagered]);
    }

    // ============================================================
    //  ★ endpoint: ایجاد اتاق بازی دوز (شروع matchmaking)
    // ============================================================
    if ($action === 'tictactoe_create_room') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $wager = (float)($_POST['wager'] ?? 0);
        if ($wager < MIN_BET_POINTS) {
            jsonOut(['ok' => false, 'error' => 'invalid_bet', 'min_bet' => MIN_BET_POINTS]);
        }

        // بررسی موجودی کافی (شخص باید حداقل wager داشته باشد)
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $bal = (int)$s->fetchColumn();
        if ($bal < $wager) {
            jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal]);
        }

        // لغو اتاق‌های قبلی منتظر همین کاربر (در صورت وجود)
        $db->prepare("UPDATE ttt_rooms SET status='cancelled' WHERE creator_id=? AND status='waiting'")
            ->execute([$tid]);

        $db->prepare("INSERT INTO ttt_rooms (creator_id, wager, status) VALUES (?, ?, 'waiting')")
            ->execute([$tid, $wager]);
        $roomId = (int)$db->lastInsertId();

        jsonOut(['ok' => true, 'room_id' => $roomId, 'wager' => $wager]);
    }

    // ============================================================
    //  ★ endpoint: لیست اتاق‌های منتظر (waiting rooms)
    // ============================================================
    if ($action === 'tictactoe_list_rooms') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        // ★ لغو خودکار اتاق‌های قدیمی‌تر از ۲ دقیقه بدون حریف
        // شرط کاربر در زمان ساخت اتاق کسر نمی‌شود (فقط در زمان join کسر می‌شود)،
        // پس فقط اتاق را به‌عنوان expired علامت‌گذاری می‌کنیم.
        $db->exec("UPDATE ttt_rooms SET status='expired' WHERE status='waiting' AND created_at < datetime('now', '-2 minutes')");

        // ★ پاکسازی اتاق‌های matched که بازیشان تمام شده → status به 'completed' تغییر می‌کند
        //   این کار از انباشت اتاق‌های matched قدیمی جلوگیری می‌کند و باعث می‌شود
        //   کلاینت سازنده با ورود مجدد به صفحه دوز، بازی‌های تمام‌شده را به‌اشتباه
        //   به‌عنوان بازی فعال تشخیص ندهد.
        try {
            $db->exec("UPDATE ttt_rooms SET status='completed' WHERE status='matched' AND id IN (SELECT room_id FROM ttt_games WHERE status='finished')");
        } catch (Exception $e) {}

        // اتاق خود کاربر (اگر دارد)
        $myRoomStmt = $db->prepare("SELECT * FROM ttt_rooms WHERE creator_id=? AND status='waiting' ORDER BY id DESC LIMIT 1");
        $myRoomStmt->execute([$tid]);
        $myRoom = $myRoomStmt->fetch(PDO::FETCH_ASSOC);

        // ★ بررسی بازی فعال برای سازنده‌ی اتاق:
        //   وقتی حریف به اتاق می‌پیوندد، status اتاق از 'waiting' به 'matched' تغییر می‌کند
        //   و یک رکورد در ttt_games ساخته می‌شود. کلاینت سازنده در حال polling لیست اتاق‌هاست
        //   و my_room او null می‌شود. باید game_id فعال را برگردانیم تا کلاینت به‌صورت خودکار
        //   وارد صفحه‌ی بازی شود.
        //   ★ فقط بازی‌های status='playing' برگردانده می‌شوند — بازی‌های 'finished' نباید
        //     باعث ورود خودکار به صفحه بازی شوند (در غیر این صورت با ورود مجدد کاربر به
        //     صفحه دوز، پیام اشتباه «حریف پیدا شد» نمایش داده می‌شد برای بازی‌های قدیمی).
        $activeGameId = 0;
        if (!$myRoom) {
            // اتاق waiting نیست → ممکن است اخیراً matched شده باشد
            // جدیدترین اتاق matched برای این کاربر را پیدا کن
            $matchedStmt = $db->prepare("SELECT id FROM ttt_rooms WHERE creator_id=? AND status='matched' ORDER BY id DESC LIMIT 1");
            $matchedStmt->execute([$tid]);
            $matchedRoomId = (int)$matchedStmt->fetchColumn();
            if ($matchedRoomId > 0) {
                // ★ فقط بازی‌های در حال اجرا (playing) — نه بازی‌های تمام‌شده
                $gameStmt = $db->prepare("SELECT id FROM ttt_games WHERE room_id=? AND status='playing' ORDER BY id DESC LIMIT 1");
                $gameStmt->execute([$matchedRoomId]);
                $activeGameId = (int)$gameStmt->fetchColumn();
            }
        }

        // لیست اتاق‌های دیگران
        $roomsStmt = $db->prepare("SELECT r.id, r.creator_id, r.wager, r.created_at, u.username, u.first_name, u.display_name, u.photo_url, u.show_profile_photo FROM ttt_rooms r LEFT JOIN users u ON r.creator_id=u.telegram_id WHERE r.status='waiting' AND r.creator_id != ? ORDER BY r.wager DESC, r.id DESC LIMIT 20");
        $roomsStmt->execute([$tid]);
        $rooms = [];
        foreach ($roomsStmt->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $roomDisplayName = !empty($r['display_name']) ? $r['display_name'] : ($r['first_name'] ?? '');
            $rooms[] = [
                'id'         => (int)$r['id'],
                'creator_id' => (int)$r['creator_id'],
                'wager'      => (int)$r['wager'],
                'username'   => $r['username'] ?? '',
                'first_name' => $roomDisplayName,
                'display_name' => $r['display_name'] ?? '',
                // ★ عکس پروفایل کاربر برای نمایش در لیست اتاق‌ها
                'show_photo' => (int)($r['show_profile_photo'] ?? 1),
                'photo_url'  => !empty($r['photo_url']) ? $r['photo_url'] : '',
                'created_at' => $r['created_at'],
            ];
        }
        jsonOut([
            'ok'               => true,
            'rooms'            => $rooms,
            'my_room'          => $myRoom ? [
                'id'         => (int)$myRoom['id'],
                'wager'      => (int)$myRoom['wager'],
                'created_at' => $myRoom['created_at'],
            ] : null,
            'active_game_id'   => $activeGameId,
        ]);
    }

    // ============================================================
    //  ★ endpoint: لغو اتاق خود
    // ============================================================
    if ($action === 'tictactoe_cancel_room') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $stmt = $db->prepare("UPDATE ttt_rooms SET status='cancelled' WHERE creator_id=? AND status='waiting'");
        $stmt->execute([$tid]);
        jsonOut(['ok' => true]);
    }

    // ============================================================
    //  ★ endpoint: پیوستن به اتاق و شروع بازی
    // ============================================================
    if ($action === 'tictactoe_join_room') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $roomId = (int)($_POST['room_id'] ?? 0);

        // ★ بررسی ضد تقلب
        $rStmt0 = $db->prepare("SELECT wager FROM ttt_rooms WHERE id=? AND status='waiting'");
        $rStmt0->execute([$roomId]);
        $wagerForCheck = (int)$rStmt0->fetchColumn();
        $antiCheat = checkAntiCheat($tid, $wagerForCheck > 0 ? $wagerForCheck : 1, 'tictactoe');
        if (!$antiCheat['ok']) {
            jsonOut(['ok' => false, 'error' => $antiCheat['error'], 'message' => $antiCheat['message'] ?? '']);
        }

        // قفل اتاق برای جلوگیری از race condition
        dbBeginWithRetry();
        try {
           $rStmt = $db->prepare("SELECT * FROM ttt_rooms WHERE id=?");

            $rStmt->execute([$roomId]);
            $room = $rStmt->fetch(PDO::FETCH_ASSOC);
            if (!$room || $room['status'] !== 'waiting') {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'room_not_available']);
            }
            $creatorId = (int)$room['creator_id'];
            $wager = (int)$room['wager'];
            if ($creatorId === $tid) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'cannot_join_own_room']);
            }
            // بررسی موجودی هر دو بازیکن
            $sBal1 = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
            $sBal1->execute([$creatorId]);
            $bal1 = (int)$sBal1->fetchColumn();
            $sBal2 = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
            $sBal2->execute([$tid]);
            $bal2 = (int)$sBal2->fetchColumn();
            if ($bal1 < $wager) {
                // سازنده دیگر موجودی کافی ندارد → اتاق را لغو کن
                $db->prepare("UPDATE ttt_rooms SET status='cancelled' WHERE id=?")->execute([$roomId]);
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'creator_insufficient']);
            }
            if ($bal2 < $wager) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal2, 'min_needed' => $wager]);
            }
            // کسر شرط از هر دو بازیکن + کاهش موجودی قفل‌شده
            $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                ->execute([$wager, $wager, $wager, $creatorId]);
            $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                ->execute([$wager, $wager, $wager, $tid]);
            // علامت‌گذاری اتاق به عنوان شروع شده
            $db->prepare("UPDATE ttt_rooms SET status='matched' WHERE id=?")->execute([$roomId]);
            // تعیین تصادفی بازیکن اول
            $firstPlayer = (mt_rand(0, 1) === 0) ? 1 : 2;
            // ایجاد رکورد بازی
            $boardStr = str_repeat('0', TTT_BOARD_SIZE * TTT_BOARD_SIZE);
            $db->prepare("INSERT INTO ttt_games (room_id, player1_id, player2_id, wager_total, board, current_turn, status, last_move_at) VALUES (?, ?, ?, ?, ?, ?, 'playing', CURRENT_TIMESTAMP)")
                ->execute([$roomId, $creatorId, $tid, $wager * 2, $boardStr, $firstPlayer]);
            $gameId = (int)$db->lastInsertId();
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        jsonOut(['ok' => true, 'game_id' => $gameId, 'first_player' => $firstPlayer]);
    }

    // ============================================================
    //  ★ endpoint: وضعیت بازی (برای polling)
    // ============================================================
    if ($action === 'tictactoe_game_state') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $gameId = (int)($_POST['game_id'] ?? 0);
        $g = $db->prepare("SELECT * FROM ttt_games WHERE id=?");
        $g->execute([$gameId]);
        $game = $g->fetch(PDO::FETCH_ASSOC);
        if (!$game) jsonOut(['ok' => false, 'error' => 'game_not_found']);

        $p1Id = (int)$game['player1_id'];
        $p2Id = (int)$game['player2_id'];
        // بررسی اینکه کاربر در این بازی هست یا نه
        if ($tid !== $p1Id && $tid !== $p2Id) {
            jsonOut(['ok' => false, 'error' => 'not_in_game']);
        }

        $winner = (int)$game['winner'];
        $currentTurn = (int)$game['current_turn'];
        $status = $game['status'];

        // ★ بررسی تایم‌اوت: اگر بیش از ۳۰ ثانیه از حرکت آخر گذشته، حریف برنده است
        if ($status === 'playing') {
            $lastMoveTs = strtotime($game['last_move_at']);
            $elapsed = time() - $lastMoveTs;
            if ($elapsed > TTT_MOVE_TIMEOUT) {
                // بازیکنی که نوبتش بود باخته → حریف برنده
                $loserNum = $currentTurn; // 1 یا 2
                $winnerNum = ($loserNum === 1) ? 2 : 1;
                $winnerId = ($winnerNum === 1) ? $p1Id : $p2Id;
                $loserId = ($loserNum === 1) ? $p1Id : $p2Id;
                tttFinishGame((int)$game['id'], $winnerId, $loserId, (int)$game['wager_total'], 'timeout');
                // رفرش مقادیر
                $g->execute([$gameId]);
                $game = $g->fetch(PDO::FETCH_ASSOC);
                $winner = (int)$game['winner'];
                $status = $game['status'];
            }
        }

        // تعیین شماره بازیکن (1 یا 2) و نوبت فعلی از دید کاربر
        $myPlayerNum = ($tid === $p1Id) ? 1 : 2;
        $isMyTurn = ($status === 'playing' && $currentTurn === $myPlayerNum);

        // اطلاعات حریف
        $oppId = ($tid === $p1Id) ? $p2Id : $p1Id;
        $oStmt = $db->prepare("SELECT username, first_name, display_name, photo_url, show_profile_photo FROM users WHERE telegram_id=?");
        $oStmt->execute([$oppId]);
        $opp = $oStmt->fetch(PDO::FETCH_ASSOC);
        $oppDisplayName = !empty($opp['display_name']) ? $opp['display_name'] : ($opp['first_name'] ?? '');

        // زمان باقی‌مانده تا تایم‌اوت (اگر نوبت من است یا حریف)
        $timeLeft = 0;
        if ($status === 'playing') {
            $lastMoveTs = strtotime($game['last_move_at']);
            $elapsed = time() - $lastMoveTs;
            $timeLeft = max(0, TTT_MOVE_TIMEOUT - $elapsed);
        }

        jsonOut([
            'ok'           => true,
            'game_id'      => (int)$game['id'],
            'board'        => $game['board'],
            'status'       => $status,
            'current_turn' => $currentTurn,
            'winner'       => $winner,
            'my_player'    => $myPlayerNum,
            'is_my_turn'   => $isMyTurn,
            'wager_total'  => (int)$game['wager_total'],
            'opponent'     => [
                'telegram_id' => $oppId,
                'username'    => $opp['username'] ?? '',
                'first_name'  => $oppDisplayName,
                'display_name' => $opp['display_name'] ?? '',
                // ★ عکس پروفایل حریف برای نمایش در صفحه بازی
                'show_photo' => (int)($opp['show_profile_photo'] ?? 1),
                'photo_url'  => !empty($opp['photo_url']) ? $opp['photo_url'] : '',
            ],
            'time_left'    => $timeLeft,
        ]);
    }

    // ============================================================
    //  ★ endpoint: انجام حرکت در بازی
    // ============================================================
    if ($action === 'tictactoe_make_move') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $gameId = (int)($_POST['game_id'] ?? 0);
        $cellIdx = (int)($_POST['cell'] ?? -1);
        $totalCells = TTT_BOARD_SIZE * TTT_BOARD_SIZE;
        if ($cellIdx < 0 || $cellIdx >= $totalCells) {
            jsonOut(['ok' => false, 'error' => 'invalid_cell']);
        }

        dbBeginWithRetry();
        try {
            $g = $db->prepare("SELECT * FROM ttt_games WHERE id=?");
            $g->execute([$gameId]);
            $game = $g->fetch(PDO::FETCH_ASSOC);
            if (!$game) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'game_not_found']);
            }
            if ($game['status'] !== 'playing') {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'game_over']);
            }
            $p1Id = (int)$game['player1_id'];
            $p2Id = (int)($game['player2_id']);
            $myPlayerNum = ($tid === $p1Id) ? 1 : 2;
            if ($tid !== $p1Id && $tid !== $p2Id) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'not_in_game']);
            }
            if ((int)$game['current_turn'] !== $myPlayerNum) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'not_your_turn']);
            }
            // بررسی تایم‌اوت (ممکن است قبل از حرکت، تایم‌اوت رخ داده باشد)
            $lastMoveTs = strtotime($game['last_move_at']);
            if ((time() - $lastMoveTs) > TTT_MOVE_TIMEOUT) {
                $loserNum = (int)$game['current_turn'];
                $winnerNum = ($loserNum === 1) ? 2 : 1;
                $winnerId = ($winnerNum === 1) ? $p1Id : $p2Id;
                $loserId = ($loserNum === 1) ? $p1Id : $p2Id;
                // ★ tttFinishGame داخل همین تراکنش اجرا می‌شود (inTransaction تشخیص می‌دهد)
                //   و باید COMMIT شود تا نتیجه تایم‌اوت ذخیره شود. قبلاً ROLLBACK می‌زدیم
                //   و تمام کارهای tttFinishGame از بین می‌رفت → برنده پاداش نمی‌گرفت.
                tttFinishGame($gameId, $winnerId, $loserId, (int)$game['wager_total'], 'timeout');
                $db->exec("COMMIT");
                jsonOut(['ok' => false, 'error' => 'timeout']);
            }
            // بررسی اینکه خانه خالی است
            $board = $game['board'];
            if ($board[$cellIdx] !== '0') {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'cell_taken']);
            }
            // قرار دادن مهره
            $board[$cellIdx] = (string)$myPlayerNum;
            $newBoard = $board;
            // بررسی برد
            $winnerNum = tttCheckWin($newBoard, $myPlayerNum);
            // تعیین بازیکن بعدی
            $nextTurn = ($myPlayerNum === 1) ? 2 : 1;
            if ($winnerNum === $myPlayerNum) {
                // ★ کاربر برنده شد.
                //   فقط board را آپدیت می‌کنیم؛ تعیین winner و status='finished'
                //   و اعطای پاداش، همگی در tttFinishGame به‌صورت اتمیک انجام می‌شود.
                //   دلیل: قبلاً status را اینجا 'finished' می‌کردیم، سپس tttFinishGame
                //   با guard "status==='playing'" آن را رد می‌کرد و پاداش اعطا نمی‌شد.
                $winnerId = ($myPlayerNum === 1) ? $p1Id : $p2Id;
                $loserId = ($myPlayerNum === 1) ? $p2Id : $p1Id;
                $db->prepare("UPDATE ttt_games SET board=?, last_move_at=CURRENT_TIMESTAMP WHERE id=?")
                    ->execute([$newBoard, $gameId]);
                tttFinishGame($gameId, $winnerId, $loserId, (int)$game['wager_total'], 'win');
            } else {
                // بررسی مساوی (آیا خانه خالی باقی مانده؟)
                $hasEmpty = (strpos($newBoard, '0') !== false);
                if (!$hasEmpty) {
                    // مساوی → برگرداندن شرط‌ها
                    $db->prepare("UPDATE ttt_games SET board=?, winner=-1, status='finished', last_move_at=CURRENT_TIMESTAMP WHERE id=?")
                        ->execute([$newBoard, $gameId]);
                    $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")->execute([(int)$game['wager_total'] / 2, $p1Id]);
                    $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")->execute([(int)$game['wager_total'] / 2, $p2Id]);
                    $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'ttt_tie','بازی دوز مساوی - برگشت شرط')")
                        ->execute([$p1Id, (int)$game['wager_total'] / 2]);
                    $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'ttt_tie','بازی دوز مساوی - برگشت شرط')")
                        ->execute([$p2Id, (int)$game['wager_total'] / 2]);
                } else {
                    // بازی ادامه دارد
                    $db->prepare("UPDATE ttt_games SET board=?, current_turn=?, last_move_at=CURRENT_TIMESTAMP WHERE id=?")
                        ->execute([$newBoard, $nextTurn, $gameId]);
                }
            }
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error', '_dbg' => $e->getMessage()]);
        }

        // ★ دیباگ: اطلاعات برد را در پاسخ قرار بده تا در کنسول مرورگر قابل بررسی باشد
        jsonOut(['ok' => true, '_dbg' => [
            'board' => $newBoard,
            'winCheck' => $winnerNum,
            'player' => $myPlayerNum,
            'isWin' => ($winnerNum === $myPlayerNum),
        ]]);
    }

    // ============================================================
    //  ★ endpoint: لغو بازی (forfeit) — حریف برنده می‌شود
    // ============================================================
    if ($action === 'tictactoe_leave_game') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $gameId = (int)($_POST['game_id'] ?? 0);
        $g = $db->prepare("SELECT * FROM ttt_games WHERE id=?");
        $g->execute([$gameId]);
        $game = $g->fetch(PDO::FETCH_ASSOC);
        if (!$game || $game['status'] !== 'playing') {
            jsonOut(['ok' => false, 'error' => 'game_not_active']);
        }
        $p1Id = (int)$game['player1_id'];
        $p2Id = (int)$game['player2_id'];
        if ($tid !== $p1Id && $tid !== $p2Id) {
            jsonOut(['ok' => false, 'error' => 'not_in_game']);
        }
        // تسلیم → حریف برنده
        $loserId = $tid;
        $winnerId = ($tid === $p1Id) ? $p2Id : $p1Id;
        tttFinishGame($gameId, $winnerId, $loserId, (int)$game['wager_total'], 'forfeit');
        jsonOut(['ok' => true]);
    }

    // ============================================================
    //  ★★★ Arena Battle — مسابقه مشترک چندنفره ★★★
    // ============================================================

    // ====== وضعیت مسابقه آرنا (polling) ======
    if ($action === 'arena_state') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        // ★ پردازش تغییرات وضعیت مسابقه
        arenaProcessTransitions();

        // ★ گرفتن مسابقه فعال
        $m = arenaGetActiveMatch();

        if (!$m) {
            // هیچ مسابقه فعالی وجود ندارد
            jsonOut([
                'ok' => true,
                'status' => 'idle',
                'match_id' => 0,
                'players' => [],
                'my_bet' => 0,
                'my_color_index' => 0,
                'min_bet' => MIN_BET_POINTS,
                'max_players' => ARENA_MAX_PLAYERS,
            ]);
        }

        $matchId = (int)$m['id'];
        $status = $m['status'];
        $seed = (int)$m['seed'];

        // ★ گرفتن لیست بازیکنان — JOIN با users برای دریافت display_name و show_profile_photo و photo_url فعلی
        $bStmt = $db->prepare("SELECT ab.*, u.display_name, u.first_name, u.username, u.show_profile_photo, u.photo_url FROM arena_bets ab LEFT JOIN users u ON ab.telegram_id=u.telegram_id WHERE ab.match_id=? ORDER BY ab.id ASC");
        $bStmt->execute([$matchId]);
        $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

        $players = [];
        $myBet = 0;
        $myColorIndex = 0;
        $totalPot = 0;
        foreach ($bets as $i => $b) {
            $pid = (int)$b['telegram_id'];
            $bet = (float)$b['bet'];
            $totalPot += $bet;
            // ★ نام فعلی: اول display_name، سپس first_name، سپس نام ثبت‌شده در bet
            $currentName = !empty($b['display_name']) ? $b['display_name'] : (!empty($b['first_name']) ? $b['first_name'] : $b['name']);
            $players[] = [
                'telegram_id' => $pid,
                'name' => $currentName,
                'bet' => $bet,
                'color_index' => (int)$b['color_index'],
                'is_me' => ($pid === $tid),
                'show_photo'    => (int)($b['show_profile_photo'] ?? 1),
                // ★ عکس پروفایل کاربر — فقط اگر show_profile_photo روشن باشد در کلاینت نمایش داده می‌شود
                'photo_url'     => !empty($b['photo_url']) ? $b['photo_url'] : '',
            ];
            if ($pid === $tid) {
                $myBet = $bet;
                $myColorIndex = (int)$b['color_index'];
            }
        }

        $winnerId = (int)$m['winner_id'];

        // ★ محاسبه سود/زیان کاربر در صورت پایان
        $myProfit = 0;
        if ($status === 'finished' && $myBet > 0) {
            if ($tid === $winnerId) {
                $myProfit = $totalPot - $myBet;
            } else {
                $myProfit = -$myBet;
            }
        }

        // ★ محاسبه زمان‌های باقی‌مانده
        $countdownLeft = 0;
        $playingLeft = 0;
        $now = time();
        if ($status === 'countdown') {
            $cdStart = strtotime($m['countdown_started_at']);
            $elapsed = $now - $cdStart;
            $countdownLeft = max(0, ARENA_COUNTDOWN_SEC - $elapsed);
        } else if ($status === 'playing') {
            $plStart = strtotime($m['playing_started_at']);
            $elapsed = $now - $plStart;
            $playingLeft = max(0, ARENA_PLAYING_SEC - $elapsed);
        }

        // ★ نرخ تبدیل برای نمایش جایزه بالقوه
        $starsToPoints = getStarsToPoints();

        jsonOut([
            'ok' => true,
            'status' => $status,
            'match_id' => $matchId,
            'seed' => $seed,
            'round_num' => (int)$m['round_num'],
            'players' => $players,
            'winner_id' => $winnerId,
            'ball_final_x' => (float)($m['ball_final_x'] ?? 0),
            'ball_final_y' => (float)($m['ball_final_y'] ?? 0),
            'wager_total' => $totalPot,
            'my_bet' => $myBet,
            'my_color_index' => $myColorIndex,
            'my_profit' => $myProfit,
            'countdown_left' => $countdownLeft,
            'playing_left' => $playingLeft,
            'min_bet' => MIN_BET_POINTS,
            'max_players' => ARENA_MAX_PLAYERS,
            'lang' => getUserLang($tid),
        ]);
    }

    // ====== پیوستن به مسابقه آرنا ======
    if ($action === 'arena_join') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $wager = (float)($_POST['wager'] ?? 0);
        if ($wager < MIN_BET_POINTS) {
            jsonOut(['ok' => false, 'error' => 'invalid_bet', 'min_bet' => MIN_BET_POINTS]);
        }

        // بررسی موجودی
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $bal = (float)$s->fetchColumn();
        if ($bal < $wager) {
            jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal]);
        }

        // ★ پردازش تغییرات وضعیت
        arenaProcessTransitions();

        // ★ گرفتن مسابقه فعال
        $m = arenaGetActiveMatch();

        if (!$m) {
            // ★ ساخت مسابقه جدید
            $seed = mt_rand(1, 999999999);
            $roundNum = (int)$db->query("SELECT COALESCE(MAX(round_num), 0) + 1 FROM arena_match")->fetchColumn();
            $db->prepare("INSERT INTO arena_match (status, seed, round_num, countdown_started_at) VALUES ('countdown', ?, ?, CURRENT_TIMESTAMP)")
                ->execute([$seed, $roundNum]);
            $matchId = (int)$db->lastInsertId();
        } else if ($m['status'] !== 'countdown') {
            // مسابقه در حال انجام است — نمی‌توان پیوست
            jsonOut(['ok' => false, 'error' => 'match_in_progress', 'status' => $m['status']]);
        } else {
            $matchId = (int)$m['id'];
        }

        // ★ بررسی تعداد بازیکنان
        $pcStmt = $db->prepare("SELECT COUNT(*) FROM arena_bets WHERE match_id=?");
        $pcStmt->execute([$matchId]);
        $playerCount = (int)$pcStmt->fetchColumn();
        if ($playerCount >= ARENA_MAX_PLAYERS) {
            jsonOut(['ok' => false, 'error' => 'match_full']);
        }

        // ★ گرفتن اطلاعات کاربر
        $uInfo = $db->prepare("SELECT username, first_name FROM users WHERE telegram_id=?");
        $uInfo->execute([$tid]);
        $uData = $uInfo->fetch(PDO::FETCH_ASSOC);
        $playerName = getUserDisplayName($tid, $uData);

        // ★ بررسی ضد تقلب
        $antiCheat = checkAntiCheat($tid, $wager, 'arena');
        if (!$antiCheat['ok']) {
            jsonOut(['ok' => false, 'error' => $antiCheat['error'], 'message' => $antiCheat['message'] ?? '']);
        }

        dbBeginWithRetry();
        try {
            // ★ بررسی اینکه قبلاً پیوسته یا نه
            $chk = $db->prepare("SELECT id, bet FROM arena_bets WHERE match_id=? AND telegram_id=?");
            $chk->execute([$matchId, $tid]);
            $existing = $chk->fetch(PDO::FETCH_ASSOC);

            if ($existing) {
                // قبلاً پیوسته — موجودی کافی برای افزایش؟
                $newBet = (int)$existing['bet'] + $wager;
                $s2 = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
                $s2->execute([$tid]);
                $bal2 = (int)$s2->fetchColumn();
                if ($bal2 < $wager) {
                    safeRollback();
                    jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal2]);
                }
                $db->prepare("UPDATE arena_bets SET bet=? WHERE id=?")->execute([$newBet, $existing['id']]);
                $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                    ->execute([$wager, $wager, $wager, $tid]);
            } else {
                // بازیکن جدید
                $colorIndex = $playerCount; // رنگ بر اساس ترتیب ورود
                $db->prepare("INSERT INTO arena_bets (match_id, telegram_id, bet, color_index, name) VALUES (?, ?, ?, ?, ?)")
                    ->execute([$matchId, $tid, $wager, $colorIndex, $playerName]);
                $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                    ->execute([$wager, $wager, $wager, $tid]);
            }
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        jsonOut(['ok' => true, 'match_id' => $matchId]);
    }

    // ============================================================
    //  ★★★ تاریخچه بازی آرنا — ۱۰ مسابقه اخیر ★★★
    //  آخرین مسابقات تمام‌شده/بایگانی‌شده همراه با برنده، بازیکنان و جایزه
    // ============================================================
    if ($action === 'arena_history') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        // ★ گرفتن ۱۰ مسابقه اخیر که وضعیت آن‌ها finished/archived/cancelled است
        $stmt = $db->query("SELECT am.id, am.round_num, am.winner_id, am.status, am.finished_at, am.created_at
                            FROM arena_match am
                            WHERE am.status IN ('finished', 'archived', 'cancelled')
                            ORDER BY am.id DESC
                            LIMIT 10");
        $matches = $stmt->fetchAll(PDO::FETCH_ASSOC);

        $history = [];
        foreach ($matches as $match) {
            $matchId = (int)$match['id'];
            $winnerId = (int)$match['winner_id'];

            // ★ گرفتن بازیکنان این مسابقه — JOIN با users برای نام فعلی و عکس پروفایل
            $bStmt = $db->prepare("SELECT ab.telegram_id, ab.name, ab.bet, ab.color_index, u.display_name, u.first_name, u.username, u.show_profile_photo, u.photo_url FROM arena_bets ab LEFT JOIN users u ON ab.telegram_id=u.telegram_id WHERE ab.match_id=? ORDER BY ab.id ASC");
            $bStmt->execute([$matchId]);
            $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

            $players = [];
            $totalPot = 0;
            $winnerName = '';
            $winnerBet = 0;
            $winnerPhoto = '';
            $winnerShowPhoto = 1;
            $myBet = 0;
            $myProfit = 0;

            foreach ($bets as $b) {
                $pid = (int)$b['telegram_id'];
                $bet = (float)$b['bet'];
                $totalPot += $bet;
                $isWinner = ($pid === $winnerId);
                // ★ نام فعلی: اول display_name، سپس first_name، سپس نام ثبت‌شده
                $currentName = !empty($b['display_name']) ? $b['display_name'] : (!empty($b['first_name']) ? $b['first_name'] : $b['name']);
                if ($isWinner) {
                    $winnerName = $currentName;
                    $winnerBet = $bet;
                    $winnerPhoto = !empty($b['photo_url']) ? $b['photo_url'] : '';
                    $winnerShowPhoto = (int)($b['show_profile_photo'] ?? 1);
                }
                if ($pid === $tid) {
                    $myBet = $bet;
                    $myProfit = $isWinner ? ($totalPot - $bet) : -$bet;
                    // نکته: my_profit به‌صورت نسبتی محاسبه می‌شود، در پایان با totalPot نهایی اصلاح می‌شود
                }
                $players[] = [
                    'telegram_id' => $pid,
                    'name'        => $currentName,
                    'bet'         => $bet,
                    'color_index' => (int)$b['color_index'],
                    'is_winner'   => $isWinner,
                    // ★ عکس پروفایل برای نمایش در لیست بازیکنان تاریخچه
                    'show_photo'  => (int)($b['show_profile_photo'] ?? 1),
                    'photo_url'   => !empty($b['photo_url']) ? $b['photo_url'] : '',
                ];
            }

            // ★ اصلاح my_profit با totalPot نهایی
            if ($myBet > 0) {
                $myProfit = ($tid === $winnerId) ? ($totalPot - $myBet) : -$myBet;
            }

            // ★ اگر winnerName از bets گرفته نشد (مثلاً cancelled)، از users بگیر
            if (empty($winnerName) && $winnerId > 0) {
                $wStmt = $db->prepare("SELECT first_name, username, display_name, photo_url, show_profile_photo FROM users WHERE telegram_id=?");
                $wStmt->execute([$winnerId]);
                $w = $wStmt->fetch(PDO::FETCH_ASSOC);
                if ($w) {
                    $winnerName = !empty($w['display_name']) ? $w['display_name'] : ($w['first_name'] ?: ($w['username'] ?: ('User ' . $winnerId)));
                    $winnerPhoto = !empty($w['photo_url']) ? $w['photo_url'] : '';
                    $winnerShowPhoto = (int)($w['show_profile_photo'] ?? 1);
                }
            }

            $history[] = [
                'match_id'        => $matchId,
                'round_num'       => (int)$match['round_num'],
                'winner_id'       => $winnerId,
                'winner_name'     => $winnerName,
                'winner_bet'      => $winnerBet,
                // ★ عکس پروفایل برنده برای نمایش در تاریخچه
                'winner_photo'    => $winnerPhoto,
                'winner_show_photo' => $winnerShowPhoto,
                'status'          => $match['status'],
                'total_pot'       => $totalPot,
                'players_count'   => count($players),
                'players'         => $players,
                'finished_at'     => $match['finished_at'] ?: $match['created_at'],
                'my_participated' => ($myBet > 0),
                'my_bet'          => $myBet,
                'my_won'          => ($tid === $winnerId && $winnerId > 0),
                'my_profit'       => $myProfit,
            ];
        }

        jsonOut(['ok' => true, 'history' => $history, 'lang' => getUserLang($tid)]);
    }

    // ============================================================
    //  ★★★ بازی انفجار مشترک (Crash Multiplayer) ★★★
    //  همه کاربران یک ضریب می‌بینند، یک لیست بازیکنان زنده دارد
    // ============================================================

    // ====== وضعیت مسابقه انفجار (polling) ======
    if ($action === 'crash_state') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        // ★ پردازش تغییرات وضعیت
        crashProcessTransitions();

        $m = crashGetActiveMatch();

        if (!$m) {
            // در حالت idle (نباید رخ دهد چون crashProcessTransitions یک مسابقه می‌سازد)
            jsonOut([
                'ok' => true,
                'status' => 'idle',
                'match_id' => 0,
                'players' => [],
                'my_bet' => 0,
                'my_cashed_out_at' => 0,
                'crash_point' => 1,
                'multiplier' => 1,
                'countdown_left' => 0,
                'running_left' => 0,
                'round_num' => 0,
                'min_bet' => MIN_BET_POINTS,
            ]);
        }

        $matchId = (int)$m['id'];
        $status = $m['status'];
        $crashPoint = (float)$m['crash_point'];

        // ★ نکته: SAFETY CAP در crashGenCrashPoint اعمال شده، پس اینجا نیازی به آن نیست.
        //   اما برای backward compatibility با مسابقات قدیمی (که crash_point ممکن است
        //   بزرگ‌تر از maxReachable باشد)، اینجا هم اعمال می‌کنیم.
        $maxReachable = floor(exp(0.16 * CRASH_RUNNING_SEC) * 0.93 * 100) / 100;
        if ($crashPoint > $maxReachable) {
            $crashPoint = $maxReachable;
        }

        // ★ گرفتن لیست بازیکنان — JOIN با users برای دریافت display_name و show_profile_photo و photo_url فعلی
        $bStmt = $db->prepare("SELECT cb.*, u.display_name, u.first_name, u.username, u.show_profile_photo, u.photo_url FROM crash_bets cb LEFT JOIN users u ON cb.telegram_id=u.telegram_id WHERE cb.match_id=? ORDER BY cb.id ASC");
        $bStmt->execute([$matchId]);
        $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

        $players = [];
        $myBet = 0;
        $myCashedOutAt = 0;
        $myProfit = 0;
        foreach ($bets as $b) {
            $pid = (int)$b['telegram_id'];
            // ★ نام فعلی: اول display_name، سپس first_name، سپس نام ثبت‌شده در bet
            $currentName = !empty($b['display_name']) ? $b['display_name'] : (!empty($b['first_name']) ? $b['first_name'] : $b['name']);
            $players[] = [
                'telegram_id'   => $pid,
                'name'          => $currentName,
                'bet'           => (float)$b['bet'],
                'cashed_out_at' => (float)$b['cashed_out_at'],
                'profit'        => (float)$b['cashed_out_profit'],
                'is_me'         => ($pid === $tid),
                'show_photo'    => (int)($b['show_profile_photo'] ?? 1),
                // ★ عکس پروفایل کاربر — فقط اگر show_profile_photo روشن باشد در کلاینت نمایش داده می‌شود
                'photo_url'     => !empty($b['photo_url']) ? $b['photo_url'] : '',
            ];
            if ($pid === $tid) {
                $myBet = (float)$b['bet'];
                $myCashedOutAt = (float)$b['cashed_out_at'];
                $myProfit = (float)$b['cashed_out_profit'];
            }
        }

        // ★ محاسبه ضریب فعلی بر اساس زمان elapsed از شروع running
        //   ★ FIX: استفاده از microtime(true) به‌جای time() برای دقت میلی‌ثانیه
        //   قبلاً time() فقط ثانیه صحیح می‌داد که باعث می‌شد ضریب سرور از کلاینت عقب‌تر باشد.
        $multiplier = 1.0;
        $countdownLeft = 0;
        $runningLeft = 0;
        if ($status === 'running') {
            $plStart = strtotime($m['running_started_at']);
            $elapsed = microtime(true) - $plStart;
            // همان فرمول کلاینت: mult = e^(0.16 * t)
            $multiplier = max(1.0, exp(0.16 * $elapsed));
            if ($multiplier >= $crashPoint) {
                $multiplier = $crashPoint;
            }
            $runningLeft = max(0, CRASH_RUNNING_SEC - $elapsed);
        } else if ($status === 'countdown') {
            $cdStart = strtotime($m['countdown_started_at']);
            $elapsed = microtime(true) - $cdStart;
            $countdownLeft = max(0, CRASH_COUNTDOWN_SEC - $elapsed);
        } else if ($status === 'finished') {
            $multiplier = $crashPoint;
        }

        jsonOut([
            'ok'                 => true,
            'status'             => $status,
            'match_id'           => $matchId,
            'crash_point'        => $crashPoint,
            'multiplier'         => round($multiplier, 2),
            'players'            => $players,
            'my_bet'             => $myBet,
            'my_cashed_out_at'   => $myCashedOutAt,
            'my_profit'          => $myProfit,
            'countdown_left'     => $countdownLeft,
            'running_left'       => $runningLeft,
            'round_num'          => (int)$m['round_num'],
            'min_bet'            => MIN_BET_POINTS,
        ]);
    }

    // ====== ثبت شرط انفجار ======
    if ($action === 'crash_join') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $wager = (float)($_POST['wager'] ?? 0);
        if ($wager < MIN_BET_POINTS) {
            jsonOut(['ok' => false, 'error' => 'invalid_bet', 'min_bet' => MIN_BET_POINTS]);
        }

        // ★ پردازش تغییرات وضعیت (خارج از تراکنش برای جلوگیری از nested transaction)
        crashProcessTransitions();

        $m = crashGetActiveMatch();
        if (!$m) {
            // نباید رخ دهد
            jsonOut(['ok' => false, 'error' => 'no_active_match']);
        }
        if ($m['status'] !== 'countdown') {
            jsonOut(['ok' => false, 'error' => 'match_in_progress', 'status' => $m['status']]);
        }

        $matchId = (int)$m['id'];

        // ★ بررسی ضد تقلب (خارج از تراکنش)
        $antiCheat = checkAntiCheat($tid, $wager, 'crash');
        if (!$antiCheat['ok']) {
            jsonOut(['ok' => false, 'error' => $antiCheat['error'], 'message' => $antiCheat['message'] ?? '']);
        }

        // ★ FIX RACE CONDITION + OPTIMIZATION:
        //   قبلاً ۳ query SELECT قبل از تراکنش انجام می‌شد (balance, bet وجود, user info).
        //   این کار کند بود و race condition داشت.
        //   حالا همه چیز در یک تراکنش انجام می‌شود:
        //   1. INSERT اتمیک با UNIQUE(match_id, telegram_id) → جلوگیری از شرط دوگانه
        //   2. UPDATE اتمیک موجودی با WHERE balance >= wager → جلوگیری از موجودی منفی
        //   3. اگر INSERT یا UPDATE شکست خورد، خطای مناسب برگردانده می‌شود
        dbBeginWithRetry();
        try {
            // ★ گرفتن اطلاعات کاربر برای نام (داخل تراکنش برای کاهش latency)
            $uInfo = $db->prepare("SELECT username, first_name, balance FROM users WHERE telegram_id=?");
            $uInfo->execute([$tid]);
            $uData = $uInfo->fetch(PDO::FETCH_ASSOC);
            if (!$uData) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'user_not_found']);
            }
            $playerName = getUserDisplayName($tid, $uData);

            // ★ INSERT اتمیک — UNIQUE(match_id, telegram_id) از شرط دوگانه جلوگیری می‌کند
            //   اگر کاربر قبلاً شرط گذاشته باشد، این INSERT شکست می‌خورد.
            try {
                $db->prepare("INSERT INTO crash_bets (match_id, telegram_id, bet, name) VALUES (?, ?, ?, ?)")
                    ->execute([$matchId, $tid, $wager, $playerName]);
            } catch (PDOException $e) {
                safeRollback();
                // ★ بررسی اینکه آیا خطا به‌خاطر UNIQUE constraint است یا چیز دیگر
                if (strpos($e->getMessage(), 'UNIQUE') !== false || strpos($e->getMessage(), 'unique') !== false || strpos($e->getMessage(), 'constraint') !== false) {
                    jsonOut(['ok' => false, 'error' => 'already_joined']);
                }
                throw $e;
            }

            // ★ UPDATE اتمیک موجودی — اگر موجودی کافی نباشد،rowCount=0 می‌شود
            //   این کار از race condition جلوگیری می‌کند: حتی اگر دو درخواست همزمان بیایند،
            //   فقط یکی از آنها می‌تواند موجودی را کسر کند.
            $updStmt = $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=? AND balance >= ?");
            $updStmt->execute([$wager, $wager, $wager, $tid, $wager]);
            $updated = $updStmt->rowCount();

            if ($updated === 0) {
                // ★ موجودی کافی نیست — باید شرط را هم حذف کنیم (rollback)
                safeRollback();
                $balStmt = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
                $balStmt->execute([$tid]);
                $bal = (float)$balStmt->fetchColumn();
                jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal]);
            }

            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        jsonOut(['ok' => true, 'match_id' => $matchId]);
    }

    // ====== برداشت از انفجار (Cash Out) ======
    if ($action === 'crash_cashout') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        // ★ پردازش تغییرات وضعیت (خارج از تراکنش برای جلوگیری از nested transaction)
        crashProcessTransitions();

        // ★ بررسی اولیه سریع — بدون query اضافه
        //   اگر وضعیت finished است، کاربر دیر کرده و نیازی به باز کردن تراکنش نیست
        $m = crashGetActiveMatch();
        if (!$m || $m['status'] !== 'running') {
            jsonOut(['ok' => false, 'error' => 'not_running']);
        }

        $matchId = (int)$m['id'];
        $crashPoint = (float)$m['crash_point'];

        // ★ SAFETY CAP: محدود کردن crash_point به حداکثر قابل دستیابی کلاینت
        //   (این فقط برای محاسبه multiplier استفاده می‌شود، نه برای تغییر مقدار ذخیره‌شده)
        $maxReachable = floor(exp(0.16 * CRASH_RUNNING_SEC) * 0.93 * 100) / 100;
        if ($crashPoint > $maxReachable) {
            $crashPoint = $maxReachable;
        }

        // ★ FIX باگ دقت زمان (مهم‌ترین اصلاح این نسخه):
        //   قبلاً سرور از time() استفاده می‌کرد که فقط ثانیه صحیح می‌دهد.
        //   این باعث می‌شد ضریب محاسبه‌شده در سرور همیشه کمتر از ضریبی باشد که کاربر در صفحه می‌بیند.
        //   مثلاً کاربر در 2.85 ثانیه دکمه می‌زد و 1.58x را می‌دید،
        //   ولی سرور با time() فقط 2 ثانیه می‌دید و 1.37x محاسبه می‌کرد.
        //   راه‌حل: ۱) microtime(true) برای دقت میلی‌ثانیه
        //          ۲) کلاینت multiplier خود را می‌فرستد و سرور آن را validation می‌کند

        // ★ محاسبه multiplier سرور با microtime(true) — دقت میلی‌ثانیه
        $plStart = strtotime($m['running_started_at']);
        $nowMicro = microtime(true);  // ثانیه اعشاری با دقت میکروثانیه
        $elapsedMicro = $nowMicro - $plStart;
        $serverMult = max(1.0, exp(0.16 * $elapsedMicro));

        // ★ دریافت multiplier کلاینت (اگر ارسال شده)
        $clientMult = (float)($_POST['client_mult'] ?? 0);

        // ★ Validation: multiplier کلاینت باید در محدوده معقول باشد
        //   - حداقل 1.0
        //   - حداکثر crashPoint
        //   - نزدیک به multiplier سرور (با tolerance 5٪ برای جبران latency شبکه)
        $validClientMult = false;
        if ($clientMult >= 1.0 && $clientMult <= $crashPoint) {
            $tolerance = 0.05; // 5٪ — برای جبران latency شبکه
            $upperBound = $serverMult * (1 + $tolerance);
            if ($clientMult <= $upperBound) {
                $validClientMult = true;
            }
        }

        // ★ انتخاب multiplier نهایی:
        //   - اگر client_mult معتبر است: از min(client_mult, server_mult) استفاده کن
        //     (منصفانه: کاربر چیزی که دیده را می‌گیرد، اما نمی‌تواند تقلب کند)
        //   - اگر client_mult نامعتبر است: از server_mult استفاده کن
        if ($validClientMult) {
            $multiplier = min($clientMult, $serverMult);
        } else {
            $multiplier = $serverMult;
        }

        // ★ بررسی سریع: اگر ضریب فعلی از crash_point بیشتر شده، دور منفجر شده
        if ($multiplier >= $crashPoint) {
            jsonOut(['ok' => false, 'error' => 'already_crashed']);
        }

        // ★ FIX CRITICAL RACE CONDITION:
        //   قبلاً SELECT و UPDATE جدا بودند، که اجازه می‌داد دو درخواست همزمان
        //   هر دو از بررسی عبور کنند و دو بار سود بگیرند.
        //   حالا با یک UPDATE اتمیک (WHERE cashed_out_at=0) این مشکل حل شده.
        //   اگر rowCount() = 0 باشد، یعنی یا قبلاً cashout کرده، یا bet ندارد.
        dbBeginWithRetry();
        try {
            // ★ آپدیت اتمیک: فقط اگر cashed_out_at=0 است، آپدیت کن
            //   این کار از race condition جلوگیری می‌کند — حتی اگر دو درخواست همزمان بیایند،
            //   فقط یکی از آنها می‌تواند رکورد را آپدیت کند (به دلیل قفل SQLite).
            $updStmt = $db->prepare("UPDATE crash_bets SET cashed_out_at=?, cashed_out_profit=? WHERE match_id=? AND telegram_id=? AND cashed_out_at=0");
            $updStmt->execute([$multiplier, 0, $matchId, $tid]);
            $updated = $updStmt->rowCount();

            if ($updated === 0) {
                // ★ یا قبلاً cashout کرده، یا bet ندارد — بررسی کن
                safeRollback();
                $chk = $db->prepare("SELECT cashed_out_at FROM crash_bets WHERE match_id=? AND telegram_id=?");
                $chk->execute([$matchId, $tid]);
                $existing = $chk->fetch(PDO::FETCH_ASSOC);
                if (!$existing) {
                    jsonOut(['ok' => false, 'error' => 'no_bet']);
                }
                if ((float)$existing['cashed_out_at'] > 0) {
                    jsonOut(['ok' => false, 'error' => 'already_cashed_out']);
                }
                // ★ اگر اینجا رسید، یعنی bet هست و cashed_out_at=0 است، اما آپدیت نشد
                //   این ممکن است به‌خاطر رقابت با crashFinishMatch باشد (دور در حین cashout تمام شده)
                jsonOut(['ok' => false, 'error' => 'already_crashed']);
            }

            // ★ حالا که رکورد با موفقیت آپدیت شد، bet و profit را بخوان
            $chk = $db->prepare("SELECT bet, cashed_out_at, cashed_out_profit FROM crash_bets WHERE match_id=? AND telegram_id=?");
            $chk->execute([$matchId, $tid]);
            $bet = $chk->fetch(PDO::FETCH_ASSOC);
            $betAmount = (float)$bet['bet'];
            $cashoutMult = (float)$bet['cashed_out_at'];

            // ★ محاسبه دقیق profit و آپدیت نهایی
            //   (از cashoutMult که در رکورد ذخیره شده استفاده می‌کنیم، نه $multiplier محلی،
            //    تا اطمینان حاصل شود که مقدار نهایی با ذخیره‌شده مطابقت دارد)
            $profit = round($betAmount * ($cashoutMult - 1), 2);
            $totalReturn = $betAmount + $profit; // شرط + سود به کاربر برمی‌گردد

            // ★ آپدیت profit نهایی (قبلاً 0 ذخیره شده بود تا race condition جلوگیری شود)
            $db->prepare("UPDATE crash_bets SET cashed_out_profit=? WHERE match_id=? AND telegram_id=?")
                ->execute([$profit, $matchId, $tid]);

            // ★ افزودن شرط + سود به موجودی کاربر
            $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
                ->execute([$totalReturn, $tid]);
            // ★ ثبت تراکنش برد
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'win','برداشت در انفجار: " . round($cashoutMult, 2) . "x')")
                ->execute([$tid, $profit]);
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        jsonOut([
            'ok'         => true,
            'multiplier' => round($cashoutMult, 2),
            'profit'     => $profit,
            'total_return' => $totalReturn,
            // ★ اطلاع به کلاینت که multiplier نهایی چیست (برای همگام‌سازی UI)
            'server_multiplier' => round($serverMult, 2),
        ]);
    }

    // ============================================================
    //  ★★★ سیستم قرعه‌کشی (Lottery) — API برای مینی‌اپ ★★★
    // ============================================================

    // ====== لیست قرعه‌کشی‌های فعال + بلیت‌های کاربر ======
    if ($action === 'lottery_list') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        // ★ پردازش قرعه‌کشی‌های زمان‌ گذشته
        processLotteryDraws();

        // گرفتن قرعه‌کشی‌های فعال
        $rows = $db->query("SELECT * FROM lotteries WHERE status='active' ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
        $activeLotteries = [];
        foreach ($rows as $l) {
            $ticketsSold = (int)$l['tickets_sold'];
            $ticketCount = (int)$l['ticket_count'];
            // محاسبه زمان باقی‌مانده تا قرعه‌کشی (به ثانیه)
            $drawTs = strtotime($l['draw_at']);
            $secondsLeft = max(0, $drawTs - time());
            $activeLotteries[] = [
                'id'             => (int)$l['id'],
                'name'           => $l['name'],
                'ticket_count'   => $ticketCount,
                'tickets_sold'   => $ticketsSold,
                'tickets_left'   => max(0, $ticketCount - $ticketsSold),
                'prize_stars'    => (int)$l['prize_stars'],
                'ticket_price'   => LOTTERY_TICKET_PRICE,
                'seconds_left'   => $secondsLeft,
                'created_at'     => $l['created_at'],
                'draw_at'        => $l['draw_at'],
            ];
        }

        // بلیت‌های کاربر در همه قرعه‌کشی‌ها (فعال + انجام‌شده)
        $myTickets = [];
        $tStmt = $db->prepare("SELECT lt.id, lt.lottery_id, lt.ticket_number, lt.purchased_at, l.name, l.prize_stars, l.status, l.winner_ticket_id FROM lottery_tickets lt LEFT JOIN lotteries l ON lt.lottery_id=l.id WHERE lt.telegram_id=? ORDER BY lt.id DESC LIMIT 50");
        $tStmt->execute([$tid]);
        foreach ($tStmt->fetchAll(PDO::FETCH_ASSOC) as $t) {
            $status = 'waiting'; // در انتظار قرعه‌کشی
            if ($t['status'] === 'drawn') {
                $status = ((int)$t['winner_ticket_id'] === (int)$t['ticket_number']) ? 'won' : 'lost';
            } else if ($t['status'] === 'cancelled') {
                $status = 'cancelled';
            }
            $myTickets[] = [
                'id'             => (int)$t['id'],
                'lottery_id'     => (int)$t['lottery_id'],
                'lottery_name'   => $t['name'] ?: '',
                'ticket_number'  => sprintf('%07d', (int)$t['ticket_number']),
                'prize_stars'    => (int)$t['prize_stars'],
                'status'         => $status,
                'purchased_at'   => $t['purchased_at'],
            ];
        }

        jsonOut([
            'ok'             => true,
            'lotteries'      => $activeLotteries,
            'my_tickets'     => $myTickets,
            'ticket_price'   => LOTTERY_TICKET_PRICE,
            'lang'           => getUserLang($tid),
        ]);
    }

    // ====== خرید بلیت قرعه‌کشی ======
    if ($action === 'lottery_buy_ticket') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $lotteryId = (int)($_POST['lottery_id'] ?? 0);
        $ticketPrice = LOTTERY_TICKET_PRICE;

        // پردازش قرعه‌کشی‌های گذشته
        processLotteryDraws();

        // ★ بررسی ضد تقلب
        $antiCheat = checkAntiCheat($tid, $ticketPrice, 'lottery');
        if (!$antiCheat['ok']) {
            jsonOut(['ok' => false, 'error' => $antiCheat['error'], 'message' => $antiCheat['message'] ?? '']);
        }

        dbBeginWithRetry();
        try {
            // قفل رکورد قرعه‌کشی برای جلوگیری از race condition
            $lStmt = $db->prepare("SELECT * FROM lotteries WHERE id=? AND status='active'");
            $lStmt->execute([$lotteryId]);
            $lot = $lStmt->fetch(PDO::FETCH_ASSOC);
            if (!$lot) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'lottery_not_found']);
            }
            // بررسی ظرفیت بلیت
            if ((int)$lot['tickets_sold'] >= (int)$lot['ticket_count']) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'sold_out']);
            }
            // بررسی موجودی کاربر
            $sBal = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
            $sBal->execute([$tid]);
            $bal = (float)$sBal->fetchColumn();
            if ($bal < $ticketPrice) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal]);
            }

            // تولید شماره بلیت ۷ رقمی یکتا برای این قرعه‌کشی
            $ticketNum = 0;
            $attempts = 0;
            while ($attempts < 50) {
                $ticketNum = mt_rand(LOTTERY_TICKET_NUM_MIN, LOTTERY_TICKET_NUM_MAX);
                $chkStmt = $db->prepare("SELECT id FROM lottery_tickets WHERE lottery_id=? AND ticket_number=?");
                $chkStmt->execute([$lotteryId, $ticketNum]);
                if (!$chkStmt->fetch()) break;
                $attempts++;
            }
            if ($ticketNum === 0) {
                safeRollback();
                jsonOut(['ok' => false, 'error' => 'ticket_generation_failed']);
            }

            // ثبت بلیت
            $db->prepare("INSERT INTO lottery_tickets (lottery_id, telegram_id, ticket_number) VALUES (?, ?, ?)")
                ->execute([$lotteryId, $tid, $ticketNum]);
            // کسر هزینه از موجودی کاربر + کاهش موجودی قفل‌شده
            $db->prepare("UPDATE users SET balance=balance-?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                ->execute([$ticketPrice, $ticketPrice, $tid]);
            // افزایش شمارنده بلیت‌های فروخته‌شده
            $db->prepare("UPDATE lotteries SET tickets_sold=tickets_sold+1 WHERE id=?")
                ->execute([$lotteryId]);
            // ثبت تراکنش خرید بلیت
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'lottery_ticket',?)")
                ->execute([$tid, $ticketPrice, 'خرید بلیت قرعه‌کشی #' . $lotteryId . ' - ' . $lot['name']]);

            // اگر همه بلیت‌ها فروخته شد، قرعه‌کشی را فوراً انجام بده
            if ((int)$lot['tickets_sold'] + 1 >= (int)$lot['ticket_count']) {
                // ابتدا commit کن تا داده‌ها ذخیره شوند، سپس قرعه‌کشی را انجام بده
                $db->exec("COMMIT");
                lotteryDraw($lotteryId);
            } else {
                $db->exec("COMMIT");
            }
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        // گرفتن موجودی جدید
        $sBal2 = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $sBal2->execute([$tid]);
        $newBalance = (float)$sBal2->fetchColumn();

        jsonOut([
            'ok'             => true,
            'ticket_number'  => sprintf('%07d', $ticketNum),
            'lottery_id'     => $lotteryId,
            'lottery_name'   => $lot['name'],
            'balance'        => $newBalance,
        ]);
    }

    // ============================================================
    //  ★★★ endpoint: اطلاعات سیستم دعوت (برای صفحه دعوت در مینی‌اپ) ★★★
    //  برمی‌گرداند: روش فعال، درصد کمیسیون، ستاره هدیه، آمار کاربر
    // ============================================================
    if ($action === 'referral_info') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $mode = getReferralMode();
        $commissionPercent = getReferralCommissionPercent();
        $perInviteStars = getReferralPerInviteStars();

        // ★ آمار کاربر دعوت‌کننده
        $myInvitesCount = 0;
        $myRewardsTotal = 0;
        if ($tid) {
            // تعداد کاربرانی که این کاربر را معرفی کرده‌اند
            $cntStmt = $db->prepare("SELECT COUNT(*) FROM users WHERE referred_by=?");
            $cntStmt->execute([$tid]);
            $myInvitesCount = (int)$cntStmt->fetchColumn();
            // مجموع پاداش‌های دریافتی از دعوت
            $rewStmt = $db->prepare("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE telegram_id=? AND type='referral'");
            $rewStmt->execute([$tid]);
            $myRewardsTotal = (float)$rewStmt->fetchColumn();
        }

        // ★ ساخت لینک دعوت
        $refLink = 'https://t.me/' . BOT_USERNAME . '?start=' . ($tid ?: '0');

        // ★ توضیح روش به فارسی
        if ($mode === 'per_invite') {
            $modeLabel = 'هدیه به ازای هر دعوت';
            $rewardText = "+" . fmt($perInviteStars) . " استارز به ازای هر دعوت موفق";
            $conditionText = "دوست دعوت‌شده باید در کانال‌های اجباری عضو شود";
        } else {
            $modeLabel = 'کمیسیون از واریز';
            $rewardText = $commissionPercent . "٪ از هر واریز دوست دعوت‌شده";
            $conditionText = "با هر واریز دوست شما، کمیسیون پرداخت می‌شود";
        }

        jsonOut([
            'ok'                  => true,
            'mode'                => $mode,
            'mode_label'          => $modeLabel,
            'commission_percent'  => $commissionPercent,
            'per_invite_stars'    => $perInviteStars,
            'reward_text'         => $rewardText,
            'condition_text'      => $conditionText,
            'ref_link'            => $refLink,
            'my_invites_count'    => $myInvitesCount,
            'my_rewards_total'    => $myRewardsTotal,
            'lang'                => getUserLang($tid),
        ]);
    }
// ============================================================
//  ★ endpoint: دریافت تنظیمات پروفایل کاربر
// ============================================================
if ($action === 'get_profile') {
    $initDataStr = $_POST['init_data'] ?? '';
    $initData = validateInitData($initDataStr);
    $tid = 0;
    if (!$initData) {
        if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
        else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
    } else {
        $userJson = json_decode($initData['user'] ?? '{}', true);
        $tid = (int)($userJson['id'] ?? 0);
        if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
    }

    $s = $db->prepare("SELECT display_name, show_profile_photo, first_name, username, photo_url FROM users WHERE telegram_id=?");
    $s->execute([$tid]);
    $row = $s->fetch(PDO::FETCH_ASSOC);
    if (!$row) jsonOut(['ok' => false, 'error' => 'user_not_found']);

    jsonOut([
        'ok' => true,
        'display_name' => $row['display_name'] ?? '',
        'show_profile_photo' => (int)($row['show_profile_photo'] ?? 1),
        'telegram_first_name' => $row['first_name'] ?? '',
        'telegram_username' => $row['username'] ?? '',
        // ★ عکس پروفایل کاربر فعلی
        'photo_url' => $row['photo_url'] ?? '',
    ]);
}

// ============================================================
//  ★ endpoint: به‌روزرسانی تنظیمات پروفایل (نام نمایشی + نمایش عکس)
// ============================================================
if ($action === 'update_profile') {
    $initDataStr = $_POST['init_data'] ?? '';
    $initData = validateInitData($initDataStr);
    $tid = 0;
    if (!$initData) {
        if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
        else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
    } else {
        $userJson = json_decode($initData['user'] ?? '{}', true);
        $tid = (int)($userJson['id'] ?? 0);
        if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
    }
    if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

    $displayName = trim($_POST['display_name'] ?? '');
    $showPhoto = isset($_POST['show_profile_photo']) ? (int)$_POST['show_profile_photo'] : null;

    // ★ اعتبارسنجی نام نمایشی: حداکثر ۵۰ کاراکتر، حذف کاراکترهای کنترلی
    if ($displayName !== '') {
        $displayName = mb_substr($displayName, 0, 50);
        $displayName = preg_replace('/[\x00-\x1F\x7F]/u', '', $displayName);
    }

    try {
        if ($showPhoto !== null) {
            $showPhoto = $showPhoto ? 1 : 0;
            $db->prepare("UPDATE users SET show_profile_photo=? WHERE telegram_id=?")
                ->execute([$showPhoto, $tid]);
        }
        if ($displayName !== '') {
            $db->prepare("UPDATE users SET display_name=? WHERE telegram_id=?")
                ->execute([$displayName, $tid]);
        }
        // ★ دریافت مقادیر جدید برای پاسخ
        $s = $db->prepare("SELECT display_name, show_profile_photo, photo_url FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $row = $s->fetch(PDO::FETCH_ASSOC);
        jsonOut([
            'ok' => true,
            'display_name' => $row['display_name'] ?? '',
            'show_profile_photo' => (int)($row['show_profile_photo'] ?? 1),
            'photo_url' => $row['photo_url'] ?? '',
        ]);
    } catch (Exception $e) {
        jsonOut(['ok' => false, 'error' => 'db_error']);
    }
}

    // ============================================================
    //  ★★★ بازی گرم یا سرد چندنفره (Hot or Cold Multiplayer) ★★★
    //  همه کاربران یک مسابقه را می‌بینند
    //  کاربر تیم گرم یا سرد را انتخاب می‌کند و شرط می‌گذارد
    //  توپ ۵ ثانیه حرکت می‌کند و هر جا متوقف شود (بر اساس نسبت شرط‌ها) تیم برنده مشخص می‌شود
    //  کل شرط‌های تیم بازنده بین برندگان تیم برنده به نسبت شرط تقسیم می‌شود
    // ============================================================

    // ====== وضعیت مسابقه گرم یا سرد (polling) ======
    if ($action === 'hotcold_state') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        // ★ پردازش تغییرات وضعیت
        hotcoldProcessTransitions();

        $m = hotcoldGetActiveMatch();

        if (!$m) {
            jsonOut([
                'ok' => true,
                'status' => 'idle',
                'match_id' => 0,
                'players' => [],
                'hot_pool' => 0,
                'cold_pool' => 0,
                'my_bet' => 0,
                'my_team' => '',
                'countdown_left' => 0,
                'playing_left' => 0,
                'round_num' => 0,
                'min_bet' => MIN_BET_POINTS,
                'winner_team' => '',
                'my_profit' => 0,
            ]);
        }

        $matchId = (int)$m['id'];
        $status = $m['status'];
        $seed = (int)$m['seed'];
        $winnerTeam = $m['winner_team'] ?? '';
        $ballFinalX = (float)($m['ball_final_x'] ?? 0);

        // ★ گرفتن لیست بازیکنان
        $bStmt = $db->prepare("SELECT hb.*, u.display_name, u.first_name, u.username, u.photo_url, u.show_profile_photo FROM hotcold_bets hb LEFT JOIN users u ON hb.telegram_id=u.telegram_id WHERE hb.match_id=? ORDER BY hb.id ASC");
        $bStmt->execute([$matchId]);
        $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

        $players = [];
        $hotPool = 0;
        $coldPool = 0;
        $myBet = 0;
        $myTeam = '';
        foreach ($bets as $b) {
            $pid = (int)$b['telegram_id'];
            $bet = (float)$b['bet'];
            $team = $b['team'];
            if ($team === 'hot') $hotPool += $bet;
            else $coldPool += $bet;
            $currentName = !empty($b['display_name']) ? $b['display_name'] : (!empty($b['first_name']) ? $b['first_name'] : $b['name']);
            $players[] = [
                'telegram_id' => $pid,
                'name' => $currentName,
                'bet' => $bet,
                'team' => $team,
                'is_me' => ($pid === $tid),
                'show_photo' => (int)($b['show_profile_photo'] ?? 1),
                'photo_url' => !empty($b['photo_url']) ? $b['photo_url'] : '',
            ];
            if ($pid === $tid) {
                $myBet = $bet;
                $myTeam = $team;
            }
        }

        // ★ محاسبه سود کاربر در صورت پایان
        $myProfit = 0;
        if ($status === 'finished' && $myBet > 0) {
            // کل استخر = گرم + سرد
            $totalPot = $hotPool + $coldPool;
            $winnerPool = ($winnerTeam === 'hot') ? $hotPool : $coldPool;
            $loserPool = ($winnerTeam === 'hot') ? $coldPool : $hotPool;
            if ($myTeam === $winnerTeam && $winnerPool > 0) {
                // سهم نسبی از استخر بازنده + برگشت شرط خود
                $myShare = $myBet / $winnerPool * $loserPool;
                $myProfit = round($myShare, 2);
            } else {
                $myProfit = -$myBet;
            }
        }

        // ★ زمان‌های باقی‌مانده
        $countdownLeft = 0;
        $playingLeft = 0;
        $now = time();
        if ($status === 'countdown') {
            $cdStart = strtotime($m['countdown_started_at']);
            $countdownLeft = max(0, HOTCOLD_COUNTDOWN_SEC - ($now - $cdStart));
        } else if ($status === 'playing') {
            $plStart = strtotime($m['playing_started_at']);
            $playingLeft = max(0, HOTCOLD_PLAYING_SEC - ($now - $plStart));
        }

        jsonOut([
            'ok' => true,
            'status' => $status,
            'match_id' => $matchId,
            'seed' => $seed,
            'round_num' => (int)$m['round_num'],
            'players' => $players,
            'hot_pool' => $hotPool,
            'cold_pool' => $coldPool,
            'my_bet' => $myBet,
            'my_team' => $myTeam,
            'countdown_left' => $countdownLeft,
            'playing_left' => $playingLeft,
            'min_bet' => MIN_BET_POINTS,
            'winner_team' => $winnerTeam,
            'ball_final_x' => $ballFinalX,
            'my_profit' => $myProfit,
            'lang' => getUserLang($tid),
        ]);
    }

    // ====== پیوستن به مسابقه گرم یا سرد ======
    if ($action === 'hotcold_join') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        $wager = (float)($_POST['wager'] ?? 0);
        $team = trim($_POST['team'] ?? 'hot');
        if (!in_array($team, ['hot', 'cold'], true)) $team = 'hot';
        if ($wager < MIN_BET_POINTS) {
            jsonOut(['ok' => false, 'error' => 'invalid_bet', 'min_bet' => MIN_BET_POINTS]);
        }

        // بررسی موجودی
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$tid]);
        $bal = (float)$s->fetchColumn();
        if ($bal < $wager) {
            jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal]);
        }

        // ★ پردازش تغییرات وضعیت
        hotcoldProcessTransitions();

        $m = hotcoldGetActiveMatch();
        if (!$m) {
            $seed = mt_rand(1, 999999999);
            $roundNum = (int)$db->query("SELECT COALESCE(MAX(round_num), 0) + 1 FROM hotcold_match")->fetchColumn();
            $db->prepare("INSERT INTO hotcold_match (status, seed, round_num, countdown_started_at) VALUES ('countdown', ?, ?, CURRENT_TIMESTAMP)")
                ->execute([$seed, $roundNum]);
            $matchId = (int)$db->lastInsertId();
        } else if ($m['status'] !== 'countdown') {
            jsonOut(['ok' => false, 'error' => 'match_in_progress', 'status' => $m['status']]);
        } else {
            $matchId = (int)$m['id'];
        }

        // ★ اطلاعات کاربر
        $uInfo = $db->prepare("SELECT username, first_name FROM users WHERE telegram_id=?");
        $uInfo->execute([$tid]);
        $uData = $uInfo->fetch(PDO::FETCH_ASSOC);
        $playerName = getUserDisplayName($tid, $uData);

        // ★ ضد تقلب
        $antiCheat = checkAntiCheat($tid, $wager, 'hotcold');
        if (!$antiCheat['ok']) {
            jsonOut(['ok' => false, 'error' => $antiCheat['error'], 'message' => $antiCheat['message'] ?? '']);
        }

        dbBeginWithRetry();
        try {
            $chk = $db->prepare("SELECT id, bet, team FROM hotcold_bets WHERE match_id=? AND telegram_id=?");
            $chk->execute([$matchId, $tid]);
            $existing = $chk->fetch(PDO::FETCH_ASSOC);

            if ($existing) {
                // ★ کاربر قبلاً پیوسته — فقط افزایش شرط در همان تیم
                $newBet = (float)$existing['bet'] + $wager;
                $s2 = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
                $s2->execute([$tid]);
                $bal2 = (float)$s2->fetchColumn();
                if ($bal2 < $wager) {
                    safeRollback();
                    jsonOut(['ok' => false, 'error' => 'insufficient_balance', 'balance' => $bal2]);
                }
                $db->prepare("UPDATE hotcold_bets SET bet=? WHERE id=?")->execute([$newBet, $existing['id']]);
                $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                    ->execute([$wager, $wager, $wager, $tid]);
                $myTeam = $existing['team'];
            } else {
                $db->prepare("INSERT INTO hotcold_bets (match_id, telegram_id, bet, team, name) VALUES (?, ?, ?, ?, ?)")
                    ->execute([$matchId, $tid, $wager, $team, $playerName]);
                $db->prepare("UPDATE users SET balance=balance-?, total_wagered=total_wagered+?, locked_balance=MAX(0, locked_balance - ?) WHERE telegram_id=?")
                    ->execute([$wager, $wager, $wager, $tid]);
                $myTeam = $team;
            }
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        jsonOut(['ok' => true, 'match_id' => $matchId, 'my_team' => $myTeam]);
    }

    // ====== تاریخچه ۱۰ مسابقه اخیر گرم یا سرد ======
    if ($action === 'hotcold_history') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }

        $stmt = $db->query("SELECT id, round_num, winner_team, status, finished_at, created_at FROM hotcold_match WHERE status IN ('finished','archived','cancelled') ORDER BY id DESC LIMIT 10");
        $matches = $stmt->fetchAll(PDO::FETCH_ASSOC);

        $history = [];
        foreach ($matches as $match) {
            $matchId = (int)$match['id'];
            $winnerTeam = $match['winner_team'] ?? '';

            $bStmt = $db->prepare("SELECT hb.telegram_id, hb.bet, hb.team, u.display_name, u.first_name, u.username, u.photo_url, u.show_profile_photo FROM hotcold_bets hb LEFT JOIN users u ON hb.telegram_id=u.telegram_id WHERE hb.match_id=? ORDER BY hb.id ASC");
            $bStmt->execute([$matchId]);
            $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

            $players = [];
            $hotPool = 0;
            $coldPool = 0;
            $myBet = 0;
            $myTeam = '';
            $myProfit = 0;
            foreach ($bets as $b) {
                $pid = (int)$b['telegram_id'];
                $bet = (float)$b['bet'];
                $team = $b['team'];
                if ($team === 'hot') $hotPool += $bet;
                else $coldPool += $bet;
                $currentName = !empty($b['display_name']) ? $b['display_name'] : (!empty($b['first_name']) ? $b['first_name'] : 'کاربر');
                $players[] = [
                    'telegram_id' => $pid,
                    'name' => $currentName,
                    'bet' => $bet,
                    'team' => $team,
                    'show_photo' => (int)($b['show_profile_photo'] ?? 1),
                    'photo_url' => !empty($b['photo_url']) ? $b['photo_url'] : '',
                ];
                if ($pid === $tid) {
                    $myBet = $bet;
                    $myTeam = $team;
                }
            }
            $totalPot = $hotPool + $coldPool;
            if ($myBet > 0 && $winnerTeam) {
                $winnerPool = ($winnerTeam === 'hot') ? $hotPool : $coldPool;
                $loserPool = ($winnerTeam === 'hot') ? $coldPool : $hotPool;
                if ($myTeam === $winnerTeam && $winnerPool > 0) {
                    $myProfit = round($myBet / $winnerPool * $loserPool, 2);
                } else {
                    $myProfit = -$myBet;
                }
            }

            $history[] = [
                'match_id' => $matchId,
                'round_num' => (int)$match['round_num'],
                'winner_team' => $winnerTeam,
                'status' => $match['status'],
                'hot_pool' => $hotPool,
                'cold_pool' => $coldPool,
                'total_pot' => $totalPot,
                'players_count' => count($players),
                'players' => $players,
                'finished_at' => $match['finished_at'] ?: $match['created_at'],
                'my_bet' => $myBet,
                'my_team' => $myTeam,
                'my_won' => ($myTeam === $winnerTeam && $winnerTeam !== ''),
                'my_profit' => $myProfit,
            ];
        }

        jsonOut(['ok' => true, 'history' => $history, 'lang' => getUserLang($tid)]);
    }

    // ============================================================
    //  ★★★ پاداش نام پروفایل (Profile Username Reward) ★★★
    //  کاربر یوزرنیم ربات را در نام نمایشی تلگرام خود قرار می‌دهد
    //  هر ۲۴ ساعت یک‌بار می‌تواند پاداش (پیش‌فرض ۵ استارز) دریافت کند
    // ============================================================

    // ====== وضعیت پاداش نام پروفایل ======
    if ($action === 'profile_username_status') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        // ★ دریافت تنظیمات
        $enabled = (int)$db->query("SELECT value FROM bot_settings WHERE key='profile_username_enabled'")->fetchColumn();
        $rewardStars = (int)$db->query("SELECT value FROM bot_settings WHERE key='profile_username_reward_stars'")->fetchColumn();
        $cooldownHours = (int)$db->query("SELECT value FROM bot_settings WHERE key='profile_username_cooldown_hours'")->fetchColumn();
        if ($rewardStars <= 0) $rewardStars = 5;
        if ($cooldownHours <= 0) $cooldownHours = 24;

        // ★ دریافت نام فعلی کاربر از Telegram API
        $chatRes = apiRequest('getChat', ['chat_id' => $tid]);
        $currentFirstName = '';
        $currentLastName = '';
        $currentUsername = '';
        if ($chatRes['ok'] && isset($chatRes['result'])) {
            $currentFirstName = $chatRes['result']['first_name'] ?? '';
            $currentLastName = $chatRes['result']['last_name'] ?? '';
            $currentUsername = $chatRes['result']['username'] ?? '';
        }
        // ★ نام کامل (first + last) برای بررسی
        $fullName = trim($currentFirstName . ' ' . $currentLastName);

        // ★ بررسی اینکه آیا یوزرنیم ربات در نام قرار دارد
        //   بررسی case-insensitive و بدون @
        $botUsernameLower = strtolower(BOT_USERNAME);
        $fullNameLower = strtolower($fullName);
        $firstNameLower = strtolower($currentFirstName);
        // ★ تطبیق: یوزرنیم ربات باید در نام نمایشی (first_name یا full_name) باشد
        //   مثال‌های قابل قبول: "ali @starsbetgame"، "starsbetgame ali"، "@StarsBetGame"
        $hasUsername = (strpos($fullNameLower, $botUsernameLower) !== false) ||
                       (strpos($firstNameLower, $botUsernameLower) !== false) ||
                       (strpos($fullNameLower, '@' . $botUsernameLower) !== false);

        // ★ دریافت آخرین زمان دریافت پاداش
        $claimStmt = $db->prepare("SELECT last_claim_at, claim_count FROM profile_username_claims WHERE telegram_id=?");
        $claimStmt->execute([$tid]);
        $claimRow = $claimStmt->fetch(PDO::FETCH_ASSOC);
        $lastClaimAt = $claimRow ? $claimRow['last_claim_at'] : null;
        $claimCount = $claimRow ? (int)$claimRow['claim_count'] : 0;

        // ★ محاسبه زمان باقی‌مانده تا دریافت بعدی
        $canClaim = false;
        $secondsUntilNext = 0;
        if (!$hasUsername) {
            $canClaim = false;
        } else if ($lastClaimAt === null) {
            // اولین بار
            $canClaim = true;
        } else {
            $lastTs = strtotime($lastClaimAt);
            if ($lastTs !== false) {
                $cooldownSec = $cooldownHours * 3600;
                $elapsed = time() - $lastTs;
                if ($elapsed >= $cooldownSec) {
                    $canClaim = true;
                } else {
                    $secondsUntilNext = $cooldownSec - $elapsed;
                }
            } else {
                $canClaim = true;
            }
        }

        // ★ متن زمان باقی‌مانده به فارسی
        $remainingText = '';
        if ($secondsUntilNext > 0) {
            $h = floor($secondsUntilNext / 3600);
            $m = floor(($secondsUntilNext % 3600) / 60);
            $s = $secondsUntilNext % 60;
            if ($h > 0) {
                $remainingText = $h . ' ساعت و ' . $m . ' دقیقه';
            } else if ($m > 0) {
                $remainingText = $m . ' دقیقه و ' . $s . ' ثانیه';
            } else {
                $remainingText = $s . ' ثانیه';
            }
        }

        jsonOut([
            'ok' => true,
            'enabled' => (bool)$enabled,
            'has_username' => $hasUsername,
            'can_claim' => $canClaim,
            'last_claim_at' => $lastClaimAt,
            'claim_count' => $claimCount,
            'seconds_until_next' => $secondsUntilNext,
            'remaining_text' => $remainingText,
            'reward_stars' => $rewardStars,
            'cooldown_hours' => $cooldownHours,
            'bot_username' => BOT_USERNAME,
            'current_first_name' => $currentFirstName,
            'current_full_name' => $fullName,
            'lang' => getUserLang($tid),
        ]);
    }

    // ====== دریافت پاداش نام پروفایل ======
    if ($action === 'claim_profile_username') {
        $initDataStr = $_POST['init_data'] ?? '';
        $initData = validateInitData($initDataStr);
        $tid = 0;
        if (!$initData) {
            if (isset($_POST['test_id'])) $tid = (int)$_POST['test_id'];
            else jsonOut(['ok' => false, 'error' => 'unauthorized'], 401);
        } else {
            $userJson = json_decode($initData['user'] ?? '{}', true);
            $tid = (int)($userJson['id'] ?? 0);
            if (!$tid) jsonOut(['ok' => false, 'error' => 'invalid_user'], 401);
        }
        if (isUserBlocked($tid)) jsonOut(['ok' => false, 'error' => 'blocked'], 403);

        // ★ بررسی فعال بودن قابلیت
        $enabled = (int)$db->query("SELECT value FROM bot_settings WHERE key='profile_username_enabled'")->fetchColumn();
        if (!$enabled) {
            jsonOut(['ok' => false, 'error' => 'feature_disabled', 'message' => tMsg($tid, 'این قابلیت موقتاً غیرفعال است', 'This feature is temporarily disabled')]);
        }

        // ★ دریافت تنظیمات
        $rewardStars = (int)$db->query("SELECT value FROM bot_settings WHERE key='profile_username_reward_stars'")->fetchColumn();
        $cooldownHours = (int)$db->query("SELECT value FROM bot_settings WHERE key='profile_username_cooldown_hours'")->fetchColumn();
        if ($rewardStars <= 0) $rewardStars = 5;
        if ($cooldownHours <= 0) $cooldownHours = 24;

        // ★ دریافت نام فعلی کاربر از Telegram API (جدیدترین مقدار)
        $chatRes = apiRequest('getChat', ['chat_id' => $tid]);
        if (!$chatRes['ok'] || !isset($chatRes['result'])) {
            jsonOut(['ok' => false, 'error' => 'cannot_fetch_user', 'message' => tMsg($tid, 'خطا در دریافت اطلاعات کاربر. لطفاً ابتدا در ربات /start بزنید.', 'Error fetching user info. Please send /start to the bot first.')]);
        }
        $currentFirstName = $chatRes['result']['first_name'] ?? '';
        $currentLastName = $chatRes['result']['last_name'] ?? '';
        $fullName = trim($currentFirstName . ' ' . $currentLastName);

        // ★ بررسی وجود یوزرنیم ربات در نام
        $botUsernameLower = strtolower(BOT_USERNAME);
        $fullNameLower = strtolower($fullName);
        $firstNameLower = strtolower($currentFirstName);
        $hasUsername = (strpos($fullNameLower, $botUsernameLower) !== false) ||
                       (strpos($firstNameLower, $botUsernameLower) !== false) ||
                       (strpos($fullNameLower, '@' . $botUsernameLower) !== false);

        if (!$hasUsername) {
            jsonOut([
                'ok' => false,
                'error' => 'username_not_set',
                'message' => tMsg($tid,
                    'یوزرنیم ربات (@' . BOT_USERNAME . ') در نام نمایشی تلگرام شما یافت نشد. لطفاً آن را در تنظیمات تلگرام خود اضافه کنید و دوباره بررسی کنید.',
                    'Bot username (@' . BOT_USERNAME . ') not found in your Telegram display name. Please add it in your Telegram settings and check again.'),
                'current_first_name' => $currentFirstName,
            ]);
        }

        // ★ بررسی زمان cooldown (۲۴ ساعت)
        $claimStmt = $db->prepare("SELECT last_claim_at FROM profile_username_claims WHERE telegram_id=?");
        $claimStmt->execute([$tid]);
        $claimRow = $claimStmt->fetch(PDO::FETCH_ASSOC);
        $lastClaimAt = $claimRow ? $claimRow['last_claim_at'] : null;

        if ($lastClaimAt !== null) {
            $lastTs = strtotime($lastClaimAt);
            if ($lastTs !== false) {
                $cooldownSec = $cooldownHours * 3600;
                $elapsed = time() - $lastTs;
                if ($elapsed < $cooldownSec) {
                    $secondsLeft = $cooldownSec - $elapsed;
                    $h = floor($secondsLeft / 3600);
                    $m = floor(($secondsLeft % 3600) / 60);
                    $timeText = $h > 0 ? ($h . ' ساعت و ' . $m . ' دقیقه') : ($m . ' دقیقه');
                    jsonOut([
                        'ok' => false,
                        'error' => 'cooldown_active',
                        'message' => tMsg($tid,
                            'شما قبلاً پاداش را دریافت کرده‌اید. ' . $timeText . ' دیگر می‌توانید دوباره دریافت کنید.',
                            'You have already claimed the reward. You can claim again in ' . $timeText . '.'),
                        'seconds_left' => $secondsLeft,
                    ]);
                }
            }
        }

        // ★ همه چیز درست است → پرداخت پاداش
        dbBeginWithRetry();
        try {
            // ★ ثبت/به‌روزرسانی رکورد دریافت (روش دو مرحله‌ای برای سازگاری با SQLite قدیمی)
            //   ابتدا INSERT OR IGNORE (اگر رکورد وجود ندارد، وارد می‌کند)
            //   سپس UPDATE (اگر رکورد وجود دارد، به‌روزرسانی می‌کند)
            $db->prepare("INSERT OR IGNORE INTO profile_username_claims (telegram_id, last_claim_at, claim_count, created_at) VALUES (?, CURRENT_TIMESTAMP, 0, CURRENT_TIMESTAMP)")
                ->execute([$tid]);
            $db->prepare("UPDATE profile_username_claims SET last_claim_at=CURRENT_TIMESTAMP, claim_count=claim_count+1 WHERE telegram_id=?")
                ->execute([$tid]);
            // ★ پاداش به موجودی و locked_balance اضافه می‌شود (مثل کد هدیه — قابل برداشت نیست، باید بازی شود)
            $db->prepare("UPDATE users SET balance=balance+?, locked_balance=locked_balance+? WHERE telegram_id=?")
                ->execute([$rewardStars, $rewardStars, $tid]);
            // ★ ثبت تراکنش
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'bonus',?)")
                ->execute([$tid, $rewardStars, 'پاداش نام پروفایل (@' . BOT_USERNAME . ') — قفل‌شده']);
            // ★ به‌روزرسانی first_name کاربر در دیتابیس (برای نمایش در پروفایل)
            $db->prepare("UPDATE users SET first_name=? WHERE telegram_id=?")
                ->execute([$currentFirstName, $tid]);
            $db->exec("COMMIT");
        } catch (Exception $e) {
            safeRollback();
            jsonOut(['ok' => false, 'error' => 'db_error']);
        }

        // ★ دریافت موجودی جدید
        $sBal = $db->prepare("SELECT balance, locked_balance FROM users WHERE telegram_id=?");
        $sBal->execute([$tid]);
        $row = $sBal->fetch(PDO::FETCH_ASSOC);
        $newBalance = (float)($row['balance'] ?? 0);
        $newLocked = (float)($row['locked_balance'] ?? 0);

        jsonOut([
            'ok' => true,
            'reward' => $rewardStars,
            'balance' => $newBalance,
            'locked_balance' => $newLocked,
            'message' => tMsg($tid,
                '🎉 پاداش نام پروفایل دریافت شد! +' . $rewardStars . ' استارز (قفل‌شده — برای برداشت بازی کنید)',
                '🎉 Profile username reward claimed! +' . $rewardStars + ' stars (locked — play to unlock)'),
        ]);
    }

    // ============================================================
    //  ★★★ بنرهای تبلیغاتی (Ad Banners) — API ★★★
    // ============================================================

    // ===== endpoint عمومی: دریافت بنرهای فعال (برای نمایش در بازی) =====
    if ($action === 'get_banners') {
        $banners = $db->query("SELECT id, image_url, link_url FROM banners WHERE active = 1 ORDER BY sort_order ASC, id ASC")->fetchAll(PDO::FETCH_ASSOC);
        jsonOut(['ok' => true, 'banners' => $banners]);
    }

    jsonOut(['ok' => false, 'error' => 'unknown_action'], 400);
}

// ================================================================
//  ★★★ توابع کمکی سیستم قرعه‌کشی (Lottery) ★★★
// ================================================================

// ★ پردازش خودکار قرعه‌کشی‌های فعال که زمانشان گذشته
//   این تابع در هر polling فراخوانی می‌شود و قرعه‌کشی‌های فعال
//   که زمان draw_at آن‌ها رسیده را به‌صورت خودکار انجام می‌دهد.
function processLotteryDraws() {
    global $db;
    $now = date('Y-m-d H:i:s');
    // گرفتن قرعه‌کشی‌های فعال که زمانشان گذشته
    $stmt = $db->prepare("SELECT * FROM lotteries WHERE status='active' AND draw_at <= ?");
    $stmt->execute([$now]);
    $lotteries = $stmt->fetchAll(PDO::FETCH_ASSOC);
    foreach ($lotteries as $lot) {
        lotteryDraw((int)$lot['id']);
    }
}

// ★ انجام قرعه‌کشی — انتخاب برنده تصادفی از بین بلیت‌های فروخته‌شده
function lotteryDraw($lotteryId) {
    global $db;
    $ownTransaction = !$db->inTransaction();
    if ($ownTransaction) {
        dbBeginWithRetry();
    }
    try {
        $lStmt = $db->prepare("SELECT * FROM lotteries WHERE id=? AND status='active'");
        $lStmt->execute([$lotteryId]);
        $lot = $lStmt->fetch(PDO::FETCH_ASSOC);
        if (!$lot) {
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }
        // گرفتن همه بلیت‌های این قرعه‌کشی
        $tStmt = $db->prepare("SELECT * FROM lottery_tickets WHERE lottery_id=? ORDER BY id ASC");
        $tStmt->execute([$lotteryId]);
        $tickets = $tStmt->fetchAll(PDO::FETCH_ASSOC);
        if (empty($tickets)) {
            // هیچ بلیتی فروخته نشده — قرعه‌کشی لغو می‌شود
            $db->prepare("UPDATE lotteries SET status='cancelled' WHERE id=?")->execute([$lotteryId]);
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }
        // انتخاب تصادفی بلیت برنده
        $winnerIdx = mt_rand(0, count($tickets) - 1);
        $winnerTicket = $tickets[$winnerIdx];
        $winnerTicketNum = (int)$winnerTicket['ticket_number'];
        $winnerUserId = (int)$winnerTicket['telegram_id'];
        $prize = (int)$lot['prize_stars'];

        // اعطای جایزه به برنده
        $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
            ->execute([$prize, $winnerUserId]);
        // ثبت تراکنش برنده
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'lottery_win',?)")
            ->execute([$winnerUserId, $prize, 'برنده قرعه‌کشی: ' . $lot['name']]);

        // به‌روزرسانی وضعیت قرعه‌کشی
        $db->prepare("UPDATE lotteries SET status='drawn', winner_ticket_id=?, winner_user_id=? WHERE id=?")
            ->execute([$winnerTicketNum, $winnerUserId, $lotteryId]);

        if ($ownTransaction) {
            $db->exec("COMMIT");
        }

        // اطلاع به برنده
        $winnerName = '';
        $uStmt = $db->prepare("SELECT first_name, username, lang FROM users WHERE telegram_id=?");
        $uStmt->execute([$winnerUserId]);
        $uData = $uStmt->fetch(PDO::FETCH_ASSOC);
        if ($uData) {
            $lang = $uData['lang'] ?? 'fa';
            if ($lang === 'en') {
                $msg = "🎉 <b>Congratulations! You won the lottery!</b>\n\n"
                     . "🎲 Lottery: <b>" . htmlspecialchars($lot['name']) . "</b>\n"
                     . "🎟 Winning ticket: <code>" . sprintf('%07d', $winnerTicketNum) . "</code>\n"
                     . "💰 Prize: <b>" . fmt($prize) . "</b> Stars\n\n"
                     . "The prize has been added to your balance.";
            } else {
                $msg = "🎉 <b>تبریک! شما در قرعه‌کشی برنده شدید!</b>\n\n"
                     . "🎲 قرعه‌کشی: <b>" . htmlspecialchars($lot['name']) . "</b>\n"
                     . "🎟 بلیت برنده: <code>" . sprintf('%07d', $winnerTicketNum) . "</code>\n"
                     . "💰 جایزه: <b>" . fmt($prize) . "</b> استارز\n\n"
                     . "جایزه به موجودی شما اضافه شد.";
            }
            @sendMessage($winnerUserId, $msg);
        }

        // اطلاع به ادمین
        $adminMsg = "🎲 <b>قرعه‌کشی انجام شد</b>\n\n"
                  . "🏷 نام: <b>" . htmlspecialchars($lot['name']) . "</b>\n"
                  . "🎟 بلیت برنده: <code>" . sprintf('%07d', $winnerTicketNum) . "</code>\n"
                  . "👤 برنده: <code>$winnerUserId</code>\n"
                  . "💰 جایزه: <b>" . fmt($prize) . "</b> استارز\n"
                  . "📊 تعداد بلیت‌های فروخته‌شده: <b>" . count($tickets) . "</b>";
        @sendMessage(ADMIN_ID, $adminMsg);

    } catch (Exception $e) {
        if ($ownTransaction) {
            safeRollback();
        }
    }
}

// ================================================================
//  ★★★ تابع کمکی: رندر پنل مدیریت دعوت‌ها برای ادمین ★★★
//  نمایش روش فعال، آمار، و دکمه‌های مدیریت
// ================================================================
function adminRenderReferralPanel($chat_id, $msg_id, $cb_id) {
    global $db;

    $mode = getReferralMode();
    $commissionPercent = getReferralCommissionPercent();
    $perInviteStars = getReferralPerInviteStars();

    // ★ آمار دعوت‌ها
    $totalInvites = (int)$db->query("SELECT COUNT(*) FROM users WHERE referred_by > 0")->fetchColumn();
    $rewardedInvites = (int)$db->query("SELECT COUNT(*) FROM users WHERE referred_by > 0 AND referral_rewarded = 1")->fetchColumn();
    // مجموع پاداش‌های پرداخت‌شده (کمیسیون + per_invite)
    $totalRewards = (float)$db->query("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='referral'")->fetchColumn();
    // تعداد معرف‌های فعال (کاربرانی که حداقل یک دعوت داشته‌اند)
    $activeReferrers = (int)$db->query("SELECT COUNT(DISTINCT referred_by) FROM users WHERE referred_by > 0")->fetchColumn();

    // ★ ساخت متن
    $txt = "👥 <b>مدیریت دعوت‌ها</b>\n\n";

    // ★ نمایش روش فعال
    if ($mode === 'per_invite') {
        $txt .= "📊 <b>روش فعال:</b> 🎁 هدیه به ازای هر دعوت\n";
        $txt .= "⭐ پاداش هر دعوت موفق: <b>" . fmt($perInviteStars) . "</b> استارز\n";
        $txt .= "📋 شرط اعتبار: دوست دعوت‌شده باید در کانال‌های اجباری عضو شود\n\n";
    } else {
        $txt .= "📊 <b>روش فعال:</b> 💰 کمیسیون از واریز\n";
        $txt .= "📈 درصد کمیسیون: <b>" . $commissionPercent . "٪</b> از هر واریز دوست دعوت‌شده\n";
        $txt .= "📋 شرط اعتبار: کاربر باید با لینک دعوت عضو شده باشد (در زمان واریز پرداخت می‌شود)\n\n";
    }

    // ★ بخش آمار
    $txt .= "📈 <b>آمار دعوت‌ها:</b>\n";
    $txt .= "👥 کل دعوت‌شده‌ها: <b>" . fmt($totalInvites) . "</b> نفر\n";
    $txt .= "✅ دعوت‌های تأییدشده: <b>" . fmt($rewardedInvites) . "</b> نفر\n";
    $txt .= "👤 معرف‌های فعال: <b>" . fmt($activeReferrers) . "</b> نفر\n";
    $txt .= "💎 مجموع پاداش‌های پرداخت‌شده: <b>" . fmt($totalRewards) . "</b> استارز\n\n";

    // ★ توضیح قفل موجودی
    $txt .= "🔒 <b>نکته مهم:</b>\n";
    $txt .= "ستاره‌های دریافتی از دعوت به موجودی <b>قفل‌شده</b> اضافه می‌شوند.\n";
    $txt .= "این مبلغ قابل برداشت نیست — فقط با بازی کردن آزاد می‌شود (مثل کد هدیه).\n\n";
    $txt .= "💡 فقط <b>یک روش</b> همزمان فعال می‌تواند باشد.";

    // ★ ساخت کیبورد
    $kbRows = [];

    // ★ دکمه‌های انتخاب روش
    $commissionBtnText = ($mode === 'commission' ? '🟢 ' : '⚪ ') . "💰 کمیسیون از واریز";
    $perInviteBtnText = ($mode === 'per_invite' ? '🟢 ' : '⚪ ') . "🎁 هدیه به ازای دعوت";
    $kbRows[] = [
        ['text' => $commissionBtnText, 'callback_data' => 'admin_referral_mode_commission'],
        ['text' => $perInviteBtnText, 'callback_data' => 'admin_referral_mode_per_invite'],
    ];

    // ★ دکمه ویرایش پاداش (نمایش بر اساس روش فعال)
    if ($mode === 'commission') {
        $kbRows[] = [['text' => "✏️ ویرایش درصد کمیسیون (" . $commissionPercent . "٪)", 'callback_data' => 'admin_referral_edit_commission']];
    } else {
        $kbRows[] = [['text' => "✏️ ویرایش ستاره هدیه (" . fmt($perInviteStars) . " استارز)", 'callback_data' => 'admin_referral_edit_per_invite']];
    }

    // ★ دکمه ویرایش هر دو روش (برای تنظیم همزمان بدون فعال‌سازی)
    $kbRows[] = [
        ['text' => '⚙️ تنظیم درصد کمیسیون', 'callback_data' => 'admin_referral_edit_commission'],
        ['text' => '⚙️ تنظیم ستاره هدیه', 'callback_data' => 'admin_referral_edit_per_invite'],
    ];

    $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
    $kb = json_encode(['inline_keyboard' => $kbRows]);

    if ($cb_id !== null) {
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
    } else {
        editMsg($chat_id, $msg_id, $txt, $kb);
    }
}

// ★ رندر لیست قرعه‌کشی‌ها برای پنل ادمین
function adminRenderLotteryList($chat_id, $msg_id, $cb_id) {
    global $db;
    $lotteries = $db->query("SELECT * FROM lotteries ORDER BY id DESC LIMIT 20")->fetchAll(PDO::FETCH_ASSOC);
    $txt = "🎲 <b>مدیریت قرعه‌کشی</b>\n\n";
    if (empty($lotteries)) {
        $txt .= "📭 هیچ قرعه‌کشی ثبت نشده است.\n\n";
        $txt .= "💡 برای ساخت قرعه‌کشی جدید، روی دکمه زیر بزنید.\n";
        $txt .= "⚙️ قیمت هر بلیت: <b>" . LOTTERY_TICKET_PRICE . "</b> استارز (ثابت)\n";
        $txt .= "🎟 شماره بلیت: ۷ رقمی (بین ۱۰۰۰۰۰۰ تا ۹۹۹۹۹۹۹)";
    } else {
        $txt .= "⚙️ قیمت هر بلیت: <b>" . LOTTERY_TICKET_PRICE . "</b> استارز (ثابت)\n\n";
        $txt .= "📋 <b>قرعه‌کشی‌های موجود:</b>\n\n";
        foreach ($lotteries as $l) {
            $status = $l['status'] === 'active' ? '🟢 فعال' : ($l['status'] === 'drawn' ? '✅ انجام‌شده' : '❌ لغوشده');
            $winnerInfo = '';
            if ($l['status'] === 'drawn' && (int)$l['winner_ticket_id'] > 0) {
                $winnerInfo = "\n   🏆 برنده: بلیت <code>" . sprintf('%07d', $l['winner_ticket_id']) . "</code> (کاربر <code>" . $l['winner_user_id'] . "</code>)";
            }
            $txt .= "🏷 <b>#" . $l['id'] . "</b> — " . htmlspecialchars($l['name']) . "\n";
            $txt .= "   💰 جایزه: " . fmt($l['prize_stars']) . " استارز\n";
            $txt .= "   🎟 بلیت: " . $l['tickets_sold'] . "/" . $l['ticket_count'] . " فروخته‌شده\n";
            $txt .= "   ⏰ قرعه‌کشی: " . toJalali($l['draw_at']) . "\n";
            $txt .= "   " . $status . $winnerInfo . "\n";
            $txt .= "──────────────\n";
        }
    }
    $kbRows = [];
    foreach ($lotteries as $l) {
        $status = $l['status'] === 'active' ? '🟢' : ($l['status'] === 'drawn' ? '✅' : '❌');
        $btnText = $status . " #" . $l['id'] . " — " . mb_substr($l['name'], 0, 20) . " (" . $l['tickets_sold'] . "/" . $l['ticket_count'] . ")";
        $row = [['text' => $btnText, 'callback_data' => 'admin_lottery_details_' . $l['id']]];
        if ($l['status'] === 'active') {
            $row[] = ['text' => '🎲 برگزار کن', 'callback_data' => 'admin_lottery_draw_now_' . $l['id']];
        }
        $kbRows[] = $row;
    }
    $kbRows[] = [['text' => '➕ ساخت قرعه‌کشی جدید', 'callback_data' => 'admin_lottery_create']];
    $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
    $kb = json_encode(['inline_keyboard' => $kbRows]);
    if ($cb_id !== null) {
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
    } else {
        editMsg($chat_id, $msg_id, $txt, $kb);
    }
}

// ================================================================
//  ★ تابع کمکی: بررسی برد در تخته دوز ۵×۵ (۴ مهره پشت سر هم)
// ================================================================
function tttCheckWin($board, $playerNum) {
    $size = TTT_BOARD_SIZE;
    $winLen = TTT_WIN_LENGTH;
    $sym = (string)$playerNum;
    // چاپ board به آرایه دو‌بعدی
    $grid = [];
    for ($r = 0; $r < $size; $r++) {
        $row = [];
        for ($c = 0; $c < $size; $c++) {
            $row[] = $board[$r * $size + $c];
        }
        $grid[] = $row;
    }
    // جهت‌ها: افقی، عمودی، مورب \، مورب /
    $directions = [[0, 1], [1, 0], [1, 1], [1, -1]];
    for ($r = 0; $r < $size; $r++) {
        for ($c = 0; $c < $size; $c++) {
            if ($grid[$r][$c] !== $sym) continue;
            foreach ($directions as $dir) {
                $dr = $dir[0]; $dc = $dir[1];
                // بررسی که خانه شروع به اندازه کافی از لبه فاصله دارد
                $endR = $r + $dr * ($winLen - 1);
                $endC = $c + $dc * ($winLen - 1);
                if ($endR < 0 || $endR >= $size || $endC < 0 || $endC >= $size) continue;
                $ok = true;
                for ($k = 1; $k < $winLen; $k++) {
                    if ($grid[$r + $dr * $k][$c + $dc * $k] !== $sym) { $ok = false; break; }
                }
                if ($ok) return $playerNum;
            }
        }
    }
    return 0;
}

// ================================================================
//  ★ تابع کمکی: پایان بازی دوز — اعطای پاداش به برنده
//    ★ این تابع اگر داخل تراکنش فعال فراخوانی شود، تراکنش جدیدی باز نمی‌کند
//      (SQLite از تراکنش تودرتو پشتیبانی نمی‌کند) و فقط عملیات را انجام می‌دهد.
//      اگر خارج از تراکنش فراخوانی شود، تراکنش خودش را مدیریت می‌کند.
//    ★ همچنین کل عملیات (به‌روزرسانی وضعیت + اعطای پاداش) داخل یک guard
//      "status==='playing'" قرار گرفته تا اگر چند polling همزمان فراخوانی کنند،
//      پاداش دو بار اعطا نشود.
// ================================================================
function tttFinishGame($gameId, $winnerId, $loserId, $wagerTotal, $reason) {
    global $db;
    // ★ تشخیص اینکه آیا تراکنش فعالی وجود دارد یا خودمان باید باز کنیم
    $ownTransaction = !$db->inTransaction();
    if ($ownTransaction) {
        dbBeginWithRetry();
    }
    try {
        // خواندن وضعیت فعلی بازی
        $gStmt = $db->prepare("SELECT * FROM ttt_games WHERE id=?");
        $gStmt->execute([$gameId]);
        $g = $gStmt->fetch(PDO::FETCH_ASSOC);
        // ★ Guard: فقط اگر بازی هنوز 'playing' است، پردازش انجام شود.
        //   این مانع از پردازش دوگانه در فراخوانی‌های همزمان (مثلاً polling همزمان) می‌شود.
        if (!$g || $g['status'] !== 'playing') {
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }
        $winnerNum = ((int)$g['player1_id'] === $winnerId) ? 1 : 2;
        // به‌روزرسانی وضعیت بازی به پایان‌یافته با برنده
        $db->prepare("UPDATE ttt_games SET winner=?, status='finished', last_move_at=CURRENT_TIMESTAMP WHERE id=?")
            ->execute([$winnerNum, $gameId]);
        // اعطای کل شرط به برنده
        $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
            ->execute([$wagerTotal, $winnerId]);
        // ثبت تراکنش برد برای برنده
        $reasonText = [
            'win'     => 'برد در بازی دوز',
            'timeout' => 'برد در بازی دوز (تایم‌اوت حریف)',
            'forfeit' => 'برد در بازی دوز (تسلیم حریف)',
        ][$reason] ?? 'برد در بازی دوز';
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'ttt_win',?)")
            ->execute([$winnerId, $wagerTotal, $reasonText]);
        // آپدیت آمار برنده و بازنده
        $db->prepare("UPDATE users SET total_wins=total_wins+1, total_profit=total_profit+?, total_games=total_games+1 WHERE telegram_id=?")
            ->execute([$wagerTotal - (int)($wagerTotal / 2), $winnerId]);
        // برای بازنده: شرط از قبل کسر شده، پس total_profit با کسر کل شرط از او به‌روزرسانی می‌شود
        // (در زمان join از او هم wager کسر شده، پس ضرر کل = wager او)
        $loserWager = (int)($wagerTotal / 2);
        $db->prepare("UPDATE users SET total_losses=total_losses+1, total_profit=total_profit-?, total_games=total_games+1 WHERE telegram_id=?")
            ->execute([$loserWager, $loserId]);
        if ($ownTransaction) {
            $db->exec("COMMIT");
        }
    } catch (Exception $e) {
        // ★ اگر تراکنش خودمان بود، rollback می‌کنیم؛ در غیر این صورت،
        //   rollback بر عهده فراخواننده است. استثنا را دوباره پرتاب می‌کنیم تا
        //   فراخواننده مطلع شود.
        if ($ownTransaction) {
            safeRollback();
        }
        throw $e;
    }
}

// ================================================================
//  ★★★ تابع کمکی: بررسی و پردازش پاداش دعوت ★★★
//  این تابع پس از تأیید عضویت کاربر در کانال‌های اجباری فراخوانی می‌شود.
//  دو روش پاداش دعوت:
//    1. commission: درصدی از واریز دوست (در handleSuccessfulPayment پردازش می‌شود)
//    2. per_invite: هدیه ستاره‌ای ثابت به ازای هر دعوت موفق (در این تابع پردازش می‌شود)
//  ★★★ شرط اعتبار دعوت در حالت per_invite ★★★
//    کاربر دعوت‌شده باید در کانال‌های اجباری عضو شده باشد تا دعوت محسوب شود.
//    این تابع فقط زمانی فراخوانی می‌شود که کاربر عضویت در کانال‌ها را تأیید کرده
//    (یعنی کالبک check_channels یا set_lang با all_joined=true اجرا شده).
//  ★ ستاره‌های دریافتی به locked_balance اضافه می‌شوند (مثل کد هدیه) — قابل برداشت نیستند.
// ================================================================
function tryProcessReferralReward($tid) {
    global $db;

    // ★ فقط در حالت per_invite پاداش ثابت می‌دهیم
    $mode = getReferralMode();
    if ($mode !== 'per_invite') return;

    // ★ گرفتن اطلاعات کاربر
    $uStmt = $db->prepare("SELECT referred_by, referral_rewarded FROM users WHERE telegram_id=?");
    $uStmt->execute([$tid]);
    $u = $uStmt->fetch(PDO::FETCH_ASSOC);
    if (!$u) return;

    $referrer = (int)($u['referred_by'] ?? 0);
    if ($referrer <= 0 || $referrer === $tid) return;

    // ★ اگر قبلاً پاداش داده شده، دوباره نده
    if ((int)($u['referral_rewarded'] ?? 0) === 1) return;

    // ★★★ بررسی عضویت کاربر در کانال‌های اجباری ★★★
    // این شرط مهم‌ترین بخش است: دعوت تا زمان جوین شدن در کانال محسوب نمی‌شود.
    if (hasRequiredChannels()) {
        $check = checkAllRequiredChannels($tid);
        if (!$check['all_joined']) {
            // هنوز در کانال‌ها عضو نشده → دعوت محسوب نمی‌شود
            return;
        }
    }

    $rewardStars = getReferralPerInviteStars();
    if ($rewardStars <= 0) return;

    // ★ پرداخت پاداش به معرف (به locked_balance اضافه می‌شود — قابل برداشت نیست)
    dbBeginWithRetry();
    try {
        // ★ علامت‌گذاری کاربر دعوت‌شده برای جلوگیری از پرداخت دوگانه
        $db->prepare("UPDATE users SET referral_rewarded=1 WHERE telegram_id=?")
            ->execute([$tid]);
        // ★ افزودن پاداش به موجودی معرف (قفل‌شده — فقط با بازی آزاد می‌شود)
        $db->prepare("UPDATE users SET balance=balance+?, locked_balance=locked_balance+? WHERE telegram_id=?")
            ->execute([$rewardStars, $rewardStars, $referrer]);
        // ★ ثبت تراکنش
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'referral',?)")
            ->execute([$referrer, $rewardStars, "پاداش دعوت دوست $tid (عضویت در کانال تأیید شد) — قفل‌شده"]);
        $db->exec("COMMIT");
    } catch (Exception $e) {
        safeRollback();
        return;
    }

    // ★ اطلاع‌رسانی به معرف
    @sendMessage($referrer,
        "🎁 <b>پاداش دعوت دریافت شد!</b>\n\n"
        . "👤 دوست دعوت‌شده شما عضو کانال‌ها شد و دعوتش تأیید گردید.\n"
        . "💎 پاداش شما: <b>+" . fmt($rewardStars) . "</b> استارز\n");
     
}



// ================================================================
//  ★★★ توابع کمکی بازی آرنا (Arena) — مسابقه مشترک ★★★
// ================================================================

// ★ گرفتن مسابقه فعال (آخرین مسابقه که هنوز تمام نشده)
function arenaGetActiveMatch() {
    global $db;
    $stmt = $db->query("SELECT * FROM arena_match WHERE status IN ('countdown', 'playing', 'finished') ORDER BY id DESC LIMIT 1");
    $m = $stmt->fetch(PDO::FETCH_ASSOC);
    return $m ?: null;
}

// ★ پردازش تغییرات وضعیت مسابقه (فراخوانی در هر polling)
function arenaProcessTransitions() {
    global $db;
    $m = arenaGetActiveMatch();
    if (!$m) return;

    $matchId = (int)$m['id'];
    $status = $m['status'];
    $now = time();

    if ($status === 'countdown') {
        $cdStart = strtotime($m['countdown_started_at']);
        if (($now - $cdStart) >= ARENA_COUNTDOWN_SEC) {
            // ★ انتقال به playing
            // بررسی اینکه حداقل یک بازیکن وجود دارد
            $pc = $db->prepare("SELECT COUNT(*) FROM arena_bets WHERE match_id=?");
            $pc->execute([$matchId]);
            $count = (int)$pc->fetchColumn();
            if ($count > 0) {
                // ★ wrap در try/catch برای جلوگیری از خطای database is locked
                try {
                    $db->prepare("UPDATE arena_match SET status='playing', playing_started_at=CURRENT_TIMESTAMP WHERE id=?")
                        ->execute([$matchId]);
                } catch (Exception $e) { /* retry در polling بعدی */ }
            } else {
                // هیچ بازیکنی نیامد — لغو مسابقه
                try {
                    $db->prepare("UPDATE arena_match SET status='cancelled', finished_at=CURRENT_TIMESTAMP WHERE id=?")
                        ->execute([$matchId]);
                } catch (Exception $e) { /* retry در polling بعدی */ }
            }
        }
    } else if ($status === 'playing') {
        $plStart = strtotime($m['playing_started_at']);
        if (($now - $plStart) >= ARENA_PLAYING_SEC) {
            // ★ انتقال به finished — تعیین برنده و پرداخت
            arenaFinishMatch($matchId);
        }
    } else if ($status === 'finished') {
        $fnStart = strtotime($m['finished_at']);
        if ($fnStart && ($now - $fnStart) >= ARENA_FINISHED_SEC) {
            // ★ بایگانی مسابقه — آماده برای دور جدید
            try {
                $db->prepare("UPDATE arena_match SET status='archived' WHERE id=?")
                    ->execute([$matchId]);
            } catch (Exception $e) { /* retry در polling بعدی */ }
        }
    }
}

// ★★★ ثابت‌های ابعاد آرنا در بالای فایل تعریف شده‌اند (ARENA_W, ARENA_H) ★★★
//   اینجا فقط توابع الگوریتمی قرار دارند.

// ★ شبیه‌سازی Math.imul جاوااسکریپت (ضرب 32 بیتی علامت‌دار)
//   JavaScript's Math.imul treats operands as signed 32-bit integers,
//   multiplies them, and returns the low 32 bits as a signed 32-bit integer.
function arenaImul($a, $b) {
    $a = (int)($a & 0xFFFFFFFF);
    $b = (int)($b & 0xFFFFFFFF);
    // تبدیل به علامت‌دار 32 بیتی
    if ($a >= 0x80000000) $a -= 0x100000000;
    if ($b >= 0x80000000) $b -= 0x100000000;
    $prod = $a * $b;
    // بازگرداندن 32 بیت پایین به‌صورت unsigned
    return $prod & 0xFFFFFFFF;
}

// ★ Seeded PRNG (mulberry32) — منطبق با arenaMakeRng در frontend
//   این تابع یک closure برمی‌گرداند که در هر فراخوانی یک عدد [0,1) تولید می‌کند.
//   الگوریتم دقیقاً با frontend یکسان است تا نتایج deterministic باشند.
function arenaMakeRng($seed) {
    $s = (int)($seed & 0xFFFFFFFF);
    if ($s == 0) $s = 1;
    // ★ استفاده از Closure با ارجاع (by reference) به $s
    $rng = function() use (&$s) {
        $s = ($s + 0x6D2B79F5) & 0xFFFFFFFF;
        $t = $s;
        // t = Math.imul(t ^ (t >>> 15), t | 1)
        $a1 = $t ^ (($t & 0xFFFFFFFF) >> 15);
        $b1 = ($t & 0xFFFFFFFF) | 1;
        $t = arenaImul($a1, $b1);
        // t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
        $a2 = $t ^ (($t & 0xFFFFFFFF) >> 7);
        $b2 = ($t & 0xFFFFFFFF) | 61;
        $t = ($t ^ ($t + arenaImul($a2, $b2))) & 0xFFFFFFFF;
        // return ((t ^ (t >>> 14)) >>> 0) / 4294967296
        $result = ($t ^ (($t & 0xFFFFFFFF) >> 14)) & 0xFFFFFFFF;
        return $result / 4294967296.0;
    };
    return $rng;
}

// ★ محاسبه مساحت چندضلعی (Shoelace formula)
function arenaPolyArea($p) {
    $a = 0.0;
    $n = count($p);
    for ($i = 0; $i < $n; $i++) {
        $q = $p[($i + 1) % $n];
        $a += $p[$i]['x'] * $q['y'] - $q['x'] * $p[$i]['y'];
    }
    return abs($a / 2.0);
}

// ★ برش چندضلعی با خط (Sutherland-Hodgman polygon clipping)
//   خط: A*x + B*y = C
//   فقط نیم‌فضای A*x + B*y <= C نگه داشته می‌شود.
function arenaClip($poly, $A, $B, $C) {
    $out = [];
    $n = count($poly);
    for ($i = 0; $i < $n; $i++) {
        $P = $poly[$i];
        $Q = $poly[($i + 1) % $n];
        $fp = $A * $P['x'] + $B * $P['y'] - $C;
        $fq = $A * $Q['x'] + $B * $Q['y'] - $C;
        $ip = ($fp <= 1e-8);
        $iq = ($fq <= 1e-8);
        if ($ip) $out[] = $P;
        if ($ip !== $iq) {
            $t = $fp / ($fp - $fq);
            $out[] = [
                'x' => $P['x'] + $t * ($Q['x'] - $P['x']),
                'y' => $P['y'] + $t * ($Q['y'] - $P['y']),
            ];
        }
    }
    return $out;
}

// ★ تقسیم بازگشتی چندضلعی به قلمروها بر اساس نسبت شرط‌ها
//   منطق: چندضلعی به دو نیمه تقسیم می‌شود که مساحت نیمه اول
//   متناسب با مجموع شرط بازیکنان آن نیمه باشد.
//   این فرآیند بازگشتی ادامه می‌یابد تا هر بازیکن یک قلمرو داشته باشد.
//   در هر مرحله، یک زاویه تصادفی (از RNG) برای خط برش انتخاب می‌شود.
function arenaSplitPoly($poly, $list, &$out, &$rng) {
    if (count($list) === 1) {
        // ★ حالت پایه: یک بازیکن، یک قلمرو
        // محاسبه مرکز ثقل قلمرو (centroid)
        $sx = 0.0; $sy = 0.0;
        foreach ($poly as $p) { $sx += $p['x']; $sy += $p['y']; }
        $cnt = count($poly);
        $cx = $sx / $cnt;
        $cy = $sy / $cnt;
        $list[0]['cx'] = $cx;
        $list[0]['cy'] = $cy;
        $out[] = ['player' => $list[0], 'poly' => $poly];
        return;
    }
    // ★ تقسیم لیست به دو نیمه
    $k = (int)ceil(count($list) / 2);
    $L = array_slice($list, 0, $k);
    $R = array_slice($list, $k);
    // ★ محاسبه مجموع شرط هر نیمه
    $sumL = 0.0;
    foreach ($L as $p) $sumL += $p['bet'];
    $sumAll = 0.0;
    foreach ($list as $p) $sumAll += $p['bet'];
    // ★ مساحت هدف برای نیمه اول
    $target = arenaPolyArea($poly) * $sumL / $sumAll;
    // ★ تعیین جهت برش: افقی یا عمودی (بر اساس ابعاد چندضلعی)
    $xs = []; $ys = [];
    foreach ($poly as $p) { $xs[] = $p['x']; $ys[] = $p['y']; }
    $widthX = max($xs) - min($xs);
    $widthY = max($ys) - min($ys);
    $wide = ($widthX >= $widthY);
    // ★ زاویه تصادفی برای خط برش
    $th = ($rng() - 0.5) * M_PI * 0.45 + ($wide ? 0.0 : M_PI / 2.0);
    $nx = cos($th);
    $ny = sin($th);
    // ★ projection همه نقاط روی خط عمود بر جهت برش
    $pr = [];
    foreach ($poly as $p) { $pr[] = $nx * $p['x'] + $ny * $p['y']; }
    $lo = min($pr);
    $hi = max($pr);
    // ★ Binary search برای پیدا کردن خط برش که مساحت هدف را می‌دهد
    for ($j = 0; $j < 60; $j++) {
        $mid = ($lo + $hi) / 2.0;
        if (arenaPolyArea(arenaClip($poly, $nx, $ny, $mid)) < $target) {
            $lo = $mid;
        } else {
            $hi = $mid;
        }
    }
    $c = ($lo + $hi) / 2.0;
    // ★ تقسیم بازگشتی هر نیمه
    arenaSplitPoly(arenaClip($poly, $nx, $ny, $c), $L, $out, $rng);
    arenaSplitPoly(arenaClip($poly, -$nx, -$ny, -$c), $R, $out, $rng);
}

// ★ بررسی اینکه نقطه (x, y) درون چندضلعی است یا نه (Ray casting)
function arenaPointInPoly($x, $y, $poly) {
    $inside = false;
    $n = count($poly);
    if ($n < 3) return false;
    for ($i = 0, $j = $n - 1; $i < $n; $j = $i++) {
        $a = $poly[$i];
        $b = $poly[$j];
        if ((($a['y'] > $y) !== ($b['y'] > $y)) &&
            ($x < ($b['x'] - $a['x']) * ($y - $a['y']) / ($b['y'] - $a['y']) + $a['x'])) {
            $inside = !$inside;
        }
    }
    return $inside;
}

// ★ ساخت قلمروها از seed + بازیکنان (منطبق با frontend)
//   ورودی: seed, players (هر کدام با telegram_id, bet, name, color_index)
//   خروجی: آرایه‌ای از cells، هر cell شامل: player, poly, cx, cy
//   ★ مهم: این تابع دقیقاً همان الگوریتم frontend را دنبال می‌کند
//     تا قلمروهای backend و frontend یکسان باشند.
function arenaComputeCells($seed, $players) {
    if (empty($players)) return [];

    $rng = arenaMakeRng($seed);

    // ★ Fisher-Yates shuffle (deterministic با RNG)
    //   این جایگزین sort-based shuffle قدیمی در frontend است.
    //   frontend نیز باید همین Fisher-Yates را استفاده کند تا نتایج یکسان باشند.
    $list = $players;
    $n = count($list);
    for ($i = $n - 1; $i > 0; $i--) {
        $j = (int)floor($rng() * ($i + 1));
        if ($j > $i) $j = $i;
        $tmp = $list[$i];
        $list[$i] = $list[$j];
        $list[$j] = $tmp;
    }

    // ★ تقسیم مستطیل اصلی به قلمروها
    $bounds = [
        ['x' => 0, 'y' => 0],
        ['x' => ARENA_W, 'y' => 0],
        ['x' => ARENA_W, 'y' => ARENA_H],
        ['x' => 0, 'y' => ARENA_H],
    ];
    $cells = [];
    arenaSplitPoly($bounds, $list, $cells, $rng);

    return $cells;
}

// ★★★ تعیین برنده بر اساس گردونه ★★★
//   منطق (گردونه شرطی):
//   1. هر بازیکن سهمی از گردونه متناسب با شرطش دارد
//   2. یک زاویه تصادفی θ ∈ [0, 2π) تولید می‌شود (seeded)
//   3. بازیکنی که سهم او شامل θ باشد، برنده است
//   4. چون سهم‌ها متناسب با شرط هستند، شرط بیشتر = شانس بیشتر برای برد
//   5. برنده کل جایزه (مجموع شرط همه) را می‌برد
//
//   خروجی: [winnerId, winAngle, 0.0]
//   winAngle در فیلد ball_final_x ذخیره می‌شود (برای نمایش در frontend)
function arenaDetermineBallAndWinner($seed, $players) {
    if (empty($players)) return [0, 0.0, 0.0];

    // ★ مجموع کل شرط‌ها
    $totalBet = 0.0;
    foreach ($players as $p) {
        $totalBet += (float)$p['bet'];
    }
    if ($totalBet <= 0) return [0, 0.0, 0.0];

    // ★ اگر فقط یک بازیکن وجود دارد، او برنده است
    if (count($players) === 1) {
        return [(int)$players[0]['telegram_id'], 0.0, 0.0];
    }

    // ★ تولید زاویه تصادفی θ ∈ [0, 2π) با seed جداگانه
    //   (مستقل از سایر پردازش‌ها تا deterministic باشد)
    $angleSeed = ((int)$seed * 7919 + 12345) & 0x7FFFFFFF;
    if ($angleSeed == 0) $angleSeed = 1;
    $rng = arenaMakeRng($angleSeed);
    $winAngle = $rng() * 2.0 * M_PI;

    // ★ پیدا کردن بازیکنی که سهم او شامل winAngle است
    //   سهم‌ها از زاویه 0 شروع می‌شوند و در جهت ساعت‌گرد ادامه می‌یابند
    $cumAngle = 0.0;
    $winnerId = 0;
    foreach ($players as $p) {
        $sliceAngle = 2.0 * M_PI * (float)$p['bet'] / $totalBet;
        if ($winAngle < $cumAngle + $sliceAngle) {
            $winnerId = (int)$p['telegram_id'];
            break;
        }
        $cumAngle += $sliceAngle;
    }

    // ★ Fallback (باید هیچ‌وقت رخ ندهد، اما برای امنیت)
    if ($winnerId === 0) {
        $winnerId = (int)$players[count($players) - 1]['telegram_id'];
    }

    return [$winnerId, (float)$winAngle, 0.0];
}


// ★ پایان مسابقه — تعیین برنده، پرداخت پاداش، آپدیت آمار
function arenaFinishMatch($matchId) {
    global $db;

    $ownTransaction = !$db->inTransaction();
    if ($ownTransaction) {
        dbBeginWithRetry();
    }
    try {
        $mStmt = $db->prepare("SELECT * FROM arena_match WHERE id=?");
        $mStmt->execute([$matchId]);
        $m = $mStmt->fetch(PDO::FETCH_ASSOC);
        if (!$m || $m['status'] !== 'playing') {
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }

        $seed = (int)$m['seed'];

        // ★ گرفتن بازیکنان
        $bStmt = $db->prepare("SELECT * FROM arena_bets WHERE match_id=? ORDER BY id ASC");
        $bStmt->execute([$matchId]);
        $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

        if (empty($bets)) {
            // هیچ بازیکنی نیست — لغو
            $db->prepare("UPDATE arena_match SET status='cancelled', finished_at=CURRENT_TIMESTAMP WHERE id=?")
                ->execute([$matchId]);
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }

        // ★ اگر فقط یک بازیکن وجود دارد (تنیه بازی) — گردش مالی حساب نشود
        //   چون بازیکن نه سودی می‌کند نه زیانی (totalPot = bet خودش)
        //   پس total_wagered را برگردان و آمار برد/باخت را ثبت نکن
        //   موجودی بازیکن هم برگردانده می‌شود (چون در arena_join کسر شده بود)
        //   این باعث می‌شود بازی تنیه در برترین‌ها (گردش مالی) تاثیر نگذارد
        if (count($bets) === 1) {
            $soloPlayerId = (int)$bets[0]['telegram_id'];
            $soloBet = (float)$bets[0]['bet'];
            // برگرداندن موجودی (چون در arena_join کسر شده بود)
            $db->prepare("UPDATE users SET balance=balance+?, total_wagered = total_wagered - ? WHERE telegram_id=?")
                ->execute([$soloBet, $soloBet, $soloPlayerId]);
            // به‌روزرسانی وضعیت مسابقه به finished بدون ثبت برنده/بازنده
            // برنده = همان بازیکن (برای نمایش در فرانت‌اند)
            $db->prepare("UPDATE arena_match SET status='finished', winner_id=?, finished_at=CURRENT_TIMESTAMP WHERE id=?")
                ->execute([$soloPlayerId, $matchId]);
            if ($ownTransaction) $db->exec("COMMIT");
            return; // از تابع خارج شو — آمار برد/باخت ثبت نمی‌شود
        }

        // ★ تعیین برنده و موقعیت توپ بر اساس قلمروها
        //   منطق: قلمروها محاسبه می‌شوند، توپ به‌صورت تصادفی روی زمین فرود می‌آید،
        //   و صاحب قلمرویی که توپ درون آن است برنده می‌شود.
        $result = arenaDetermineBallAndWinner($seed, $bets);
        $winnerId = $result[0];
        $ballFinalX = $result[1];
        $ballFinalY = $result[2];

        // ★ محاسبه کل جایزه
        $totalPot = 0;
        foreach ($bets as $b) {
            $totalPot += (float)$b['bet'];
        }

        // ★ اعطای کل جایزه به برنده
        $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
            ->execute([$totalPot, $winnerId]);

        // ★ ثبت تراکنش برد برای برنده
        $winnerBet = 0;
        foreach ($bets as $b) {
            if ((int)$b['telegram_id'] === $winnerId) {
                $winnerBet = (float)$b['bet'];
                break;
            }
        }
        $winnerProfit = round($totalPot - $winnerBet, 2);
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'arena_win','برد در نبرد آرنا (دور " . (int)$m['round_num'] . ")')")
            ->execute([$winnerId, $totalPot]);
        $db->prepare("UPDATE users SET total_wins=total_wins+1, total_profit=total_profit+?, total_games=total_games+1 WHERE telegram_id=?")
            ->execute([$winnerProfit, $winnerId]);

        // ★ آپدیت آمار بازنده‌ها
        foreach ($bets as $b) {
            $pid = (int)$b['telegram_id'];
            $bet = (float)$b['bet'];
            if ($pid === $winnerId) continue;
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'arena_loss','باخت در نبرد آرنا (دور " . (int)$m['round_num'] . ")')")
                ->execute([$pid, $bet]);
            $db->prepare("UPDATE users SET total_losses=total_losses+1, total_profit=total_profit-?, total_games=total_games+1 WHERE telegram_id=?")
                ->execute([$bet, $pid]);
        }

        // ★ به‌روزرسانی وضعیت مسابقه + ذخیره موقعیت نهایی توپ
        $db->prepare("UPDATE arena_match SET status='finished', winner_id=?, ball_final_x=?, ball_final_y=?, finished_at=CURRENT_TIMESTAMP WHERE id=?")
            ->execute([$winnerId, $ballFinalX, $ballFinalY, $matchId]);

        if ($ownTransaction) {
            $db->exec("COMMIT");
        }
    } catch (Exception $e) {
        if ($ownTransaction) {
            safeRollback();
        }
    }
}


// ================================================================
//  ★★★ توابع کمکی بازی انفجار مشترک (Crash Multiplayer) ★★★
//  یک مسابقه مشترک برای همه کاربران — ضریب انفجار در سرور تولید می‌شود
// ================================================================

// ★ گرفتن مسابقه فعال انفجار (آخرین مسابقه که هنوز تمام/archived نشده)
function crashGetActiveMatch() {
    global $db;
    $stmt = $db->query("SELECT * FROM crash_match WHERE status IN ('countdown', 'running', 'finished') ORDER BY id DESC LIMIT 1");
    $m = $stmt->fetch(PDO::FETCH_ASSOC);
    return $m ?: null;
}

// ★ تولید ضریب انفجار بر اساس seed (deterministic)
//   ★ فرمول جدید (اصلاح شده): توزیع نمایی سبک + ضرایب متوسط و بزرگ
//   - 5٪: ضرایب بزرگ (5x تا maxReachable) — برای هیجان
//   - 15٪: ضرایب متوسط (2x تا 5x)
//   - 80٪: توزیع نمایی سبک (میانگین ~1.8x، cap در 3x)
//     برخلاف فرمول قدیمی (1/(1-0.67r)) که به شدت به سمت 1.0x متمایل بود،
//     این توزیع متوازن‌تر است و میانه ~1.85x دارد.
//
//   ★ نکته: SAFETY CAP اینجا اعمال می‌شود تا crash_point هرگز از حداکثر قابل
//     دستیابی کلاینت بیشتر نشود. این کار از پرش ناگهانی ضریب (مثلاً 5x → 40x)
//     در انتقال از running به finished جلوگیری می‌کند.
//     فرمول کلاینت: mult = e^(0.16 * t)، حداکثر در CRASH_RUNNING_SEC ≈ 9.39x
//     با 7٪ حاشیه امن: cap ≈ 8.73x
//
//   ★ نکته: حداقل crash_point = 1.05x است تا کاربران حداقل فرصت cashout داشته باشند.
//     (قبلاً 1.01x بود که تقریباً غیرممکن cashout می‌کرد)
function crashGenCrashPoint($seed) {
    // ★ Seeded PRNG (LCG)
    $state = abs((int)$seed) % 2147483647;
    if ($state == 0) $state = 1;
    $rng = function() use (&$state) {
        $state = ($state * 1103515245 + 12345) & 0x7FFFFFFF;
        return $state / 0x7FFFFFFF;
    };
    $r = $rng();

    // ★ حداکثر ضریب قابل دستیابی در CRASH_RUNNING_SEC ثانیه با فرمول e^(0.16*t)
    //   با ۷٪ حاشیه امن برای جلوگیری از پرش ناگهانی در انتقال به finished
    $maxReachable = floor(exp(0.16 * CRASH_RUNNING_SEC) * 0.93 * 100) / 100; // ≈ 8.73x

    // ۵٪: ضرایب بزرگ (5x تا maxReachable) — برای هیجان
    if ($r < 0.05) {
        return round(5 + $rng() * ($maxReachable - 5), 2);
    }
    // ۱۵٪: ضرایب متوسط (2x تا 5x)
    if ($r < 0.20) {
        return round(2 + $rng() * 3, 2);
    }
    // ۸۰٪: توزیع نمایی سبک (میانگین ~1.8x، cap در 3x)
    //   فرمول: 1 + (-ln(1-r)) / 1.2
    //   این فرمول توزیع نمایی خالص است که در crash games استاندارد استفاده می‌شود.
    //   برخلاف فرمول قدیمی 1/(1-0.67r)، این توزیع یکنواخت‌تر است و
    //   به سمت 1.0x به شدت متمایل نیست.
    $r2 = $rng();
    // ★ جلوگیری از log(0) — اگر r2 خیلی نزدیک 1 باشد
    if ($r2 >= 0.999) $r2 = 0.999;
    $crash = 1 + (-log(1 - $r2)) / 1.2;
    // ★ cap در 3x برای حفظ house edge معقول
    if ($crash > 3.0) $crash = 3.0;
    // ★ حداقل 1.05x — کاربران حداقل فرصت cashout داشته باشند
    if ($crash < 1.05) $crash = 1.05;
    return round($crash, 2);
}

// ★ پردازش تغییرات وضعیت مسابقه انفجار (فراخوانی در هر polling)
//   - اگر هیچ مسابقه فعالی نیست → یکی بساز
//   - اگر countdown تمام شده → به running برو (یا لغو اگر بازیکنی نیست)
//   - اگر running به crash_point رسیده یا زمان تمام شده → به finished برو
//   - اگر finished تمام شده → archived کن و دور جدید بساز
function crashProcessTransitions() {
    global $db;
    $m = crashGetActiveMatch();

    // ★ اگر هیچ مسابقه فعالی نیست → یکی بساز
    if (!$m) {
        $seed = mt_rand(1, 999999999);
        $crashPoint = crashGenCrashPoint($seed);
        $roundNum = (int)$db->query("SELECT COALESCE(MAX(round_num), 0) + 1 FROM crash_match")->fetchColumn();
        try {
            $db->prepare("INSERT INTO crash_match (status, seed, crash_point, round_num, countdown_started_at) VALUES ('countdown', ?, ?, ?, CURRENT_TIMESTAMP)")
                ->execute([$seed, $crashPoint, $roundNum]);
        } catch (Exception $e) {}
        return;
    }

    $matchId = (int)$m['id'];
    $status = $m['status'];
    // ★ FIX: استفاده از microtime(true) برای دقت میلی‌ثانیه
    //   قبلاً time() فقط ثانیه صحیح می‌داد که باعث می‌شد transitionها دیر انجام شوند.
    $now = microtime(true);

    // ★ بهینه‌سازی: بررسی سریع آیا نیاز به transition هست یا نه
    //   اگر در countdown هست و زمان کافی نگذشته، یا در running هست و هنوز به crash_point نرسیده‌ایم،
    //   یا در finished هست و زمان نمایش نگذشته، سریع return کن (بدون query اضافی)
    if ($status === 'countdown') {
        $cdStart = strtotime($m['countdown_started_at']);
        if (($now - $cdStart) < CRASH_COUNTDOWN_SEC) return; // هنوز وقت داریم
        // ★ زمان countdown تمام شده
        $pc = $db->prepare("SELECT COUNT(*) FROM crash_bets WHERE match_id=?");
        $pc->execute([$matchId]);
        $count = (int)$pc->fetchColumn();
        if ($count > 0) {
            // ★ حداقل یک بازیکن هست → شروع بازی
            try {
                $db->prepare("UPDATE crash_match SET status='running', running_started_at=CURRENT_TIMESTAMP WHERE id=?")
                    ->execute([$matchId]);
            } catch (Exception $e) { /* retry در polling بعدی */ }
        } else {
            // ★ هیچ بازیکنی نیامد → لغو و دور جدید
            try {
                $db->prepare("UPDATE crash_match SET status='cancelled', finished_at=CURRENT_TIMESTAMP WHERE id=?")
                    ->execute([$matchId]);
            } catch (Exception $e) { /* retry در polling بعدی */ }
            // ساخت مسابقه جدید
            $seed = mt_rand(1, 999999999);
            $crashPoint = crashGenCrashPoint($seed);
            $roundNum = (int)$m['round_num'] + 1;
            try {
                $db->prepare("INSERT INTO crash_match (status, seed, crash_point, round_num, countdown_started_at) VALUES ('countdown', ?, ?, ?, CURRENT_TIMESTAMP)")
                    ->execute([$seed, $crashPoint, $roundNum]);
            } catch (Exception $e) {}
        }
    } else if ($status === 'running') {
        $plStart = strtotime($m['running_started_at']);
        $elapsed = $now - $plStart;
        $crashPoint = (float)$m['crash_point'];
        // ★ SAFETY CAP: محدود کردن crash_point به حداکثر قابل دستیابی کلاینت
        $maxReachable = floor(exp(0.16 * CRASH_RUNNING_SEC) * 0.93 * 100) / 100;
        if ($crashPoint > $maxReachable) {
            $crashPoint = $maxReachable;
        }
        // ★ محاسبه ضریب فعلی — اگر هنوز به crash_point نرسیده‌ایم و زمان هم نگذشته، return
        $currentMult = max(1.0, exp(0.16 * $elapsed));
        if ($currentMult < $crashPoint && $elapsed < CRASH_RUNNING_SEC) return;
        // ★ به نقطه انفجار رسید یا زمان تمام شد
        crashFinishMatch($matchId);
    } else if ($status === 'finished') {
        $fnStart = strtotime($m['finished_at']);
        if (!$fnStart || ($now - $fnStart) < CRASH_FINISHED_SEC) return; // هنوز وقت داریم
        // ★ زمان نمایش نتیجه تمام شد → archived و دور جدید
        try {
            $db->prepare("UPDATE crash_match SET status='archived' WHERE id=?")
                ->execute([$matchId]);
        } catch (Exception $e) { /* retry در polling بعدی */ }
        // ساخت مسابقه جدید
        $seed = mt_rand(1, 999999999);
        $crashPoint = crashGenCrashPoint($seed);
        $roundNum = (int)$m['round_num'] + 1;
        try {
            $db->prepare("INSERT INTO crash_match (status, seed, crash_point, round_num, countdown_started_at) VALUES ('countdown', ?, ?, ?, CURRENT_TIMESTAMP)")
                ->execute([$seed, $crashPoint, $roundNum]);
        } catch (Exception $e) {}
    }
}

// ★ پایان مسابقه انفجار — ثبت باخت برای بازنده‌ها و آمار برندگان
function crashFinishMatch($matchId) {
    global $db;

    $ownTransaction = !$db->inTransaction();
    if ($ownTransaction) {
        dbBeginWithRetry();
    }
    try {
        $mStmt = $db->prepare("SELECT * FROM crash_match WHERE id=?");
        $mStmt->execute([$matchId]);
        $m = $mStmt->fetch(PDO::FETCH_ASSOC);
        if (!$m || $m['status'] !== 'running') {
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }

        // ★ ثبت باخت برای کسانی که cashout نکردند (شرط از قبل کسر شده)
        $lStmt = $db->prepare("SELECT * FROM crash_bets WHERE match_id=? AND cashed_out_at=0");
        $lStmt->execute([$matchId]);
        $losers = $lStmt->fetchAll(PDO::FETCH_ASSOC);
        foreach ($losers as $b) {
            $loserId = (int)$b['telegram_id'];
            $betAmount = (float)$b['bet'];
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'loss','باخت در انفجار: شرط سوخت')")
                ->execute([$loserId, $betAmount]);
            $db->prepare("UPDATE users SET total_losses=total_losses+1, total_profit=total_profit-?, total_games=total_games+1 WHERE telegram_id=?")
                ->execute([$betAmount, $loserId]);
        }

        // ★ آپدیت آمار برندگان (cashout کرده‌اند)
        $wStmt = $db->prepare("SELECT * FROM crash_bets WHERE match_id=? AND cashed_out_at>0");
        $wStmt->execute([$matchId]);
        $winners = $wStmt->fetchAll(PDO::FETCH_ASSOC);
        foreach ($winners as $w) {
            $winnerId = (int)$w['telegram_id'];
            $profit = (float)$w['cashed_out_profit'];
            $db->prepare("UPDATE users SET total_wins=total_wins+1, total_profit=total_profit+?, total_games=total_games+1 WHERE telegram_id=?")
                ->execute([$profit, $winnerId]);
        }

        // ★ به‌روزرسانی وضعیت مسابقه به finished
        $db->prepare("UPDATE crash_match SET status='finished', finished_at=CURRENT_TIMESTAMP WHERE id=?")
            ->execute([$matchId]);

        if ($ownTransaction) {
            $db->exec("COMMIT");
        }
    } catch (Exception $e) {
        if ($ownTransaction) {
            safeRollback();
        }
    }
}


// ================================================================
//  ★★★ توابع کمکی بازی گرم یا سرد چندنفره ★★★
// ================================================================

// ★ گرفتن مسابقه فعال (آخری که هنوز تمام نشده)
function hotcoldGetActiveMatch() {
    global $db;
    $stmt = $db->query("SELECT * FROM hotcold_match WHERE status IN ('countdown', 'playing', 'finished') ORDER BY id DESC LIMIT 1");
    $m = $stmt->fetch(PDO::FETCH_ASSOC);
    return $m ?: null;
}

// ★ پردازش تغییرات وضعیت مسابقه (فراخوانی در هر polling)
function hotcoldProcessTransitions() {
    global $db;
    $m = hotcoldGetActiveMatch();
    if (!$m) return;

    $matchId = (int)$m['id'];
    $status = $m['status'];
    $now = time();

    if ($status === 'countdown') {
        $cdStart = strtotime($m['countdown_started_at']);
        if (($now - $cdStart) >= HOTCOLD_COUNTDOWN_SEC) {
            $pc = $db->prepare("SELECT COUNT(*) FROM hotcold_bets WHERE match_id=?");
            $pc->execute([$matchId]);
            $count = (int)$pc->fetchColumn();
            if ($count > 0) {
                // ★ پیش‌محاسبه ball_final_x هنگام انتقال به playing
                //   این کار باعث می‌شود همه کلاینت‌ها در حین playing موقعیت نهایی توپ را بدانند
                //   و انیمیشن یکسانی ببینند (مستقل از ابعاد صفحه و فریم‌ریت)
                $bStmt = $db->prepare("SELECT * FROM hotcold_bets WHERE match_id=? ORDER BY id ASC");
                $bStmt->execute([$matchId]);
                $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);
                $hotPool = 0; $coldPool = 0;
                foreach ($bets as $b) {
                    if ($b['team'] === 'hot') $hotPool += (float)$b['bet'];
                    else $coldPool += (float)$b['bet'];
                }
                $seed = (int)$m['seed'];
                $rng = hotcoldMakeRng($seed);
                $ballFinalRatio = $rng(); // 0.0 تا 1.0
                $ballFinalX = $ballFinalRatio * 100.0; // درصد 0-100
                try {
                    $db->prepare("UPDATE hotcold_match SET status='playing', playing_started_at=CURRENT_TIMESTAMP, ball_final_x=? WHERE id=?")
                        ->execute([$ballFinalX, $matchId]);
                } catch (Exception $e) {}
            } else {
                try {
                    $db->prepare("UPDATE hotcold_match SET status='cancelled', finished_at=CURRENT_TIMESTAMP WHERE id=?")
                        ->execute([$matchId]);
                } catch (Exception $e) {}
            }
        }
    } else if ($status === 'playing') {
        $plStart = strtotime($m['playing_started_at']);
        if (($now - $plStart) >= HOTCOLD_PLAYING_SEC) {
            hotcoldFinishMatch($matchId);
        }
    } else if ($status === 'finished') {
        $fnStart = strtotime($m['finished_at']);
        if ($fnStart && ($now - $fnStart) >= HOTCOLD_FINISHED_SEC) {
            try {
                $db->prepare("UPDATE hotcold_match SET status='archived' WHERE id=?")
                    ->execute([$matchId]);
            } catch (Exception $e) {}
        }
    }
}

// ★ تولید PRNG seeded (mulberry32) برای تعیین تیم برنده
function hotcoldMakeRng($seed) {
    $s = (int)($seed & 0xFFFFFFFF);
    if ($s == 0) $s = 1;
    $rng = function() use (&$s) {
        $s = ($s + 0x6D2B79F5) & 0xFFFFFFFF;
        $t = $s;
        $a1 = $t ^ (($t & 0xFFFFFFFF) >> 15);
        $b1 = ($t & 0xFFFFFFFF) | 1;
        $t = arenaImul($a1, $b1);
        $a2 = $t ^ (($t & 0xFFFFFFFF) >> 7);
        $b2 = ($t & 0xFFFFFFFF) | 61;
        $t = ($t ^ ($t + arenaImul($a2, $b2))) & 0xFFFFFFFF;
        $result = ($t ^ (($t & 0xFFFFFFFF) >> 14)) & 0xFFFFFFFF;
        return $result / 4294967296.0;
    };
    return $rng;
}

// ★ پایان مسابقه — تعیین تیم برنده (بر اساس موقعیت توپ) و تقسیم استخر
// منطق:
//   1. موقعیت نهایی توپ (seeded) در عرض زمین تولید می‌شود
//   2. ناحیه گرم به نسبت شرط‌های گرم بزرگ‌تر است (مثل بازی آرنا)
//   3. اگر هر دو تیم خالی باشند → لغو مسابقه + بازگشت شرط‌ها
//   4. اگر فقط یک تیم بازیکن داشته باشد → همان تیم برنده است
//   5. اگر هر دو تیم بازیکن داشته باشند:
//      - کل استخر = گرم + سرد
//      - تیم برنده کل استخر بازنده را می‌برد
//      - بین برندگان تیم برنده به نسبت شرط تقسیم می‌شود
//      - هر برنده: شرط خود + سهم نسبی از استخر بازنده
//      - بازنده‌ها: شرط خود را از دست می‌دهند
function hotcoldFinishMatch($matchId) {
    global $db;

    $ownTransaction = !$db->inTransaction();
    if ($ownTransaction) {
        dbBeginWithRetry();
    }
    try {
        $mStmt = $db->prepare("SELECT * FROM hotcold_match WHERE id=?");
        $mStmt->execute([$matchId]);
        $m = $mStmt->fetch(PDO::FETCH_ASSOC);
        if (!$m || $m['status'] !== 'playing') {
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }

        $seed = (int)$m['seed'];

        $bStmt = $db->prepare("SELECT * FROM hotcold_bets WHERE match_id=? ORDER BY id ASC");
        $bStmt->execute([$matchId]);
        $bets = $bStmt->fetchAll(PDO::FETCH_ASSOC);

        if (empty($bets)) {
            $db->prepare("UPDATE hotcold_match SET status='cancelled', finished_at=CURRENT_TIMESTAMP WHERE id=?")
                ->execute([$matchId]);
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }

        // ★ محاسبه استخر هر تیم
        $hotPool = 0.0;
        $coldPool = 0.0;
        $hotBets = [];
        $coldBets = [];
        foreach ($bets as $b) {
            $bet = (float)$b['bet'];
            if ($b['team'] === 'hot') {
                $hotPool += $bet;
                $hotBets[] = $b;
            } else {
                $coldPool += $bet;
                $coldBets[] = $b;
            }
        }

        $winnerTeam = '';
        // ★ استفاده از ball_final_x که در زمان شروع playing از پیش محاسبه شده
        //   اگر از قبل محاسبه نشده (مثلاً دیتابیس قدیمی)، در اینجا محاسبه کن
        $ballFinalX = (float)($m['ball_final_x'] ?? 0);

        // ★ اگر فقط یک تیم بازیکن دارد → همان برنده است
        if ($hotPool > 0 && $coldPool > 0) {
            // ★ هر دو تیم بازیکن دارند — تعیین برنده بر اساس موقعیت توپ
            //   منطق: ناحیه گرم به نسبت شرط‌های گرم بزرگ‌تر است
            //   توپ در یک موقعیت تصادفی (seeded) روی زمین فرود می‌آید
            //   اگر در ناحیه گرم باشد → گرم برنده، اگر در ناحیه سرد → سرد برنده
            //   این یعنی شرط بیشتر = ناحیه بزرگ‌تر = شانس برد بیشتر
            if ($ballFinalX <= 0) {
                // Fallback: اگر ball_final_x از قبل محاسبه نشده بود
                $rng = hotcoldMakeRng($seed);
                $ballFinalRatio = $rng(); // 0.0 تا 1.0
                $ballFinalX = $ballFinalRatio * 100.0;
            }
            $ballFinalRatio = $ballFinalX / 100.0;
            $totalPool = $hotPool + $coldPool;
            $hotRatio = $totalPool > 0 ? $hotPool / $totalPool : 0.5;
            $winnerTeam = ($ballFinalRatio < $hotRatio) ? 'hot' : 'cold';
        } else if ($hotPool > 0) {
            // ★ فقط تیم گرم بازیکن دارد
            $winnerTeam = 'hot';
            $ballFinalX = 25.0; // وسط ناحیه گرم
        } else if ($coldPool > 0) {
            // ★ فقط تیم سرد بازیکن دارد
            $winnerTeam = 'cold';
            $ballFinalX = 75.0; // وسط ناحیه سرد
        } else {
            // ★ هیچ تیمی بازیکن ندارد (نمی‌تواند رخ دهد چون empty($bets) چک شد)
            $db->prepare("UPDATE hotcold_match SET status='cancelled', finished_at=CURRENT_TIMESTAMP WHERE id=?")
                ->execute([$matchId]);
            if ($ownTransaction) $db->exec("COMMIT");
            return;
        }

        $winnerPool = ($winnerTeam === 'hot') ? $hotPool : $coldPool;
        $loserPool = ($winnerTeam === 'hot') ? $coldPool : $hotPool;
        $winnerBets = ($winnerTeam === 'hot') ? $hotBets : $coldBets;
        $loserBets = ($winnerTeam === 'hot') ? $coldBets : $hotBets;

        // ★ اگر تیم بازنده خالی است → فقط برگشت شرط برندگان (بدون سود)
        if ($loserPool == 0) {
            // برنده فقط شرط خود را پس می‌گیرد
            foreach ($winnerBets as $b) {
                $pid = (int)$b['telegram_id'];
                $bet = (float)$b['bet'];
                $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
                    ->execute([$bet, $pid]);
            }
            $totalPot = $winnerPool;
        } else {
            // ★ تقسیم استخر بازنده بین برندگان به نسبت شرط
            foreach ($winnerBets as $b) {
                $pid = (int)$b['telegram_id'];
                $bet = (float)$b['bet'];
                // سهم نسبی از استخر بازنده
                $share = $loserPool * ($bet / $winnerPool);
                // کل پرداختی = شرط خود (برگشت) + سهم نسبی از استخر بازنده
                $totalPayout = $bet + $share;
                $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
                    ->execute([$totalPayout, $pid]);
                // ★ ثبت تراکنش برد (فقط سود خالص)
                $profit = $share;
                $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'win',?)")
                    ->execute([$pid, $profit, 'برد گرم یا سرد (تیم ' . $winnerTeam . ') — دور ' . (int)$m['round_num']]);
                // ★ آپدیت آمار کاربر
                $db->prepare("UPDATE users SET total_wins=total_wins+1, total_profit=total_profit+?, total_games=total_games+1 WHERE telegram_id=?")
                    ->execute([$profit, $pid]);
            }

            // ★ ثبت باخت برای بازنده‌ها
            foreach ($loserBets as $b) {
                $pid = (int)$b['telegram_id'];
                $bet = (float)$b['bet'];
                $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'loss',?)")
                    ->execute([$pid, $bet, 'باخت گرم یا سرد (تیم ' . ($winnerTeam === 'hot' ? 'cold' : 'hot') . ') — دور ' . (int)$m['round_num']]);
                $db->prepare("UPDATE users SET total_losses=total_losses+1, total_profit=total_profit-?, total_games=total_games+1 WHERE telegram_id=?")
                    ->execute([$bet, $pid]);
            }
        }

        // ★ به‌روزرسانی وضعیت مسابقه
        $db->prepare("UPDATE hotcold_match SET status='finished', winner_team=?, ball_final_x=?, finished_at=CURRENT_TIMESTAMP WHERE id=?")
            ->execute([$winnerTeam, $ballFinalX, $matchId]);

        if ($ownTransaction) {
            $db->exec("COMMIT");
        }
    } catch (Exception $e) {
        if ($ownTransaction) {
            safeRollback();
        }
    }
}


// ================================================================
//     هندلر pre_checkout (تایید خودکار قبل از پرداخت استارز)
// ================================================================
function handlePreCheckout($pcq) {
    apiRequest('answerPreCheckoutQuery', [
        'pre_checkout_query_id' => $pcq['id'],
        'ok' => true,
    ]);
    echo json_encode(['ok' => true]);
    exit;
}


// ================================================================
//     هندلر پرداخت موفق استارز (successful_payment)
// ================================================================
function handleSuccessfulPayment($message, $chat_id, $from) {
    global $db;

    $payment = $message['successful_payment'];
    $payload = json_decode($payment['invoice_payload'], true);
    $tid = (int)($from['id'] ?? ($payload['user_id'] ?? 0));
    if (!$tid) return;

    $stars  = (int)($payload['stars']  ?? 0);
    // ★ نرخ 1:1 — دیگه ضرب در rate نمی‌شه
    $points = (float)$stars;

    if ($stars <= 0) {
        sendMessage($chat_id, "❌ خطا در پردازش پرداخت: مقدار استارز نامعتبر است.");
        return;
    }
    // ★ اطمینان از وجود کاربر و گرفتن referred_by برای کمیسیون
    if (!isset($user)) {
        $user = ensureUser($tid, $from['username'] ?? '', $from['first_name'] ?? '', $from['last_name'] ?? '');
    }

    ensureUser($tid, $from['username'] ?? '', $from['first_name'] ?? '', $from['last_name'] ?? '');

    // ★ ثبت زمان واریز برای محاسبه قفل 24 ساعته برداشت
    $chkDep = $db->prepare("SELECT first_deposit_at FROM users WHERE telegram_id=?");
    $chkDep->execute([$tid]);
    $depRow = $chkDep->fetch(PDO::FETCH_ASSOC);
    $nowDate = date('Y-m-d H:i:s');
    // موجودی و زمان آخرین واریز رو همیشه آپدیت کن
    $db->prepare("UPDATE users SET balance=balance+?, last_deposit_at=? WHERE telegram_id=?")
        ->execute([$points, $nowDate, $tid]);
    // اولین واریز رو اگه خالی بود پر کن
    if ($depRow && empty($depRow['first_deposit_at'])) {
        $db->prepare("UPDATE users SET first_deposit_at=? WHERE telegram_id=? AND (first_deposit_at IS NULL OR first_deposit_at='')")
            ->execute([$nowDate, $tid]);
    }
    $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'deposit',?)")
        ->execute([$tid, $points, "واریز $stars استارز"]);

    // ★★★ پرداخت پاداش دعوت — فقط در حالت commission ★★★
    // در حالت per_invite، پاداش در tryProcessReferralReward پردازش می‌شود
    // (وقتی کاربر دعوت‌شده عضو کانال‌های اجباری شود).
    // ★ ستاره‌های دریافتی به locked_balance اضافه می‌شوند — قابل برداشت نیستند (مثل کد هدیه).
    $referrer = (int)($user['referred_by'] ?? 0);
    if ($referrer > 0 && $referrer !== $tid) {
        $refMode = getReferralMode();
        if ($refMode === 'commission') {
            $commissionPercent = getReferralCommissionPercent();
            $commission = round($stars * $commissionPercent / 100, 2);
            if ($commission > 0) {
                // ★ کمیسیون دعوت به موجودی اضافه می‌شود اما قفل می‌شود (باید بازی شود قبل از برداشت)
                $db->prepare("UPDATE users SET balance=balance+?, locked_balance=locked_balance+? WHERE telegram_id=?")
                    ->execute([$commission, $commission, $referrer]);
                $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'referral',?)")
                    ->execute([$referrer, $commission, "کمیسیون " . $commissionPercent . "٪ واریز کاربر $tid ($stars استارز) — قفل‌شده"]);
                @sendMessage($referrer,
                    "🎁 <b>کمیسیون دعوت دریافت شد!</b>\n\n"
                    . "👤 دوست دعوت‌شده شما $stars استارز واریز کرد.\n"
                    . "💎 کمیسیون " . $commissionPercent . "٪ شما: <b>+" . fmt($commission) . "</b> استارز\n");
               
            }
        }
        // ★ در حالت per_invite هیچ کاری اینجا انجام نمی‌شود —
        //   پاداش ثابت در tryProcessReferralReward پردازش می‌شود (هنگام عضویت در کانال).
    }

    // ★ پاداش درصدی واریز
    $bonusPercent = (int)$db->query("SELECT value FROM bot_settings WHERE key='deposit_bonus_percent'")->fetchColumn();
    $bonusPoints = 0;
    if ($bonusPercent > 0) {
        $bonusPoints = round($points * $bonusPercent / 100, 2);
        if ($bonusPoints > 0) {
            // ★ پاداش واریز به موجودی اضافه می‌شود اما قفل می‌شود
            $db->prepare("UPDATE users SET balance=balance+?, locked_balance=locked_balance+? WHERE telegram_id=?")
                ->execute([$bonusPoints, $bonusPoints, $tid]);
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'deposit_bonus',?)")
                ->execute([$tid, $bonusPoints, "پاداش $bonusPercent% واریز (= $bonusPoints استارز) — قفل‌شده"]);
        }
    }

    $newBal = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
    $newBal->execute([$tid]);
    $newBalance = (int)$newBal->fetchColumn();

    $txt = "✅ <b>پرداخت استارز موفق بود!</b>\n\n"
         . "⭐ استارز پرداخت شده: <b>$stars</b>\n"
         . "💎 استارز اضافه شده: <b>+" . fmt($points) . "</b>\n";
    if ($bonusPoints > 0) {
        $txt .= "🎁 پاداش واریز ($bonusPercent%): <b>+" . fmt($bonusPoints) . "</b> استارز\n";
    }
    $txt .= "💳 موجودی جدید: <b>" . fmt($newBalance) . "</b> استارز\n\n"
         . "🎮 برای ادامه، دکمه شروع بازی را بزنید.";
    sendMessage($chat_id, $txt, startKB());

    // اطلاع به ادمین
    $adminTxt = "⭐ <b>واریز استارز جدید (خودکار)</b>\n\n"
              . "👤 کاربر: @" . htmlspecialchars($from['username'] ?? 'ندارد') . "\n"
              . "🆔 آیدی: <code>$tid</code>\n"
              . "⭐ استارز: <b>$stars</b>\n"
              . "💎 استارز اضافه شده: <b>" . fmt($points) . "</b>";
    if ($bonusPoints > 0) {
        $adminTxt .= "\n🎁 پاداش واریز ($bonusPercent%): <b>+" . fmt($bonusPoints) . "</b> استارز";
    }
    @sendMessage(ADMIN_ID, $adminTxt);
}


// ================================================================
//                      هندلر پیام‌ها
// ================================================================

function handleMessage($message) {
    global $db;
    $chat_id = $message['chat']['id'];
    $text = $message['text'] ?? '';
    $from = $message['from'] ?? [];
    $tid = $from['id'] ?? 0;
    $photo = $message['photo'] ?? [];

    if (!$tid) return;

    // ★ پردازش پرداخت موفق استارز - قبل از بررسی مسدودیت
    if (isset($message['successful_payment'])) {
        handleSuccessfulPayment($message, $chat_id, $from);
        return;
    }

    // بررسی مسدودیت کاربر (غیر ادمین)
    if (!isAdminCheck($tid) && isUserBlocked($tid)) {
        sendMessage($chat_id, "🚫 <b>حساب شما مسدود شده است.</b>\n\nبرای پیگیری به پشتیبانی مراجعه کنید.");
        return;
    }

    // بررسی استیت‌های کاربر (برای ادمین)
    $s = $db->prepare("SELECT * FROM user_states WHERE telegram_id=?");
    $s->execute([$tid]);
    $state = $s->fetch(PDO::FETCH_ASSOC);

    // ★★★ پردازش عکس بنر تبلیغاتی (state ادمین) ★★★
    // اگر ادمین در حال افزودن بنر است و عکس ارسال کرده، آن را ذخیره کن
    if (!empty($photo) && $state && isAdminCheck($tid)) {
        $stateName = $state['state'] ?? '';
        if ($stateName === 'awaiting_banner_image') {
            // ★ دریافت عکس با بالاترین کیفیت
            $fileId = end($photo)['file_id'];
            // دانلود عکس از Telegram
            $fileRes = apiRequest('getFile', ['file_id' => $fileId]);
            if (!$fileRes['ok']) {
                sendMessage($chat_id, "❌ خطا در دریافت عکس. دوباره تلاش کنید.",
                    json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به بنرها', 'callback_data' => 'admin_banners']]]]));
                return;
            }
            $filePath = $fileRes['result']['file_path'];
            $fileUrl = 'https://api.telegram.org/file/bot' . BOT_TOKEN . '/' . $filePath;
            // ★ پوشه آپلود
            $uploadDir = __DIR__ . '/uploads/banners/';
            if (!is_dir($uploadDir)) {
                mkdir($uploadDir, 0755, true);
            }
            // ★ بررسی فرمت فایل
            $ext = strtolower(pathinfo($filePath, PATHINFO_EXTENSION));
            $allowed = ['jpg', 'jpeg', 'png', 'gif', 'webp'];
            if (!in_array($ext, $allowed)) {
                sendMessage($chat_id, "❌ فرمت عکس نامعتبر است.\n\nفرمت‌های مجاز: jpg, png, gif, webp",
                    json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به بنرها', 'callback_data' => 'admin_banners']]]]));
                return;
            }
            // ★ نام فایل یکتا
            $filename = 'banner_' . time() . '_' . rand(1000, 9999) . '.' . $ext;
            $localPath = $uploadDir . $filename;
            // ★ دانلود و ذخیره عکس
            $imgData = @file_get_contents($fileUrl);
            if ($imgData === false) {
                sendMessage($chat_id, "❌ خطا در دانلود عکس. دوباره تلاش کنید.",
                    json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به بنرها', 'callback_data' => 'admin_banners']]]]));
                return;
            }
            // ★ بررسی حجم (حداکثر ۵ مگابایت)
            if (strlen($imgData) > 5 * 1024 * 1024) {
                sendMessage($chat_id, "❌ حجم عکس بیش از ۵ مگابایت است.",
                    json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به بنرها', 'callback_data' => 'admin_banners']]]]));
                return;
            }
            file_put_contents($localPath, $imgData);
            // ★ URL نسبی برای ذخیره در دیتابیس
            $imageUrl = 'uploads/banners/' . $filename;
            // ★ ثبت state برای دریافت لینک
            $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
            $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_banner_link', ?)")
                ->execute([$tid, json_encode(['image_url' => $imageUrl])]);
            sendMessage($chat_id,
                "✅ عکس ذخیره شد!\n\n"
                . "🔗 <b>افزودن بنر — مرحله ۲ از ۲</b>\n\n"
                . "حالا <b>لینک بنر</b> را ارسال کنید (با http یا https):\n"
                . "مثال: <code>https://t.me/yourchannel</code>",
                json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_banners']]]]));
            return;
        }
    }

    // ---------- /start ----------
    if ($text === '/start' || (strpos($text, '/start ') === 0)) {
        $ref = '';
        if (preg_match('/\/start\s+(\S+)/', $text, $m)) $ref = $m[1];

        $user = ensureUser($tid, $from['username'] ?? '', $from['first_name'] ?? '', $from['last_name'] ?? '');

        // ★ چک کانال‌های اجباری قبل از پردازش دعوت
        if (!isAdminCheck($tid) && hasRequiredChannels()) {
            $check = checkAllRequiredChannels($tid);
            if (!$check['all_joined']) {
                $txt = "🚪 <b>عضویت در کانال‌ها الزامی است</b>\n\n"
                     . "برای استفاده از ربات، ابتدا در کانال‌های زیر عضو شوید:";
                sendMessage($chat_id, $txt, channelsKB($check['missing']));
                return;
            }
        }

        // ★★★ پردازش دعوت (فقط ثبت referred_by) ★★★
        // پاداش بر اساس روش فعال پردازش می‌شود:
        //   - commission: در handleSuccessfulPayment پردازش می‌شود (وقتی دوست واریز کند)
        //   - per_invite: در tryProcessReferralReward پردازش می‌شود (وقتی دوست عضو کانال شود)
        if ($ref && !$user['referred_by']) {
            $s = $db->prepare("SELECT telegram_id FROM users WHERE telegram_id = ?");
            $s->execute([$ref]);
            $referrer = $s->fetch(PDO::FETCH_ASSOC);

            if ($referrer && $referrer['telegram_id'] != $tid) {
                // فقط ثبت referred_by (بدون پرداخت فوری پاداش)
                $db->prepare("UPDATE users SET referred_by=? WHERE telegram_id=?")
                    ->execute([$referrer['telegram_id'], $tid]);

                // ★ متن اطلاع‌رسانی به معرف بر اساس روش فعال
                $refMode = getReferralMode();
                if ($refMode === 'per_invite') {
                    $rewardStars = getReferralPerInviteStars();
                    @sendMessage($referrer['telegram_id'],
                        "🎁 <b>دوست جدیدی با لینک دعوت شما عضو شد!</b>\n\n"
                        . "⏳ به‌محض اینکه دوست شما در کانال‌های اجباری عضو شود:\n"
                        . "💎 پاداش شما: <b>+" . fmt($rewardStars) . "</b> استارز (به‌ازای هر دعوت)\n");
                    
                } else {
                    $commissionPercent = getReferralCommissionPercent();
                    @sendMessage($referrer['telegram_id'],
                        "🎁 <b>دوست جدیدی با لینک دعوت شما عضو شد!</b>\n\n"
                        . "⏳ با هر واریز دوست شما، <b>" . $commissionPercent . "٪</b> مبلغ واریز به‌عنوان کمیسیون به شما اضافه می‌شه.\n");
                       
                }

                $s = $db->prepare("SELECT * FROM users WHERE telegram_id=?");
                $s->execute([$tid]);
                $user = $s->fetch(PDO::FETCH_ASSOC);
            }
        }

        // ★ متن دعوت بر اساس روش فعال
        $refMode = getReferralMode();
        if ($refMode === 'per_invite') {
            $rewardStars = getReferralPerInviteStars();
            $inviteLine = "• 👥 دعوت دوستان (+" . fmt($rewardStars) . " استارز به‌ازای هر دعوت)";
        } else {
            $commissionPercent = getReferralCommissionPercent();
            $inviteLine = "• 👥 دعوت دوستان (" . $commissionPercent . "٪ کمیسیون از واریز)";
        }

        // ★ فقط یک دکمه: شروع بازی
        $txt = "💣 <b>به بازی Stars Bet خوش آمدید!</b>\n\n"
             . "🎮 همه چیز داخل بازی است:\n"
             . "• 🎯 بازی انفجار، سنگ‌کاغذ‌قیچی، اسلات، مین‌یاب\n"
             . "• ⭕ بازی دوز ۵×۵ آنلاین (چندنفره)\n"
             . "• ✅ انجام تسک و دریافت استارز\n"
             . "• 🏆 رتبه‌بندی برترین‌ها\n"
             . "• 💰 کیف پول و واریز/برداشت استارز\n"
             . "• 📋 تراکنش‌ها، حساب کاربری، کد هدیه\n"
             . $inviteLine . "\n"
             . "• 💬 پشتیبانی\n\n"
             . "👇 برای شروع، دکمه زیر را بزنید:";
        sendMessage($chat_id, $txt, startKB());
        return;
    }

    // ---------- /admin ----------
    if ($text === '/admin' && ADMIN_ID && isAdminCheck($tid)) {
        $txt = "🔧 <b>پنل مدیریت ربات</b>\n\n⬇️ گزینه مورد نظر را انتخاب کنید:";
        sendMessage($chat_id, $txt, adminKB());
        return;
    }

    // ---------- /gift ----------
if (strpos($text, '/gift') === 0 && ADMIN_ID && isAdminCheck($tid)) {
    $parts = explode(' ', trim($text));
    if (count($parts) >= 2) {
        $code = strtoupper(trim($parts[1]));
        if (strlen($code) < 4) {
            sendMessage($chat_id, "❌ کد باید حداقل ۴ کاراکتر باشد.");
        } else {
            $chk = $db->prepare("SELECT id FROM gift_codes WHERE code=?");
            $chk->execute([$code]);
            if ($chk->fetch()) {
                sendMessage($chat_id, "❌ این کد قبلاً ساخته شده.");
            } else {
                $amt = isset($parts[2]) ? (int)$parts[2] : 50;
                $maxUses = isset($parts[3]) ? (int)$parts[3] : 1;  /* پارامتر جدید: تعداد استفاده */
                $db->prepare("INSERT INTO gift_codes (code, amount, max_uses, uses_count, is_active) VALUES (?, ?, ?, 0, 1)")
                    ->execute([$code, $amt, $maxUses]);
                $limitText = $maxUses > 0 ? "$maxUses نفر" : 'نامحدود';
                sendMessage($chat_id, "✅ کد هدیه ساخته شد:\n\n🎁 <code>$code</code>\n💰 مبلغ: " . fmt($amt) . " استارز\n👤 سقف استفاده: <b>$limitText</b>");
            }
        }
    } else {
        sendMessage($chat_id, "استفاده:\n<code>/gift CODE [مبلغ] [تعداد استفاده]\nمثال: /gift ABC123 50 10\n/gift ABC123 50 0 (نامحدود)</code>");
    }
    return;
}

    // ---------- /user ----------
    if (strpos($text, '/user ') === 0 && ADMIN_ID && isAdminCheck($tid)) {
        $searchId = (int)trim(str_replace('/user ', '', $text));
        $s = $db->prepare("SELECT * FROM users WHERE telegram_id = ?");
        $s->execute([$searchId]);
        $user = $s->fetch(PDO::FETCH_ASSOC);

        if ($user) {
            $totalGames = ($user['total_wins'] ?? 0) + ($user['total_losses'] ?? 0);
            $profitStr = ($user['total_profit'] >= 0 ? '+' : '') . fmt($user['total_profit']);
            $blockedStr = ($user['is_blocked'] ?? 0) == 1 ? '🔴 مسدود' : '🟢 فعال';
            $txt = "🔍 <b>نتیجه استعلام کاربر</b>\n\n"
                 . "🆔 آیدی: <code>" . $user['telegram_id'] . "</code>\n"
                 . "📛 نام: " . htmlspecialchars($user['first_name'] ?: 'نامشخص') . "\n"
                 . "👤 یوزرنیم: @" . htmlspecialchars($user['username'] ?: 'ندارد') . "\n"
                 . "💰 موجودی: <b>" . fmt($user['balance']) . "</b> استارز\n"
                 . "🎮 بازی: <b>$totalGames</b> | 🏆 برد: " . ($user['total_wins'] ?? 0) . " | 💔 باخت: " . ($user['total_losses'] ?? 0) . "\n"
                 . "📊 سود/زیان: <b>$profitStr</b> استارز\n"
                 . "🔒 وضعیت: <b>$blockedStr</b>\n"
                 . "📅 عضویت: " . toJalali($user['created_at']);

            $kb = json_encode(['inline_keyboard' => [
                [
                    ['text' => '💰 افزایش شارژ', 'callback_data' => 'admin_add_balance_' . $user['telegram_id']],
                    ['text' => '📉 کاهش شارژ', 'callback_data' => 'admin_sub_balance_' . $user['telegram_id']]
                ],
                [
                    ['text' => '🔴 مسدودیت', 'callback_data' => 'admin_block_' . $user['telegram_id']],
                    ['text' => '🟢 رفع مسدودیت', 'callback_data' => 'admin_unblock_' . $user['telegram_id']]
                ],
                [
                    ['text' => '📜 تاریخچه بازی', 'callback_data' => 'admin_user_history_' . $user['telegram_id']],
                    ['text' => '🗑 حذف کامل کاربر', 'callback_data' => 'admin_delete_user_' . $user['telegram_id']]
                ],
                [
                    ['text' => '👑 تبدیل به ادمین', 'callback_data' => 'admin_make_admin_' . $user['telegram_id']],
                    ['text' => '🛡 کنترل ریسک', 'callback_data' => 'admin_user_risk_' . $user['telegram_id']]
                ],
                [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']],
            ]]);
            sendMessage($chat_id, $txt, $kb);
        } else {
            sendMessage($chat_id, "❌ کاربری با آیدی <code>$searchId</code> یافت نشد.");
        }
        return;
    }

    // ---------- /charge ----------
    if (strpos($text, '/charge ') === 0 && ADMIN_ID && isAdminCheck($tid)) {
        $parts = explode(' ', trim($text));
        if (count($parts) >= 3) {
            $uid = (int)$parts[1];
            $amt = (int)$parts[2];
            $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")->execute([$amt, $uid]);
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'admin_charge','شارژ توسط ادمین')")
                ->execute([$uid, $amt]);
            sendMessage($chat_id, "✅ حساب $uid به مبلغ " . fmt($amt) . " استارز شارژ شد.");
            @sendMessage($uid, "💎 حساب شما به مبلغ " . fmt($amt) . " استارز شارژ شد.");
        }
        return;
    }

    // ---------- /setbalance ----------
    if (strpos($text, '/setbalance ') === 0 && ADMIN_ID && isAdminCheck($tid)) {
        $parts = explode(' ', trim($text));
        if (count($parts) >= 3) {
            $uid = (int)$parts[1];
            $amt = (int)$parts[2];
            $db->prepare("UPDATE users SET balance=? WHERE telegram_id=?")->execute([$amt, $uid]);
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'admin_set','تنظیم موجودی توسط ادمین')")
                ->execute([$uid, $amt]);
            sendMessage($chat_id, "✅ موجودی حساب $uid به " . fmt($amt) . " استارز تنظیم شد.");
            @sendMessage($uid, "💎 موجودی حساب شما به " . fmt($amt) . " استارز تغییر کرد.");
        }
        return;
    }

    // ---------- /reset_all ----------
    if ($text === '/reset_all' && ADMIN_ID && isAdminCheck($tid)) {
        $totalUsers = (int)$db->query("SELECT COUNT(*) FROM users")->fetchColumn();
        $totalBalance = (int)$db->query("SELECT SUM(balance) FROM users")->fetchColumn();
        $positiveUsers = (int)$db->query("SELECT COUNT(*) FROM users WHERE balance > 0")->fetchColumn();

        $txt = "🗑 <b>صفر کردن موجودی همه کاربران</b>\n\n"
             . "👥 کل کاربران: <b>" . fmt($totalUsers) . "</b>\n"
             . "💰 کاربران با موجودی: <b>" . fmt($positiveUsers) . "</b>\n"
             . "💎 مجموع استارز قابل حذف: <b>" . fmt($totalBalance) . "</b> استارز\n\n"
             . "⚠️ این عملیات <b>غیرقابل بازگشت</b> است!\n\nآیا مطمئن هستید؟";
        $kb = json_encode(['inline_keyboard' => [
            [
                ['text' => '✅ بله، همه را صفر کن', 'callback_data' => 'admin_confirm_reset_all_balances'],
                ['text' => '❌ انصراف', 'callback_data' => 'admin_panel']
            ]
        ]]);
        sendMessage($chat_id, $txt, $kb);
        return;
    }

    // ========== پردازش استیت‌های کاربر (فقط ادمین) ==========
    if ($state) {
        handleAdminState($state, $tid, $chat_id, $text, $from);
    }
}


// ================================================================
//     پردازش استیت‌های ادمین (در پیام‌ها)
// ================================================================
function handleAdminState($state, $tid, $chat_id, $text, $from) {
    global $db;

    // ★★★ در انتظار لینک بنر تبلیغاتی (مرحله ۲ از ۲ افزودن بنر) ★★★
    if ($state['state'] === 'awaiting_banner_link') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $imageUrl = $stateData['image_url'] ?? '';
        $link = trim($text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if (!preg_match('#^https?://#i', $link)) {
            sendMessage($chat_id, "❌ لینک باید با http:// یا https:// شروع شود.\n\nمثال: <code>https://t.me/yourchannel</code>",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به بنرها', 'callback_data' => 'admin_banners']]]]));
            return;
        }
        // ثبت بنر در دیتابیس
        try {
            $db->prepare("INSERT INTO banners (image_url, link_url, sort_order, active) VALUES (?, ?, 0, 1)")
                ->execute([$imageUrl, $link]);
            $bannerId = (int)$db->lastInsertId();
        } catch (Exception $e) {
            sendMessage($chat_id, "❌ خطا در ثبت بنر: " . htmlspecialchars($e->getMessage()),
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به بنرها', 'callback_data' => 'admin_banners']]]]));
            return;
        }
        sendMessage($chat_id,
            "✅ <b>بنر با موفقیت اضافه شد!</b>\n\n"
            . "🆔 شناسه: <b>#$bannerId</b>\n"
            . "🔗 لینک: <code>" . htmlspecialchars($link) . "</code>\n"
            . "🖼 عکس: <a href=\"" . htmlspecialchars($imageUrl) . "\">نمایش</a>\n"
            . "🟢 وضعیت: <b>فعال</b>\n\n"
            . "📋 بنر در بالای صفحه بازی‌ها نمایش داده می‌شود.",
            json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت بنرها', 'callback_data' => 'admin_banners']]]]));
        return;
    }

    // --- در انتظار دلیل رد برداشت استارز ---
    if ($state['state'] === 'awaiting_withdraw_reject_reason') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $rid = (int)($stateData['req_id'] ?? 0);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $reason = trim($text);
        if ($rid <= 0 || $reason === '') {
            sendMessage($chat_id, "❌ عملیات لغو شد یا دلیل خالی بود.", adminKB());
            return;
        }
        // محدودیت طول دلیل
        if (mb_strlen($reason) > 500) {
            $reason = mb_substr($reason, 0, 500);
        }
        $s = $db->prepare("SELECT * FROM charge_requests WHERE id=? AND status='pending_withdraw'");
        $s->execute([$rid]);
        $req = $s->fetch(PDO::FETCH_ASSOC);
        if (!$req) {
            sendMessage($chat_id, "❌ درخواست یافت نشد یا قبلاً پردازش شده.", adminKB());
            return;
        }
        // اجرای رد همراه با دلیل
        $db->prepare("UPDATE charge_requests SET status='rejected', reject_reason=? WHERE id=?")->execute([$reason, $rid]);
        $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")->execute([$req['amount'], $req['telegram_id']]);
        $starsAmt = (int)$req['stars_amount'];
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'refund','بازگشت استارز برداشت رد شده: $starsAmt استارز — دلیل: $reason')")
            ->execute([$req['telegram_id'], $req['amount']]);

        $reasonEsc = htmlspecialchars($reason);
        sendMessage($chat_id,
            "✅ <b>درخواست با دلیل رد شد</b>\n\n"
            . "🔹 شناسه: <b>#$rid</b>\n"
            . "👤 کاربر: <code>" . $req['telegram_id'] . "</code>\n"
            . "⭐ مقدار: <b>$starsAmt استارز</b>\n"
            . "💎 استارز بازگشت داده شد: <b>" . fmt($req['amount']) . "</b>\n\n"
            . "✏️ دلیل رد:\n<i>$reasonEsc</i>\n\n"
            . "✅ دلیل به کاربر ارسال شد.",
            json_encode(['inline_keyboard' => [[['text' => '🔧 پنل ادمین', 'callback_data' => 'admin_panel']]]]));

        @sendMessage($req['telegram_id'],
            "❌ <b>درخواست برداشت استارز شما رد شد</b>\n\n"
            . "⭐ مقدار: <b>$starsAmt استارز</b>\n"
            . "💎 مبلغ " . fmt($req['amount']) . " استارز به حساب شما بازگشت داده شد.\n\n"
            . "✏️ <b>دلیل رد:</b>\n<i>$reasonEsc</i>\n\n"
            . "در صورت اعتراض می‌توانید به پشتیبانی پیام دهید.");
        return;
    }

    // --- در انتظار مبلغ افزایش شارژ ---
    if ($state['state'] === 'awaiting_add_balance') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $targetUid = $stateData['target_uid'] ?? 0;
        $amount = (float)preg_replace('/[^0-9.]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);

        if ($amount <= 0) {
            sendMessage($chat_id, "❌ مبلغ نامعتبر است.", adminKB());
            return;
        }
        $db->prepare("UPDATE users SET balance=balance+?, last_deposit_at=? WHERE telegram_id=?")->execute([$amount, date('Y-m-d H:i:s'), $targetUid]);
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'admin_charge','افزایش شارژ توسط ادمین')")
            ->execute([$targetUid, $amount]);
        // اولین واریز رو اگر خالی بود پر کن
        $db->prepare("UPDATE users SET first_deposit_at=? WHERE telegram_id=? AND (first_deposit_at IS NULL OR first_deposit_at='')")
            ->execute([date('Y-m-d H:i:s'), $targetUid]);
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$targetUid]);
        $newBal = $s->fetchColumn();
        sendMessage($chat_id, "✅ <b>افزایش شارژ موفق</b>\n\n🆔 کاربر: <code>$targetUid</code>\n💰 مبلغ: <b>+" . fmt($amount) . "</b> استارز\n💳 موجودی جدید: <b>" . fmt($newBal) . "</b> استارز");
        @sendMessage($targetUid, "💎 حساب شما به مبلغ " . fmt($amount) . " استارز شارژ شد.\n💳 موجودی جدید: " . fmt($newBal) . " استارز");
        sendMessage($chat_id, "🔧 <b>پنل مدیریت ربات</b>\n\n⬇️ گزینه مورد نظر را انتخاب کنید:", adminKB());
        return;
    }

    // --- در انتظار مبلغ کاهش شارژ ---
    if ($state['state'] === 'awaiting_sub_balance') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $targetUid = $stateData['target_uid'] ?? 0;
        $amount = (float)preg_replace('/[^0-9.]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);

        if ($amount <= 0) {
            sendMessage($chat_id, "❌ مبلغ نامعتبر است.", adminKB());
            return;
        }
        dbBeginWithRetry();
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$targetUid]);
        $currentBal = (int)$s->fetchColumn();
        if ($amount > $currentBal) {
            safeRollback();
            sendMessage($chat_id, "❌ مبلغ بیشتر از موجودی کاربر است.\n💰 موجودی فعلی: " . fmt($currentBal) . " استارز", adminKB());
            return;
        }
        $db->prepare("UPDATE users SET balance=balance-? WHERE telegram_id=?")->execute([$amount, $targetUid]);
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'admin_deduct','کاهش شارژ توسط ادمین')")
            ->execute([$targetUid, $amount]);
        $db->exec("COMMIT");
        $s = $db->prepare("SELECT balance FROM users WHERE telegram_id=?");
        $s->execute([$targetUid]);
        $newBal = $s->fetchColumn();
        sendMessage($chat_id, "✅ <b>کاهش شارژ موفق</b>\n\n🆔 کاربر: <code>$targetUid</code>\n💰 مبلغ: <b>-" . fmt($amount) . "</b> استارز\n💳 موجودی جدید: <b>" . fmt($newBal) . "</b> استارز");
        @sendMessage($targetUid, "⚠️ مبلغ " . fmt($amount) . " استارز از حساب شما کسر شد.\n💳 موجودی جدید: " . fmt($newBal) . " استارز");
        sendMessage($chat_id, "🔧 <b>پنل مدیریت ربات</b>\n\n⬇️ گزینه مورد نظر را انتخاب کنید:", adminKB());
        return;
    }

    // --- در انتظار مبلغ بونوس جدید ---
    if ($state['state'] === 'awaiting_bonus_amount') {
        $amount = (float)preg_replace('/[^0-9.]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($amount < 0) $amount = 0;
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('welcome_bonus', ?)")
            ->execute([(string)$amount]);
        $txt = $amount == 0
            ? "✅ <b>بونوس خوش‌آمدگویی غیرفعال شد</b>"
            : "✅ <b>بونوس خوش‌آمدگویی تغییر کرد</b>\n\n🎁 مبلغ جدید: <b>" . fmt($amount) . "</b> استارز";
        sendMessage($chat_id, $txt, adminKB());
        return;
    }

    // ★★★ در انتظار درصد کمیسیون دعوت ★★★
    if ($state['state'] === 'awaiting_referral_commission_percent') {
        $percent = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($percent < 0) $percent = 0;
        if ($percent > 100) $percent = 100;
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('referral_commission_percent', ?)")
            ->execute([(string)$percent]);
        $txt = "✅ <b>درصد کمیسیون دعوت تغییر کرد</b>\n\n📈 درصد جدید: <b>$percent٪</b>\n\n"
             . "📌 مثال: دوست شما ۱۰ استارز واریز کند → شما <b>" . fmt(round(10 * $percent / 100, 2)) . "</b> استارز کمیسیون می‌گیرید.";
        // ★ نمایش پنل مدیریت دعوت‌ها پس از ذخیره
        $kb = json_encode(['inline_keyboard' => [[['text' => '👥 بازگشت به مدیریت دعوت‌ها', 'callback_data' => 'admin_referral']]]]);
        sendMessage($chat_id, $txt, $kb);
        return;
    }

    // ★★★ در انتظار تعداد ستاره هدیه به ازای دعوت ★★★
    if ($state['state'] === 'awaiting_referral_per_invite_stars') {
        $stars = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($stars < 1) $stars = 1;
        if ($stars > 10000) $stars = 10000; // حداکثر منطقی
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('referral_per_invite_stars', ?)")
            ->execute([(string)$stars]);
        $txt = "✅ <b>ستاره هدیه به ازای هر دعوت تغییر کرد</b>\n\n"
             . "⭐ پاداش هر دعوت موفق: <b>" . fmt($stars) . "</b> استارز\n\n"
             . "📋 شرط اعتبار دعوت: دوست دعوت‌شده باید در کانال‌های اجباری عضو شود.\n"
             . "🔒 پاداش به موجودی قفل‌شده اضافه می‌شود — قابل برداشت نیست (مثل کد هدیه).";
        $kb = json_encode(['inline_keyboard' => [[['text' => '👥 بازگشت به مدیریت دعوت‌ها', 'callback_data' => 'admin_referral']]]]);
        sendMessage($chat_id, $txt, $kb);
        return;
    }

    // --- در انتظار نرخ جدید استارز ---
    if ($state['state'] === 'awaiting_stars_rate') {
        // ★ نرخ تبدیل حذف شده — همیشه 1 است
        $amount = 1;
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('stars_to_points', ?)")
            ->execute([(string)$amount]);
        sendMessage($chat_id, "✅ سیستم اکنون با استارز کار می‌کند (نرخ 1:1)", adminKB());
        return;
    }

    // --- در انتظار متن پیام همگانی ---
    if ($state['state'] === 'awaiting_broadcast_msg') {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $broadcastText = $text;
        if (empty(trim($broadcastText))) {
            sendMessage($chat_id, "❌ پیام نمی‌تواند خالی باشد.", adminKB());
            return;
        }
        $allUsers = $db->prepare("SELECT telegram_id FROM users");
        $allUsers->execute([]);
        $users = $allUsers->fetchAll(PDO::FETCH_COLUMN);
        $total = count($users);
        $success = 0; $failed = 0;
        sendMessage($chat_id, "📢 <b>ارسال پیام همگانی شروع شد...</b>\n\n👥 تعداد گیرندگان: <b>$total</b> نفر\n⏳ لطفا صبر کنید...", adminKB());
        $batches = array_chunk($users, 30);
        foreach ($batches as $batch) {
            foreach ($batch as $uid) {
              // ★ حذف parse_mode برای حفظ اموجی پریمیوم — متن خام ارسال می‌شود
 $res = apiRequest('sendMessage', [
    'chat_id' => $uid,
    'text' => $broadcastText,
    'disable_web_page_preview' => true,
]);
                if ($res['ok']) $success++; else $failed++;
            }
            usleep(1000000);
        }
        sendMessage($chat_id, "📢 <b>نتیجه ارسال پیام همگانی</b>\n\n👥 کل گیرندگان: <b>$total</b>\n✅ ارسال موفق: <b>$success</b>\n❌ ارسال ناموفق: <b>$failed</b>", adminKB());
        return;
    }
// ★ حالت شیشه‌ای — مرحله ۱: عنوان
if ($state['state'] === 'awaiting_broadcast_glass_title') {
    $title = trim($text);
    $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
    if (mb_strlen($title) < 1) {
        sendMessage($chat_id, "❌ عنوان نمی‌تواند خالی باشد.", adminKB());
        return;
    }
    $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_broadcast_glass_link', ?)")
        ->execute([$tid, json_encode(['title' => $title])]);
    sendMessage($chat_id,
        "🔗 <b>ارسال شیشه‌ای — مرحله ۲ از ۳</b>\n\nعنوان ثبت شد.\n\nحالا لینک را ارسال کنید (با http یا https):\nمثال: <code>https://t.me/starsbetgame</code>",
        json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]));
    return;
}

// ★ حالت شیشه‌ای — مرحله ۲: لینک
if ($state['state'] === 'awaiting_broadcast_glass_link') {
    $stateData = json_decode($state['data'] ?? '{}', true);
    $title = $stateData['title'] ?? '';
    $link = trim($text);
    $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
    if (!preg_match('#^https?://#i', $link)) {
        sendMessage($chat_id, "❌ لینک باید با http:// یا https:// شروع شود.",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]));
        return;
    }
    $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_broadcast_glass_btn', ?)")
        ->execute([$tid, json_encode(['title' => $title, 'link' => $link])]);
    sendMessage($chat_id,
        "🔗 <b>ارسال شیشه‌ای — مرحله ۳ از ۳</b>\n\nعنوان: " . htmlspecialchars($title) . "\nلینک: <code>" . htmlspecialchars($link) . "</code>\n\nحالا متن دکمه شیشه‌ای را ارسال کنید (مثال: «🎮 شروع بازی»):",
        json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]));
    return;
}

// ★ حالت شیشه‌ای — مرحله ۳: متن دکمه + ارسال
if ($state['state'] === 'awaiting_broadcast_glass_btn') {
    $stateData = json_decode($state['data'] ?? '{}', true);
    $title = $stateData['title'] ?? '';
    $link  = $stateData['link']  ?? '';
    $btnText = trim($text);
    $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
    if (mb_strlen($btnText) < 1) {
        sendMessage($chat_id, "❌ متن دکمه نمی‌تواند خالی باشد.", adminKB());
        return;
    }
    // ساخت کیبورد شیشه‌ای (URL button)
  // ★ ساخت کیبورد شیشه‌ای با دکمه سبز
$glassKB = json_encode([
    'inline_keyboard' => [
        [[
            'text' => $btnText,
            'url' => $link,
            'style' => 'success'
        ]]
    ]
], JSON_UNESCAPED_UNICODE);

    $allUsers = $db->prepare("SELECT telegram_id FROM users");
    $allUsers->execute([]);
    $users = $allUsers->fetchAll(PDO::FETCH_COLUMN);
    $total = count($users);
    $success = 0; $failed = 0;
    sendMessage($chat_id, "🔗 <b>ارسال شیشه‌ای شروع شد...</b>\n👥 گیرندگان: $total نفر\n⏳ صبر کنید...", adminKB());
    $batches = array_chunk($users, 30);
    foreach ($batches as $batch) {
        foreach ($batch as $uid) {
            $res = apiRequest('sendMessage', [
                'chat_id' => $uid,
                'text' => $title,
                'reply_markup' => $glassKB,
                'disable_web_page_preview' => true,
            ]);
            if ($res['ok']) $success++; else $failed++;
        }
        usleep(1000000);
    }
    sendMessage($chat_id,
        "🔗 <b>نتیجه ارسال شیشه‌ای</b>\n\n👥 کل: <b>$total</b>\n✅ موفق: <b>$success</b>\n❌ ناموفق: <b>$failed</b>\n\n📋 متن پیام: " . htmlspecialchars($title) . "\n🔗 لینک: <code>" . htmlspecialchars($link) . "</code>\n🔘 دکمه: " . htmlspecialchars($btnText),
        adminKB());
    return;
}
    // --- در انتظار آیدی عددی برای تاریخچه ---
    if ($state['state'] === 'awaiting_history_id') {
        $searchId = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($searchId <= 0) {
            sendMessage($chat_id, "❌ آیدی نامعتبر است.", adminKB());
            return;
        }
        $rows = $db->prepare("SELECT * FROM transactions WHERE telegram_id=? AND type IN ('win','loss') ORDER BY id DESC LIMIT 20");
        $rows->execute([$searchId]);
        $history = $rows->fetchAll(PDO::FETCH_ASSOC);
        $s = $db->prepare("SELECT first_name, username FROM users WHERE telegram_id=?");
        $s->execute([$searchId]);
        $u = $s->fetch(PDO::FETCH_ASSOC);
        if (!$u) {
            sendMessage($chat_id, "❌ کاربری با آیدی <code>$searchId</code> یافت نشد.", adminKB());
            return;
        }
        $userName = htmlspecialchars($u['first_name'] ?: 'نامشخص') . ' (@' . htmlspecialchars($u['username'] ?: 'ندارد') . ')';
        if (empty($history)) {
            $txt = "📜 <b>تاریخچه بازی کاربر</b>\n\n🆔 آیدی: <code>$searchId</code>\n👤 نام: $userName\n\n✅ هیچ بازی‌ای ثبت نشده است.";
        } else {
            $txt = "📜 <b>تاریخچه بازی کاربر</b>\n\n🆔 آیدی: <code>$searchId</code>\n👤 نام: $userName\n\n";
            $winCount = 0; $lossCount = 0;
            foreach ($history as $i => $h) {
                $idx = $i + 1;
                if ($h['type'] === 'win') { $winCount++; $icon = "🟢"; $sign = "+"; }
                else { $lossCount++; $icon = "🔴"; $sign = "-"; }
                $txt .= "$icon #$idx | {$sign}" . fmt($h['amount']) . " استارز | " . $h['description'] . "\n📅 " . toJalali($h['created_at']) . "\n──────────────\n";
            }
            $txt .= "\n📊 خلاصه:\n🟢 برد: <b>$winCount</b> | 🔴 باخت: <b>$lossCount</b> | 📋 کل: <b>" . ($winCount + $lossCount) . "</b>";
        }
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }

    // --- در انتظار آیدی کاربر برای استعلام ---
    if ($state['state'] === 'awaiting_search_id') {
        $searchId = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($searchId <= 0) {
            sendMessage($chat_id, "❌ آیدی نامعتبر است.", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            return;
        }
        $s = $db->prepare("SELECT * FROM users WHERE telegram_id = ?");
        $s->execute([$searchId]);
        $user = $s->fetch(PDO::FETCH_ASSOC);
        if (!$user) {
            sendMessage($chat_id, "❌ کاربری با آیدی <code>$searchId</code> یافت نشد.", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            return;
        }
        $totalGames = ($user['total_wins'] ?? 0) + ($user['total_losses'] ?? 0);
        $profitStr = ($user['total_profit'] >= 0 ? '+' : '') . fmt($user['total_profit']);
        $blockedStr = ($user['is_blocked'] ?? 0) == 1 ? '🔴 مسدود' : '🟢 فعال';
        $txt = "🔍 <b>نتیجه استعلام کاربر</b>\n\n"
             . "🆔 آیدی: <code>" . $user['telegram_id'] . "</code>\n"
             . "📛 نام: " . htmlspecialchars($user['first_name'] ?: 'نامشخص') . "\n"
             . "👤 یوزرنیم: @" . htmlspecialchars($user['username'] ?: 'ندارد') . "\n"
             . "💰 موجودی: <b>" . fmt($user['balance']) . "</b> استارز\n"
             . "🎮 بازی: <b>$totalGames</b> | 🏆 برد: " . ($user['total_wins'] ?? 0) . " | 💔 باخت: " . ($user['total_losses'] ?? 0) . "\n"
             . "📊 سود/زیان: <b>$profitStr</b> استارز\n"
             . "🔒 وضعیت: <b>$blockedStr</b>\n"
             . "📅 عضویت: " . toJalali($user['created_at']);
        $kb = json_encode(['inline_keyboard' => [
            [
                ['text' => '💰 افزایش شارژ', 'callback_data' => 'admin_add_balance_' . $user['telegram_id']],
                ['text' => '📉 کاهش شارژ', 'callback_data' => 'admin_sub_balance_' . $user['telegram_id']]
            ],
            [
                ['text' => '🔴 مسدودیت', 'callback_data' => 'admin_block_' . $user['telegram_id']],
                ['text' => '🟢 رفع مسدودیت', 'callback_data' => 'admin_unblock_' . $user['telegram_id']]
            ],
            [
                ['text' => '📜 تاریخچه بازی', 'callback_data' => 'admin_user_history_' . $user['telegram_id']],
                ['text' => '🗑 حذف کامل کاربر', 'callback_data' => 'admin_delete_user_' . $user['telegram_id']]
            ],
            [
                ['text' => '👑 تبدیل به ادمین', 'callback_data' => 'admin_make_admin_' . $user['telegram_id']],
                ['text' => '🛡 کنترل ریسک', 'callback_data' => 'admin_user_risk_' . $user['telegram_id']]
            ],
            [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']],
        ]]);
        sendMessage($chat_id, $txt, $kb);
        return;
    }

    // --- در انتظار افزودن کانال اجباری ---
    if ($state['state'] === 'awaiting_channel_add') {
        $channelInput = trim($text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if (strpos($channelInput, '@') !== 0) {
            $channelInput = '@' . ltrim($channelInput, '@');
        }
        $channelInput = preg_replace('/\s+/', '', $channelInput);
        if (!preg_match('/^@[a-zA-Z][a-zA-Z0-9_]{4,31}$/', $channelInput)) {
            sendMessage($chat_id, "❌ <b>نام کاربری نامعتبر است</b>\n\nنام کاربری باید با @ شروع شود و حداقل ۵ کاراکتر باشد.\nمثال صحیح: <code>@my_channel</code>",
                json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_channels']]]]));
            $db->prepare("INSERT OR REPLACE INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_channel_add', '')")
                ->execute([$tid]);
            return;
        }
        $chk = $db->prepare("SELECT id FROM required_channels WHERE channel_username=?");
        $chk->execute([$channelInput]);
        if ($chk->fetch()) {
            sendMessage($chat_id, "❌ این کانال قبلاً ثبت شده است.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت کانال‌ها', 'callback_data' => 'admin_channels']]]]));
            return;
        }
        $res = apiRequest('getChat', ['chat_id' => $channelInput]);
        $channelTitle = '';
        if ($res['ok']) {
            $channelTitle = $res['result']['title'] ?? '';
        } else {
            $errMsg = $res['description'] ?? 'unknown error';
            sendMessage($chat_id, "⚠️ <b>هشدار: ربات به این کانال دسترسی ندارد</b>\n\nخطا: <code>" . htmlspecialchars($errMsg) . "</code>\n\n💡 ربات باید در کانال ادمین باشد تا بتواند عضویت کاربران را چک کند.\n\n✅ با این حال کانال ثبت شد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت کانال‌ها', 'callback_data' => 'admin_channels']]]]));
        }
        $db->prepare("INSERT INTO required_channels (channel_username, channel_title, is_active) VALUES (?, ?, 1)")
            ->execute([$channelInput, $channelTitle]);
        if ($res['ok']) {
            sendMessage($chat_id, "✅ <b>کانال با موفقیت اضافه شد</b>\n\n🆔 نام کاربری: <code>$channelInput</code>\n📛 عنوان: " . htmlspecialchars($channelTitle ?: 'نامشخص') . "\n🟢 وضعیت: <b>فعال</b>",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت کانال‌ها', 'callback_data' => 'admin_channels']]]]));
        }
        return;
    }

    // ===================================================================
    //  ★ Stateهای مدیریت تسک‌ها
    // ===================================================================

    // --- در انتظار عنوان تسک جدید ---
    if ($state['state'] === 'awaiting_task_title') {
        $title = trim($text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if (mb_strlen($title) < 3 || mb_strlen($title) > 100) {
            sendMessage($chat_id, "❌ عنوان باید بین ۳ تا ۱۰۰ کاراکتر باشد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت تسک‌ها', 'callback_data' => 'admin_tasks']]]]));
            return;
        }
        // ذخیره عنوان در state و درخواست کانال
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_task_target', ?)")
            ->execute([$tid, json_encode(['title' => $title])]);
        sendMessage($chat_id,
            "📢 <b>افزودن تسک جدید — مرحله ۲ از ۴</b>\n\n"
            . "📝 عنوان: <b>" . htmlspecialchars($title) . "</b>\n\n"
            . "👥 حالا نام کاربری کانال را با @ ارسال کنید:\n"
            . "مثال: <code>@my_channel</code>\n\n"
            . "⚠️ ربات باید در کانال ادمین باشد تا بتواند عضویت کاربر را چک کند.",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_tasks']]]]));
        return;
    }

    // --- در انتظار کانال (target) تسک ---
    if ($state['state'] === 'awaiting_task_target') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $title = $stateData['title'] ?? '';
        $channelInput = trim($text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if (strpos($channelInput, '@') !== 0) {
            $channelInput = '@' . ltrim($channelInput, '@');
        }
        $channelInput = preg_replace('/\s+/', '', $channelInput);
        if (!preg_match('/^@[a-zA-Z][a-zA-Z0-9_]{4,31}$/', $channelInput)) {
            sendMessage($chat_id, "❌ <b>نام کاربری کانال نامعتبر است</b>\n\nباید با @ شروع شود و حداقل ۵ کاراکتر باشد.\nمثال: <code>@my_channel</code>",
                json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_tasks']]]]));
            // برگرد به state قبلی
            $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_task_target', ?)")
                ->execute([$tid, json_encode(['title' => $title])]);
            return;
        }
        // پیش‌دریافت عنوان کانال (اختیاری)
        $res = apiRequest('getChat', ['chat_id' => $channelInput]);
        $channelTitle = '';
        if ($res['ok']) {
            $channelTitle = $res['result']['title'] ?? '';
        }
        // ذخیره عنوان + کانال و درخواست پاداش
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_task_reward', ?)")
            ->execute([$tid, json_encode(['title' => $title, 'target' => $channelInput, 'channel_title' => $channelTitle])]);
        sendMessage($chat_id,
            "💰 <b>افزودن تسک جدید — مرحله ۳ از ۴</b>\n\n"
            . "📝 عنوان: <b>" . htmlspecialchars($title) . "</b>\n"
            . "📢 کانال: <code>$channelInput</code>" . ($channelTitle ? " ($channelTitle)" : "") . "\n\n"
            . "💎 حالا مبلغ پاداش (به استارز) را ارسال کنید:\n"
            . "مثال: <code>100</code>",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_tasks']]]]));
        return;
    }

    // --- در انتظار مبلغ پاداش تسک ---
    if ($state['state'] === 'awaiting_task_reward') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $title = $stateData['title'] ?? '';
        $target = $stateData['target'] ?? '';
        $channelTitle = $stateData['channel_title'] ?? '';
        $reward = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($reward <= 0) {
            sendMessage($chat_id, "❌ مبلغ پاداش نامعتبر است. باید عددی بزرگتر از 0 باشد.",
                json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_tasks']]]]));
            return;
        }
        // ذخیره کامل و درخواست max_claims
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_task_max_claims', ?)")
            ->execute([$tid, json_encode(['title' => $title, 'target' => $target, 'channel_title' => $channelTitle, 'reward' => $reward])]);
        sendMessage($chat_id,
            "🎯 <b>افزودن تسک جدید — مرحله ۴ از ۴</b>\n\n"
            . "📝 عنوان: <b>" . htmlspecialchars($title) . "</b>\n"
            . "📢 کانال: <code>$target</code>\n"
            . "💎 پاداش: <b>" . fmt($reward) . "</b> استارز\n\n"
            . "🔢 حالا حداکثر تعداد دریافت پاداش را ارسال کنید:\n"
            . "• <code>0</code> = نامحدود (همیشه فعال)\n"
            . "• مثلاً <code>50</code> = فقط ۵۰ نفر اول پاداش می‌گیرند (مناسب برای مناسبت‌ها و هدیه‌های محدود)",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_tasks']]]]));
        return;
    }

    // --- در انتظار max_claims (سقف دریافت) ---
    if ($state['state'] === 'awaiting_task_max_claims') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $title = $stateData['title'] ?? '';
        $target = $stateData['target'] ?? '';
        $channelTitle = $stateData['channel_title'] ?? '';
        $reward = (int)($stateData['reward'] ?? 0);
        $maxClaims = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($maxClaims < 0) $maxClaims = 0;

        // بررسی تکراری نبودن (title + target)
        $chk = $db->prepare("SELECT id FROM tasks WHERE type='channel_join' AND target=? AND title=?");
        $chk->execute([$target, $title]);
        if ($chk->fetch()) {
            sendMessage($chat_id, "❌ تسکی با همین عنوان و کانال قبلاً ساخته شده است.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت تسک‌ها', 'callback_data' => 'admin_tasks']]]]));
            return;
        }

        // ایجاد تسک
        $db->prepare("INSERT INTO tasks (type, target, title, reward, max_claims, claims_count, is_active, is_manual) VALUES ('channel_join', ?, ?, ?, ?, 0, 1, 1)")
            ->execute([$target, $title, $reward, $maxClaims]);
        $taskId = (int)$db->lastInsertId();

        $limitText = $maxClaims > 0 ? "🎯 سقف دریافت: <b>$maxClaims نفر</b>" : "♾ سقف دریافت: <b>نامحدود</b>";
        sendMessage($chat_id,
            "✅ <b>تسک با موفقیت ساخته شد!</b>\n\n"
            . "🆔 شناسه: <b>#$taskId</b>\n"
            . "📝 عنوان: <b>" . htmlspecialchars($title) . "</b>\n"
            . "📢 کانال: <code>$target</code>" . ($channelTitle ? " ($channelTitle)" : "") . "\n"
            . "💎 پاداش: <b>" . fmt($reward) . "</b> استارز\n"
            . $limitText . "\n"
            . "🟢 وضعیت: <b>فعال</b>",
            json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت تسک‌ها', 'callback_data' => 'admin_tasks']]]]));
        return;
    }

    // ===================================================================
    //  ★ Stateهای مدیریت روش‌های برداشت
    // ===================================================================

    // --- در انتظار نام روش برداشت جدید ---
    if ($state['state'] === 'awaiting_wd_method_name') {
        $name = trim($text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if (mb_strlen($name) < 2 || mb_strlen($name) > 50) {
            sendMessage($chat_id, "❌ نام باید بین ۲ تا ۵۰ کاراکتر باشد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به روش‌های برداشت', 'callback_data' => 'admin_withdraw_methods']]]]));
            return;
        }
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_wd_method_min_stars', ?)")
            ->execute([$tid, json_encode(['name' => $name])]);
        sendMessage($chat_id,
            "🎯 <b>افزودن روش برداشت — مرحله ۲ از ۲</b>\n\n"
            . "📝 نام روش: <b>" . htmlspecialchars($name) . "</b>\n\n"
            . "🔢 حداقل استارز برای فعال شدن این روش را ارسال کنید:\n"
            . "• <code>15</code> = فقط برای برداشت‌های ۱۵ استارز یا بیشتر فعال می‌شود\n"
            . "• <code>0</code> = همیشه فعال",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_withdraw_methods']]]]));
        return;
    }

    // --- در انتظار حداقل استارز روش برداشت ---
    if ($state['state'] === 'awaiting_wd_method_min_stars') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $name = $stateData['name'] ?? '';
        $minStars = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($minStars < 0) $minStars = 0;

        $db->prepare("INSERT INTO withdraw_methods (name, type, min_stars, is_active) VALUES (?, 'username', ?, 1)")
            ->execute([$name, $minStars]);
        $mId = (int)$db->lastInsertId();

        sendMessage($chat_id,
            "✅ <b>روش برداشت با موفقیت اضافه شد!</b>\n\n"
            . "🆔 شناسه: <b>#$mId</b>\n"
            . "📝 نام: <b>" . htmlspecialchars($name) . "</b>\n"
            . "👤 نوع: ارسال یوزرنیم\n"
            . "🎯 حداقل استارز: <b>$minStars</b>\n"
            . "🟢 وضعیت: <b>فعال</b>",
            json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به روش‌های برداشت', 'callback_data' => 'admin_withdraw_methods']]]]));
        return;
    }

    // --- در انتظار درصد پاداش واریز ---
    if ($state['state'] === 'awaiting_deposit_bonus_percent') {
        $percent = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($percent < 0) $percent = 0;
        if ($percent > 1000) $percent = 1000; // حداکثر ۱۰۰۰٪
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('deposit_bonus_percent', ?)")
            ->execute([(string)$percent]);
        $txt = $percent == 0
            ? "✅ <b>پاداش درصدی واریز غیرفعال شد</b>"
            : "✅ <b>پاداش درصدی واریز تغییر کرد</b>\n\n💎 درصد جدید: <b>$percent%</b>\n\n"
             . "📌 مثال: واریز ۱۰ استارز → کاربر <b>" . (100 + $percent) . " استارز</b> پاداش دریافت می‌کند.";
        sendMessage($chat_id, $txt, adminKB());
        return;
    }

    // ===================================================================
    //  ★ Stateهای مدیریت قرعه‌کشی
    // ===================================================================

    // --- در انتظار نام قرعه‌کشی ---
    if ($state['state'] === 'awaiting_lottery_name') {
        $name = trim($text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if (mb_strlen($name) < 2 || mb_strlen($name) > 100) {
            sendMessage($chat_id, "❌ نام باید بین ۲ تا ۱۰۰ کاراکتر باشد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
            return;
        }
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_lottery_ticket_count', ?)")
            ->execute([$tid, json_encode(['name' => $name])]);
        sendMessage($chat_id,
            "🎟 <b>ساخت قرعه‌کشی — مرحله ۲ از ۴</b>\n\n"
            . "🏷 نام: <b>" . htmlspecialchars($name) . "</b>\n\n"
            . "🔢 تعداد بلیت‌ها را ارسال کنید (حداقل ۱، حداکثر ۱۰۰۰۰):\n"
            . "مثال: <code>100</code>",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_lottery']]]]));
        return;
    }

    // --- در انتظار تعداد بلیت ---
    if ($state['state'] === 'awaiting_lottery_ticket_count') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $name = $stateData['name'] ?? '';
        $ticketCount = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($ticketCount < 1 || $ticketCount > 10000) {
            sendMessage($chat_id, "❌ تعداد بلیت باید بین ۱ تا ۱۰۰۰۰ باشد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
            return;
        }
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_lottery_prize', ?)")
            ->execute([$tid, json_encode(['name' => $name, 'ticket_count' => $ticketCount])]);
        sendMessage($chat_id,
            "💰 <b>ساخت قرعه‌کشی — مرحله ۳ از ۴</b>\n\n"
            . "🏷 نام: <b>" . htmlspecialchars($name) . "</b>\n"
            . "🎟 تعداد بلیت: <b>$ticketCount</b>\n\n"
            . "💎 مبلغ جایزه (به استارز) را ارسال کنید:\n"
            . "مثال: <code>500</code>\n\n"
            . "⚠️ این مبلغ به برنده نهایی تعلق می‌گیرد.",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_lottery']]]]));
        return;
    }

    // --- در انتظار مبلغ جایزه ---
    if ($state['state'] === 'awaiting_lottery_prize') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $name = $stateData['name'] ?? '';
        $ticketCount = (int)($stateData['ticket_count'] ?? 0);
        $prizeStars = (int)preg_replace('/[^0-9]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($prizeStars < 1) {
            sendMessage($chat_id, "❌ مبلغ جایزه باید حداقل ۱ استارز باشد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
            return;
        }
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_lottery_hours', ?)")
            ->execute([$tid, json_encode(['name' => $name, 'ticket_count' => $ticketCount, 'prize_stars' => $prizeStars])]);
        sendMessage($chat_id,
            "⏰ <b>ساخت قرعه‌کشی — مرحله ۴ از ۴</b>\n\n"
            . "🏷 نام: <b>" . htmlspecialchars($name) . "</b>\n"
            . "🎟 تعداد بلیت: <b>$ticketCount</b>\n"
            . "💰 جایزه: <b>" . fmt($prizeStars) . "</b> استارز\n\n"
            . "🕐 زمان قرعه‌کشی (به ساعت) را ارسال کنید:\n"
            . "• <code>1</code> = یک ساعت بعد قرعه‌کشی انجام می‌شود\n"
            . "• <code>24</code> = ۲۴ ساعت بعد\n"
            . "• <code>0.5</code> = نیم ساعت بعد\n\n"
            . "📌 نکته: اگر همه بلیت‌ها قبل از زمان مقرر فروخته شوند، قرعه‌کشی زودتر انجام می‌شود.",
            json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_lottery']]]]));
        return;
    }

    // --- در انتظار زمان قرعه‌کشی (ساعت) — مرحله نهایی: ساخت ---
    if ($state['state'] === 'awaiting_lottery_hours') {
        $stateData = json_decode($state['data'] ?? '{}', true);
        $name = $stateData['name'] ?? '';
        $ticketCount = (int)($stateData['ticket_count'] ?? 0);
        $prizeStars = (int)($stateData['prize_stars'] ?? 0);
        $hours = (float)preg_replace('/[^0-9.]/', '', $text);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        if ($hours <= 0 || $hours > 720) { // حداکثر ۳۰ روز
            sendMessage($chat_id, "❌ زمان باید بین ۰.۱ تا ۷۲۰ ساعت باشد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
            return;
        }
        // محاسبه زمان قرعه‌کشی
        $drawAt = date('Y-m-d H:i:s', time() + (int)($hours * 3600));
        // ساخت قرعه‌کشی
        $db->prepare("INSERT INTO lotteries (name, ticket_count, tickets_sold, prize_stars, draw_after_hours, status, draw_at) VALUES (?, ?, 0, ?, ?, 'active', ?)")
            ->execute([$name, $ticketCount, $prizeStars, $hours, $drawAt]);
        $lotId = (int)$db->lastInsertId();
        $hoursDisplay = $hours == (int)$hours ? (int)$hours . ' ساعت' : $hours . ' ساعت';
        sendMessage($chat_id,
            "✅ <b>قرعه‌کشی با موفقیت ساخته شد!</b>\n\n"
            . "🆔 شناسه: <b>#$lotId</b>\n"
            . "🏷 نام: <b>" . htmlspecialchars($name) . "</b>\n"
            . "🎟 تعداد بلیت: <b>$ticketCount</b>\n"
            . "💰 جایزه: <b>" . fmt($prizeStars) . "</b> استارز\n"
            . "⚙️ قیمت هر بلیت: <b>" . LOTTERY_TICKET_PRICE . "</b> استارز\n"
            . "🕐 زمان قرعه‌کشی: <b>$hoursDisplay</b> (در " . toJalali($drawAt) . ")\n"
            . "🟢 وضعیت: <b>فعال</b>\n\n"
            . "📌 کاربران می‌توانند از همین حالا بلیت بخرند.",
            json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
        return;
    }
}


// ================================================================
//                    هندلر کال‌بک‌ها
// ================================================================

function handleCallback($cb) {
    global $db;
    $cb_id = $cb['id'];
    $data = $cb['data'] ?? '';
    $chat_id = $cb['message']['chat']['id'];
    $msg_id = $cb['message']['message_id'];
    $from = $cb['from'] ?? [];
    $tid = $from['id'] ?? 0;
    $user = ensureUser($tid, $from['username'] ?? '', $from['first_name'] ?? '', $from['last_name'] ?? '');

    if (!isAdminCheck($tid) && isUserBlocked($tid)) {
        answerCB($cb_id, '🚫 حساب شما مسدود شده است', true);
        return;
    }

    // ===== بررسی مجدد عضویت در کانال‌ها =====
    if ($data === 'check_channels') {
        if (isAdminCheck($tid)) {
            editMsg($chat_id, $msg_id, "🔧 شما ادمین هستید.\n\n💣 <b>منوی اصلی:</b>", startKB());
            return;
        }
        $check = checkAllRequiredChannels($tid);
        if (!$check['all_joined']) {
            answerCB($cb_id, '❌ هنوز در همه کانال‌ها عضو نشده‌اید', true);
            $txt = "🚪 <b>عضویت در کانال‌ها الزامی است</b>\n\nشما هنوز در همه کانال‌های اجباری عضو نشده‌اید.\nلطفاً در کانال‌های زیر عضو شوید و دوباره روی «عضو شدم» بزنید:";
            editMsg($chat_id, $msg_id, $txt, channelsKB($check['missing']));
        } else {
    answerCB($cb_id, '✅ عضویت شما تایید شد!', true);
    // ★★★ پردازش پاداش دعوت در حالت per_invite ★★★
    // این تابع فقط در حالت per_invite پاداش می‌دهد و شرط آن عضویت در کانال‌هاست
    // (که اینجا تأیید شده). اگر قبلاً پاداش داده شده، دوباره نمی‌دهد.
    tryProcessReferralReward($tid);
    // ★ مرحله انتخاب زبان قبل از ورود به بازی
    $txt = "✅ <b>عضویت شما تایید شد!</b>\n\n🌍 لطفاً زبان خود را انتخاب کنید:\n\nChoose your language:";
    $langKB = json_encode(['inline_keyboard' => [
        [['text' => '🇮🇷 فارسی', 'callback_data' => 'set_lang_fa'],
         ['text' => '🇬🇧 English', 'callback_data' => 'set_lang_en']]
    ]]);
    editMsg($chat_id, $msg_id, $txt, $langKB);
}
        return;
    }

    // ===== بازگشت به منوی اصلی (برای کاربر: فقط شروع بازی) =====
    if ($data === 'back') {
        if (isAdminCheck($tid)) {
            editMsg($chat_id, $msg_id, "🔧 <b>پنل مدیریت ربات</b>\n\n⬇️ گزینه مورد نظر را انتخاب کنید:", adminKB());
            return;
        }
        // ★ چک کانال‌های اجباری
        if (hasRequiredChannels()) {
            $check = checkAllRequiredChannels($tid);
            if (!$check['all_joined']) {
                $txt = "🚪 <b>عضویت در کانال‌ها الزامی است</b>\n\nبرای استفاده از ربات، ابتدا در کانال‌های زیر عضو شوید:";
                editMsg($chat_id, $msg_id, $txt, channelsKB($check['missing']));
                return;
            }
        }
        $txt = "💣 <b>به بازی Stars Bet خوش آمدید!</b>\n\n🎮 همه چیز داخل بازی است.\n\n👇 برای شروع، دکمه زیر را بزنید:";
        editMsg($chat_id, $msg_id, $txt, startKB());
        return;
    }
// ★ انتخاب زبان و ورود به بازی
if ($data === 'set_lang_fa' || $data === 'set_lang_en') {
    $lang = ($data === 'set_lang_fa') ? 'fa' : 'en';
    // ذخیره در دیتابیس (ستون lang) — اگر ستون lang نداری، ALTER TABLE اضافه کن
    try { $db->prepare("UPDATE users SET lang=? WHERE telegram_id=?")->execute([$lang, $tid]); } catch(Exception $e) {}
    answerCB($cb_id);
    if ($lang === 'fa') {
        $txt = "✅ زبان فارسی انتخاب شد.\n\n💣 به بازی Stars Bet خوش آمدید!\n👇 برای شروع، دکمه زیر را بزنید:";
    } else {
        $txt = "✅ Language set to English.\n\n💣 Welcome to Stars Bet!\n👇 Tap the button below to start:";
    }
    editMsg($chat_id, $msg_id, $txt, startKB());
    tryProcessReferralReward($tid);
    return;
}
    // ===================================================================
    //                          پنل ادمین
    // ===================================================================

    if ($data === 'admin_panel' && ADMIN_ID && isAdminCheck($tid)) {
        editMsg($chat_id, $msg_id, "🔧 <b>پنل مدیریت ربات</b>\n\n⬇️ گزینه مورد نظر را انتخاب کنید:", adminKB());
        return;
    }

    // ===================================================================
    //  ★★★ مدیریت دعوت‌ها (Referral Management) ★★★
    //  دو روش پاداش دعوت:
    //    1. commission: درصدی از واریز دوست دعوت‌شده
    //    2. per_invite: هدیه ستاره‌ای ثابت به ازای هر دعوت موفق (با شرط عضویت در کانال)
    //  فقط یک روش همزمان فعال است.
    //  ستاره‌های دریافتی به locked_balance اضافه می‌شوند — قابل برداشت نیستند.
    // ===================================================================

    if ($data === 'admin_referral' && isAdminCheck($tid)) {
        adminRenderReferralPanel($chat_id, $msg_id, $cb_id);
        return;
    }

    // ★ فعال‌سازی روش کمیسیون
    if ($data === 'admin_referral_mode_commission' && isAdminCheck($tid)) {
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('referral_mode', 'commission')")->execute([]);
        answerCB($cb_id, '✅ روش کمیسیون فعال شد', true);
        adminRenderReferralPanel($chat_id, $msg_id, null);
        return;
    }

    // ★ فعال‌سازی روش هدیه به ازای دعوت
    if ($data === 'admin_referral_mode_per_invite' && isAdminCheck($tid)) {
        $db->prepare("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('referral_mode', 'per_invite')")->execute([]);
        answerCB($cb_id, '✅ روش هدیه به ازای دعوت فعال شد', true);
        adminRenderReferralPanel($chat_id, $msg_id, null);
        return;
    }

    // ★ ویرایش درصد کمیسیون (state)
    if ($data === 'admin_referral_edit_commission' && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_referral_commission_percent', '')")->execute([$tid]);
        $currentPercent = getReferralCommissionPercent();
        $txt = "📊 <b>ویرایش درصد کمیسیون دعوت</b>\n\n"
             . "📈 درصد فعلی: <b>$currentPercent٪</b>\n\n"
             . "عدد جدید (بین ۰ تا ۱۰۰) را ارسال کنید:\n"
             . "<i>مثال: ۱۵ → کاربری که دوستش ۱۰ استارز واریز کند، ۱.۵ استارز کمیسیون می‌گیرد</i>";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_referral']]]]);
        answerCB($cb_id, '✏️ درصد جدید را ارسال کنید');
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // ★ ویرایش تعداد ستاره به ازای دعوت (state)
    if ($data === 'admin_referral_edit_per_invite' && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_referral_per_invite_stars', '')")->execute([$tid]);
        $currentStars = getReferralPerInviteStars();
        $txt = "⭐ <b>ویرایش ستاره هدیه به ازای هر دعوت</b>\n\n"
             . "📊 مقدار فعلی: <b>" . fmt($currentStars) . "</b> استارز به ازای هر دعوت\n\n"
             . "عدد جدید (≥ ۱) را ارسال کنید:\n"
             . "<i>مثال: ۵ → هر دعوت موفق (با عضویت در کانال) ۵ استارز پاداش دارد</i>";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_referral']]]]);
        answerCB($cb_id, '✏️ مقدار جدید را ارسال کنید');
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // --- آمار کلی ---
    if ($data === 'admin_stats' && ADMIN_ID && isAdminCheck($tid)) {
        $totalUsers = $db->query("SELECT COUNT(*) FROM users")->fetchColumn();
        $totalBalance = $db->query("SELECT SUM(balance) FROM users")->fetchColumn();
        $totalGames = $db->query("SELECT SUM(total_games) FROM users")->fetchColumn();
        $totalWins = $db->query("SELECT SUM(total_wins) FROM users")->fetchColumn();
        $totalLosses = $db->query("SELECT SUM(total_losses) FROM users")->fetchColumn();
        $totalProfit = $db->query("SELECT SUM(total_profit) FROM users")->fetchColumn();
        $pendingDeposits = $db->query("SELECT COUNT(*) FROM charge_requests WHERE status='pending_receipt'")->fetchColumn();
        $pendingWithdraws = $db->query("SELECT COUNT(*) FROM charge_requests WHERE status='pending_withdraw'")->fetchColumn();
        $blockedUsers = $db->query("SELECT COUNT(*) FROM users WHERE is_blocked=1")->fetchColumn();
        $profitStr = ($totalProfit >= 0 ? '+' : '') . fmt($totalProfit);
        $txt = "📊 <b>آمار کلی ربات</b>\n\n"
             . "👥 کل کاربران: <b>" . fmt($totalUsers) . "</b>\n"
             . "🔴 کاربران مسدود: <b>$blockedUsers</b>\n\n"
             . "💰 کل استارز: <b>" . fmt($totalBalance) . "</b> استارز\n"
             . "🎮 کل بازی‌ها: <b>" . fmt($totalGames) . "</b>\n"
             . "🏆 کل بردها: <b>" . fmt($totalWins) . "</b>\n"
             . "💔 کل باخت‌ها: <b>" . fmt($totalLosses) . "</b>\n"
             . "📊 سود/زیان کل: <b>$profitStr</b> استارز\n\n"
             . "📥 واریزهای در انتظار: <b>$pendingDeposits</b>\n"
             . "📤 برداشت‌های در انتظار: <b>$pendingWithdraws</b>\n\n"
             . "💡 نکته: واریز استارز به صورت خودکار توسط تلگرام تأیید می‌شود.";
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }

    // --- استعلام کاربر ---
    if ($data === 'admin_search' && ADMIN_ID && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $txt = "🔍 <b>استعلام کاربر</b>\n\nآیدی عددی کاربر را ارسال کنید:";
        $kb = json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]);
        editMsg($chat_id, $msg_id, $txt, $kb);
        $db->prepare("INSERT OR REPLACE INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_search_id', '')")
            ->execute([$tid]);
        return;
    }

    // --- افزایش شارژ ---
    if (preg_match('/^admin_add_balance_(\d+)$/', $data, $m)) {
        $targetUid = (int)$m[1];
        if (ADMIN_ID && isAdminCheck($tid)) {
            $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
            $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_add_balance', ?)")
                ->execute([$tid, json_encode(['target_uid' => $targetUid])]);
            answerCB($cb_id, '💰 مبلغ افزایش شارژ را ارسال کنید');
            sendMessage($chat_id, "💰 <b>افزایش شارژ کاربر</b>\n\n🆔 کاربر: <code>$targetUid</code>\n\nمبلغ را ارسال کنید (به استارز):", json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]));
        }
        return;
    }

    // --- کاهش شارژ ---
    if (preg_match('/^admin_sub_balance_(\d+)$/', $data, $m)) {
        $targetUid = (int)$m[1];
        if (ADMIN_ID && isAdminCheck($tid)) {
            $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
            $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_sub_balance', ?)")
                ->execute([$tid, json_encode(['target_uid' => $targetUid])]);
            answerCB($cb_id, '📉 مبلغ کاهش شارژ را ارسال کنید');
            sendMessage($chat_id, "📉 <b>کاهش شارژ کاربر</b>\n\n🆔 کاربر: <code>$targetUid</code>\n\nمبلغ را ارسال کنید (به استارز):", json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]));
        }
        return;
    }

    // --- مسدودیت کاربر ---
    if (preg_match('/^admin_block_(\d+)$/', $data, $m)) {
        $targetUid = (int)$m[1];
        if (ADMIN_ID && isAdminCheck($tid)) {
            $db->prepare("UPDATE users SET is_blocked=1 WHERE telegram_id=?")->execute([$targetUid]);
            answerCB($cb_id, '🔴 کاربر مسدود شد', true);
            sendMessage($chat_id, "🔴 <b>کاربر مسدود شد</b>\n\n🆔 آیدی: <code>$targetUid</code>", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            @sendMessage($targetUid, "🚫 <b>حساب شما مسدود شده است.</b>\n\nبرای پیگیری به پشتیبانی مراجعه کنید.");
        }
        return;
    }

    // --- رفع مسدودیت کاربر ---
    if (preg_match('/^admin_unblock_(\d+)$/', $data, $m)) {
        $targetUid = (int)$m[1];
        if (ADMIN_ID && isAdminCheck($tid)) {
            $db->prepare("UPDATE users SET is_blocked=0 WHERE telegram_id=?")->execute([$targetUid]);
            answerCB($cb_id, '🟢 مسدودیت رفع شد', true);
            sendMessage($chat_id, "🟢 <b>مسدودیت رفع شد</b>\n\n🆔 آیدی: <code>$targetUid</code>", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            @sendMessage($targetUid, "✅ <b>حساب شما فعال شد.</b>");
        }
        return;
    }

    // --- تاریخچه بازی کاربر خاص ---
    if (preg_match('/^admin_user_history_(\d+)$/', $data, $m)) {
        $searchId = (int)$m[1];
        if (ADMIN_ID && isAdminCheck($tid)) {
            $rows = $db->prepare("SELECT * FROM transactions WHERE telegram_id=? AND type IN ('win','loss') ORDER BY id DESC LIMIT 20");
            $rows->execute([$searchId]);
            $history = $rows->fetchAll(PDO::FETCH_ASSOC);
            $s = $db->prepare("SELECT first_name, username FROM users WHERE telegram_id=?");
            $s->execute([$searchId]);
            $u = $s->fetch(PDO::FETCH_ASSOC);
            $userName = htmlspecialchars($u['first_name'] ?: 'نامشخص') . ' (@' . htmlspecialchars($u['username'] ?: 'ندارد') . ')';
            if (empty($history)) {
                $txt = "📜 <b>تاریخچه بازی کاربر</b>\n\n🆔 آیدی: <code>$searchId</code>\n👤 نام: $userName\n\n✅ هیچ بازی‌ای ثبت نشده است.";
            } else {
                $txt = "📜 <b>تاریخچه بازی کاربر</b>\n\n🆔 آیدی: <code>$searchId</code>\n👤 نام: $userName\n\n";
                $winCount = 0; $lossCount = 0;
                foreach ($history as $i => $h) {
                    $idx = $i + 1;
                    if ($h['type'] === 'win') { $winCount++; $icon = "🟢"; $sign = "+"; }
                    else { $lossCount++; $icon = "🔴"; $sign = "-"; }
                    $txt .= "$icon #$idx | {$sign}" . fmt($h['amount']) . " استارز | " . $h['description'] . "\n📅 " . toJalali($h['created_at']) . "\n──────────────\n";
                }
                $txt .= "\n📊 خلاصه:\n🟢 برد: <b>$winCount</b> | 🔴 باخت: <b>$lossCount</b> | 📋 کل: <b>" . ($winCount + $lossCount) . "</b>";
            }
            answerCB($cb_id);
            sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [
                [['text' => '📄 خروجی TXT کامل', 'callback_data' => 'admin_export_history_' . $searchId]],
                [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]
            ]]));
        }
        return;
    }

    // ★ خروجی TXT کامل تاریخچه کاربر — شامل همه تراکنش‌ها، واریزها، بازی‌ها و...
    if (preg_match('/^admin_export_history_(\d+)$/', $data, $m)) {
        $searchId = (int)$m[1];
        if (ADMIN_ID && isAdminCheck($tid)) {
            answerCB($cb_id, '📄 در حال ساخت فایل TXT...');
            $txtPath = sys_get_temp_dir() . '/user_history_' . $searchId . '_' . time() . '.txt';
            $txtContent = generateUserHistoryTXT($searchId);
            file_put_contents($txtPath, $txtContent);
            $caption = "📄 تاریخچه کامل کاربر <code>$searchId</code>\n📅 " . toJalali(date('Y-m-d H:i:s'));
            sendDocument($chat_id, $txtPath, $caption, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            @unlink($txtPath);
        }
        return;
    }

    // --- ارسال پیام همگانی ---
  if ($data === 'admin_broadcast' && ADMIN_ID && isAdminCheck($tid)) {
    $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
    $txt = "📢 <b>ارسال پیام همگانی</b>\n\nنوع ارسال را انتخاب کنید:\n\n• <b>📝 متنی</b> — پیام متنی ساده (با اموجی پریمیوم)\n• <b>🔗 شیشه‌ای</b> — پیام با دکمه لینک‌دار";
    $kb = json_encode(['inline_keyboard' => [
        [['text' => '📝 متنی', 'callback_data' => 'admin_broadcast_text']],
        [['text' => '🔗 شیشه‌ای', 'callback_data' => 'admin_broadcast_glass']],
        [['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]
    ]]);
    editMsg($chat_id, $msg_id, $txt, $kb);
    return;
}

// ★ حالت متنی (همان قبلی)
if ($data === 'admin_broadcast_text' && ADMIN_ID && isAdminCheck($tid)) {
    $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
    $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_broadcast_msg', '')")->execute([$tid]);
    $txt = "📝 <b>ارسال پیام متنی</b>\n\nمتن پیام را ارسال کنید (اموجی پریمیوم پشتیبانی می‌شود):";
    $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]);
    editMsg($chat_id, $msg_id, $txt, $kb);
    return;
}

// ★ حالت شیشه‌ای — مرحله ۱: عنوان پیام
if ($data === 'admin_broadcast_glass' && ADMIN_ID && isAdminCheck($tid)) {
    $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
    $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_broadcast_glass_title', '')")->execute([$tid]);
    $txt = "🔗 <b>ارسال شیشه‌ای — مرحله ۱ از ۳</b>\n\nمتن/عنوان پیام را ارسال کنید (این متن بالای دکمه نمایش داده می‌شود):";
    $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]);
    editMsg($chat_id, $msg_id, $txt, $kb);
    return;
}

    // --- استعلام تاریخچه بازی ---
    if ($data === 'admin_history' && ADMIN_ID && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_history_id', '')")->execute([$tid]);
        $txt = "📜 <b>استعلام تاریخچه بازی</b>\n\nآیدی عددی کاربر را ارسال کنید:";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]);
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // --- ۱۰ کاربر برتر ---
    if ($data === 'admin_top10' && ADMIN_ID && isAdminCheck($tid)) {
        // ★ مرتب بر اساس total_wagered (گردش مالی) — هماهنگ با مینی‌اپ
        $rows = $db->query("SELECT first_name, total_wagered FROM users WHERE total_wagered > 0 ORDER BY total_wagered DESC LIMIT 10");
        $topUsers = $rows->fetchAll(PDO::FETCH_ASSOC);
        $txt = "🏆 <b>۱۰ کاربر برتر (بر اساس گردش مالی)</b>\n\n";
        if (empty($topUsers)) {
            $txt .= "✅ هنوز کاربری در لیست برترین‌ها نیست.";
        } else {
            $medals = ['🥇', '🥈', '🥉', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟'];
            foreach ($topUsers as $i => $u) {
                $medal = $medals[$i] ?? ($i + 1);
                $name = htmlspecialchars($u['first_name'] ?: 'نامشخص');
                $txt .= "$medal $name\n   💰 گردش مالی: <b>" . fmt($u['total_wagered']) . "</b> استارز\n──────────────\n";
            }
        }
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }

    // --- درخواست‌های واریز ---
    if ($data === 'admin_pending' && ADMIN_ID && isAdminCheck($tid)) {
        $txt = "📥 <b>واریز استارز</b>\n\n✅ واریزهای استارز به صورت <b>خودکار</b> توسط تلگرام تأیید می‌شوند و نیاز به تأیید ادمین ندارند.";
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }

    // --- درخواست‌های برداشت ---
    if ($data === 'admin_withdrawals' && ADMIN_ID && isAdminCheck($tid)) {
        $rows = $db->query("SELECT cr.*, u.first_name, u.username FROM charge_requests cr LEFT JOIN users u ON cr.telegram_id=u.telegram_id WHERE cr.status='pending_withdraw' ORDER BY cr.id DESC LIMIT 20");
        $requests = $rows->fetchAll(PDO::FETCH_ASSOC);

        if (empty($requests)) {
            $txt = "📤 <b>درخواست‌های برداشت استارز</b>\n\n✅ هیچ درخواست در انتظاری نیست";
            $kb = json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]);
            answerCB($cb_id);
            sendMessage($chat_id, $txt, $kb);
        } else {
            $txt = "📤 <b>درخواست‌های برداشت استارز در انتظار</b>\n\nبرای بررسی کلیک کنید:";
            $kbRows = [];
            foreach ($requests as $req) {
                $starsAmt = (int)$req['stars_amount'];
                $btnText = "⭐ #" . $req['id'] . " | " . $starsAmt . " استارز | " . htmlspecialchars($req['first_name'] ?: 'نامشخص');
                $kbRows[] = [['text' => $btnText, 'callback_data' => 'admin_withdraw_detail_' . $req['id']]];
            }
            $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
            answerCB($cb_id);
            sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        }
        return;
    }

    if (preg_match('/^admin_withdraw_detail_(\d+)$/', $data, $m)) {
        $reqId = (int)$m[1];
        $s = $db->prepare("SELECT cr.*, u.first_name, u.username FROM charge_requests cr LEFT JOIN users u ON cr.telegram_id=u.telegram_id WHERE cr.id=?");
        $s->execute([$reqId]);
        $req = $s->fetch(PDO::FETCH_ASSOC);
        if (!$req) { answerCB($cb_id, '❌ یافت نشد', true); return; }

        $starsAmt = (int)$req['stars_amount'];
        $postLink = trim($req['post_link'] ?? '');
        $withdrawMethod = trim($req['withdraw_method'] ?? 'post_link');
        $withdrawUsername = trim($req['withdraw_username'] ?? '');

        // تعیین نام روش
        $methodName = 'ارسال پست';
        if ($withdrawMethod !== 'post_link' && $withdrawMethod !== '') {
            $mStmt = $db->prepare("SELECT name FROM withdraw_methods WHERE id=?");
            $mStmt->execute([(int)$withdrawMethod]);
            $mn = $mStmt->fetchColumn();
            if ($mn) $methodName = $mn;
        }

        $txt = "⭐ <b>جزئیات درخواست برداشت استارز</b>\n\n"
             . "🔹 شناسه: <b>#" . $req['id'] . "</b>\n"
             . "👤 نام: " . htmlspecialchars($req['first_name'] ?: 'نامشخص') . "\n"
             . "🆔 آیدی: <code>" . $req['telegram_id'] . "</code>\n"
             . "👤 یوزرنیم: @" . htmlspecialchars($req['username'] ?: 'ندارد') . "\n\n"
             . "⭐ مقدار استارز: <b>$starsAmt</b>\n"
             . "💎 استارز معادل: <b>" . fmt($req['amount']) . "</b> استارز\n"
             . "📤 روش برداشت: <b>$methodName</b>\n"
             . "📅 تاریخ: " . toJalali($req['created_at']) . "\n";

        if ($withdrawMethod === 'post_link') {
            if (!empty($postLink)) {
                $txt .= "🔗 لینک پست کاربر:\n<code>" . htmlspecialchars($postLink) . "</code>\n\n"
                     . "📌 روی دکمه «🔗 باز کردن لینک پست» بزنید، سپس روی پیام کاربر راست‌کلیک کرده و گزینه «Gift Stars» را انتخاب کنید.";
            } else {
                $txt .= "⚠️ لینک پست کاربر ثبت نشده است.";
            }
        } else {
            if (!empty($withdrawUsername)) {
                $txt .= "👤 یوزرنیم کاربر برای ارسال:\n<code>" . htmlspecialchars($withdrawUsername) . "</code>\n\n"
                     . "📌 روی دکمه «👤 باز کردن چت کاربر» بزنید و استارز را به‌صورت هدیه ارسال کنید.";
            } else {
                $txt .= "⚠️ یوزرنیم کاربر ثبت نشده است.";
            }
        }

        $kbRows = [];
        if ($withdrawMethod === 'post_link' && !empty($postLink)) {
            $kbRows[] = [['text' => '🔗 باز کردن لینک پست', 'url' => $postLink]];
        } else if (!empty($withdrawUsername)) {
            $kbRows[] = [['text' => '👤 باز کردن چت کاربر', 'url' => 'https://t.me/' . ltrim($withdrawUsername, '@')]];
        }
        $kbRows[] = [
            ['text' => '✅ تایید و ارسال شد', 'callback_data' => 'admin_approve_withdraw_' . $reqId],
            ['text' => '❌ رد و بازگشت استارز', 'callback_data' => 'admin_reject_withdraw_' . $reqId]
        ];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // ★ تایید برداشت استارز
    if (preg_match('/^admin_approve_withdraw_(\d+)$/', $data, $m)) {
        if (!isAdminCheck($tid)) { answerCB($cb_id, '⛔ دسترسی ندارید', true); return; }
        $rid = (int)$m[1];
        $s = $db->prepare("SELECT * FROM charge_requests WHERE id=? AND status='pending_withdraw'");
        $s->execute([$rid]);
        $req = $s->fetch(PDO::FETCH_ASSOC);
        if ($req) {
            $db->prepare("UPDATE charge_requests SET status='approved' WHERE id=?")->execute([$rid]);
            $starsAmt = (int)$req['stars_amount'];
            $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'withdraw','برداشت استارز: $starsAmt استارز')")
                ->execute([$req['telegram_id'], $req['amount']]);
            answerCB($cb_id, '✅ تایید شد');
            editMsg($chat_id, $msg_id, "✅ <b>برداشت استارز تایید شد</b>\n\n🔹 شناسه: <b>#$rid</b>\n⭐ مقدار: <b>$starsAmt استارز</b>\n💎 استارز: <b>" . fmt($req['amount']) . "</b> استارز\n\n⚠️ حتماً استارز را برای کاربر ارسال کنید.", json_encode(['inline_keyboard' => [[['text' => '🔧 پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            @sendMessage($req['telegram_id'], "✅ درخواست برداشت استارز شما تایید شد.\n\n⭐ مقدار: <b>$starsAmt استارز</b>\n💎 استارز کسر شده: <b>" . fmt($req['amount']) . "</b> استارز");
        } else {
            answerCB($cb_id, '❌ درخواست یافت نشد', true);
        }
        return;
    }

    // ★ رد برداشت استارز — مرحله ۱: درخواست دلیل از ادمین
    if (preg_match('/^admin_reject_withdraw_(\d+)$/', $data, $m)) {
        if (!isAdminCheck($tid)) { answerCB($cb_id, '⛔ دسترسی ندارید', true); return; }
        $rid = (int)$m[1];
        $s = $db->prepare("SELECT * FROM charge_requests WHERE id=? AND status='pending_withdraw'");
        $s->execute([$rid]);
        $req = $s->fetch(PDO::FETCH_ASSOC);
        if (!$req) { answerCB($cb_id, '❌ درخواست یافت نشد', true); return; }
        // ثبت state برای دریافت دلیل
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_withdraw_reject_reason', ?)")
            ->execute([$tid, json_encode(['req_id' => $rid])]);
        answerCB($cb_id, '✏️ دلیل رد را ارسال کنید');
        $starsAmt = (int)$req['stars_amount'];
        $txt = "❌ <b>رد درخواست برداشت</b>\n\n"
             . "🔹 شناسه: <b>#$rid</b>\n"
             . "👤 کاربر: <code>" . $req['telegram_id'] . "</code>\n"
             . "⭐ مقدار: <b>$starsAmt استارز</b>\n"
             . "💎 استارز: <b>" . fmt($req['amount']) . "</b>\n\n"
             . "✏️ لطفاً <b>دلیل رد</b> این درخواست را به صورت متن ارسال کنید:\n"
             . "<i>(این دلیل به کاربر نمایش داده می‌شود)</i>";
        $kb = json_encode(['inline_keyboard' => [[['text' => '↩️ انصراف و رد بدون دلیل', 'callback_data' => 'admin_reject_withdraw_now_' . $rid]]]]);
        sendMessage($chat_id, $txt, $kb);
        return;
    }

    // ★ رد بدون دلیل (انصراف از نوشتن دلیل)
    if (preg_match('/^admin_reject_withdraw_now_(\d+)$/', $data, $m)) {
        if (!isAdminCheck($tid)) { answerCB($cb_id, '⛔ دسترسی ندارید', true); return; }
        $rid = (int)$m[1];
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $s = $db->prepare("SELECT * FROM charge_requests WHERE id=? AND status='pending_withdraw'");
        $s->execute([$rid]);
        $req = $s->fetch(PDO::FETCH_ASSOC);
        if (!$req) { answerCB($cb_id, '❌ درخواست یافت نشد', true); return; }
        // اجرای رد بدون دلیل
        $db->prepare("UPDATE charge_requests SET status='rejected', reject_reason='' WHERE id=?")->execute([$rid]);
        $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")->execute([$req['amount'], $req['telegram_id']]);
        $starsAmt = (int)$req['stars_amount'];
        $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'refund','بازگشت استارز برداشت رد شده: $starsAmt استارز')")
            ->execute([$req['telegram_id'], $req['amount']]);
        answerCB($cb_id, '❌ رد شد');
        editMsg($chat_id, $msg_id, "❌ <b>برداشت استارز رد شد (بدون دلیل)</b>\n\n🔹 شناسه: <b>#$rid</b>\n⭐ مقدار: <b>$starsAmt استارز</b>\n💎 استارز بازگشت داده شد به حساب کاربر", json_encode(['inline_keyboard' => [[['text' => '🔧 پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        @sendMessage($req['telegram_id'], "❌ درخواست برداشت استارز شما رد شد.\n\n⭐ مقدار: <b>$starsAmt استارز</b>\n💎 مبلغ " . fmt($req['amount']) . " استارز به حساب شما بازگشت داده شد.");
        return;
    }

    // --- ساخت کد هدیه ---
   /* ===== مدیریت کدهای هدیه (لیست + ساخت + حذف) ===== */
if ($data === 'admin_gift_codes' && ADMIN_ID && isAdminCheck($tid)) {
    adminRenderGiftCodesList($chat_id, $msg_id, $cb_id);
    return;
}

/* ساخت کد جدید (همان راهنمای /gift) */
if ($data === 'admin_gift_create' && ADMIN_ID && isAdminCheck($tid)) {
    $txt = "🎁 <b>ساخت کد هدیه</b>\n\nاز دستور زیر استفاده کنید:\n\n<code>/gift CODE [مبلغ] [تعداد استفاده]\nمثال: /gift ABC123 50 10\n/gift ABC123 50 0 (نامحدود)</code>\n\nمبلغ پیش‌فرض: ۵۰ استارز\nتعداد پیش‌فرض: ۱ نفر";
    answerCB($cb_id);
    editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت کدها', 'callback_data' => 'admin_gift_codes']]]]));
    return;
}

/* حذف کد هدیه */
if (preg_match('/^admin_gift_delete_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
    $codeId = (int)$m[1];
    $db->prepare("DELETE FROM gift_codes WHERE id=?")->execute([$codeId]);
    answerCB($cb_id, '🗑 کد حذف شد', true);
    adminRenderGiftCodesList($chat_id, $msg_id, null);
    return;
}

/* فعال/غیرفعال کردن کد */
if (preg_match('/^admin_gift_toggle_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
    $codeId = (int)$m[1];
    $s = $db->prepare("SELECT * FROM gift_codes WHERE id=?");
    $s->execute([$codeId]);
    $row = $s->fetch(PDO::FETCH_ASSOC);
    if ($row) {
        $newStatus = $row['is_active'] ? 0 : 1;
        $db->prepare("UPDATE gift_codes SET is_active=? WHERE id=?")->execute([$newStatus, $codeId]);
        answerCB($cb_id, $newStatus ? '✅ کد فعال شد' : '🔴 کد غیرفعال شد', true);
    }
    adminRenderGiftCodesList($chat_id, $msg_id, null);
    return;
}

    // --- حذف کامل کاربر ---
    if (strpos($data, 'admin_delete_user_') === 0) {
        if (!isAdminCheck($tid)) { answerCB($cb_id, '❌ فقط ادمین'); return; }
        $targetUid = (int)str_replace('admin_delete_user_', '', $data);
        $confirmKB = json_encode(['inline_keyboard' => [
            [
                ['text' => '✅ بله، حذف شود', 'callback_data' => 'admin_confirm_delete_' . $targetUid],
                ['text' => '❌ انصراف', 'callback_data' => 'admin_panel']
            ]
        ]]);
        editMsg($chat_id, $msg_id,
            "⚠️ <b>تایید حذف کامل کاربر</b>\n\n🆔 آیدی: <code>$targetUid</code>\n\n🗑 با حذف کاربر:\n• تمام اطلاعات حساب پاک می‌شود\n• تمام تراکنش‌ها حذف می‌شود\n• تمام درخواست‌های واریز/برداشت حذف می‌شود\n\nآیا مطمئن هستید؟",
            $confirmKB);
        answerCB($cb_id);
        return;
    }

    if (strpos($data, 'admin_confirm_delete_') === 0) {
        if (!isAdminCheck($tid)) { answerCB($cb_id, '❌ فقط ادمین'); return; }
        $targetUid = (int)str_replace('admin_confirm_delete_', '', $data);
        $db->prepare("DELETE FROM transactions WHERE telegram_id=?")->execute([$targetUid]);
        $db->prepare("DELETE FROM charge_requests WHERE telegram_id=?")->execute([$targetUid]);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$targetUid]);
        $db->prepare("DELETE FROM users WHERE telegram_id=?")->execute([$targetUid]);
        editMsg($chat_id, $msg_id,
            "🗑 <b>کاربر با موفقیت حذف شد</b>\n\n🆔 آیدی حذف شده: <code>$targetUid</code>\n\n✅ تمام اطلاعات از دیتابیس پاک شد",
            json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        answerCB($cb_id, '✅ کاربر حذف شد', true);
        return;
    }

    // ===== تنظیم بونوس خوش‌آمدگویی =====
    if ($data === 'admin_set_bonus' && ADMIN_ID && isAdminCheck($tid)) {
        $currentBonus = (float)$db->query("SELECT value FROM bot_settings WHERE key='welcome_bonus'")->fetchColumn();
        if ($currentBonus <= 0) $currentBonus = 10;
        $txt = "💰 <b>تنظیم بونوس خوش‌آمدگویی</b>\n\n🎁 مبلغ فعلی: <b>" . fmt($currentBonus) . "</b> استارز\n\nمبلغ جدید را ارسال کنید (به استارز):\nبرای عدم دادن بونوس: <code>0</code>";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_bonus_amount', '')")->execute([$tid]);
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // ===== مدیریت کانال‌های اجباری =====
    if ($data === 'admin_channels' && ADMIN_ID && isAdminCheck($tid)) {
        $channels = $db->query("SELECT * FROM required_channels ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "🚪 <b>مدیریت کانال‌های اجباری</b>\n\n";
        if (empty($channels)) {
            $txt .= "📭 هیچ کانالی ثبت نشده است.\n\n";
        } else {
            $txt .= "📋 کانال‌های فعال:\n\n";
            $i = 1;
            foreach ($channels as $ch) {
                $status = $ch['is_active'] ? '🟢' : '🔴';
                $title = !empty($ch['channel_title']) ? $ch['channel_title'] : $ch['channel_username'];
                $txt .= "$i. $status <code>" . $ch['channel_username'] . "</code>\n   نام: " . htmlspecialchars($title) . "\n";
                $i++;
            }
            $txt .= "\n";
        }
        $txt .= "💡 برای افزودن کانال جدید، نام کاربری کانال را با @ ارسال کنید.";

        $kbRows = [];
        if (!empty($channels)) {
            foreach ($channels as $ch) {
                $status = $ch['is_active'] ? '🟢' : '🔴';
                $btnText = $status . " " . $ch['channel_username'];
                $kbRows[] = [
                    ['text' => $btnText, 'callback_data' => 'admin_channel_toggle_' . $ch['id']],
                    ['text' => '🗑 حذف', 'callback_data' => 'admin_channel_delete_' . $ch['id']],
                ];
            }
        }
        $kbRows[] = [['text' => '➕ افزودن کانال جدید', 'callback_data' => 'admin_channel_add']];
        $kbRows[] = [['text' => '🔄 بررسی مجدد همه کانال‌ها', 'callback_data' => 'admin_channel_recheck']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];

        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // افزودن کانال جدید (state)
    if ($data === 'admin_channel_add' && ADMIN_ID && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_channel_add', '')")->execute([$tid]);
        $txt = "➕ <b>افزودن کانال اجباری جدید</b>\n\nنام کاربری کانال را با @ ارسال کنید:\n\nمثال:\n<code>@my_channel</code>\n\n⚠️ ربات باید ادمین کانال باشد و کانال عمومی باشد.";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_channels']]]]);
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // فعال/غیرفعال کردن کانال
    if (preg_match('/^admin_channel_toggle_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $chId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM required_channels WHERE id=?");
        $s->execute([$chId]);
        $ch = $s->fetch(PDO::FETCH_ASSOC);
        if (!$ch) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        $newStatus = $ch['is_active'] ? 0 : 1;
        $db->prepare("UPDATE required_channels SET is_active=? WHERE id=?")->execute([$newStatus, $chId]);
        answerCB($cb_id, $newStatus ? '✅ کانال فعال شد' : '🔴 کانال غیرفعال شد', true);
        // رفرش لیست
        $channels = $db->query("SELECT * FROM required_channels ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "🚪 <b>مدیریت کانال‌های اجباری</b>\n\n";
        if (empty($channels)) {
            $txt .= "📭 هیچ کانالی ثبت نشده است.\n\n";
        } else {
            $txt .= "📋 کانال‌های فعال:\n\n";
            $i = 1;
            foreach ($channels as $ch) {
                $status = $ch['is_active'] ? '🟢' : '🔴';
                $title = !empty($ch['channel_title']) ? $ch['channel_title'] : $ch['channel_username'];
                $txt .= "$i. $status <code>" . $ch['channel_username'] . "</code>\n   نام: " . htmlspecialchars($title) . "\n";
                $i++;
            }
        }
        $kbRows = [];
        if (!empty($channels)) {
            foreach ($channels as $ch) {
                $status = $ch['is_active'] ? '🟢' : '🔴';
                $btnText = $status . " " . $ch['channel_username'];
                $kbRows[] = [
                    ['text' => $btnText, 'callback_data' => 'admin_channel_toggle_' . $ch['id']],
                    ['text' => '🗑 حذف', 'callback_data' => 'admin_channel_delete_' . $ch['id']],
                ];
            }
        }
        $kbRows[] = [['text' => '➕ افزودن کانال جدید', 'callback_data' => 'admin_channel_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // حذف کانال
    if (preg_match('/^admin_channel_delete_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $chId = (int)$m[1];
        $db->prepare("DELETE FROM required_channels WHERE id=?")->execute([$chId]);
        answerCB($cb_id, '🗑 کانال حذف شد', true);
        $channels = $db->query("SELECT * FROM required_channels ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "🚪 <b>مدیریت کانال‌های اجباری</b>\n\n";
        if (empty($channels)) {
            $txt .= "📭 هیچ کانالی ثبت نشده است.\n\n";
        } else {
            $txt .= "📋 کانال‌های فعال:\n\n";
            $i = 1;
            foreach ($channels as $ch) {
                $status = $ch['is_active'] ? '🟢' : '🔴';
                $title = !empty($ch['channel_title']) ? $ch['channel_title'] : $ch['channel_username'];
                $txt .= "$i. $status <code>" . $ch['channel_username'] . "</code>\n   نام: " . htmlspecialchars($title) . "\n";
                $i++;
            }
        }
        $kbRows = [];
        if (!empty($channels)) {
            foreach ($channels as $ch) {
                $status = $ch['is_active'] ? '🟢' : '🔴';
                $btnText = $status . " " . $ch['channel_username'];
                $kbRows[] = [
                    ['text' => $btnText, 'callback_data' => 'admin_channel_toggle_' . $ch['id']],
                    ['text' => '🗑 حذف', 'callback_data' => 'admin_channel_delete_' . $ch['id']],
                ];
            }
        }
        $kbRows[] = [['text' => '➕ افزودن کانال جدید', 'callback_data' => 'admin_channel_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // بررسی مجدد همه کانال‌ها
    if ($data === 'admin_channel_recheck' && ADMIN_ID && isAdminCheck($tid)) {
        $channels = $db->query("SELECT * FROM required_channels WHERE is_active=1")->fetchAll(PDO::FETCH_ASSOC);
        $total = count($channels);
        $alive = 0;
        $dead = [];
        foreach ($channels as $ch) {
            $username = ltrim($ch['channel_username'], '@');
            $res = apiRequest('getChat', ['chat_id' => '@' . $username]);
            if ($res['ok']) {
                $alive++;
                if (empty($ch['channel_title']) && isset($res['result']['title'])) {
                    $db->prepare("UPDATE required_channels SET channel_title=? WHERE id=?")
                        ->execute([$res['result']['title'], $ch['id']]);
                }
            } else {
                $dead[] = $ch['channel_username'] . ' (' . ($res['description'] ?? 'error') . ')';
            }
        }
        $txt = "🔄 <b>بررسی مجدد کانال‌ها</b>\n\n📊 کل کانال‌های فعال: <b>$total</b>\n✅ قابل دسترسی: <b>$alive</b>\n❌ غیرقابل دسترسی: <b>" . count($dead) . "</b>\n";
        if (!empty($dead)) {
            $txt .= "\n⚠️ کانال‌های غیرقابل دسترسی:\n";
            foreach ($dead as $d) $txt .= "• <code>" . htmlspecialchars($d) . "</code>\n";
        }
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت کانال‌ها', 'callback_data' => 'admin_channels']]]]));
        return;
    }

    // ===================================================================
    //  ★ مدیریت تسک‌ها (Tasks)
    // ===================================================================
    if ($data === 'admin_tasks' && ADMIN_ID && isAdminCheck($tid)) {
        adminRenderTasksList($chat_id, $msg_id, $cb_id);
        return;
    }

    // --- افزودن تسک جدید (شروع state) ---
    if ($data === 'admin_task_add' && ADMIN_ID && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_task_title', '')")->execute([$tid]);
        $txt = "📝 <b>افزودن تسک جدید — مرحله ۱ از ۴</b>\n\n"
             . "اول عنوان تسک را ارسال کنید.\n"
             . "مثال: <code>عضویت در کانال هدیه مناسبت</code>\n\n"
             . "این عنوان به کاربران نمایش داده می‌شود.";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_tasks']]]]);
        answerCB($cb_id, '📝 عنوان تسک را ارسال کنید');
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // --- فعال/غیرفعال کردن تسک ---
    if (preg_match('/^admin_task_toggle_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $taskId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM tasks WHERE id=?");
        $s->execute([$taskId]);
        $t = $s->fetch(PDO::FETCH_ASSOC);
        if (!$t) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        $newStatus = $t['is_active'] ? 0 : 1;
        $db->prepare("UPDATE tasks SET is_active=? WHERE id=?")->execute([$newStatus, $taskId]);
        answerCB($cb_id, $newStatus ? '✅ تسک فعال شد' : '🔴 تسک غیرفعال شد', true);
        adminRenderTasksList($chat_id, $msg_id, null);
        return;
    }

    // --- حذف تسک ---
    if (preg_match('/^admin_task_delete_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $taskId = (int)$m[1];
        $db->prepare("DELETE FROM tasks WHERE id=?")->execute([$taskId]);
        $db->prepare("DELETE FROM user_tasks WHERE task_id=?")->execute([$taskId]);
        answerCB($cb_id, '🗑 تسک حذف شد', true);
        adminRenderTasksList($chat_id, $msg_id, null);
        return;
    }

    // --- ریست claims_count یک تسک (برای جوایز مناسبت که تمام شده‌اند) ---
    if (preg_match('/^admin_task_reset_claims_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $taskId = (int)$m[1];
        $db->prepare("UPDATE tasks SET claims_count=0, is_active=1 WHERE id=?")->execute([$taskId]);
        answerCB($cb_id, '✅ شمارنده ریست شد', true);
        adminRenderTasksList($chat_id, $msg_id, null);
        return;
    }

    // ===================================================================
    //  ★ مدیریت روش‌های برداشت
    // ===================================================================
    if ($data === 'admin_withdraw_methods' && ADMIN_ID && isAdminCheck($tid)) {
        $methods = $db->query("SELECT * FROM withdraw_methods ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "📤 <b>مدیریت روش‌های برداشت</b>\n\n";
        $txt .= "📌 <b>روش پیش‌فرض:</b> ارسال پست (لینک پست) — همیشه فعال\n\n";
        if (empty($methods)) {
            $txt .= "📭 هیچ روش اضافه‌ای ثبت نشده است.\n\n";
        } else {
            $txt .= "📋 <b>روش‌های اضافه‌شده:</b>\n\n";
            foreach ($methods as $m) {
                $status = $m['is_active'] ? '🟢' : '🔴';
                $txt .= "$status <b>#{$m['id']}</b> — " . htmlspecialchars($m['name']) . "\n";
                $txt .= "   👤 نوع: ارسال یوزرنیم | 🎯 حداقل: {$m['min_stars']} استارز\n";
            }
            $txt .= "\n";
        }
        $txt .= "💡 برای افزودن روش جدید (مثل «گیفت تدی»)، روی دکمه زیر بزنید.\n";
        $txt .= "⚠️ نوع همه روش‌های اضافه‌شده «ارسال یوزرنیم» است.";

        $kbRows = [];
        foreach ($methods as $m) {
            $status = $m['is_active'] ? '🟢' : '🔴';
            $btnText = $status . " #" . $m['id'] . " — " . mb_substr($m['name'], 0, 20) . " ({$m['min_stars']}⭐)";
            $row = [['text' => $btnText, 'callback_data' => 'admin_wd_method_toggle_' . $m['id']]];
            $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_wd_method_delete_' . $m['id']];
            $kbRows[] = $row;
        }
        $kbRows[] = [['text' => '➕ افزودن روش برداشت جدید', 'callback_data' => 'admin_wd_method_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // افزودن روش برداشت جدید (شروع state)
    if ($data === 'admin_wd_method_add' && ADMIN_ID && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_wd_method_name', '')")->execute([$tid]);
        $txt = "📤 <b>افزودن روش برداشت جدید — مرحله ۱ از ۲</b>\n\n"
             . "نام روش را ارسال کنید.\n"
             . "مثال: <code>گیفت تدی</code>\n\n"
             . "⚠️ نوع روش «ارسال یوزرنیم» خواهد بود — کاربر یوزرنیم خود را ارسال می‌کند.";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_withdraw_methods']]]]);
        answerCB($cb_id, '📝 نام روش را ارسال کنید');
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // فعال/غیرفعال روش برداشت
    if (preg_match('/^admin_wd_method_toggle_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $mId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM withdraw_methods WHERE id=?");
        $s->execute([$mId]);
        $method = $s->fetch(PDO::FETCH_ASSOC);
        if (!$method) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        $newStatus = $method['is_active'] ? 0 : 1;
        $db->prepare("UPDATE withdraw_methods SET is_active=? WHERE id=?")->execute([$newStatus, $mId]);
        answerCB($cb_id, $newStatus ? '✅ روش فعال شد' : '🔴 روش غیرفعال شد', true);
        // رفرش لیست با کلیک مجدد
        $methods = $db->query("SELECT * FROM withdraw_methods ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "📤 <b>مدیریت روش‌های برداشت</b>\n\n📌 <b>روش پیش‌فرض:</b> ارسال پست — همیشه فعال\n\n";
        foreach ($methods as $mm) {
            $status = $mm['is_active'] ? '🟢' : '🔴';
            $txt .= "$status <b>#{$mm['id']}</b> — " . htmlspecialchars($mm['name']) . "\n   👤 نوع: ارسال یوزرنیم | 🎯 حداقل: {$mm['min_stars']} استارز\n";
        }
        $txt .= "\n💡 برای افزودن روش جدید، روی دکمه زیر بزنید.";
        $kbRows = [];
        foreach ($methods as $mm) {
            $status = $mm['is_active'] ? '🟢' : '🔴';
            $row = [['text' => $status . " #" . $mm['id'] . " — " . mb_substr($mm['name'], 0, 20) . " ({$mm['min_stars']}⭐)", 'callback_data' => 'admin_wd_method_toggle_' . $mm['id']]];
            $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_wd_method_delete_' . $mm['id']];
            $kbRows[] = $row;
        }
        $kbRows[] = [['text' => '➕ افزودن روش برداشت جدید', 'callback_data' => 'admin_wd_method_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // حذف روش برداشت
    if (preg_match('/^admin_wd_method_delete_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $mId = (int)$m[1];
        $db->prepare("DELETE FROM withdraw_methods WHERE id=?")->execute([$mId]);
        answerCB($cb_id, '🗑 روش حذف شد', true);
        $methods = $db->query("SELECT * FROM withdraw_methods ORDER BY id ASC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "📤 <b>مدیریت روش‌های برداشت</b>\n\n📌 <b>روش پیش‌فرض:</b> ارسال پست — همیشه فعال\n\n";
        if (empty($methods)) {
            $txt .= "📭 هیچ روش اضافه‌ای ثبت نشده است.\n\n";
        } else {
            foreach ($methods as $mm) {
                $status = $mm['is_active'] ? '🟢' : '🔴';
                $txt .= "$status <b>#{$mm['id']}</b> — " . htmlspecialchars($mm['name']) . "\n   👤 نوع: ارسال یوزرنیم | 🎯 حداقل: {$mm['min_stars']} استارز\n";
            }
        }
        $txt .= "\n💡 برای افزودن روش جدید، روی دکمه زیر بزنید.";
        $kbRows = [];
        foreach ($methods as $mm) {
            $status = $mm['is_active'] ? '🟢' : '🔴';
            $row = [['text' => $status . " #" . $mm['id'] . " — " . mb_substr($mm['name'], 0, 20) . " ({$mm['min_stars']}⭐)", 'callback_data' => 'admin_wd_method_toggle_' . $mm['id']]];
            $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_wd_method_delete_' . $mm['id']];
            $kbRows[] = $row;
        }
        $kbRows[] = [['text' => '➕ افزودن روش برداشت جدید', 'callback_data' => 'admin_wd_method_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // ===== پاداش درصدی واریز =====
    if ($data === 'admin_deposit_bonus' && ADMIN_ID && isAdminCheck($tid)) {
        $currentPercent = (int)$db->query("SELECT value FROM bot_settings WHERE key='deposit_bonus_percent'")->fetchColumn();
        if ($currentPercent < 0) $currentPercent = 0;
        $txt = "💎 <b>پاداش درصدی واریز</b>\n\n"
             . "📊 درصد فعلی: <b>$currentPercent%</b>\n\n"
             . " Percentage پاداش به کاربران هنگام واریز استارز داده می‌شود.\n\n"
             . "📌 مثال: اگر ۱۰٪ تنظیم کنید، کاربری که ۱۰ استارز واریز کند، ۱۱ استارز دریافت می‌کند.\n\n"
             . "عدد جدید را ارسال کنید (۰ = بدون پاداش):";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_panel']]]]);
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_deposit_bonus_percent', '')")->execute([$tid]);
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // ===== نرخ تبدیل (غیرفعال — سیستم 1:1 است) =====
    if ($data === 'admin_set_stars_rate' && ADMIN_ID && isAdminCheck($tid)) {
        $txt = "⭐ <b>نرخ تبدیل حذف شده</b>\n\nسیستم اکنون مستقیم با استارز کار می‌کند (1:1).\nاین تنظیم دیگر کاربردی ندارد.";
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]));
        return;
    }

    // ===== صفر کردن موجودی همه کاربران =====
    if ($data === 'admin_reset_all_balances' && ADMIN_ID && isAdminCheck($tid)) {
        $totalUsers = (int)$db->query("SELECT COUNT(*) FROM users")->fetchColumn();
        $totalBalance = (int)$db->query("SELECT SUM(balance) FROM users")->fetchColumn();
        $positiveUsers = (int)$db->query("SELECT COUNT(*) FROM users WHERE balance > 0")->fetchColumn();
        $txt = "🗑 <b>صفر کردن موجودی همه کاربران</b>\n\n👥 کل کاربران: <b>" . fmt($totalUsers) . "</b>\n💰 کاربران با موجودی: <b>" . fmt($positiveUsers) . "</b>\n💎 مجموع استارز قابل حذف: <b>" . fmt($totalBalance) . "</b> استارز\n\n⚠️ این عملیات <b>غیرقابل بازگشت</b> است!\n\nآیا مطمئن هستید؟";
        $kb = json_encode(['inline_keyboard' => [
            [
                ['text' => '✅ بله، همه را صفر کن', 'callback_data' => 'admin_confirm_reset_all_balances'],
                ['text' => '❌ انصراف', 'callback_data' => 'admin_panel']
            ]
        ]]);
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // ★ تأیید نهایی صفر کردن موجودی همه کاربران
    if ($data === 'admin_confirm_reset_all_balances' && ADMIN_ID && isAdminCheck($tid)) {
        $totalUsers = (int)$db->query("SELECT COUNT(*) FROM users")->fetchColumn();
        $totalBalance = (int)$db->query("SELECT SUM(balance) FROM users")->fetchColumn();
        if ($totalBalance == 0) {
            answerCB($cb_id, 'ℹ️ موجودی همه کاربران از قبل صفر است', true);
            editMsg($chat_id, $msg_id, "ℹ️ <b>موجودی همه کاربران صفر است</b>\n\nنیازی به عملیات نیست.", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            return;
        }
        dbBeginWithRetry();
        try {
            $rowsStmt = $db->query("SELECT telegram_id, balance FROM users WHERE balance > 0");
            $users = $rowsStmt->fetchAll(PDO::FETCH_ASSOC);
            $resetCount = 0;
            $insTx = $db->prepare("INSERT INTO transactions (telegram_id, amount, type, description) VALUES (?, ?, 'admin_reset', 'صفرسازی موجودی توسط ادمین')");
            foreach ($users as $u) {
                $amt = (int)$u['balance'];
                if ($amt > 0) {
                    $insTx->execute([$u['telegram_id'], $amt]);
                    $resetCount++;
                }
            }
            $db->exec("UPDATE users SET balance = 0");
            $db->exec("COMMIT");
            $txt = "🗑 <b>موجودی همه کاربران صفر شد</b>\n\n👥 کل کاربران: <b>" . fmt($totalUsers) . "</b>\n💎 کاربرانی که موجودی‌شان صفر شد: <b>" . fmt($resetCount) . "</b>\n💰 مجموع استارز حذف شده: <b>" . fmt($totalBalance) . "</b> استارز";
            answerCB($cb_id, '✅ موجودی همه صفر شد', true);
            editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            if (defined('LOG_CHANNEL_ID') && LOG_CHANNEL_ID) {
                $logTxt = "🗑 <b>صفرسازی موجودی همه کاربران</b>\n\n👤 ادمین: <code>$tid</code>\n👥 کل کاربران: <b>" . fmt($totalUsers) . "</b>\n💎 کاربران تأثیرپذیرفته: <b>" . fmt($resetCount) . "</b>\n💰 مجموع استارز حذف شده: <b>" . fmt($totalBalance) . "</b> استارز\n📅 " . toJalali(date('Y-m-d H:i:s'));
                @sendMessage(LOG_CHANNEL_ID, $logTxt);
            }
        } catch (Exception $e) {
            safeRollback();
            answerCB($cb_id, '❌ خطا در عملیات', true);
            editMsg($chat_id, $msg_id, "❌ <b>خطا در صفر کردن موجودی</b>\n\nخطا: <code>" . htmlspecialchars($e->getMessage()) . "</code>", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        }
        return;
    }

    // ===================================================================
    //  ★ ریست برترین‌ها (گردش مالی) — صفر کردن total_wagered همه کاربران
    //    دلیل: قبلاً سیستم بر اساس امتیاز بود (۱ استار = ۵۰۰ امتیاز) و
    //    گردش مالی قدیمی بر این اساس محاسبه شده بود. حالا که سیستم مستقیم
    //    با استارز کار می‌کند، مقادیر قدیمی ۵۰۰ برابر بزرگتر هستند و باید صفر شوند.
    // ===================================================================
    if ($data === 'admin_reset_leaderboard' && ADMIN_ID && isAdminCheck($tid)) {
        $topCount = (int)$db->query("SELECT COUNT(*) FROM users WHERE total_wagered > 0")->fetchColumn();
        $totalWagered = (float)$db->query("SELECT COALESCE(SUM(total_wagered),0) FROM users")->fetchColumn();
        $txt = "🏆 <b>ریست برترین‌ها (گردش مالی)</b>\n\n"
             . "👥 کاربران با گردش مالی: <b>" . fmt($topCount) . "</b>\n"
             . "💰 مجموع گردش مالی فعلی: <b>" . fmt($totalWagered) . "</b> استارز\n\n"
             . "⚠️ این عملیات <b>غیرقابل بازگشت</b> است!\n\n"
             . "📌 <b>دلیل:</b> قبلاً سیستم بر اساس امتیاز بود (۱ استار = ۵۰۰ امتیاز) و گردش مالی قدیمی بر این اساس محاسبه شده بود. حالا که سیستم مستقیم با استارز کار می‌کند، مقادیر قدگی نامعتبر و بسیار بزرگ هستند.\n\n"
             . "✅ پس از ریست:\n"
             . "• لیست برترین‌ها (مینی‌اپ و پنل ادمین) خالی می‌شود\n"
             . "• رتبه همه کاربران صفر می‌شود\n"
             . "• با شرط‌های جدید (بر اساس استارز) دوباره به‌صورت صحیح پر می‌شود\n"
             . "• موجودی کاربران و سایر اطلاعات تغییری نمی‌کند\n\n"
             . "آیا مطمئن هستید؟";
        $kb = json_encode(['inline_keyboard' => [
            [
                ['text' => '✅ بله، ریست کن', 'callback_data' => 'admin_confirm_reset_leaderboard'],
                ['text' => '❌ انصراف', 'callback_data' => 'admin_panel']
            ]
        ]]);
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // ★ تأیید نهایی ریست برترین‌ها
    if ($data === 'admin_confirm_reset_leaderboard' && ADMIN_ID && isAdminCheck($tid)) {
        $topCount = (int)$db->query("SELECT COUNT(*) FROM users WHERE total_wagered > 0")->fetchColumn();
        $totalWagered = (float)$db->query("SELECT COALESCE(SUM(total_wagered),0) FROM users")->fetchColumn();
        if ($totalWagered == 0 && $topCount == 0) {
            answerCB($cb_id, 'ℹ️ لیست برترین‌ها از قبل خالی است', true);
            editMsg($chat_id, $msg_id, "ℹ️ <b>لیست برترین‌ها خالی است</b>\n\nهیچ کاربری گردش مالی ثبت نشده است. نیازی به عملیات نیست.", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            return;
        }
        dbBeginWithRetry();
        try {
            // ★ صفر کردن گردش مالی همه کاربران
            $db->exec("UPDATE users SET total_wagered = 0");
            // ★ اطمینان از اینکه backfill دوباره اجرا نشود تا مقادیر قدیمی از transactions برنگردد
            $db->exec("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('wagered_backfilled', '1')");
            $db->exec("COMMIT");
            $txt = "🏆 <b>برترین‌ها با موفقیت ریست شد</b>\n\n"
                 . "👥 کاربرانی که گردش مالی‌شان صفر شد: <b>" . fmt($topCount) . "</b>\n"
                 . "💰 مجموع گردش مالی حذف شده: <b>" . fmt($totalWagered) . "</b> استارز\n\n"
                 . "✅ لیست برترین‌ها اکنون خالی است.\n"
                 . "📊 با شرط‌های جدید (بر اساس استارز) دوباره به‌صورت صحیح پر می‌شود.\n"
                 . "💳 موجودی کاربران و سایر اطلاعات بدون تغییر باقی ماند.";
            answerCB($cb_id, '✅ برترین‌ها ریست شد', true);
            editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
            // ثبت در کانال لاگ
            if (defined('LOG_CHANNEL_ID') && LOG_CHANNEL_ID) {
                $logTxt = "🏆 <b>ریست برترین‌ها (گردش مالی)</b>\n\n"
                        . "👤 ادمین: <code>$tid</code>\n"
                        . "👥 کاربران تأثیرپذیرفته: <b>" . fmt($topCount) . "</b>\n"
                        . "💰 مجموع گردش مالی حذف شده: <b>" . fmt($totalWagered) . "</b> استارز\n"
                        . "📅 " . toJalali(date('Y-m-d H:i:s'));
                @sendMessage(LOG_CHANNEL_ID, $logTxt);
            }
        } catch (Exception $e) {
            safeRollback();
            answerCB($cb_id, '❌ خطا در عملیات', true);
            editMsg($chat_id, $msg_id, "❌ <b>خطا در ریست برترین‌ها</b>\n\nخطا: <code>" . htmlspecialchars($e->getMessage()) . "</code>", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        }
        return;
    }

    // ===================================================================
    //  ★ مدیریت قرعه‌کشی (Lottery) — Callbacks
    // ===================================================================
    if ($data === 'admin_lottery' && ADMIN_ID && isAdminCheck($tid)) {
        adminRenderLotteryList($chat_id, $msg_id, $cb_id);
        return;
    }

    // شروع فرآیند ساخت قرعه‌کشی (state)
    if ($data === 'admin_lottery_create' && ADMIN_ID && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_lottery_name', '')")->execute([$tid]);
        $txt = "🎲 <b>ساخت قرعه‌کشی جدید — مرحله ۱ از ۴</b>\n\n"
             . "⚙️ قیمت هر بلیت: <b>" . LOTTERY_TICKET_PRICE . "</b> استارز (ثابت)\n"
             . "🎟 شماره بلیت: ۷ رقمی (بین ۱۰۰۰۰۰۰ تا ۹۹۹۹۹۹۹)\n\n"
             . "🏷 نام قرعه‌کشی را ارسال کنید:\n"
             . "مثال: <code>قرعه‌کشی ماهانه اسفند</code>";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_lottery']]]]);
        answerCB($cb_id, '🏷 نام قرعه‌کشی را ارسال کنید');
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // نمایش جزئیات یک قرعه‌کشی خاص + لیست خریداران
    if (preg_match('/^admin_lottery_details_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $lotId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM lotteries WHERE id=?");
        $s->execute([$lotId]);
        $lot = $s->fetch(PDO::FETCH_ASSOC);
        if (!$lot) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        $status = $lot['status'] === 'active' ? '🟢 فعال' : ($lot['status'] === 'drawn' ? '✅ انجام‌شده' : '❌ لغوشده');
        $winnerInfo = '';
        if ($lot['status'] === 'drawn' && (int)$lot['winner_ticket_id'] > 0) {
            $winnerInfo = "\n\n🏆 <b>برنده:</b>\n🎟 بلیت: <code>" . sprintf('%07d', $lot['winner_ticket_id']) . "</code>\n👤 کاربر: <code>" . $lot['winner_user_id'] . "</code>";
        }
        $txt = "🎲 <b>جزئیات قرعه‌کشی</b>\n\n"
             . "🆔 شناسه: <b>#" . $lot['id'] . "</b>\n"
             . "🏷 نام: <b>" . htmlspecialchars($lot['name']) . "</b>\n"
             . "🎟 تعداد بلیت: <b>" . $lot['ticket_count'] . "</b>\n"
             . "📊 بلیت فروخته‌شده: <b>" . $lot['tickets_sold'] . "</b>\n"
             . "💰 جایزه: <b>" . fmt($lot['prize_stars']) . "</b> استارز\n"
             . "⚙️ قیمت هر بلیت: <b>" . LOTTERY_TICKET_PRICE . "</b> استارز\n"
             . "🕐 زمان قرعه‌کشی: " . toJalali($lot['draw_at']) . "\n"
             . "📅 ساخته‌شده در: " . toJalali($lot['created_at']) . "\n"
             . "📌 وضعیت: " . $status . $winnerInfo;

        // لیست خریداران بلیت — به ازای هر کاربر یک خط (آیدی، یوزرنیم، تعداد بلیت)
        $tStmt = $db->prepare("SELECT u.telegram_id, u.first_name, u.username, COUNT(lt.id) AS ticket_count FROM lottery_tickets lt LEFT JOIN users u ON lt.telegram_id=u.telegram_id WHERE lt.lottery_id=? GROUP BY lt.telegram_id ORDER BY ticket_count DESC, lt.id ASC");
        $tStmt->execute([$lotId]);
        $buyers = $tStmt->fetchAll(PDO::FETCH_ASSOC);
        if (!empty($buyers)) {
            $txt .= "\n\n📋 <b>خریداران بلیت (" . count($buyers) . " کاربر):</b>\n";
            foreach ($buyers as $i => $b) {
                $idx = $i + 1;
                $tid = (int)$b['telegram_id'];
                $name = htmlspecialchars($b['first_name'] ?: 'نامشخص');
             //   $uname = $b['username'] ? ' @' . htmlspecialchars($b['username']) : ' بدون یوزرنیم';
                $cnt = (int)$b['ticket_count'];
                // بررسی برنده بودن این کاربر
                $isWinnerUser = ($lot['status'] === 'drawn' && (int)$lot['winner_user_id'] === $tid);
                $icon = $isWinnerUser ? '🏆' : '🎟';
                $winnerTag = $isWinnerUser ? ' ⭐ برنده' : '';
                $txt .= "$icon $idx. آیدی: <code>$tid</code> ($name) — $cnt بلیت$winnerTag\n";
            }
        }

        $kbRows = [];
        if ($lot['status'] === 'active') {
            $kbRows[] = [
                ['text' => '🎲 همین حالا برگزار کن', 'callback_data' => 'admin_lottery_draw_now_' . $lotId],
                ['text' => '❌ لغو قرعه‌کشی', 'callback_data' => 'admin_lottery_cancel_' . $lotId]
            ];
        }
        $kbRows[] = [['text' => '🗑 حذف قرعه‌کشی', 'callback_data' => 'admin_lottery_delete_' . $lotId]];
        $kbRows[] = [['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']];
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // برگزار کردن فوری قرعه‌کشی
    if (preg_match('/^admin_lottery_draw_now_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $lotId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM lotteries WHERE id=? AND status='active'");
        $s->execute([$lotId]);
        $lot = $s->fetch(PDO::FETCH_ASSOC);
        if (!$lot) { answerCB($cb_id, '❌ قرعه‌کشی فعال نیست', true); return; }
        // بررسی اینکه حداقل یک بلیت فروخته شده
        if ((int)$lot['tickets_sold'] < 1) {
            answerCB($cb_id, '❌ هیچ بلیتی فروخته نشده', true);
            return;
        }
        answerCB($cb_id, '🎲 در حال برگزار کردن...');
        lotteryDraw($lotId);
        // اطلاع به ادمین
        $s2 = $db->prepare("SELECT * FROM lotteries WHERE id=?");
        $s2->execute([$lotId]);
        $updated = $s2->fetch(PDO::FETCH_ASSOC);
        if ($updated && $updated['status'] === 'drawn') {
            $txt = "✅ <b>قرعه‌کشی با موفقیت برگزار شد</b>\n\n"
                 . "🏷 نام: <b>" . htmlspecialchars($updated['name']) . "</b>\n"
                 . "🎟 بلیت برنده: <code>" . sprintf('%07d', $updated['winner_ticket_id']) . "</code>\n"
                 . "👤 برنده: <code>" . $updated['winner_user_id'] . "</code>\n"
                 . "💰 جایزه: <b>" . fmt($updated['prize_stars']) . "</b> استارز";
        } else {
            $txt = "⚠️ قرعه‌کشی برگزار نشد — احتمالاً هیچ بلیتی فروخته نشده بود.";
        }
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
        return;
    }

    // لغو قرعه‌کشی فعال (بدون برگزار کردن)
    if (preg_match('/^admin_lottery_cancel_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $lotId = (int)$m[1];
        // ابتدا بررسی و بازگشت پول به خریداران
        $s = $db->prepare("SELECT * FROM lotteries WHERE id=? AND status='active'");
        $s->execute([$lotId]);
        $lot = $s->fetch(PDO::FETCH_ASSOC);
        if (!$lot) { answerCB($cb_id, '❌ قرعه‌کشی فعال نیست', true); return; }
        dbBeginWithRetry();
        try {
            // بازگشت هزینه به خریداران
            $tStmt = $db->prepare("SELECT DISTINCT telegram_id FROM lottery_tickets WHERE lottery_id=?");
            $tStmt->execute([$lotId]);
            $buyers = $tStmt->fetchAll(PDO::FETCH_COLUMN);
            $refundPerUser = LOTTERY_TICKET_PRICE;
            foreach ($buyers as $buyerId) {
                // شمارش تعداد بلیت‌های این کاربر در این قرعه‌کشی
                $cntStmt = $db->prepare("SELECT COUNT(*) FROM lottery_tickets WHERE lottery_id=? AND telegram_id=?");
                $cntStmt->execute([$lotId, $buyerId]);
                $count = (int)$cntStmt->fetchColumn();
                $totalRefund = $count * $refundPerUser;
                if ($totalRefund > 0) {
                    $db->prepare("UPDATE users SET balance=balance+? WHERE telegram_id=?")
                        ->execute([$totalRefund, $buyerId]);
                    $db->prepare("INSERT INTO transactions (telegram_id,amount,type,description) VALUES (?,?,'refund',?)")
                        ->execute([$buyerId, $totalRefund, 'بازگشت هزینه بلیت قرعه‌کشی لغوشده #' . $lotId]);
                }
            }
            // به‌روزرسانی وضعیت قرعه‌کشی
            $db->prepare("UPDATE lotteries SET status='cancelled' WHERE id=?")->execute([$lotId]);
            $db->exec("COMMIT");
            answerCB($cb_id, '❌ قرعه‌کشی لغو شد', true);
            sendMessage($chat_id,
                "❌ <b>قرعه‌کشی لغو شد</b>\n\n🆔 شناسه: <b>#$lotId</b>\n🏷 نام: <b>" . htmlspecialchars($lot['name']) . "</b>\n\n💰 هزینه بلیت‌ها به " . count($buyers) . " کاربر بازگردانده شد.",
                json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به مدیریت قرعه‌کشی', 'callback_data' => 'admin_lottery']]]]));
        } catch (Exception $e) {
            safeRollback();
            answerCB($cb_id, '❌ خطا در لغو', true);
        }
        return;
    }

    // حذف قرعه‌کشی (فقط اگر لغوشده یا انجام‌شده باشد)
    if (preg_match('/^admin_lottery_delete_(\d+)$/', $data, $m) && ADMIN_ID && isAdminCheck($tid)) {
        $lotId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM lotteries WHERE id=?");
        $s->execute([$lotId]);
        $lot = $s->fetch(PDO::FETCH_ASSOC);
        if (!$lot) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        if ($lot['status'] === 'active') {
            answerCB($cb_id, '❌ ابتدا قرعه‌کشی را لغو یا برگزار کنید', true);
            return;
        }
        $db->prepare("DELETE FROM lottery_tickets WHERE lottery_id=?")->execute([$lotId]);
        $db->prepare("DELETE FROM lotteries WHERE id=?")->execute([$lotId]);
        answerCB($cb_id, '🗑 حذف شد', true);
        adminRenderLotteryList($chat_id, $msg_id, null);
        return;
    }

    // ===================================================================
    //  ★★★ بنرهای تبلیغاتی — Callbacks ★★★
    // ===================================================================

    // ===== نمایش لیست بنرها =====
    if ($data === 'admin_banners' && isAdminCheck($tid)) {
        $banners = $db->query("SELECT * FROM banners ORDER BY sort_order ASC, id DESC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "📢 <b>مدیریت بنرهای تبلیغاتی</b>\n\n";
        if (empty($banners)) {
            $txt .= "📭 هیچ بنری ثبت نشده است.\n\n";
            $txt .= "💡 برای افزودن بنر جدید، روی دکمه زیر بزنید.\n";
            $txt .= "📐 اندازه پیشنهادی: تمام عرض × نصف عرض (مثلاً ۶۰۰×۳۰۰ پیکسل)\n";
            $txt .= "🔄 اگر ۲+ بنر اضافه کنید، هر ۳ ثانیه یکی نمایش داده می‌شود.";
        } else {
            $txt .= "📋 <b>بنرهای موجود:</b>\n\n";
            foreach ($banners as $b) {
                $status = $b['active'] ? '🟢' : '🔴';
                $txt .= "$status <b>#{$b['id']}</b> — <a href=\"" . htmlspecialchars($b['image_url']) . "\">نمایش عکس</a>\n";
                $txt .= "   🔗 <code>" . htmlspecialchars($b['link_url']) . "</code>\n";
                $txt .= "   📅 " . toJalali($b['created_at']) . "\n";
                $txt .= "──────────────\n";
            }
        }
        $kbRows = [];
        foreach ($banners as $b) {
            $status = $b['active'] ? '🟢' : '🔴';
            $btnText = $status . " #" . $b['id'] . " — " . mb_substr($b['link_url'], 0, 25);
            $row = [['text' => $btnText, 'callback_data' => 'admin_banner_toggle_' . $b['id']]];
            $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_banner_delete_' . $b['id']];
            $kbRows[] = $row;
        }
        $kbRows[] = [['text' => '➕ افزودن بنر جدید', 'callback_data' => 'admin_banner_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // ===== شروع افزودن بنر (درخواست عکس از ادمین) =====
    if ($data === 'admin_banner_add' && isAdminCheck($tid)) {
        $db->prepare("DELETE FROM user_states WHERE telegram_id=?")->execute([$tid]);
        $db->prepare("INSERT INTO user_states (telegram_id, state, data) VALUES (?, 'awaiting_banner_image', '')")->execute([$tid]);
        $txt = "➕ <b>افزودن بنر جدید — مرحله ۱ از ۲</b>\n\n"
             . "🖼 حالا <b>عکس بنر</b> را ارسال کنید.\n\n"
             . "📐 اندازه پیشنهادی: تمام عرض × نصف عرض (مثلاً ۶۰۰×۳۰۰ پیکسل)\n"
             . "📁 فرمت‌های مجاز: jpg, png, gif, webp\n"
             . "📦 حداکثر حجم: ۵ مگابایت";
        $kb = json_encode(['inline_keyboard' => [[['text' => '❌ انصراف', 'callback_data' => 'admin_banners']]]]);
        answerCB($cb_id, '🖼 عکس بنر را ارسال کنید');
        editMsg($chat_id, $msg_id, $txt, $kb);
        return;
    }

    // ===== فعال/غیرفعال کردن بنر =====
    if (preg_match('/^admin_banner_toggle_(\d+)$/', $data, $m) && isAdminCheck($tid)) {
        $bannerId = (int)$m[1];
        $s = $db->prepare("SELECT * FROM banners WHERE id=?");
        $s->execute([$bannerId]);
        $b = $s->fetch(PDO::FETCH_ASSOC);
        if (!$b) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        $newStatus = $b['active'] ? 0 : 1;
        $db->prepare("UPDATE banners SET active=? WHERE id=?")->execute([$newStatus, $bannerId]);
        answerCB($cb_id, $newStatus ? '✅ بنر فعال شد' : '🔴 بنر غیرفعال شد', true);
        // رفرش لیست
        $banners = $db->query("SELECT * FROM banners ORDER BY sort_order ASC, id DESC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "📢 <b>مدیریت بنرهای تبلیغاتی</b>\n\n";
        foreach ($banners as $bn) {
            $status = $bn['active'] ? '🟢' : '🔴';
            $txt .= "$status <b>#{$bn['id']}</b> — <a href=\"" . htmlspecialchars($bn['image_url']) . "\">نمایش عکس</a>\n";
            $txt .= "   🔗 <code>" . htmlspecialchars($bn['link_url']) . "</code>\n";
            $txt .= "──────────────\n";
        }
        $kbRows = [];
        foreach ($banners as $bn) {
            $status = $bn['active'] ? '🟢' : '🔴';
            $row = [['text' => $status . " #" . $bn['id'] . " — " . mb_substr($bn['link_url'], 0, 25), 'callback_data' => 'admin_banner_toggle_' . $bn['id']]];
            $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_banner_delete_' . $bn['id']];
            $kbRows[] = $row;
        }
        $kbRows[] = [['text' => '➕ افزودن بنر جدید', 'callback_data' => 'admin_banner_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // ===== حذف بنر =====
    if (preg_match('/^admin_banner_delete_(\d+)$/', $data, $m) && isAdminCheck($tid)) {
        $bannerId = (int)$m[1];
        // دریافت مسیر عکس برای حذف فایل
        $s = $db->prepare("SELECT image_url FROM banners WHERE id=?");
        $s->execute([$bannerId]);
        $banner = $s->fetch(PDO::FETCH_ASSOC);
        if ($banner) {
            $filePath = __DIR__ . '/' . $banner['image_url'];
            if (file_exists($filePath)) {
                @unlink($filePath);
            }
            $db->prepare("DELETE FROM banners WHERE id=?")->execute([$bannerId]);
            answerCB($cb_id, '🗑 بنر حذف شد', true);
        } else {
            answerCB($cb_id, '❌ یافت نشد', true);
        }
        // رفرش لیست
        $banners = $db->query("SELECT * FROM banners ORDER BY sort_order ASC, id DESC")->fetchAll(PDO::FETCH_ASSOC);
        $txt = "📢 <b>مدیریت بنرهای تبلیغاتی</b>\n\n";
        if (empty($banners)) {
            $txt .= "📭 هیچ بنری ثبت نشده است.\n\n";
            $txt .= "💡 برای افزودن بنر جدید، روی دکمه زیر بزنید.";
        } else {
            foreach ($banners as $bn) {
                $status = $bn['active'] ? '🟢' : '🔴';
                $txt .= "$status <b>#{$bn['id']}</b> — <a href=\"" . htmlspecialchars($bn['image_url']) . "\">نمایش عکس</a>\n";
                $txt .= "   🔗 <code>" . htmlspecialchars($bn['link_url']) . "</code>\n";
                $txt .= "──────────────\n";
            }
        }
        $kbRows = [];
        foreach ($banners as $bn) {
            $status = $bn['active'] ? '🟢' : '🔴';
            $row = [['text' => $status . " #" . $bn['id'] . " — " . mb_substr($bn['link_url'], 0, 25), 'callback_data' => 'admin_banner_toggle_' . $bn['id']]];
            $row[] = ['text' => '🗑 حذف', 'callback_data' => 'admin_banner_delete_' . $bn['id']];
            $kbRows[] = $row;
        }
        $kbRows[] = [['text' => '➕ افزودن بنر جدید', 'callback_data' => 'admin_banner_add']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // ===================================================================
    //  ★ کنترل ریسک و ضد تقلب — Callbacks
    // ===================================================================

    // پنل اصلی کنترل ریسک
    if ($data === 'admin_risk_control' && isAdminCheck($tid)) {
        $suspiciousUsers = $db->query("SELECT telegram_id, first_name, username, risk_level, games_last_hour, is_blocked FROM users WHERE risk_level > 0 OR is_blocked = 1 ORDER BY risk_level DESC, telegram_id DESC LIMIT 30")->fetchAll(PDO::FETCH_ASSOC);
        $totalBlocked = (int)$db->query("SELECT COUNT(*) FROM users WHERE is_blocked=1")->fetchColumn();
        $totalRisk = (int)$db->query("SELECT COUNT(*) FROM users WHERE risk_level > 0")->fetchColumn();
        $recentEvents = $db->query("SELECT * FROM risk_events ORDER BY id DESC LIMIT 10")->fetchAll(PDO::FETCH_ASSOC);

        $txt = "🛡 <b>کنترل ریسک و ضد تقلب</b>\n\n";
        $txt .= "📊 <b>آمار کلی:</b>\n";
        $txt .= "🔴 کاربران مسدود: <b>$totalBlocked</b>\n";
        $txt .= "⚠️ کاربران تحت نظارت: <b>$totalRisk</b>\n\n";

        if (!empty($recentEvents)) {
            $txt .= "📋 <b>رویدادهای اخیر:</b>\n";
            foreach ($recentEvents as $ev) {
                $sevIcon = $ev['severity'] === 'high' ? '🔴' : ($ev['severity'] === 'medium' ? '🟡' : '🟢');
                $txt .= "$sevIcon <code>" . $ev['telegram_id'] . "</code> — " . htmlspecialchars($ev['event_type']) . "\n   📝 " . htmlspecialchars($ev['description']) . "\n   📅 " . toJalali($ev['created_at']) . "\n";
            }
            $txt .= "\n";
        }

        if (!empty($suspiciousUsers)) {
            $txt .= "⚠️ <b>کاربران مشکوک:</b>\n";
            foreach ($suspiciousUsers as $u) {
                $riskLabel = ['عادی', 'تحت نظارت', 'پرخطر', 'مسدود خودکار'][$u['risk_level']] ?? 'نامشخص';
                $blockedTag = (int)$u['is_blocked'] === 1 ? ' 🔴مسدود' : '';
                $txt .= "• <code>" . $u['telegram_id'] . "</code> — " . htmlspecialchars($u['first_name'] ?: 'نامشخص') . " | سطح: $riskLabel$blockedTag | بازی/ساعت: " . $u['games_last_hour'] . "\n";
            }
        } else {
            $txt .= "✅ هیچ کاربر مشکوکی وجود ندارد.";
        }

        $kbRows = [];
        $kbRows[] = [['text' => '🔄 به‌روزرسانی', 'callback_data' => 'admin_risk_control']];
        $kbRows[] = [['text' => '🗑 پاک کردن رویدادها', 'callback_data' => 'admin_risk_clear_events']];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        answerCB($cb_id);
        editMsg($chat_id, $msg_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // پاک کردن رویدادهای ریسک
    if ($data === 'admin_risk_clear_events' && isAdminCheck($tid)) {
        $db->exec("DELETE FROM risk_events");
        answerCB($cb_id, '✅ رویدادها پاک شدند', true);
        sendMessage($chat_id, "✅ تمام رویدادهای ریسک پاک شدند.", json_encode(['inline_keyboard' => [[['text' => '🛡 بازگشت به کنترل ریسک', 'callback_data' => 'admin_risk_control']]]]));
        return;
    }

    // کنترل ریسک کاربر خاص
    if (preg_match('/^admin_user_risk_(\d+)$/', $data, $m) && isAdminCheck($tid)) {
        $targetUid = (int)$m[1];
        $s = $db->prepare("SELECT * FROM users WHERE telegram_id=?");
        $s->execute([$targetUid]);
        $u = $s->fetch(PDO::FETCH_ASSOC);
        if (!$u) { answerCB($cb_id, '❌ یافت نشد', true); return; }

        $riskLevel = (int)($u['risk_level'] ?? 0);
        $riskLabels = ['🟢 عادی', '🟡 تحت نظارت', '🔴 پرخطر', '⛔ مسدود خودکار'];
        $riskLabel = $riskLabels[$riskLevel] ?? 'نامشخص';

        $txt = "🛡 <b>کنترل ریسک کاربر</b>\n\n"
             . "🆔 آیدی: <code>$targetUid</code>\n"
             . "📛 نام: " . htmlspecialchars($u['first_name'] ?: 'نامشخص') . "\n"
             . "📊 سطح ریسک: <b>$riskLabel</b>\n"
             . "🎮 بازی‌های آخرین ساعت: <b>" . ($u['games_last_hour'] ?? 0) . "</b>\n"
             . "🔒 مسدود: " . ((int)$u['is_blocked'] === 1 ? '🔴 بله' : '🟢 خیر') . "\n";

        // رویدادهای ریسک این کاربر
        $evStmt = $db->prepare("SELECT * FROM risk_events WHERE telegram_id=? ORDER BY id DESC LIMIT 10");
        $evStmt->execute([$targetUid]);
        $events = $evStmt->fetchAll(PDO::FETCH_ASSOC);
        if (!empty($events)) {
            $txt .= "\n📋 <b>رویدادهای ریسک:</b>\n";
            foreach ($events as $ev) {
                $sevIcon = $ev['severity'] === 'high' ? '🔴' : ($ev['severity'] === 'medium' ? '🟡' : '🟢');
                $autoTag = (int)$ev['auto_detected'] === 1 ? ' (خودکار)' : ' (دستی)';
                $txt .= "$sevIcon " . htmlspecialchars($ev['event_type']) . "$autoTag\n   📝 " . htmlspecialchars($ev['description']) . "\n   📅 " . toJalali($ev['created_at']) . "\n";
            }
        }

        $kbRows = [];
        $kbRows[] = [
            ['text' => '🟢 ریست سطح ریسک', 'callback_data' => 'admin_reset_risk_' . $targetUid],
            ['text' => '🟡 نظارت', 'callback_data' => 'admin_set_risk_' . $targetUid . '_1']
        ];
        $kbRows[] = [
            ['text' => '🔴 پرخطر', 'callback_data' => 'admin_set_risk_' . $targetUid . '_2'],
            ['text' => '⛔ مسدود خودکار', 'callback_data' => 'admin_set_risk_' . $targetUid . '_3']
        ];
        $kbRows[] = [['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']];
        answerCB($cb_id);
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => $kbRows]));
        return;
    }

    // ریست سطح ریسک کاربر
    if (preg_match('/^admin_reset_risk_(\d+)$/', $data, $m) && isAdminCheck($tid)) {
        $targetUid = (int)$m[1];
        $db->prepare("UPDATE users SET risk_level=0, games_last_hour=0 WHERE telegram_id=?")->execute([$targetUid]);
        answerCB($cb_id, '✅ سطح ریسک ریست شد', true);
        sendMessage($chat_id, "✅ سطح ریسک کاربر <code>$targetUid</code> به عادی ریست شد.", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }

    // تنظیم سطح ریسک کاربر
    if (preg_match('/^admin_set_risk_(\d+)_(\d+)$/', $data, $m) && isAdminCheck($tid)) {
        $targetUid = (int)$m[1];
        $newRisk = (int)$m[2];
        if ($newRisk < 0 || $newRisk > 3) $newRisk = 0;
        $db->prepare("UPDATE users SET risk_level=? WHERE telegram_id=?")->execute([$newRisk, $targetUid]);
        // اگر risk_level = 3 → مسدود کن
        if ($newRisk >= 3) {
            $db->prepare("UPDATE users SET is_blocked=1 WHERE telegram_id=?")->execute([$targetUid]);
            logRiskEvent($targetUid, 'manual_block', 'high', 'مسدودسازی دستی توسط ادمین', 0);
        } else {
            $db->prepare("UPDATE users SET is_blocked=0 WHERE telegram_id=?")->execute([$targetUid]);
        }
        $riskLabels = ['عادی', 'تحت نظارت', 'پرخطر', 'مسدود خودکار'];
        logRiskEvent($targetUid, 'risk_level_change', 'medium', 'تغییر سطح ریسک به: ' . $riskLabels[$newRisk], 0);
        answerCB($cb_id, '✅ سطح ریسک تغییر کرد', true);
        sendMessage($chat_id, "✅ سطح ریسک کاربر <code>$targetUid</code> به <b>" . $riskLabels[$newRisk] . "</b> تغییر کرد.", json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }

    // ★ تبدیل کاربر به ادمین
    if (preg_match('/^admin_make_admin_(\d+)$/', $data, $m) && isAdminCheck($tid)) {
        $targetUid = (int)$m[1];
        // بررسی وضعیت فعلی
        $s = $db->prepare("SELECT is_admin, first_name FROM users WHERE telegram_id=?");
        $s->execute([$targetUid]);
        $u = $s->fetch(PDO::FETCH_ASSOC);
        if (!$u) { answerCB($cb_id, '❌ یافت نشد', true); return; }
        $currentAdmin = (int)$u['is_admin'];
        $newStatus = $currentAdmin === 1 ? 0 : 1;
        $db->prepare("UPDATE users SET is_admin=? WHERE telegram_id=?")->execute([$newStatus, $targetUid]);
        if ($newStatus === 1) {
            answerCB($cb_id, '👑 ادمین شد', true);
            $txt = "👑 <b>کاربر به ادمین تبدیل شد</b>\n\n🆔 آیدی: <code>$targetUid</code>\n📛 نام: " . htmlspecialchars($u['first_name'] ?: 'نامشخص') . "\n\n✅ این کاربر اکنون به پنل مدیریت دسترسی دارد.";
            @sendMessage($targetUid, "👑 <b>شما به ادمین تبدیل شدید!</b>\n\nاکنون می‌توانید با ارسال /admin به پنل مدیریت دسترسی پیدا کنید.");
        } else {
            answerCB($cb_id, '👤 ادمینی گرفته شد', true);
            $txt = "👤 <b>ادمینی کاربر گرفته شد</b>\n\n🆔 آیدی: <code>$targetUid</code>\n📛 نام: " . htmlspecialchars($u['first_name'] ?: 'نامشخص');
            @sendMessage($targetUid, "👤 دسترسی ادمینی شما گرفته شد.");
        }
        sendMessage($chat_id, $txt, json_encode(['inline_keyboard' => [[['text' => '🔧 بازگشت به پنل ادمین', 'callback_data' => 'admin_panel']]]]));
        return;
    }
}
