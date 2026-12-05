<?php
 $API_URL = 'ادرس فایل ربات همان bot.php';
 $BOT_USERNAME = 'یورنیم رباتبدون@';
 $SUPPORT_USERNAME = 'یورنیم پستیبانی بدون@';
?>
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>Stars Bet</title>
    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
<script>
// ================================================================
//  ★ ===== سیستم تغییر زبان (FA <-> EN) =====
// ================================================================
const I18N = {
    fa: {
        nav_game: 'بازی', nav_tasks: 'تسک', nav_wallet: 'کیف پول', nav_leaderboard: 'برترین‌ها', nav_account: 'حساب',
        select_game: 'انتخاب بازی', select_game_sub: 'یک بازی را برای شروع انتخاب کنید',
        crash_game: 'بازی انفجار', cashout_before_crash: 'قبل از انفجار برداشت کنید',
        rps: 'سنگ کاغذ قیچی', rps_sub: 'سیستم اول انتخاب می‌کند، سپس شما',
        slot_machine: 'اسلات ماشین', slot_sub: 'سه گردونه را بچرخان و برنده شو',
        mines: 'مین‌یاب', mines_sub: 'خانه‌های امن را باز کن، هر مرحله استارز بیشتر',
        wallet: 'کیف پول', wallet_sub: 'مدیریت استارز و استارز',
        account: 'حساب کاربری', account_sub: 'اطلاعات و آمار شما',
        transactions: 'تراکنش‌ها', transactions_sub: 'تاریخچه مالی شما',
        invite_friends: 'دعوت دوستان', invite_sub: 'دریافت هدیه برای هر دعوت',
        gift_code: 'کد هدیه', gift_code_sub: 'استفاده از کد هدیه',
        support: 'پشتیبانی', support_sub: 'ما اینجام تا کمک کنیم',
        rules: 'قوانین بازی', rules_sub: 'مقررات و شرایط',
        tasks: 'تسک‌ها', tasks_sub: 'تسک‌ها را انجام دهید و استارز بگیرید',
        leaderboard: 'برترین‌ها', leaderboard_sub: '۱۰ کاربر برتر بر اساس گردش مالی',
        ttt: 'بازی دوز ۵×۵', ttt_sub: 'آنلاین با حریف واقعی — ۴ مهره برای برد',
        arena: '⚔️ نبرد آرنا', arena_sub: 'گردونه شرطی — برنده کل جایزه را می‌برد',
        dice: '🎲 بازی تاس', dice_sub: 'مجموع دو تاس را پیش‌بینی کن',
        unit_points: 'استارز', points: 'استارز', stars: 'استارز',
        current_balance: 'موجودی فعلی', equivalent_to: 'معادل',
        deposit_stars: 'واریز استارز', withdraw_stars: 'برداشت استارز',
        pay_with_stars: 'پرداخت با استارز',
        bet_amount_pts_min: 'مبلغ شرط (استارز) — حداقل:',
        place_bet: 'شرط‌بندی کنید',
        quick_access: 'دسترسی سریع', game_stats: 'آمار بازی',
        wins: 'برد', losses: 'باخت', total_games: 'کل بازی', profit_loss: 'سود/زیان',
        invite_friends_pts: 'دعوت دوستان',
        games_info_1: 'برای شروع، روی یکی از بازی‌ها ضربه بزنید. موجودی شما به صورت',
        games_info_2: 'محاسبه می‌شود.',
        // ★ رشته‌های اضافه شده برای پشتیبانی کامل زبان
        live_games: 'بازی‌های زنده و چندنفره', classic_games: 'بازی‌های کلاسیک', action_games: 'بازی‌های هیجانی',
        live_badge: 'زنده', new_badge: 'جدید',
        crash_title: 'انفجار', crash_sub_card: 'ضریب مشترک — زنده',
        arena_title: 'نبرد آرنا', arena_sub_card: 'مسابقه چندنفره',
        rps_title: 'سنگ کاغذ قیچی', rps_sub_card: 'سرعت + شانس',
        slot_title: 'اسلات ماشین', slot_sub_card: 'سه گردونه — ۲×',
        mines_title: 'مین‌یاب', mines_sub_card: '۵×۵ — تا ۵.۸×',
        dice_title: 'بازی تاس', dice_sub_card: 'پیش‌بینی مجموع — ۲×',
        waiting: 'در انتظار', running: 'در حال اجرا', crashed: 'منفجر شد', preparing: 'آماده‌سازی',
        waiting_start: 'در انتظار شروع', game_running: 'بازی در حال اجراست',
        waiting_new_round: 'در حال آماده‌سازی دور جدید...',
        round_ready: 'دور جدید آماده می‌شود...',
        bet_registered: 'شرط ثبت شد', bet_amount: 'مبلغ',
        cashout: 'برداشت', profit: 'سود', please_wait: 'صبر کنید',
        players_this_round: 'بازیکنان این دور', no_players_yet: 'هنوز بازیکنی وارد نشده',
        auto_bet: 'شرط خودکار', auto_bet_off: 'خاموش کردن',
        half: 'نصف', double: 'دوبرابر',
        start_game: 'شروع بازی', play_again: 'بازی مجدد', spin: 'چرخش', roll_dice: 'پرتاب تاس',
        start_match: 'شروع مسابقه', raise_bet: 'افزایش شرط',
        predict_sum: 'پیش‌بینی مجموع دو تاس (۲ تا ۱۲):',
        predict_first: 'یک عدد را پیش‌بینی کنید و پرتاب کنید',
        game_history: 'تاریخچه بازی‌های اخیر', no_games_yet: 'هنوز بازی‌ای انجام نشده',
        win: 'برد', loss: 'باخت', tie: 'مساوی',
        system: 'سیستم', you: 'شما', thinking: 'در حال انتخاب...',
        rock: 'سنگ', paper: 'کاغذ', scissors: 'قیچی',
        select_to_start: 'برای شروع، یکی را انتخاب کنید',
        win_msg: 'شما بردید!', loss_msg: 'شما باختید', tie_msg: 'مساوی!',
        stars_returned: 'استارز شما برگشت',
        stage: 'مرحله', total_cashout: 'جمع برداشت', mines_left: 'مین‌های باقی‌مانده',
        safe_cells: 'خانه امن', mines_count: 'مین',
        start_mining: 'شروع بازی', cashout_btn: 'برداشت',
        arena_rules: 'قوانین نبرد آرنا', mines_rules: 'قوانین مین‌یاب',
        ttt_rules: 'قوانین بازی دوز ۵×۵',
        create_room: 'ساخت اتاق و منتظر حریف', cancel_room: 'لغو اتاق',
        rooms_waiting: 'اتاق‌های منتظر حریف', refresh_list: 'به‌روزرسانی لیست',
        join_game: 'شرکت در بازی', waiting_opponent: 'اتاق شما در انتظار حریف',
        total_bet: 'شرط کل بازی', your_turn: 'نوبت شما', opp_turn: 'نوبت حریف',
        opponent: 'حریف', surrender: 'تسلیم شدن', back_to_lobby: 'بازگشت به لابی',
        you_won: 'شما برنده شدید!', you_lost: 'شما باختید', game_draw: 'بازی مساوی شد',
        deposit: 'واریز', withdraw: 'برداشت', gift_code_redeem: 'ثبت کد هدیه',
        enter_gift_code: 'مثال: ABC123', have_gift: 'کد هدیه دارید؟',
        enter_code_msg: 'کد هدیه خود را وارد کنید تا استارز هدیه به موجودی شما اضافه شود.',
        support_24h: 'پشتیبانی ۲۴ ساعته', contact_support: 'ارتباط با پشتیبانی',
        faq: 'سوالات متداول', how_charge: 'چطور شارژ کنم؟', how_withdraw: 'چطور برداشت کنم؟',
        why_locked: 'چرا نمی‌توانم برداشت کنم؟', min_deposit: 'حداقل واریز چقدر است؟',
        how_game: 'بازی چطور کار می‌کند؟',
        invite_friends_btn: 'دوستانت رو دعوت کن!', invite_desc: 'با هر واریز دوست دعوت‌شده، ۱۰٪ مبلغ واریز به‌عنوان کمیسیون به شما اضافه می‌شود.',
        your_ref_link: 'لینک دعوت شما', copy: 'کپی', share: 'اشتراک‌گذاری',
        rewards: 'جوایز', invite_commission: 'کمیسیون دعوت', no_limit: 'بدون محدودیت',
        per_invite_with: 'با هر واریز دوست دعوت‌شده', unlimited_invites: 'تا هر تعداد دعوت',
        tasks_done: 'تسک‌های انجام‌شده', tasks_list: 'لیست تسک‌ها',
        claim_reward: 'دریافت پاداش', your_rank: 'رتبه شما', top_10: '۱۰ کاربر برتر',
        what_is_wagered: 'گردش مالی چیست؟',
        wagered_desc: 'مجموع تمام مبلغ شرط‌های شما در بازی‌ها — چه برنده چه بازنده. هرچه بیشتر بازی کنید، رتبه بالاتری می‌گیرید.',
        loading: 'در حال بارگذاری...', no_connection: 'اتصال برقرار نیست',
        no_tasks: 'هنوز تسکی تعریف نشده است.', no_transactions: 'هنوز تراکنشی ثبت نشده است',
        insufficient_balance: 'موجودی کافی نیست', min_bet_msg: 'حداقل مبلغ شرط',
        bet_placed: 'شرط شما ثبت شد', waiting_ball: 'منتظر شروع توپ',
        match_full: 'ظرفیت مسابقه پر است', match_progress: 'مسابقه در حال انجام است',
        arena_waiting: 'برای شروع، شرط را تنظیم و دکمه زیر را بزن',
        arena_countdown: 'شمارش معکوس', arena_pot: 'جایزه',
        arena_running: 'گردونه در حال چرخش...', arena_winner: 'برنده',
        you_win_arena: 'شما برنده شدید!', you_lost_arena: 'شما باختید',
        new_round_soon: 'دور جدید به‌زودی شروع می‌شود',
        arena_chance: 'شانس برد', players_count: 'بازیکن',
        arena_history_title: 'تاریخچه ۱۰ بازی اخیر',
        arena_rule_1: 'این یک مسابقه مشترک است — همه کاربران یک بازی را می‌بینند.',
        arena_rule_2: 'شرط خود را تعیین کنید و «شروع مسابقه» را بزنید تا به مسابقه فعلی بپیوندید.',
        arena_rule_3: 'در زمان شمارش معکوس می‌توانید شرط خود را افزایش دهید یا بازیکنان دیگر اضافه شوند.',
        arena_rule_4: 'گردونه بر اساس نسبت شرط‌ها تقسیم می‌شود — شرط بیشتر = سهم بزرگ‌تر = شانس بیشتر.',
        arena_rule_5: 'گردونه می‌چرخد و هر جا متوقف شود، صاحب آن سهم برنده کل جایزه (مجموع شرط همه) می‌شود.',
        arena_rule_6: 'برنده بر اساس محل توقف گردونه تعیین می‌شود — شرط بیشتر = سهم بزرگ‌تر = شانس بیشتر برای برد.',
        arena_rule_7: 'بعد از پایان مسابقه، دور جدید به‌طور خودکار شروع می‌شود.',
        arena_rule_8: 'حداقل شرط: ۱ استارز.',
        arena_hist_round: 'دور', arena_hist_winner: 'برنده', arena_hist_pot: 'جایزه',
        arena_hist_players: 'بازیکن', arena_hist_you_won: 'بردید', arena_hist_you_lost: 'باختید',
        arena_hist_no_part: 'شرط نگذاشتید', arena_hist_cancelled: 'لغو شد',
        // ★ کلیدهای اضافه برای ترجمه کامل
        loader_text: 'در حال بارگذاری...', win_banner_label: 'برداشت موفق',
        bet_amount_label: 'مبلغ', stars_unit: 'استارز', of_bet: 'شرط',
        win_profit_label: 'سود برد', house_reward: 'پاداش خانه',
        crash_players_title: 'بازیکنان این دور', crash_exploded_at: 'منفجار در',
        rolling_status: 'در حال چرخش...', dice_rolling: 'تاس در حال پرتاب...',
        dice_sum_label: 'مجموع', predict_result: 'پیش‌بینی: مجموع =',
        fixed_multiplier_2x: 'ضریب ثابت ۲×', payout_title: 'ضریب پرداخت',
        fixed_payout_all: 'ضریب ثابت برای همه پیش‌بینی‌ها',
        dice_predict_label: 'پیش‌بینی مجموع دو تاس (۲ تا ۱۲):',
        dice_table_title: 'جدول ضریب‌ها', spin_to_start: 'برای شروع، دکمه چرخش را بزن',
        mines_rules_title: 'قوانین مین‌یاب', ttt_rules_title: 'قوانین بازی دوز ۵×۵',
        reward_house_percent: 'پاداش خانه', mines_rule_1: 'صفحه', mines_rule_2: 'مین مخفی',
        mines_rule_3: 'هر خانه امن = پاداش (هر مرحله ۲٪ بیشتر)',
        mines_rule_4: 'مثال شرط ۱۰۰', mines_rule_5: 'مثال شرط ۱۰۰۰',
        mines_rule_6: 'می‌توانید هر زمان دکمه «برداشت» را بزنید',
        mines_rule_7: 'کل شرط را از دست می‌دهید', mines_rule_8: 'حداکثر پاداش',
        ttt_rule_1: 'تخته', ttt_rule_2: 'مهره پشت سر هم', ttt_rule_3: 'بازیکن اول به‌صورت تصادفی',
        ttt_rule_4: 'هر حرکت', ttt_rule_5: 'ثانیه وقت دارد', ttt_rule_6: 'کل شرط هر دو',
        ttt_rule_7: 'در صورت مساوی، شرط‌ها به هر دو برگردانده می‌شود',
        rules_title: 'قوانین بازی', faq_title: 'سوالات متداول',
        faq_q1: 'چطور شارژ کنم؟', faq_a1: 'به بخش کیف پول بروید، گزینه «واریز استارز» را بزنید، مقدار استارز را انتخاب کنید و فاکتور را پرداخت کنید. استارز به صورت خودکار اضافه می‌شود.',
        faq_q2: 'چطور برداشت کنم؟', faq_a2: 'از بخش کیف پول، «برداشت استارز» را بزنید، مقدار را وارد کنید و سپس لینک یکی از پست‌های خود در تلگرام را ارسال کنید. ادمین استارز را به همان لینک ارسال می‌کند. توجه: پس از هر واریز، ۲۴ ساعت باید بگذرد تا برداشت ممکن شود.',
        faq_q3: 'چرا نمی‌توانم برداشت کنم؟', faq_a3: 'دو دلیل ممکن است وجود داشته باشد: ۱. هیچ واریزی نکرده‌اید: برای فعال شدن گزینه برداشت، باید حداقل یک بار استارز واریز کرده باشید. ۲. واریز اخیر: اگر اخیراً واریز کرده‌اید، به دلیل قفل ۲۴ ساعته برداشت موقتاً غیرفعال است.',
        faq_q4: 'حداقل واریز چقدر است؟', faq_a4: 'حداقل واریز ۵ استارز و حداقل برداشت ۵۰ استارز است.',
        faq_q5: 'بازی چطور کار می‌کند؟', faq_a5: 'شرط ثبت کنید و قبل از انفجار، دکمه «برداشت» را بزنید تا سود خود را دریافت کنید. هرچه ضریب بالاتر باشد، سود بیشتر اما ریسک انفجار هم بیشتر است.',
        invite_note_title: 'نکته درباره دعوت دوستان',
        invite_note_1: 'با هر واریز دوست دعوت‌شده، ۱۰٪ مبلغ واریز به‌عنوان کمیسیون به شما اضافه می‌شود.',
        invite_note_2: 'مثال: اگر دوست شما ۱۰ استارز واریز کند، شما ۱ استارز کمیسیون دریافت می‌کنید.',
        invite_note_3: 'هیچ محدودیتی وجود ندارد — هر بار واریز دوست شما، کمیسیون شما هم پرداخت می‌شود.',
        tasks_done_label: 'تسک‌های انجام‌شده', tasks_list_title: 'لیست تسک‌ها',
        wagered_label: 'گردش مالی', rank_label: 'رتبه شما', rank_of: 'از کل کاربران',
        not_played_yet: 'هنوز بازی نکرده‌اید', wallet_shortcuts: 'میانبرها',
        tx_history: 'مشاهده تاریخچه واریز و برداشت', payment_rules: 'قوانین پرداخت',
        min_deposit_withdraw: 'حداقل واریز و برداشت', gift_title: 'کد هدیه دارید؟',
        gift_desc: 'کد هدیه خود را وارد کنید تا استارز هدیه به موجودی شما اضافه شود.',
        enter_code: 'وارد کردن کد', deposit_sheet_title: 'واریز استارز',
        custom_amount: 'مقدار دلخواه (استارز)', withdraw_sheet_title: 'برداشت استارز',
        your_balance: 'موجودی شما', amount_stars: 'مقدار استارز', continue_btn: 'ادامه',
        select_method: 'انتخاب روش برداشت', your_post_link: 'لینک پست شما',
        post_link_desc: 'برای ارسال استارز، لینک یکی از پست‌های خود در تلگرام را ارسال کنید.',
        submit_withdraw: 'ثبت درخواست برداشت', back_btn: 'بازگشت',
        rank_based_wagered: 'رتبه شما (بر اساس گردش مالی)', top_users_title: '۱۰ کاربر برتر',
        what_is_wagered_q: 'گردش مالی چیست؟', wagered_explain: 'مجموع تمام مبلغ شرط‌های شما در بازی‌ها — چه برنده چه بازنده. هرچه بیشتر بازی کنید، رتبه بالاتری می‌گیرید.',
        confirm_surrender: 'تسلیم شدن؟', surrender_text: 'اگر تسلیم شوید، حریف برنده می‌شود و کل شرط را می‌برد.',
        yes_surrender: 'بله، تسلیم می‌شوم', game_ended: 'بازی پایان یافت',
        opponent_found: 'حریف پیدا شد! بازی شروع می‌شود...', game_started: 'بازی شروع شد!',
        room_created: 'اتاق ساخته شد — منتظر حریف...', room_cancelled: 'اتاق لغو شد',
        no_rooms: 'هیچ اتاق منتظری وجود ندارد. شما می‌توانید اتاق بسازید!',
        loading_rooms: 'در حال بارگذاری اتاق‌ها...', join_game_btn: 'شرکت در بازی',
        my_room_waiting: 'اتاق شما در انتظار حریف', my_room_desc_1: 'شما با شرط',
        my_room_desc_2: 'استارز منتظر حریف هستید.', my_room_desc_3: 'به محض اینکه حریفی پیدا شود، بازی شروع می‌شود.',
        my_room_desc_4: 'اگر تا ۲ دقیقه حریفی پیدا نشد، اتاق به‌صورت خودکار لغو می‌شود.',
        create_room_bet: 'ثبت شرط و ساخت اتاق', waiting_for_opponent: 'اتاق شما در انتظار حریف',
        total_game_bet: 'شرط کل بازی', opp_name: 'حریف', turn_label: 'نوبت',
        game_over: 'پایان بازی', you_won_ttt: 'شما برنده شدید!', you_lost_ttt: 'شما باختید',
        game_draw_ttt: 'بازی مساوی شد — شرط‌ها برگردانده شد', stars_lost: 'استارز از دست رفت',
        your_turn_msg: 'نوبت شماست — یک خانه خالی را انتخاب کنید',
        waiting_opp_move: 'در انتظار حرکت حریف...', timeout_msg: 'زمان شما به پایان رسید — حریف برنده شد',
        // ★★★ رشته‌های قرعه‌کشی (Lottery) ★★★
        lottery_section_title: '🎟 قرعه‌کشی‌های فعال',
        lottery_loading: 'در حال بارگذاری قرعه‌کشی‌ها...',
        lottery_view_all: 'مشاهده همه قرعه‌کشی‌ها و بلیت‌های من',
        lottery_title: '🎟 قرعه‌کشی',
        lottery_sub: 'بلیت بخر و برنده جایزه شو',
        lottery_ticket_price_label: 'قیمت هر بلیت',
        lottery_ticket_format: 'شماره بلیت: ۷ رقمی یکتا',
        lottery_active: 'قرعه‌کشی‌های فعال',
        lottery_my_tickets: 'بلیت‌های من',
        lottery_no_tickets: 'شما هنوز بلیتی نخریده‌اید',
        lottery_rules_title: 'قوانین قرعه‌کشی',
        lottery_rule_1: 'هر بلیت قیمت ثابت ۱ استارز دارد.',
        lottery_rule_2: 'به هر کاربر یک شماره بلیت ۷ رقمی یکتا تعلق می‌گیرد.',
        lottery_rule_3: 'قرعه‌کشی در زمان مقرر به‌صورت خودکار انجام می‌شود.',
        lottery_rule_4: 'اگر همه بلیت‌ها قبل از زمان مقرر فروخته شوند، قرعه‌کشی زودتر انجام می‌شود.',
        lottery_rule_5: 'برنده به‌صورت تصادفی از بین تمام بلیت‌های فروخته‌شده انتخاب می‌شود.',
        lottery_rule_6: 'جایزه مستقیماً به موجودی برنده اضافه می‌شود.',
        lottery_rule_7: 'سه وضعیت بلیت: در انتظار قرعه‌کشی / برنده شده / برنده نشده',
        lottery_stat_tickets: 'بلیت',
        lottery_stat_left: 'باقیمانده',
        lottery_stat_draws_in: 'قرعه‌کشی تا',
        lottery_no_active: 'هیچ قرعه‌کشی فعالی وجود ندارد',
        lottery_buy_btn: 'خرید بلیت',
        lottery_buy_btn_with_price: 'خرید بلیت (۱ استارز)',
        lottery_sold_out: 'بلیت‌ها تمام شده‌اند',
        lottery_ticket_status_waiting: 'در انتظار قرعه‌کشی',
        lottery_ticket_status_won: 'برنده شده‌اید',
        lottery_ticket_status_lost: 'برنده نشده‌اید',
        lottery_ticket_status_cancelled: 'لغوشده',
        lottery_buy_success: 'بلیت شما با موفقیت ثبت شد!',
        lottery_buy_success_sub: 'شماره بلیت شما',
        lottery_ticket_your_number: 'شماره بلیت شما',
        lottery_prize_label: 'جایزه',
        lottery_draw_at: 'زمان قرعه‌کشی',
        lottery_tickets_sold: 'فروخته‌شده',
        // ★ قوانین بازی — متن کامل برای صفحه قوانین
        rule_1: 'پرداخت و برداشت فقط از طریق Telegram Stars (⭐) انجام می‌شود.',
        rule_2: 'حداقل واریز: ۵ استارز | حداقل برداشت: ۵۰ استارز.',
        rule_3: 'سیستم با استارز کار می‌کند — نرخ ۱:۱ (۱ استارز = ۱ استارز).',
        rule_4: 'موجودی شما به صورت «استارز» است و با استارز بازی می‌کنید.',
        rule_5: '⛔ شرط برداشت: برای فعال شدن گزینه برداشت، باید حداقل یک بار استارز واریز کرده باشید. پس از هر واریز نیز باید ۲۴ ساعت صبر کنید تا برداشت ممکن شود. در صفحه کیف پول وضعیت و شمارش معکوس نمایش داده می‌شود.',
        rule_6: 'استفاده از ربات‌های اتوماتیک یا تقلب باعث مسدودی حساب می‌شود.',
        rule_7: 'حداقل مبلغ شرط در هر بازی: ۱ استارز.',
        rule_8: 'تصمیمات ادمین نهایی است.',
        // ★ متن قوانین مین‌یاب و دوز و آرنا
        mines_rule_text_1: 'صفحه ۵×۵ (۲۵ خانه) با ۵ مین مخفی.',
        mines_rule_text_2: 'هر خانه امن = ۱۰٪ مبلغ شرط پاداش (هر مرحله ۲٪ بیشتر).',
        mines_rule_text_3: 'مثال شرط ۱۰۰: مرحله ۱ = ۱۰، مرحله ۲ = ۱۲، مرحله ۳ = ۱۴ استارز...',
        mines_rule_text_4: 'مثال شرط ۱۰۰۰: مرحله ۱ = ۱۰۰، مرحله ۲ = ۱۲۰، مرحله ۳ = ۱۴۰ استارز...',
        mines_rule_text_5: 'می‌توانید هر زمان دکمه «برداشت» را بزنید و استارز جمع‌شده را بگیرید.',
        mines_rule_text_6: 'اگر خانه مین را باز کنید، کل شرط را از دست می‌دهید.',
        mines_rule_text_7: 'اگر همه ۲۰ خانه امن را باز کنید، حداکثر پاداش (حدود ۵.۸ برابر شرط) را می‌برید.',
        ttt_rule_text_1: 'تخته ۵×۵ (۲۵ خانه).',
        ttt_rule_text_2: 'برای برد باید ۴ مهره پشت سر هم (افقی، عمودی یا مورب) قرار دهید.',
        ttt_rule_text_3: 'بازیکن اول به‌صورت تصادفی انتخاب می‌شود.',
        ttt_rule_text_4: 'هر حرکت ۳۰ ثانیه وقت دارد — در غیر این صورت حریف برنده می‌شود.',
        ttt_rule_text_5: 'برنده کل شرط هر دو را می‌برد.',
        ttt_rule_text_6: 'در صورت مساوی، شرط‌ها به هر دو برگردانده می‌شود.',
        ttt_create_room_title: 'ثبت شرط و ساخت اتاق',
        ttt_waiting_rooms: 'اتاق‌های منتظر حریف',
        ttt_my_room_waiting: 'اتاق شما در انتظار حریف',
        ttt_my_room_desc: 'شما با شرط',
        ttt_my_room_desc_2: 'استارز منتظر حریف هستید.',
        ttt_my_room_desc_3: 'به محض اینکه حریفی پیدا شود، بازی شروع می‌شود.',
        ttt_my_room_desc_4: 'اگر تا ۲ دقیقه حریفی پیدا نشد، اتاق به‌صورت خودکار لغو می‌شود.',
        ttt_wager_total: 'شرط کل بازی',
        ttt_turn: 'نوبت',
        ttt_cancel_room: 'لغو اتاق',
        _dir: 'rtl'
    },
    en: {
        nav_game: 'Games', nav_tasks: 'Tasks', nav_wallet: 'Wallet', nav_leaderboard: 'Top', nav_account: 'Account',
        select_game: 'Select Game', select_game_sub: 'Choose a game to start',
        crash_game: 'Crash Game', cashout_before_crash: 'Cash out before the crash',
        rps: 'Rock Paper Scissors', rps_sub: 'System picks first, then you',
        slot_machine: 'Slot Machine', slot_sub: 'Spin the reels and win',
        mines: 'Mines', mines_sub: 'Open safe cells, more Stars each stage',
        wallet: 'Wallet', wallet_sub: 'Manage your Stars',
        account: 'Account', account_sub: 'Your info and stats',
        transactions: 'Transactions', transactions_sub: 'Your financial history',
        invite_friends: 'Invite Friends', invite_sub: 'Get a reward per invite',
        gift_code: 'Gift Code', gift_code_sub: 'Redeem a gift code',
        support: 'Support', support_sub: 'We are here to help',
        rules: 'Game Rules', rules_sub: 'Terms & conditions',
        tasks: 'Tasks', tasks_sub: 'Complete tasks and earn Stars',
        leaderboard: 'Leaderboard', leaderboard_sub: 'Top 10 users by wager volume',
        ttt: '5x5 Tic-Tac-Toe', ttt_sub: 'Online vs real opponent — 4 in a row to win',
        arena: '⚔️ Arena Battle', arena_sub: 'Betting wheel — winner takes the entire pot',
        dice: '🎲 Dice Game', dice_sub: 'Predict the sum of two dice',
        unit_points: 'Stars', points: 'stars', stars: 'Stars',
        current_balance: 'Current Balance', equivalent_to: 'Equivalent to',
        deposit_stars: 'Deposit Stars', withdraw_stars: 'Withdraw Stars',
        pay_with_stars: 'Pay with Stars',
        bet_amount_pts_min: 'Bet amount (Stars) — min:',
        place_bet: 'Place Bet',
        quick_access: 'Quick Access', game_stats: 'Game Stats',
        wins: 'Wins', losses: 'Losses', total_games: 'Total Games', profit_loss: 'Profit/Loss',
        invite_friends_pts: 'Invite Friends<br>(10% commission)',
        games_info_1: 'Tap one of the games to start. Your balance is counted as',
        games_info_2: '.',
        // ★ Additional strings for full language support
        live_games: 'Live & Multiplayer', classic_games: 'Classic Games', action_games: 'Action Games',
        live_badge: 'LIVE', new_badge: 'NEW',
        crash_title: 'Crash', crash_sub_card: 'Shared multiplier — live',
        arena_title: 'Arena Battle', arena_sub_card: 'Multiplayer match',
        rps_title: 'Rock Paper Scissors', rps_sub_card: 'Speed + luck',
        slot_title: 'Slot Machine', slot_sub_card: 'Three reels — 2x',
        mines_title: 'Mines', mines_sub_card: '5x5 — up to 5.8x',
        dice_title: 'Dice Game', dice_sub_card: 'Predict sum — 2x',
        waiting: 'Waiting', running: 'Running', crashed: 'Crashed', preparing: 'Preparing',
        waiting_start: 'Waiting to start', game_running: 'Game is running',
        waiting_new_round: 'Preparing new round...',
        round_ready: 'New round is starting...',
        bet_registered: 'Bet placed', bet_amount: 'Amount',
        cashout: 'Cash out', profit: 'Profit', please_wait: 'Please wait',
        players_this_round: 'Players this round', no_players_yet: 'No players yet',
        auto_bet: 'Auto Bet', auto_bet_off: 'Turn off',
        half: 'Half', double: 'Double',
        start_game: 'Start Game', play_again: 'Play Again', spin: 'Spin', roll_dice: 'Roll Dice',
        start_match: 'Start Match', raise_bet: 'Raise Bet',
        predict_sum: 'Predict sum of two dice (2 to 12):',
        predict_first: 'Pick a number and roll',
        game_history: 'Recent games', no_games_yet: 'No games played yet',
        win: 'Win', loss: 'Loss', tie: 'Tie',
        system: 'System', you: 'You', thinking: 'Picking...',
        rock: 'Rock', paper: 'Paper', scissors: 'Scissors',
        select_to_start: 'Pick one to start',
        win_msg: 'You won!', loss_msg: 'You lost', tie_msg: 'Tie!',
        stars_returned: 'Your stars returned',
        stage: 'Stage', total_cashout: 'Total cashout', mines_left: 'Mines left',
        safe_cells: 'safe cells', mines_count: 'mines',
        start_mining: 'Start Game', cashout_btn: 'Cash out',
        arena_rules: 'Arena Battle Rules', mines_rules: 'Mines Rules',
        ttt_rules: '5x5 Tic-Tac-Toe Rules',
        create_room: 'Create Room & Wait', cancel_room: 'Cancel Room',
        rooms_waiting: 'Rooms waiting for opponent', refresh_list: 'Refresh list',
        join_game: 'Join Game', waiting_opponent: 'Your room is waiting for opponent',
        total_bet: 'Total bet', your_turn: 'Your turn', opp_turn: 'Opponent\'s turn',
        opponent: 'Opponent', surrender: 'Surrender', back_to_lobby: 'Back to Lobby',
        you_won: 'You won!', you_lost: 'You lost', game_draw: 'Game ended in a draw',
        deposit: 'Deposit', withdraw: 'Withdraw', gift_code_redeem: 'Redeem Gift Code',
        enter_gift_code: 'e.g. ABC123', have_gift: 'Have a gift code?',
        enter_code_msg: 'Enter your gift code to add bonus Stars to your balance.',
        support_24h: '24/7 Support', contact_support: 'Contact Support',
        faq: 'FAQ', how_charge: 'How to deposit?', how_withdraw: 'How to withdraw?',
        why_locked: 'Why can\'t I withdraw?', min_deposit: 'What is the minimum deposit?',
        how_game: 'How does the game work?',
        invite_friends_btn: 'Invite your friends!', invite_desc: 'For each deposit by an invited friend, you get 10% of the deposit amount as commission.',
        your_ref_link: 'Your invite link', copy: 'Copy', share: 'Share',
        rewards: 'Rewards', invite_commission: 'Invite commission', no_limit: 'No limit',
        per_invite_with: 'Per invited friend\'s deposit', unlimited_invites: 'Unlimited invites',
        tasks_done: 'Tasks completed', tasks_list: 'Tasks list',
        claim_reward: 'Claim reward', your_rank: 'Your rank', top_10: 'Top 10 Users',
        what_is_wagered: 'What is wagered amount?',
        wagered_desc: 'The total of all your bets in games — win or lose. The more you play, the higher your rank.',
        loading: 'Loading...', no_connection: 'No connection',
        no_tasks: 'No tasks defined yet.', no_transactions: 'No transactions yet',
        insufficient_balance: 'Insufficient balance', min_bet_msg: 'Minimum bet',
        bet_placed: 'Your bet is placed', waiting_ball: 'Waiting for ball to start',
        match_full: 'Match is full', match_progress: 'Match in progress',
        arena_waiting: 'Set your bet and tap the button below to start',
        arena_countdown: 'Countdown', arena_pot: 'Pot',
        arena_running: 'Wheel is spinning...', arena_winner: 'Winner',
        you_win_arena: 'You won!', you_lost_arena: 'You lost',
        new_round_soon: 'New round starting soon',
        arena_chance: 'win chance', players_count: 'players',
        arena_history_title: 'Last 10 Games History',
        arena_rule_1: 'This is a shared match — all users see the same game.',
        arena_rule_2: 'Set your bet and tap "Start Match" to join the current match.',
        arena_rule_3: 'During countdown you can raise your bet or wait for more players.',
        arena_rule_4: 'The wheel is divided by bet ratio — higher bet = larger slice = more chance to win.',
        arena_rule_5: 'The wheel spins; wherever it stops, that slice owner wins the entire pot (sum of all bets).',
        arena_rule_6: 'Winner is determined by where the wheel stops — higher bet = larger slice = more chance to win.',
        arena_rule_7: 'After the match ends, a new round starts automatically.',
        arena_rule_8: 'Minimum bet: 1 star.',
        arena_hist_round: 'Round', arena_hist_winner: 'Winner', arena_hist_pot: 'Pot',
        arena_hist_players: 'players', arena_hist_you_won: 'won', arena_hist_you_lost: 'lost',
        arena_hist_no_part: 'did not participate', arena_hist_cancelled: 'cancelled',
        // ★ Additional keys for full translation
        loader_text: 'Loading...', win_banner_label: 'Successful cashout',
        bet_amount_label: 'Amount', stars_unit: 'Stars', of_bet: 'of bet',
        win_profit_label: 'Win profit', house_reward: 'House reward',
        crash_players_title: 'Players this round', crash_exploded_at: 'Crashed at',
        rolling_status: 'Spinning...', dice_rolling: 'Rolling dice...',
        dice_sum_label: 'Sum', predict_result: 'Prediction: sum =',
        fixed_multiplier_2x: 'Fixed multiplier 2x', payout_title: 'Payout multiplier',
        fixed_payout_all: 'Fixed multiplier for all predictions',
        dice_predict_label: 'Predict sum of two dice (2 to 12):',
        dice_table_title: 'Multiplier table', spin_to_start: 'Tap spin to start',
        mines_rules_title: 'Mines Rules', ttt_rules_title: '5x5 Tic-Tac-Toe Rules',
        reward_house_percent: 'House reward', mines_rule_1: 'Board', mines_rule_2: 'hidden mines',
        mines_rule_3: 'Each safe cell = reward (2% more per stage)',
        mines_rule_4: 'Example bet 100', mines_rule_5: 'Example bet 1000',
        mines_rule_6: 'You can tap "Cash out" anytime',
        mines_rule_7: 'You lose the entire bet', mines_rule_8: 'Maximum reward',
        ttt_rule_1: 'Board', ttt_rule_2: 'in a row', ttt_rule_3: 'First player is random',
        ttt_rule_4: 'Each move has', ttt_rule_5: 'seconds', ttt_rule_6: 'entire pot',
        ttt_rule_7: 'If tied, bets are returned to both',
        rules_title: 'Game Rules', faq_title: 'FAQ',
        faq_q1: 'How to deposit?', faq_a1: 'Go to Wallet, tap "Deposit Stars", select the amount and pay the invoice. Stars are added automatically.',
        faq_q2: 'How to withdraw?', faq_a2: 'From Wallet, tap "Withdraw Stars", enter the amount and send a link to one of your Telegram posts. Admin sends stars to that link. Note: 24 hours must pass after each deposit before withdrawal is possible.',
        faq_q3: 'Why can\'t I withdraw?', faq_a3: 'Two possible reasons: 1. No deposits made: You must deposit stars at least once to enable withdrawals. 2. Recent deposit: If you recently deposited, withdrawals are temporarily locked for 24 hours.',
        faq_q4: 'What is the minimum deposit?', faq_a4: 'Minimum deposit is 5 stars and minimum withdrawal is 50 stars.',
        faq_q5: 'How does the game work?', faq_a5: 'Place a bet and tap "Cash out" before the crash to claim your profit. Higher multiplier means more profit but also more crash risk.',
        invite_note_title: 'About inviting friends',
        invite_note_1: 'For each deposit by an invited friend, 10% of the deposit is added as commission.',
        invite_note_2: 'Example: If your friend deposits 10 stars, you get 1 star commission.',
        invite_note_3: 'No limit — every time your friend deposits, you get commission.',
        tasks_done_label: 'Tasks completed', tasks_list_title: 'Tasks list',
        wagered_label: 'Wagered', rank_label: 'Your rank', rank_of: 'of all users',
        not_played_yet: 'Not played yet', wallet_shortcuts: 'Shortcuts',
        tx_history: 'View deposit and withdrawal history', payment_rules: 'Payment rules',
        min_deposit_withdraw: 'Minimum deposit and withdrawal', gift_title: 'Have a gift code?',
        gift_desc: 'Enter your gift code to add bonus Stars to your balance.',
        enter_code: 'Enter code', deposit_sheet_title: 'Deposit Stars',
        custom_amount: 'Custom amount (Stars)', withdraw_sheet_title: 'Withdraw Stars',
        your_balance: 'Your balance', amount_stars: 'Amount (Stars)', continue_btn: 'Continue',
        select_method: 'Select withdrawal method', your_post_link: 'Your post link',
        post_link_desc: 'To send stars, send a link to one of your Telegram posts.',
        submit_withdraw: 'Submit withdrawal request', back_btn: 'Back',
        rank_based_wagered: 'Your rank (by wagered amount)', top_users_title: 'Top 10 Users',
        what_is_wagered_q: 'What is wagered amount?', wagered_explain: 'The total of all your bets in games — win or lose. The more you play, the higher your rank.',
        confirm_surrender: 'Surrender?', surrender_text: 'If you surrender, the opponent wins the entire bet.',
        yes_surrender: 'Yes, I surrender', game_ended: 'Game ended',
        opponent_found: 'Opponent found! Starting game...', game_started: 'Game started!',
        room_created: 'Room created — waiting for opponent...', room_cancelled: 'Room cancelled',
        no_rooms: 'No waiting rooms available. You can create one!',
        loading_rooms: 'Loading rooms...', join_game_btn: 'Join Game',
        my_room_waiting: 'Your room is waiting for opponent', my_room_desc_1: 'You are waiting with a bet of',
        my_room_desc_2: 'stars for an opponent.', my_room_desc_3: 'As soon as an opponent is found, the game starts.',
        my_room_desc_4: 'If no opponent is found within 2 minutes, the room is automatically cancelled.',
        create_room_bet: 'Place bet and create room', waiting_for_opponent: 'Your room is waiting for opponent',
        total_game_bet: 'Total game bet', opp_name: 'Opponent', turn_label: 'Turn',
        game_over: 'Game over', you_won_ttt: 'You won!', you_lost_ttt: 'You lost',
        game_draw_ttt: 'Game tied — bets returned', stars_lost: 'stars lost',
        your_turn_msg: 'Your turn — pick an empty cell',
        waiting_opp_move: 'Waiting for opponent\'s move...', timeout_msg: 'Your time ran out — opponent won',
        // ★★★ Lottery strings (English) ★★★
        lottery_section_title: '🎟 Active Lotteries',
        lottery_loading: 'Loading lotteries...',
        lottery_view_all: 'View all lotteries and my tickets',
        lottery_title: '🎟 Lottery',
        lottery_sub: 'Buy a ticket and win the prize',
        lottery_ticket_price_label: 'Ticket price',
        lottery_ticket_format: 'Ticket number: unique 7-digit',
        lottery_active: 'Active lotteries',
        lottery_my_tickets: 'My tickets',
        lottery_no_tickets: 'You have not purchased any tickets yet',
        lottery_rules_title: 'Lottery rules',
        lottery_rule_1: 'Each ticket has a fixed price of 1 star.',
        lottery_rule_2: 'Each user receives a unique 7-digit ticket number.',
        lottery_rule_3: 'The lottery is drawn automatically at the scheduled time.',
        lottery_rule_4: 'If all tickets are sold before the scheduled time, the lottery is drawn earlier.',
        lottery_rule_5: 'The winner is selected randomly from all sold tickets.',
        lottery_rule_6: 'The prize is added directly to the winner\'s balance.',
        lottery_rule_7: 'Three ticket statuses: waiting for draw / won / did not win',
        lottery_stat_tickets: 'Tickets',
        lottery_stat_left: 'Left',
        lottery_stat_draws_in: 'Draws in',
        lottery_no_active: 'No active lotteries',
        lottery_buy_btn: 'Buy ticket',
        lottery_buy_btn_with_price: 'Buy ticket (1 star)',
        lottery_sold_out: 'Tickets are sold out',
        lottery_ticket_status_waiting: 'Waiting for draw',
        lottery_ticket_status_won: 'You won',
        lottery_ticket_status_lost: 'Did not win',
        lottery_ticket_status_cancelled: 'Cancelled',
        lottery_buy_success: 'Your ticket has been purchased successfully!',
        lottery_buy_success_sub: 'Your ticket number',
        lottery_ticket_your_number: 'Your ticket number',
        lottery_prize_label: 'Prize',
        lottery_draw_at: 'Draw time',
        lottery_tickets_sold: 'Sold',
        // ★ Game rules text
        rule_1: 'Payments and withdrawals are only via Telegram Stars (⭐).',
        rule_2: 'Minimum deposit: 5 stars | Minimum withdrawal: 50 stars.',
        rule_3: 'The system works with stars — 1:1 ratio (1 star = 1 star).',
        rule_4: 'Your balance is in "stars" and you play with stars.',
        rule_5: '⛔ Withdrawal condition: To enable withdrawals, you must deposit stars at least once. After each deposit, you must wait 24 hours before withdrawal is possible. The status and countdown are displayed on the wallet page.',
        rule_6: 'Using automatic bots or cheating will result in account suspension.',
        rule_7: 'Minimum bet in each game: 1 star.',
        rule_8: 'Admin decisions are final.',
        // ★ Mines, TTT, Arena rule texts
        mines_rule_text_1: '5x5 board (25 cells) with 5 hidden mines.',
        mines_rule_text_2: 'Each safe cell = 10% of bet as reward (2% more per stage).',
        mines_rule_text_3: 'Example bet 100: stage 1 = 10, stage 2 = 12, stage 3 = 14 stars...',
        mines_rule_text_4: 'Example bet 1000: stage 1 = 100, stage 2 = 120, stage 3 = 140 stars...',
        mines_rule_text_5: 'You can tap "Cash out" anytime and take the collected stars.',
        mines_rule_text_6: 'If you open a mine cell, you lose the entire bet.',
        mines_rule_text_7: 'If you open all 20 safe cells, you win the maximum reward (about 5.8x the bet).',
        ttt_rule_text_1: '5x5 board (25 cells).',
        ttt_rule_text_2: 'To win, you must place 4 marks in a row (horizontal, vertical, or diagonal).',
        ttt_rule_text_3: 'The first player is selected randomly.',
        ttt_rule_text_4: 'Each move has 30 seconds — otherwise the opponent wins.',
        ttt_rule_text_5: 'The winner takes the entire combined bet.',
        ttt_rule_text_6: 'In case of a tie, bets are returned to both players.',
        ttt_create_room_title: 'Place bet and create room',
        ttt_waiting_rooms: 'Rooms waiting for opponent',
        ttt_my_room_waiting: 'Your room is waiting for opponent',
        ttt_my_room_desc: 'You are waiting with a bet of',
        ttt_my_room_desc_2: 'stars for an opponent.',
        ttt_my_room_desc_3: 'As soon as an opponent is found, the game starts.',
        ttt_my_room_desc_4: 'If no opponent is found within 2 minutes, the room is automatically cancelled.',
        ttt_wager_total: 'Total game bet',
        ttt_turn: 'Turn',
        ttt_cancel_room: 'Cancel Room',
        _dir: 'ltr'
    }
};

let currentLang = 'fa';

// ★ تابع ترجمه پویا: t('key') → متن زبان فعلی
// برای استفاده در toastها، دکمه‌های تولیدشده با JS و ...
function t(key, fallback) {
    const dict = I18N[currentLang];
    if (dict && dict[key] !== undefined) return dict[key];
    return fallback !== undefined ? fallback : key;
}

function applyLang(lang) {
    currentLang = lang;
    const dict = I18N[lang];
    if (!dict) return;
    document.documentElement.setAttribute('dir', dict._dir);
    document.documentElement.setAttribute('lang', lang);
    document.querySelectorAll('[data-i18n]').forEach(function(el) {
        const key = el.getAttribute('data-i18n');
        if (dict[key] !== undefined) {
            el.innerHTML = dict[key];
        }
    });
    // ★ آپدیت عناصر با data-i18n-text (فقط textContent، بدون HTML)
    document.querySelectorAll('[data-i18n-text]').forEach(function(el) {
        const key = el.getAttribute('data-i18n-text');
        if (dict[key] !== undefined) {
            el.textContent = dict[key];
        }
    });
    // ★ آپدیت placeholder ها
    document.querySelectorAll('[data-i18n-ph]').forEach(function(el) {
        const key = el.getAttribute('data-i18n-ph');
        if (dict[key] !== undefined) {
            el.placeholder = dict[key];
        }
    });
    const lbl = document.getElementById('langCurrent');
    if (lbl) lbl.textContent = lang.toUpperCase();
    try { localStorage.setItem('starsbet_lang', lang); } catch(e) {}
    // ★ ارسال زبان انتخاب‌شده به سرور برای ذخیره دائمی
    try { if (typeof saveLangToServer === 'function') saveLangToServer(lang); } catch(e) {}
    try {
        if (typeof updateActBtn === 'function') updateActBtn();
        if (typeof updateMultBadge === 'function') updateMultBadge();
        if (typeof updateAutoBetBtn === 'function') updateAutoBetBtn();
    } catch(e) {}
    // ★ به‌روزرسانی برچسب‌های بازی‌های داینامیک
    try { if (typeof updateGameLabels === 'function') updateGameLabels(); } catch(e) {}
    // ★ به‌روزرسانی وضعیت بازی آرنا
    try { if (typeof updateArenaStatusLabel === 'function') updateArenaStatusLabel(); } catch(e) {}
}

// ★ ارسال زبان انتخاب‌شده به سرور برای ذخیره دائمی
function saveLangToServer(lang) {
    try {
        var fd = new FormData();
        fd.append('init_data', initData || '');
        if (!userId) fd.append('test_id', '123456');
        fd.append('lang', lang);
        fetch(API_URL + '?action=set_lang', { method: 'POST', body: fd });
    } catch(e) {}
}

function toggleLang() {
    const next = (currentLang === 'fa') ? 'en' : 'fa';
    applyLang(next);
    if (typeof haptic === 'function') haptic('light');
}

(function initLang() {
    let saved = 'fa';
    try { saved = localStorage.getItem('starsbet_lang') || 'fa'; } catch(e) {}
    function go() { applyLang(saved); }
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', go);
    } else {
        go();
    }
})();

</script>
    <style>
        :root {
           --bg: #000000;
--bg2: #000000;
--bg3: #0a0a0a;
            --card: #000000;
            --card-solid: #000000;
            --card-hover: #0a0a0a;
            --border: rgba(255, 255, 255, 0.08);
            --border-strong: rgba(255, 255, 255, 0.15);
            --fg: #f5f7ff;
            --fg-2: #dce5f5;
            --muted: #8794ad;
            --muted-2: #66748e;
            --accent: #2d70ff;
            --accent-2: #5590ff;
            --accent-3: #78a8ff;
            --accent-glow: rgba(45, 112, 255, 0.28);
            --accent-soft: rgba(45, 112, 255, 0.12);
            --success: #00d99b;
            --success-2: #20e8b0;
            --success-glow: rgba(0, 217, 155, 0.3);
            --gold: #ffd24a;
            --gold-2: #ffb72e;
            --gold-glow: rgba(255, 210, 74, 0.25);
            --danger: #ff4d6d;
            --danger-2: #ff6b85;
            --danger-glow: rgba(255, 77, 109, 0.3);
            --purple: #a78bfa;
            --safe-b: env(safe-area-inset-bottom, 0px);
            --safe-t: env(safe-area-inset-top, 0px);
            --radius-xl: 28px;
            --radius-lg: 22px;
            --radius-md: 16px;
            --radius-sm: 12px;
            --radius-xs: 9px;
            --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
            --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
            --ease-smooth: cubic-bezier(0.4, 0, 0.2, 1);
        }

        * { margin: 0; padding: 0; box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
        html, body {
            font-family: 'Vazirmatn', sans-serif;
            background: var(--bg);
            color: var(--fg);
            overflow: hidden;
            height: 100vh; height: 100dvh;
            -webkit-font-smoothing: antialiased;
            text-rendering: optimizeLegibility;
        }
        button { font-family: inherit; }
        input { font-family: inherit; }

        /* ====== لودر ====== */
        #loader {
            position: fixed; inset: 0; z-index: 9999;
            background: #000000;
            display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px;
            transition: opacity .55s var(--ease-smooth);
        }
        #loader.hide { opacity: 0; pointer-events: none; }
        .loader-orb {
            width: 64px; height: 64px; border-radius: 50%;
            background: radial-gradient(circle at 30% 30%, var(--accent-3), var(--accent) 60%, transparent 80%);
            position: relative;
            animation: loaderPulse 2s ease-in-out infinite;
            filter: drop-shadow(0 0 24px var(--accent-glow));
        }
        .loader-orb::before {
            content: ''; position: absolute; inset: -6px;
            border-radius: 50%; border: 2px solid transparent;
            border-top-color: var(--accent-3); border-bottom-color: var(--accent);
            animation: loaderSpin 1.4s linear infinite;
        }
        .loader-orb::after {
            content: ''; position: absolute; inset: 6px;
            border-radius: 50%; border: 1.5px solid transparent;
            border-left-color: var(--gold); border-right-color: var(--gold-2);
            animation: loaderSpin 2s linear infinite reverse;
            opacity: 0.6;
        }
        @keyframes loaderPulse {
            0%, 100% { transform: scale(1); filter: drop-shadow(0 0 24px var(--accent-glow)); }
            50% { transform: scale(1.08); filter: drop-shadow(0 0 36px var(--accent-glow)); }
        }
        @keyframes loaderSpin {
            0% { transform: rotate(0); }
            100% { transform: rotate(360deg); }
        }
        .loader-brand {
            font-size: 24px; font-weight: 900; letter-spacing: 1.5px;
            background: linear-gradient(135deg, var(--accent-3), var(--gold));
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        .loader-bar {
            width: 130px; height: 3px; background: rgba(255,255,255,0.08);
            border-radius: 4px; overflow: hidden; position: relative;
        }
        .loader-bar::after {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(90deg, transparent, var(--accent-3), transparent);
            animation: loaderBar 1.6s ease-in-out infinite;
        }
        @keyframes loaderBar {
            0% { transform: translateX(-100%); }
            100% { transform: translateX(100%); }
        }
        #loader p { color: var(--muted); font-size: 12px; letter-spacing: 1px; }

        /* ====== پس‌زمینه لایه‌ای ====== */
        .bg-layer {
            position: fixed; inset: 0; z-index: 0; pointer-events: none;
            background: #000000;
        }
        .bg-grid {
            position: fixed; inset: 0; z-index: 0; pointer-events: none; opacity: 0.18;
            background-image: radial-gradient(rgba(255,255,255,0.15) 1px, transparent 1.5px);
            background-size: 48px 48px;
            mask-image: linear-gradient(#000, transparent 90%);
            -webkit-mask-image: linear-gradient(#000, transparent 90%);
        }
        .bg-orb {
            position: fixed; border-radius: 50%; filter: blur(60px);
            z-index: 0; pointer-events: none; opacity: 0.35;
        }
        .bg-orb.o1 { width: 240px; height: 240px; background: var(--accent); top: -80px; right: -60px; animation: orbFloat 14s ease-in-out infinite; }
        .bg-orb.o2 { width: 200px; height: 200px; background: var(--gold); bottom: -60px; left: -40px; animation: orbFloat 18s ease-in-out infinite reverse; }
        @keyframes orbFloat {
            0%, 100% { transform: translate(0, 0) scale(1); }
            50% { transform: translate(20px, 30px) scale(1.1); }
        }

        /* ====== اپ ====== */
        #app {
            position: relative; z-index: 1;
            display: flex; flex-direction: column;
            height: 100vh; height: 100dvh;
          background: #000000;
            opacity: 0; transition: opacity .5s var(--ease-out);
            padding-bottom: var(--safe-b);
        }
        #app.show { opacity: 1; }

        /* ====== نوار بالا ====== */
        .top-bar {
            flex-shrink: 0;
            display: flex; align-items: center; justify-content: space-between;
            padding: calc(12px + var(--safe-t)) 18px 12px;
            background: #000000;
            backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
            position: relative; z-index: 10;
            border-bottom: 1px solid var(--border);
        }
        .logo { display: flex; align-items: center; gap: 11px; cursor: pointer; }
        .logo-icon {
            width: 38px; height: 38px; border-radius: 50%;
            background: linear-gradient(145deg, #1a1a1a, #000000);
            border: 1px solid rgba(255,255,255,0.08);
            display: flex; align-items: center; justify-content: center;
            box-shadow: 0 4px 16px rgba(0,0,0,0.5);
            transition: transform .3s var(--ease-spring);
        }
        .logo:active .logo-icon { transform: scale(0.9); }
        .logo-icon i { color: #fff; font-size: 17px; }
        .logo-text { display: flex; flex-direction: column; line-height: 1; }
        .logo-text .name { font-size: 17px; font-weight: 800; color: #fff; letter-spacing: 0; }
        .logo-text .sub { font-size: 9px; color: var(--muted); margin-top: 3px; letter-spacing: 1.5px; font-weight: 500; }
        .top-right { display: flex; align-items: center; gap: 8px; }
        .bal-chip {
            display: flex; align-items: center; gap: 8px;
            background: #0a0a0a; border: 1px solid rgba(255,255,255,0.08);
            border-radius: 28px; padding: 9px 15px;
            cursor: pointer; transition: transform .2s var(--ease-spring);
            position: relative; overflow: hidden;
        }
        .bal-chip:active { transform: scale(0.94); }
        .bal-chip::after {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent, rgba(45,112,255,0.08), transparent);
            transform: translateX(-100%); transition: transform .8s;
        }
        .bal-chip:active::after { transform: translateX(100%); }
        .bal-chip i { color: var(--gold); font-size: 15px; }
        .bal-chip .amt { color: #fff; font-size: 15px; font-weight: 800; font-feature-settings: 'tnum'; transition: color .3s; }
        .bal-chip .amt.g { color: var(--success); }
        .bal-chip .amt.r { color: var(--danger); }
        .bal-chip .unit { color: var(--muted); font-size: 10px; font-weight: 500; }
        .icon-btn {
            width: 38px; height: 38px; border-radius: 50%;
            background: #0a0a0a; border: 1px solid rgba(255,255,255,0.08);
            color: #fff; cursor: pointer;
            display: flex; align-items: center; justify-content: center;
            transition: transform .2s var(--ease-spring), background .2s;
            font-size: 15px;
        }
        .icon-btn:active { transform: scale(0.88); background: rgba(45, 112, 255, 0.25); }
        .lang-btn {
            width: 38px; height: 38px; border-radius: 50%;
            background: #0a0a0a; border: 1px solid rgba(255,255,255,0.08);
            color: #fff; cursor: pointer;
            display: flex; align-items: center; justify-content: center;
            transition: transform .2s var(--ease-spring), background .2s;
            font-size: 13px; font-weight: 800; letter-spacing: 0.5px;
            font-family: inherit;
        }
        .lang-btn:active { transform: scale(0.88); background: rgba(45, 112, 255, 0.25); }
        .lang-btn .lang-current { font-size: 12px; font-weight: 800; }
        /* LTR mode adjustments */
        html[dir="ltr"] .rps-arena { direction: ltr; }
        html[dir="ltr"] .hist-row, html[dir="ltr"] .rps-history { direction: ltr; }
        html[dir="ltr"] .back-btn i { transform: rotate(180deg); }
        html[dir="ltr"] .game-card-arrow { transform: rotate(180deg); }
        html[dir="ltr"] .mr-arrow { transform: rotate(180deg); }
        html[dir="ltr"] .nav-item .fa-chevron-left { transform: rotate(180deg); }
        html[dir="ltr"] .ref-link { direction: ltr; }

        /* ====== محتوای صفحه‌ها ====== */
        .views-wrap {
            flex: 1; min-height: 0; position: relative; overflow: hidden;
        }
        .view {
            position: absolute; inset: 0;
            display: flex; flex-direction: column;
            overflow-y: auto; overflow-x: hidden;
            -webkit-overflow-scrolling: touch;
            scrollbar-width: none;
            opacity: 0; pointer-events: none;
            transform: translateY(12px) scale(0.985);
            transition: opacity .45s var(--ease-smooth), transform .45s var(--ease-smooth);
            padding: 14px 16px 16px;
        }
        .view::-webkit-scrollbar { display: none; }
        .view.active {
            opacity: 1; pointer-events: auto;
            transform: translateY(0) scale(1);
        }
        .view.exit-left { transform: translateY(-12px) scale(0.985); }

        /* ★ مهم: جلوگیری از فشرده شدن عناصر بازی در viewport‌های کوچک
           چون view از display:flex استفاده می‌کند، فرزندان به طور پیش‌فرض
           flex-shrink:1 دارند و در ارتفاع کم جمع می‌شوند. این قانون
           flex-shrink:0 را برای همه فرزندان مستقیم view‌ها تنظیم می‌کند
           تا محتوا به جای فشرده شدن، اسکرول شود. */
        .view > * { flex-shrink: 0; }

        /* ====== عنوان صفحه ====== */
        .page-head {
            display: flex; align-items: center; gap: 12px;
            margin-bottom: 16px; padding: 4px 2px;
        }
        .page-head .back-btn {
            width: 36px; height: 36px; border-radius: 50%;
            background: var(--card); border: 1px solid var(--border);
            color: var(--fg); cursor: pointer;
            display: flex; align-items: center; justify-content: center;
            font-size: 14px; transition: transform .2s var(--ease-spring);
            flex-shrink: 0;
        }
        .page-head .back-btn:active { transform: scale(0.88); }
        .page-head .ph-title { font-size: 20px; font-weight: 800; color: #fff; }
        .page-head .ph-sub { font-size: 12px; color: var(--muted); margin-top: 2px; }

        /* ====== کارت ====== */
        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 16px;
            backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            margin-bottom: 12px;
        }
        .card-title {
            font-size: 13px; font-weight: 700; color: var(--fg-2);
            margin-bottom: 12px; display: flex; align-items: center; gap: 8px;
        }
        .card-title i { color: var(--accent-3); font-size: 14px; }

        /* ====== ردیف‌های آماری ====== */
        .stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
        .stat-box {
            background: rgba(10, 10, 10, 0.85);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            padding: 14px 12px;
            text-align: center;
        }
        .stat-box .sb-icon {
            width: 36px; height: 36px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            margin: 0 auto 8px; font-size: 15px;
        }
        .stat-box .sb-icon.green { background: rgba(0, 217, 155, 0.12); color: var(--success); }
        .stat-box .sb-icon.red { background: rgba(255, 77, 109, 0.12); color: var(--danger); }
        .stat-box .sb-icon.blue { background: var(--accent-soft); color: var(--accent-3); }
        .stat-box .sb-icon.gold { background: rgba(255, 210, 74, 0.12); color: var(--gold); }
        .stat-box .sb-val { font-size: 18px; font-weight: 800; color: #fff; font-feature-settings: 'tnum'; }
        .stat-box .sb-label { font-size: 10px; color: var(--muted); margin-top: 3px; font-weight: 500; }

        /* ====== دکمه‌ها ====== */
        .btn {
            width: 100%; border: none; cursor: pointer;
            border-radius: var(--radius-md); padding: 14px;
            font-size: 15px; font-weight: 700;
            display: flex; align-items: center; justify-content: center; gap: 8px;
            transition: transform .15s var(--ease-spring), filter .2s, box-shadow .2s;
            position: relative; overflow: hidden;
            -webkit-touch-callout: none; user-select: none; touch-action: manipulation;
        }
        .btn:active { transform: scale(0.97); }
        .btn-primary {
            background: linear-gradient(135deg, var(--accent), var(--accent-2));
            color: #fff;
            box-shadow: 0 8px 22px var(--accent-glow);
        }
        .btn-primary::before {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.18) 50%, transparent 70%);
            background-size: 200% 200%;
            animation: shimmer 3s ease-in-out infinite;
            pointer-events: none;
        }
        @keyframes shimmer {
            0%, 100% { background-position: 200% 0; }
            50% { background-position: -100% 0; }
        }
        .btn-success {
            background: linear-gradient(135deg, var(--success), var(--success-2));
            color: #021a14;
            box-shadow: 0 8px 22px var(--success-glow);
        }
        .btn-gold {
            background: linear-gradient(135deg, var(--gold-2), var(--gold));
            color: #1a1100;
            box-shadow: 0 8px 22px var(--gold-glow);
        }
        .btn-ghost {
            background: rgba(10, 10, 10, 0.85);
            color: var(--fg);
            border: 1px solid var(--border-strong);
        }
        .btn-danger {
            background: linear-gradient(135deg, var(--danger), var(--danger-2));
            color: #fff;
            box-shadow: 0 8px 22px var(--danger-glow);
        }
        .btn.disabled { opacity: 0.4; pointer-events: none; filter: grayscale(0.4); }

        /* ====== ورودی ====== */
        .input-wrap { position: relative; }
        .input {
            width: 100%;
            background: rgba(0, 0, 0, 0.6);
            border: 1px solid var(--border-strong);
            border-radius: var(--radius-md);
            padding: 14px 16px;
            color: var(--fg); font-size: 17px; font-weight: 700;
            text-align: center; outline: none;
            transition: border-color .2s, box-shadow .2s;
            font-feature-settings: 'tnum';
        }
        .input:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 4px var(--accent-soft);
        }
        .input::placeholder { color: var(--muted-2); font-weight: 500; }

        /* ====== صفحه بازی ====== */
        .game-view { padding: 8px 12px 12px; }
        .hist-row {
            display: flex; gap: 6px; overflow-x: auto;
            padding: 3px 4px; margin-top: 3px;
            scrollbar-width: none; direction: ltr;
            min-height: 30px;
        }
        .hist-row::-webkit-scrollbar { display: none; }
        .hist-chip {
            flex-shrink: 0; padding: 5px 12px; border-radius: 20px;
            background: #1a1a1a; color: #aab5c9;
            font-size: 11.5px; font-weight: 800; font-feature-settings: 'tnum';
            animation: chipIn .5s var(--ease-smooth);
        }
        .hist-chip.g { background: rgba(0, 217, 155, 0.15); color: var(--success); }
        .hist-chip.g.hl { background: #fff; color: #101827; box-shadow: 0 0 14px rgba(255,255,255,0.2); }
        .hist-chip.r { background: rgba(255, 77, 109, 0.12); color: var(--danger-2); }
        @keyframes chipIn {
            0% { transform: scale(0.7) translateX(15px); opacity: 0; }
            100% { transform: scale(1) translateX(0); opacity: 1; }
        }

        .mult-box {
            text-align: center; padding: 2px 0 1px;
            display: flex; align-items: center; justify-content: center; gap: 8px;
            position: relative; z-index: 2;
        }
        .mult-badge {
            padding: 4px 9px; border-radius: 18px;
            font-size: 9.5px; font-weight: 700; letter-spacing: 0.5px;
            background: #1a1a1a; color: var(--muted);
            transition: all .3s;
        }
        .mult-badge.run { background: var(--accent-soft); color: var(--accent-3); }
        .mult-badge.crash { background: rgba(255, 77, 109, 0.16); color: var(--danger-2); }
        .mult {
            font-size: 24px; font-weight: 900; letter-spacing: -1px;
            color: #dce6f8; line-height: 1;
            font-feature-settings: 'tnum';
            transition: color .35s var(--ease-smooth);
        }
        .mult.run { color: #fff; text-shadow: 0 0 22px rgba(45,112,255,0.55); animation: multBreath 2.4s ease-in-out infinite; }
        @keyframes multBreath {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.025); }
        }
        .mult.crash { color: var(--danger-2); animation: crashShake .55s cubic-bezier(0.36, 0.07, 0.19, 0.97); }
        @keyframes crashShake {
            0%, 100% { transform: translateX(0); }
            15% { transform: translateX(-4px); }
            30% { transform: translateX(4px); }
            45% { transform: translateX(-2.5px); }
            60% { transform: translateX(2.5px); }
            75% { transform: translateX(-1px); }
            90% { transform: translateX(1px); }
        }
        .mult .x { font-size: 12px; font-weight: 600; opacity: 0.7; }
        .status-line { font-size: 10px; color: var(--muted); text-align: center; margin-top: 1px; min-height: 14px; font-weight: 500; }

        .chart-wrap {
            flex: 1; min-height: 120px;
            position: relative;
            display: flex; align-items: center; justify-content: center;
            overflow: hidden;
            margin: 4px 0;
            border-radius: var(--radius-lg);
            background:
                radial-gradient(ellipse at 50% 55%, rgba(45,112,255,0.10), transparent 60%),
                #000000;
        }
        .chart-glow-orb {
            position: absolute; left: 50%; top: 50%;
            transform: translate(-50%, -50%);
            width: 180px; height: 180px; border-radius: 50%;
            background: radial-gradient(circle, rgba(45,112,255,0.18), rgba(45,112,255,0.04) 50%, transparent 75%);
            filter: blur(12px);
            animation: glowOrbPulse 4s ease-in-out infinite;
            pointer-events: none; z-index: 1;
        }
        .chart-glow-orb.run {
            background: radial-gradient(circle, rgba(0,217,155,0.2), rgba(0,217,155,0.05) 50%, transparent 75%);
        }
        .chart-glow-orb.crash {
            background: radial-gradient(circle, rgba(255,77,109,0.22), rgba(255,77,109,0.05) 50%, transparent 75%);
        }
        @keyframes glowOrbPulse {
            0%, 100% { transform: translate(-50%, -50%) scale(0.92); opacity: 0.65; }
            50% { transform: translate(-50%, -50%) scale(1.08); opacity: 1; }
        }
        .chart-particles {
            position: absolute; inset: 0; opacity: 0.4;
            background-image:
                radial-gradient(circle at 30% 40%, #fff 0 1px, transparent 2px),
                radial-gradient(circle at 60% 70%, #fff 0 1px, transparent 2px),
                radial-gradient(circle at 80% 30%, #fff 0 1px, transparent 2px),
                radial-gradient(circle at 20% 75%, #fff 0 1px, transparent 2px),
                radial-gradient(circle at 45% 25%, #fff 0 1px, transparent 2px);
            animation: particlesTwinkle 5s ease-in-out infinite;
            pointer-events: none; z-index: 0;
        }
        @keyframes particlesTwinkle {
            0%, 100% { opacity: 0.3; }
            50% { opacity: 0.55; }
        }
        #chartCanvas { width: 100%; height: 100%; display: block; position: absolute; inset: 0; z-index: 2; transform: translateZ(0); will-change: transform; }

        /* ★ موشک کارتونی — در حالت running پرواز می‌کند */
        .crash-rocket {
            position: absolute;
            left: 50%; bottom: 8px;
            width: 90px; height: 95px;
            transform: translateX(-50%) translateY(0);
            transition: transform 0.15s ease-out, opacity 0.3s;
            z-index: 4;
            pointer-events: none;
            opacity: 0;
        }
        .crash-rocket svg { width: 100%; height: 100%; filter: drop-shadow(0 4px 8px rgba(0,0,0,0.4)); }
        /* وقتی chart در حالت running است، موشک نمایش داده می‌شود و بالا می‌رود */
        .chart-wrap.is-running .crash-rocket {
            opacity: 1;
            animation: rocketRumble 0.13s linear infinite alternate;
        }
        .chart-wrap.is-crashed .crash-rocket {
            opacity: 0.2;
            transform: translateX(-50%) translateY(40px) rotate(-25deg);
            transition: transform 0.5s ease-in, opacity 0.4s;
        }
        @keyframes rocketRumble {
            from { transform: translateX(calc(-50% - 1px), 1px) rotate(-0.5deg); }
            to { transform: translateX(calc(-50% + 1px), -1px) rotate(0.5deg); }
        }
        /* شعله موشک */
        .rocket-flame {
            transform-origin: 120px 196px;
            animation: rocketFlame 0.28s ease-in-out infinite alternate;
        }
        .chart-wrap.is-running .rocket-flame { animation-duration: 0.16s; }
        .chart-wrap.is-running.is-high .rocket-flame { animation-duration: 0.09s; }
        @keyframes rocketFlame {
            from { transform: scaleY(0.72); }
            to { transform: scaleY(1.16); }
        }

        .exp-ov { position: absolute; inset: 0; z-index: 5; display: none; align-items: center; justify-content: center; pointer-events: none; }
        .exp-ov.on { display: flex; animation: expOvFade .9s ease-out forwards; }
        @keyframes expOvFade {
            0% { opacity: 1; }
            100% { opacity: 0; }
        }
        .exp-ring { position: absolute; width: 8px; height: 8px; border: 2px solid var(--danger); border-radius: 50%; animation: ering 1s ease-out forwards; box-shadow: 0 0 24px var(--danger-glow); }
        @keyframes ering { 0% { transform: scale(1); opacity: 0.85; } 100% { transform: scale(38); opacity: 0; } }
        .exp-flash { position: absolute; inset: 0; background: radial-gradient(circle, rgba(255,77,109,0.35), transparent 65%); animation: eflash .65s ease-out forwards; }
        @keyframes eflash { 0% { opacity: 1; } 100% { opacity: 0; } }

        .countdown-bar { height: 3px; background: #1a1a1a; flex-shrink: 0; overflow: hidden; border-radius: 3px; margin: 3px 4px 4px; }
        .countdown-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent-3)); box-shadow: 0 0 9px var(--accent-glow); border-radius: 3px; transition: width .05s linear; }

        .bet-section {
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg) var(--radius-lg) 0 0;
            padding: 8px 12px 6px;
            box-shadow: 0 -6px 25px rgba(0,0,0,0.18);
        }
        .bet-label { font-size: 10px; color: var(--muted); margin-bottom: 4px; display: flex; align-items: center; gap: 5px; font-weight: 600; }
        .bet-label i { color: var(--accent-3); font-size: 10px; }
        .bet-label b { color: var(--accent-3); font-weight: 700; }
        .bet-input-wrap { position: relative; margin-bottom: 4px; }
        .bet-input {
            width: 100%; background: rgba(0, 0, 0, 0.6);
            border: 1px solid var(--border-strong); border-radius: 12px;
            padding: 7px 12px; color: #fff; font-size: 15px; font-weight: 800;
            text-align: center; outline: none; transition: all .2s;
            font-feature-settings: 'tnum';
        }
        .bet-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
        .bet-input.locked { opacity: 0.45; pointer-events: none; filter: grayscale(0.4); }
        .quick-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-bottom: 4px; }
        .qbtn {
            background: #161616; border: 1px solid rgba(132,158,201,0.08);
            border-radius: 10px; color: var(--fg-2);
            padding: 6px 2px; font-size: 11px; font-weight: 700; cursor: pointer;
            transition: all .15s var(--ease-spring);
            font-feature-settings: 'tnum';
        }
        .qbtn:active { background: var(--accent); border-color: var(--accent-2); color: #fff; transform: scale(0.94); }
        .qbtn.locked { opacity: 0.35; pointer-events: none; filter: grayscale(0.4); }
        .hd-row { display: grid; grid-template-columns: 1fr 1fr 1.4fr; gap: 4px; margin-bottom: 4px; }
        .hdbtn {
            background: #161616; border: 1px solid rgba(132,158,201,0.08);
            border-radius: 10px; color: var(--fg-2);
            padding: 6px; font-size: 11px; font-weight: 700; cursor: pointer;
            display: flex; align-items: center; justify-content: center; gap: 4px;
            transition: all .15s var(--ease-spring);
        }
        .hdbtn i { color: var(--accent-3); }
        .hdbtn:active { background: var(--accent); color: #fff; transform: scale(0.94); }
        .hdbtn.locked { opacity: 0.35; pointer-events: none; filter: grayscale(0.4); }
        .autobet-row { display: flex; gap: 4px; }
        .autobet-btn {
            flex: 1; background: #161616; border: 1px solid rgba(132,158,201,0.08);
            border-radius: 10px; color: var(--muted);
            padding: 6px; font-size: 11px; font-weight: 700; cursor: pointer;
            display: flex; align-items: center; justify-content: center; gap: 4px;
            transition: all .2s;
        }
        .autobet-btn.on {
            background: var(--accent-soft); border-color: var(--accent); color: var(--accent-3);
            box-shadow: 0 0 15px var(--accent-glow);
        }
        .autobet-btn.on i { animation: botPulse 1.5s ease-in-out infinite; }
        @keyframes botPulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.15); } }

        .bottom-action { flex-shrink: 0; padding: 4px 12px 4px; }
        .act-btn {
            width: 100%; min-height: 42px; padding: 8px;
            border: none; border-radius: var(--radius-md);
            font-size: 14px; font-weight: 800; cursor: pointer;
            transition: transform .15s var(--ease-spring);
            position: relative; overflow: hidden;
            font-feature-settings: 'tnum';
            -webkit-touch-callout: none; user-select: none; touch-action: manipulation;
        }
        .act-btn.bet {
            background: linear-gradient(135deg, var(--accent), var(--accent-2));
            color: #fff; box-shadow: 0 8px 22px var(--accent-glow);
        }
        .act-btn.bet::before {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.2) 50%, transparent 70%);
            background-size: 200% 200%;
            animation: shimmer 3s ease-in-out infinite;
            pointer-events: none;
        }
        .act-btn.cashout {
            background: linear-gradient(135deg, var(--success), var(--success-2));
            color: #021a14;
            box-shadow: 0 8px 24px var(--success-glow);
            animation: pcash 1s ease-in-out infinite;
        }
        @keyframes pcash {
            0%, 100% { box-shadow: 0 8px 24px var(--success-glow); }
            50% { box-shadow: 0 12px 36px rgba(0,217,155,0.5); }
        }
        .act-btn.cashout::before {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.25) 50%, transparent 70%);
            background-size: 200% 200%;
            animation: shimmer 1.5s ease-in-out infinite;
            pointer-events: none;
        }
        .act-btn.dis { background: #1c1c1c; color: var(--muted); box-shadow: none; cursor: default; }
        .act-btn:active { transform: scale(0.97); }
        .act-btn .lbl { position: relative; z-index: 1; display: block; pointer-events: none; }
        .act-btn .sub { font-size: 9.5px; font-weight: 500; opacity: 0.85; display: block; margin-top: 1px; position: relative; z-index: 1; pointer-events: none; }

        /* ====== صفحه کیف پول ====== */
        .wallet-hero {
            text-align: center; padding: 26px 16px 22px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border); border-radius: var(--radius-xl);
            margin-bottom: 14px; position: relative;
        }
        .wallet-hero::before {
            content: ''; position: absolute; top: -40px; left: -40px;
            width: 140px; height: 140px; border-radius: 50%;
            background: radial-gradient(circle, var(--accent-glow), transparent 70%);
            filter: blur(20px); pointer-events: none; z-index: 0;
        }
        .wallet-hero .wh-icon {
            width: 64px; height: 64px; border-radius: 50%;
            background: linear-gradient(135deg, var(--accent-soft), rgba(255,210,74,0.08));
            border: 1px solid var(--accent-soft);
            display: flex; align-items: center; justify-content: center;
            margin: 0 auto 12px; font-size: 26px; color: var(--gold);
            box-shadow: 0 0 24px var(--gold-glow);
            position: relative; z-index: 1;
        }
        .wallet-hero .wh-label { font-size: 12px; color: var(--muted); margin-bottom: 4px; position: relative; z-index: 1; }
        .wallet-hero .wh-amount { font-size: 34px; font-weight: 900; color: #fff; font-feature-settings: 'tnum'; position: relative; z-index: 1; letter-spacing: -1px; line-height: 1.15; }
        .wallet-hero .wh-eq { font-size: 11px; color: var(--muted); margin-top: 6px; position: relative; z-index: 1; }
        .wallet-hero .wh-eq b { color: var(--gold); }

        .wallet-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
        .wallet-actions .btn { padding: 14px 8px; font-size: 14px; }

        .dep-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }
        .dep-chip {
            background: rgba(10, 10, 10, 0.85); border: 1px solid var(--border-strong);
            border-radius: var(--radius-md); padding: 14px 8px;
            cursor: pointer; text-align: center;
            transition: all .2s var(--ease-spring);
        }
        .dep-chip:active { transform: scale(0.94); }
        .dep-chip.sel { border-color: var(--accent); background: var(--accent-soft); box-shadow: 0 0 14px var(--accent-glow); }
        .dep-chip .dc-star { font-size: 18px; margin-bottom: 4px; }
        .dep-chip .dc-amt { font-size: 15px; font-weight: 800; color: #fff; }
        .dep-chip .dc-pts { font-size: 10px; color: var(--muted); margin-top: 2px; }

        .rate-info {
            display: flex; align-items: center; justify-content: center; gap: 8px;
            padding: 10px; background: rgba(45, 112, 255, 0.06);
            border: 1px dashed var(--border-strong); border-radius: var(--radius-md);
            margin-bottom: 12px; font-size: 12px; color: var(--muted);
        }
        .rate-info b { color: var(--accent-3); }
        .rate-info i { color: var(--gold); }

        .info-row {
            display: flex; align-items: center; gap: 10px;
            padding: 12px; background: rgba(10, 10, 10, 0.7);
            border-radius: var(--radius-md); margin-bottom: 8px;
            transition: background .2s;
        }
        .info-row .ir-icon {
            width: 36px; height: 36px; border-radius: 10px;
            background: var(--accent-soft); color: var(--accent-3);
            display: flex; align-items: center; justify-content: center; font-size: 14px;
            flex-shrink: 0;
        }
        .info-row .ir-body { flex: 1; min-width: 0; }
        .info-row .ir-title { font-size: 13px; font-weight: 700; color: #fff; }
        .info-row .ir-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
        .info-row .ir-val { font-size: 14px; font-weight: 800; color: var(--accent-3); font-feature-settings: 'tnum'; }

        /* ====== صفحه حساب کاربری ====== */
        .profile-head {
            text-align: center; padding: 22px 16px 18px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border); border-radius: var(--radius-xl);
            margin-bottom: 14px; position: relative;
        }
        .profile-head::after {
            content: ''; position: absolute; bottom: -50px; right: -30px;
            width: 130px; height: 130px; border-radius: 50%;
            background: radial-gradient(circle, var(--gold-glow), transparent 70%);
            filter: blur(20px); pointer-events: none; z-index: 0;
        }
        .profile-avatar {
            width: 72px; height: 72px; border-radius: 50%;
            background: linear-gradient(135deg, var(--accent), var(--accent-2));
            display: flex; align-items: center; justify-content: center;
            margin: 0 auto 12px; font-size: 28px; color: #fff; font-weight: 900;
            border: 3px solid rgba(255,255,255,0.1);
            box-shadow: 0 0 30px var(--accent-glow);
            position: relative; z-index: 1;
        }
        .profile-name { font-size: 18px; font-weight: 800; color: #fff; position: relative; z-index: 1; }
        .profile-username { font-size: 12px; color: var(--muted); margin-top: 3px; position: relative; z-index: 1; }
        .profile-id-chip {
            display: inline-flex; align-items: center; gap: 6px;
            margin-top: 10px; padding: 5px 12px;
            background: rgba(10, 10, 10, 0.85); border-radius: 20px;
            font-size: 11px; color: var(--muted); position: relative; z-index: 1;
        }
        .profile-id-chip code { color: var(--fg-2); font-weight: 700; }

        .menu-row {
            display: flex; align-items: center; gap: 12px;
            padding: 14px; background: var(--card);
            border: 1px solid var(--border); border-radius: var(--radius-md);
            margin-bottom: 8px; cursor: pointer;
            transition: all .2s var(--ease-smooth);
        }
        .menu-row:active { transform: scale(0.98); background: var(--card-hover); }
        .menu-row .mr-icon {
            width: 40px; height: 40px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center; font-size: 16px;
            flex-shrink: 0;
        }
        .menu-row .mr-icon.blue { background: var(--accent-soft); color: var(--accent-3); }
        .menu-row .mr-icon.gold { background: rgba(255,210,74,0.12); color: var(--gold); }
        .menu-row .mr-icon.green { background: rgba(0,217,155,0.12); color: var(--success); }
        .menu-row .mr-icon.purple { background: rgba(167,139,250,0.12); color: var(--purple); }
        .menu-row .mr-icon.red { background: rgba(255,77,109,0.12); color: var(--danger-2); }
        .menu-row .mr-body { flex: 1; }
        .menu-row .mr-title { font-size: 14px; font-weight: 700; color: #fff; }
        .menu-row .mr-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
        .menu-row .mr-arrow { color: var(--muted-2); font-size: 12px; }

        /* ====== تراکنش‌ها ====== */
        .tx-item {
            display: flex; align-items: center; gap: 12px;
            padding: 12px; background: rgba(10, 10, 10, 0.7);
            border-radius: var(--radius-md); margin-bottom: 8px;
            border: 1px solid var(--border);
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        @keyframes txIn { 0% { opacity: 0; transform: translateY(10px); } 100% { opacity: 1; transform: translateY(0); } }
        .tx-item .tx-icon {
            width: 38px; height: 38px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            font-size: 15px; flex-shrink: 0;
        }
        .tx-item .tx-icon.win { background: rgba(0,217,155,0.12); color: var(--success); }
        .tx-item .tx-icon.loss { background: rgba(255,77,109,0.12); color: var(--danger-2); }
        .tx-item .tx-icon.dep { background: rgba(255,210,74,0.12); color: var(--gold); }
        .tx-item .tx-icon.wd { background: var(--accent-soft); color: var(--accent-3); }
        .tx-item .tx-body { flex: 1; min-width: 0; }
        .tx-item .tx-title { font-size: 13px; font-weight: 700; color: #fff; }
        .tx-item .tx-date { font-size: 10px; color: var(--muted); margin-top: 2px; }
        .tx-item .tx-amount { font-size: 14px; font-weight: 800; font-feature-settings: 'tnum'; }
        .tx-item .tx-amount.pos { color: var(--success); }
        .tx-item .tx-amount.neg { color: var(--danger-2); }
        .tx-status {
            display: inline-block; padding: 2px 8px; border-radius: 10px;
            font-size: 9px; font-weight: 700; margin-top: 4px;
        }
        .tx-status.pending { background: rgba(255,210,74,0.15); color: var(--gold); }
        .tx-status.approved { background: rgba(0,217,155,0.15); color: var(--success); }
        .tx-status.rejected { background: rgba(255,77,109,0.15); color: var(--danger-2); }

        /* دلیل رد در تراکنش */
        .tx-reject-reason {
            margin-top: 6px; padding: 8px 10px;
            background: rgba(255,77,109,0.07);
            border: 1px solid rgba(255,77,109,0.2);
            border-radius: 10px;
            font-size: 11px; color: var(--danger-2); line-height: 1.5;
        }
        .tx-reject-reason b { color: var(--danger); font-weight: 800; }

        /* بنر قفل ۲۴ ساعته برداشت */
        .withdraw-lock-banner {
            display: none;
            margin: 12px 0 14px;
            padding: 14px 16px;
            background: linear-gradient(135deg, rgba(255,210,74,0.10), rgba(255,180,46,0.05));
            border: 1px solid rgba(255,210,74,0.30);
            border-radius: var(--radius-md);
            text-align: center;
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .withdraw-lock-banner.show { display: block; }
        .withdraw-lock-banner .wlb-icon {
            font-size: 22px; color: var(--gold); margin-bottom: 6px;
            filter: drop-shadow(0 0 12px var(--gold-glow));
        }
        .withdraw-lock-banner .wlb-title {
            font-size: 13px; font-weight: 800; color: var(--gold); margin-bottom: 4px;
        }
        .withdraw-lock-banner .wlb-text {
            font-size: 11px; color: var(--muted); line-height: 1.6;
        }
        .withdraw-lock-banner .wlb-countdown {
            margin-top: 8px;
            font-size: 16px; font-weight: 900; color: var(--gold);
            font-feature-settings: 'tnum';
            text-shadow: 0 0 14px var(--gold-glow);
            letter-spacing: 0.5px;
        }
        /* در حالت قفل، دکمه برداشت را کم‌رنگ کن */
        .wallet-actions .btn.btn-gold.locked {
            opacity: 0.45; pointer-events: none; filter: grayscale(0.5);
        }

        .empty-state {
            text-align: center; padding: 40px 20px;
            color: var(--muted);
        }
        .empty-state i { font-size: 42px; opacity: 0.4; margin-bottom: 12px; display: block; }
        .empty-state p { font-size: 13px; }

        /* ====== صفحه دعوت ====== */
        .invite-hero {
            text-align: center; padding: 26px 16px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border); border-radius: var(--radius-xl);
            margin-bottom: 14px; position: relative;
        }
        .invite-hero::before {
            content: ''; position: absolute; top: -60px; right: -60px;
            width: 180px; height: 180px; border-radius: 50%;
            background: radial-gradient(circle, rgba(167,139,250,0.25), transparent 70%);
            filter: blur(30px); pointer-events: none; z-index: 0;
        }
        .invite-hero .ih-icon {
            font-size: 48px; margin-bottom: 12px;
            filter: drop-shadow(0 0 16px rgba(167,139,250,0.5));
            position: relative; z-index: 1;
        }
        .invite-hero .ih-title { font-size: 18px; font-weight: 800; color: #fff; margin-bottom: 6px; position: relative; z-index: 1; }
        .invite-hero .ih-desc { font-size: 12px; color: var(--muted); line-height: 1.6; position: relative; z-index: 1; }
        .ref-card {
            background: rgba(10, 10, 10, 0.85); border: 1px dashed var(--border-strong);
            border-radius: var(--radius-md); padding: 12px 14px;
            display: flex; align-items: center; gap: 10px; margin-bottom: 10px;
        }
        .ref-card .ref-link { flex: 1; font-size: 12px; color: var(--fg-2); font-weight: 600; word-break: break-all; direction: ltr; }
        .copy-btn {
            background: var(--accent-soft); border: 1px solid var(--accent);
            color: var(--accent-3); border-radius: 10px; padding: 8px 12px;
            font-size: 12px; font-weight: 700; cursor: pointer;
            transition: transform .15s var(--ease-spring);
            flex-shrink: 0;
        }
        .copy-btn:active { transform: scale(0.9); }

        .reward-box {
            display: flex; align-items: center; gap: 12px;
            padding: 14px; background: rgba(0,217,155,0.06);
            border: 1px solid rgba(0,217,155,0.15); border-radius: var(--radius-md);
            margin-bottom: 8px;
        }
        .reward-box .rb-icon {
            width: 40px; height: 40px; border-radius: 50%;
            background: rgba(0,217,155,0.15); color: var(--success);
            display: flex; align-items: center; justify-content: center; font-size: 16px;
            flex-shrink: 0;
        }
        .reward-box .rb-body { flex: 1; }
        .reward-box .rb-title { font-size: 13px; font-weight: 700; color: #fff; }
        .reward-box .rb-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
        .reward-box .rb-val { font-size: 16px; font-weight: 900; color: var(--success); font-feature-settings: 'tnum'; }

        /* ====== صفحه پشتیبانی ====== */
        .support-card {
            text-align: center; padding: 30px 16px 20px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border); border-radius: var(--radius-xl);
            margin-bottom: 14px;
        }
        .support-card .sc-icon {
            width: 72px; height: 72px; border-radius: 50%;
            background: linear-gradient(135deg, var(--accent-soft), rgba(45,112,255,0.04));
            border: 1px solid var(--accent-soft);
            display: flex; align-items: center; justify-content: center;
            margin: 0 auto 14px; font-size: 28px; color: var(--accent-3);
            box-shadow: 0 0 28px var(--accent-glow);
        }
        .support-card .sc-title { font-size: 18px; font-weight: 800; color: #fff; margin-bottom: 6px; }
        .support-card .sc-desc { font-size: 12px; color: var(--muted); line-height: 1.6; }

        .faq-item {
            background: var(--card); border: 1px solid var(--border);
            border-radius: var(--radius-md); margin-bottom: 8px; overflow: hidden;
        }
        .faq-q {
            padding: 14px; display: flex; align-items: center; justify-content: space-between;
            cursor: pointer; font-size: 13px; font-weight: 700; color: #fff;
        }
        .faq-q i { color: var(--muted); transition: transform .3s; font-size: 11px; }
        .faq-item.open .faq-q i { transform: rotate(180deg); }
        .faq-a {
            max-height: 0; overflow: hidden;
            transition: max-height .3s var(--ease-smooth);
            font-size: 12px; color: var(--muted); line-height: 1.7;
        }
        .faq-item.open .faq-a { max-height: 200px; }
        .faq-a-inner { padding: 0 14px 14px; }

        /* ====== قوانین ====== */
        .rule-item {
            display: flex; gap: 12px; padding: 14px;
            background: rgba(10, 10, 10, 0.7); border-radius: var(--radius-md);
            margin-bottom: 8px;
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .rule-item .rl-num {
            width: 28px; height: 28px; border-radius: 50%;
            background: var(--accent-soft); color: var(--accent-3);
            display: flex; align-items: center; justify-content: center;
            font-size: 13px; font-weight: 800; flex-shrink: 0;
        }
        .rule-item .rl-body { font-size: 12.5px; color: var(--fg-2); line-height: 1.7; }
        .rule-item .rl-body b { color: var(--gold); }

        /* ====== بنر برداشت ====== */
        .win-banner {
            position: absolute; top: 45%; left: 50%;
            transform: translate(-50%, -50%); z-index: 6;
            pointer-events: none; opacity: 0;
            text-align: center;
        }
        .win-banner.on { animation: winPop 1.3s cubic-bezier(0.22, 1, 0.36, 1); }
        @keyframes winPop {
            0% { transform: translate(-50%, -50%) scale(0.5); opacity: 0; }
            18% { transform: translate(-50%, -50%) scale(1.12); opacity: 1; }
            65% { transform: translate(-50%, -50%) scale(1); opacity: 1; }
            100% { transform: translate(-50%, -55%) scale(0.95); opacity: 0; }
        }
        .win-banner .win-amount { font-size: 34px; font-weight: 900; color: var(--success); text-shadow: 0 0 30px var(--success-glow); font-feature-settings: 'tnum'; }
        .win-banner .win-label { font-size: 11px; color: var(--success); letter-spacing: 2px; font-weight: 700; margin-top: 4px; }

        /* ====== توست ====== */
        .toast-c {
            position: fixed; top: max(14px, env(safe-area-inset-top, 14px)); left: 50%;
            transform: translateX(-50%); z-index: 9000;
            display: flex; flex-direction: column; gap: 8px; align-items: center;
            width: 90%; max-width: 380px; pointer-events: none;
        }
        .toast {
            padding: 12px 18px; border-radius: 14px;
            font-size: 13px; font-weight: 700; text-align: center;
            animation: tin .45s var(--ease-smooth), tout .35s ease-in 2.5s forwards;
            box-shadow: 0 8px 32px rgba(0,0,0,0.5);
            backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
            width: 100%; line-height: 1.5; pointer-events: auto;
        }
        .toast.suc { background: linear-gradient(135deg, rgba(0,217,155,0.25), rgba(0,217,155,0.1)); color: var(--success); border: 1px solid rgba(0,217,155,0.4); }
        .toast.err { background: linear-gradient(135deg, rgba(255,77,109,0.25), rgba(255,77,109,0.1)); color: var(--danger-2); border: 1px solid rgba(255,77,109,0.4); }
        .toast.inf { background: linear-gradient(135deg, rgba(45,112,255,0.25), rgba(45,112,255,0.1)); color: var(--accent-3); border: 1px solid rgba(45,112,255,0.4); }
        .toast.gold { background: linear-gradient(135deg, rgba(255,210,74,0.25), rgba(255,210,74,0.1)); color: var(--gold); border: 1px solid rgba(255,210,74,0.4); }
        @keyframes tin { 0% { transform: translateY(-30px) scale(0.92); opacity: 0; } 100% { transform: translateY(0) scale(1); opacity: 1; } }
        @keyframes tout { to { opacity: 0; transform: translateY(-15px) scale(0.95); } }

        /* ====== مودال ====== */
        .modal-bg {
            position: fixed; inset: 0; z-index: 8000;
            background: rgba(0, 0, 0, 0.75);
            backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
            display: flex; align-items: center; justify-content: center;
            padding: 24px; opacity: 0; pointer-events: none;
            transition: opacity .25s var(--ease-smooth);
        }
        .modal-bg.on { opacity: 1; pointer-events: auto; }
        .modal {
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border-strong);
            border-radius: var(--radius-xl);
            padding: 24px 20px 18px; width: 100%; max-width: 340px;
            text-align: center;
            transform: scale(0.9) translateY(20px);
            transition: transform .4s var(--ease-smooth);
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
        }
        .modal-bg.on .modal { transform: scale(1) translateY(0); }
        .modal-icon {
            width: 60px; height: 60px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            margin: 0 auto 14px; font-size: 24px;
        }
        .modal-icon.suc { background: rgba(0,217,155,0.15); color: var(--success); }
        .modal-icon.err { background: rgba(255,77,109,0.15); color: var(--danger-2); }
        .modal-icon.warn { background: rgba(255,210,74,0.15); color: var(--gold); }
        .modal-title { font-size: 17px; font-weight: 800; color: #fff; margin-bottom: 8px; }
        .modal-text { font-size: 13px; color: var(--muted); line-height: 1.6; margin-bottom: 18px; }
        .modal-actions { display: flex; gap: 8px; }
        .modal-actions .btn { padding: 12px; font-size: 14px; }

        /* ====== شیت پایین (منو) ====== */
        .sheet-bg {
            position: fixed; inset: 0; z-index: 7500;
            background: rgba(0, 0, 0, 0.65);
            backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
            opacity: 0; pointer-events: none;
            transition: opacity .3s var(--ease-smooth);
        }
        .sheet-bg.on { opacity: 1; pointer-events: auto; }
        .sheet {
            position: fixed; bottom: 0; left: 0; right: 0; z-index: 7501;
            background: linear-gradient(180deg, #0a0a0a, #000000);
            border-radius: var(--radius-xl) var(--radius-xl) 0 0;
            padding: 20px 16px calc(20px + var(--safe-b));
            transform: translateY(100%);
            transition: transform .45s var(--ease-smooth);
            border-top: 1px solid var(--border-strong);
            box-shadow: 0 -10px 40px rgba(0,0,0,0.3);
            max-height: 70vh; overflow-y: auto;
            scrollbar-width: none;
        }
        .sheet::-webkit-scrollbar { display: none; }
        .sheet-bg.on + .sheet, .sheet.show { transform: translateY(0); }
        .sheet-handle {
            width: 40px; height: 4px; background: var(--muted-2);
            border-radius: 4px; margin: 0 auto 16px;
        }
        .sheet-title { font-size: 16px; font-weight: 800; color: #fff; margin-bottom: 16px; text-align: center; }

        /* ====== نوار پایین ====== */
        .bottom-nav {
            flex-shrink: 0;
            display: grid; grid-template-columns: repeat(4, 1fr);
            margin: 0 14px 6px; padding: 5px 4px;
            border: 1px solid var(--border); border-radius: 24px;
            background: #000000;
            box-shadow: 0 8px 30px rgba(0,0,0,0.2);
            backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
            gap: 2px;
            width: calc(100% - 28px);
            max-width: 520px;
            box-sizing: border-box;
        }
        /* ★ نوار پایین ۵ آیتمی */
        .bottom-nav.bottom-nav-5 {
            grid-template-columns: repeat(5, 1fr);
            padding: 4px 3px;
            gap: 1px;
        }
        .bottom-nav-5 .nav-item {
            padding: 4px 1px;
            font-size: 9px;
        }
        .bottom-nav-5 .nav-item i { font-size: 14px; }
        .bottom-nav-5 .nav-item span { font-size: 9px; }
        .nav-item {
            min-width: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
            gap: 2px; padding: 4px 2px; border-radius: 18px;
            color: var(--muted); font-size: 10px; font-weight: 700; cursor: pointer;
            transition: all .25s var(--ease-spring);
            position: relative;
            white-space: nowrap; overflow: hidden;
            text-overflow: ellipsis;
        }
        .nav-item span { 
            display: block; max-width: 100%; 
            overflow: hidden; text-overflow: ellipsis; 
            white-space: nowrap;
        }
        .nav-item i { font-size: 16px; transition: transform .25s var(--ease-spring); }
        .nav-item:active i { transform: scale(0.85); }
        .nav-item.active {
            background: linear-gradient(135deg, var(--accent), var(--accent-2));
            color: #fff;
            box-shadow: 0 4px 14px var(--accent-glow);
        }
        .nav-item.active i { transform: scale(1.05); }
        .nav-badge {
            position: absolute; top: 3px; right: calc(50% - 15px);
            width: 7px; height: 7px; border-radius: 50%;
            background: var(--danger); border: 2px solid #182944;
        }

        /* ====== اسکلتون لودر ====== */
        .skeleton {
            background: linear-gradient(90deg, rgba(255,255,255,0.04) 25%, rgba(255,255,255,0.08) 50%, rgba(255,255,255,0.04) 75%);
            background-size: 200% 100%;
            animation: skel 1.4s ease-in-out infinite;
            border-radius: 8px;
        }
        @keyframes skel { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
        .skel-line { height: 14px; margin-bottom: 8px; }
        .skel-line.w70 { width: 70%; }
        .skel-line.w50 { width: 50%; }
        .skel-line.w90 { width: 90%; }

        /* ====== انیمیشن ورود کارت‌ها ====== */
        .stagger > * {
            animation: staggerIn .55s var(--ease-smooth) backwards;
        }
        .stagger > *:nth-child(1) { animation-delay: 0.06s; }
        .stagger > *:nth-child(2) { animation-delay: 0.12s; }
        .stagger > *:nth-child(3) { animation-delay: 0.18s; }
        .stagger > *:nth-child(4) { animation-delay: 0.24s; }
        .stagger > *:nth-child(5) { animation-delay: 0.3s; }
        .stagger > *:nth-child(6) { animation-delay: 0.36s; }
        .stagger > *:nth-child(7) { animation-delay: 0.42s; }
        .stagger > *:nth-child(8) { animation-delay: 0.48s; }
        @keyframes staggerIn {
            0% { opacity: 0; transform: translateY(14px); }
            100% { opacity: 1; transform: translateY(0); }
        }

        /* ====== انیمیشن شمارش ====== */
        .count-up { display: inline-block; }

        /* ====== ریسپانسیو ====== */
        @media (max-height: 700px) {
            .top-bar { padding-top: calc(8px + var(--safe-t)); padding-bottom: 8px; }
            .logo-icon { width: 34px; height: 34px; }
            .logo-text .name { font-size: 15px; }
            .bal-chip { padding: 7px 13px; }
            .bottom-nav { padding: 4px 4px; margin-bottom: 4px; }
            .nav-item { padding: 3px 2px; }
            .nav-item i { font-size: 14px; }
            .nav-item { font-size: 9.5px; }
        }
        /* ====== ریسپانسیو موبایل (عرض کم) ====== */
        @media (max-width: 380px) {
            .bottom-nav { 
                margin: 0 8px 4px; 
                padding: 4px 2px;
                border-radius: 20px;
                width: calc(100% - 16px);
            }
            .nav-item { 
                padding: 4px 1px; 
                gap: 2px; 
                border-radius: 16px;
            }
            .nav-item i { font-size: 14px; }
            .nav-item span { font-size: 9px; }
            .nav-badge { top: 2px; right: calc(50% - 12px); width: 6px; height: 6px; }
        }
        @media (max-width: 340px) {
            .bottom-nav { 
                margin: 0 6px 4px; 
                padding: 3px 2px;
                border-radius: 18px;
                width: calc(100% - 12px);
            }
            .nav-item { 
                padding: 3px 1px; 
                gap: 2px;
            }
            .nav-item i { font-size: 13px; }
            .nav-item span { font-size: 8.5px; }
        }
        /* ====== لندسکیپ و ارتفاع کم ====== */
        @media (max-height: 580px) and (orientation: landscape) {
            .bottom-nav { 
                margin: 0 14px 3px;
                padding: 2px 4px;
            }
            .nav-item { padding: 2px 2px; gap: 1px; }
            .nav-item i { font-size: 12px; }
            .nav-item span { font-size: 8.5px; }
        }
        .view { padding-bottom: 24px; }
        .game-view { padding-bottom: 12px; }
        /* صفحه RPS فشرده‌تر برای جا شدن در موبایل */
        #view-rps { padding: 10px 12px 20px; }
        /* صفحه اسلات */
        #view-slot { padding: 10px 12px 20px; }

        /* ====== صفحه دوز ۵×۵ ====== */
        .ttt-board {
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 6px;
            padding: 14px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            margin-bottom: 12px;
            position: relative;
            overflow: hidden;
        }
        .ttt-board::before {
            content: '';
            position: absolute; top: -50px; left: 50%;
            transform: translateX(-50%);
            width: 200px; height: 200px; border-radius: 50%;
            background: radial-gradient(circle, rgba(255,180,46,0.15), transparent 70%);
            filter: blur(28px); pointer-events: none;
        }
        .ttt-cell {
            aspect-ratio: 1;
            background: linear-gradient(145deg, #0d0d0d, #000000);
            border: 1px solid var(--border-strong);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 26px;
            font-weight: 900;
            cursor: pointer;
            transition: transform .15s var(--ease-spring), background .2s, border-color .2s;
            user-select: none;
            -webkit-tap-highlight-color: transparent;
            position: relative;
            overflow: hidden;
            z-index: 1;
        }
        .ttt-cell::before {
            content: '';
            position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.08) 50%, transparent 70%);
            transform: translateX(-100%);
            transition: transform .5s;
            pointer-events: none;
        }
        .ttt-cell:not(.taken):not(.disabled):active::before {
            transform: translateX(100%);
        }
        .ttt-cell:not(.taken):not(.disabled):active {
            transform: scale(0.92);
            background: linear-gradient(145deg, #1a1a1a, #0a0a0a);
        }
        .ttt-cell.taken {
            cursor: default;
            animation: tttCellPop .35s var(--ease-spring);
        }
        @keyframes tttCellPop {
            0%   { transform: scale(0.5); opacity: 0.4; }
            60%  { transform: scale(1.1); opacity: 1; }
            100% { transform: scale(1); opacity: 1; }
        }
        .ttt-cell.player1 {
            background: linear-gradient(145deg, rgba(45,112,255,0.20), rgba(45,112,255,0.06));
            border-color: rgba(45,112,255,0.5);
            color: var(--accent-3);
            box-shadow: inset 0 0 14px rgba(45,112,255,0.15);
        }
        .ttt-cell.player2 {
            background: linear-gradient(145deg, rgba(255,77,109,0.20), rgba(255,77,109,0.06));
            border-color: rgba(255,77,109,0.5);
            color: var(--danger-2);
            box-shadow: inset 0 0 14px rgba(255,77,109,0.15);
        }
        .ttt-cell.winning {
            animation: tttWinPulse 0.8s ease-in-out infinite;
            border-color: var(--success) !important;
            box-shadow: 0 0 18px var(--success-glow), inset 0 0 14px rgba(0,217,155,0.25) !important;
        }
        @keyframes tttWinPulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
      .ttt-cell.disabled:not(.taken) {
    pointer-events: none;
    opacity: 0.7;
}
/* خانه‌های پر شده هرگز disabled نمی‌شوند */
.ttt-cell.taken.disabled {
    opacity: 1;
    pointer-events: none;
}
        /* آیتم لیست اتاق */
        .ttt-room-item {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 12px;
            background: rgba(10,10,10,0.8);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            transition: background .2s, transform .15s var(--ease-spring);
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .ttt-room-item:active {
            transform: scale(0.98);
            background: rgba(45,112,255,0.12);
        }
        .ttt-room-item .tri-icon {
            width: 38px; height: 38px; border-radius: 12px;
            background: var(--accent-soft); color: var(--accent-3);
            display: flex; align-items: center; justify-content: center; font-size: 15px;
            flex-shrink: 0;
        }
        .ttt-room-item .tri-body { flex: 1; min-width: 0; }
        .ttt-room-item .tri-title { font-size: 13px; font-weight: 700; color: #fff; }
        .ttt-room-item .tri-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
        .ttt-room-item .tri-join {
            background: linear-gradient(135deg, var(--success), var(--success-2));
            color: #021a14;
            border: none; border-radius: 10px;
            padding: 8px 14px;
            font-size: 12px; font-weight: 800;
            cursor: pointer; flex-shrink: 0;
            box-shadow: 0 4px 12px var(--success-glow);
            transition: transform .15s var(--ease-spring);
        }
        .ttt-room-item .tri-join:active { transform: scale(0.92); }
        /* آیتم برترین‌ها */
        .lb-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px;
            background: rgba(10,10,10,0.8);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            transition: background .2s;
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .lb-item.me {
            background: rgba(255,210,74,0.10);
            border-color: rgba(255,210,74,0.3);
        }
        .lb-item .lbi-rank {
            width: 38px; height: 38px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            font-size: 15px; font-weight: 900; flex-shrink: 0;
            background: rgba(10,10,10,0.95); color: var(--muted);
        }
        .lb-item .lbi-rank.gold { background: linear-gradient(135deg, var(--gold-2), var(--gold)); color: #1a1100; box-shadow: 0 0 14px var(--gold-glow); }
        .lb-item .lbi-rank.silver { background: linear-gradient(135deg, #c0c8d4, #e4eaf2); color: #1a1a1a; }
        .lb-item .lbi-rank.bronze { background: linear-gradient(135deg, #c87f4a, #a86637); color: #fff; }
        .lb-item .lbi-body { flex: 1; min-width: 0; }
        .lb-item .lbi-name { font-size: 13px; font-weight: 700; color: #fff; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .lb-item .lbi-id { font-size: 10px; color: var(--muted); margin-top: 2px; }
        .lb-item .lbi-amount { font-size: 13px; font-weight: 800; color: var(--gold); font-feature-settings: 'tnum'; flex-shrink: 0; }
        /* آیتم تسک */
        .task-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 14px;
            background: rgba(10,10,10,0.8);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            transition: background .2s;
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .task-item.completed {
            background: rgba(0,217,155,0.08);
            border-color: rgba(0,217,155,0.25);
        }
        .task-item .tki-icon {
            width: 42px; height: 42px; border-radius: 12px;
            background: var(--accent-soft); color: var(--accent-3);
            display: flex; align-items: center; justify-content: center; font-size: 17px;
            flex-shrink: 0;
        }
        .task-item.completed .tki-icon {
            background: rgba(0,217,155,0.15); color: var(--success);
        }
        .task-item .tki-body { flex: 1; min-width: 0; }
        .task-item .tki-title { font-size: 13px; font-weight: 700; color: #fff; }
        .task-item .tki-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
        .task-item .tki-reward { font-size: 13px; font-weight: 800; color: var(--gold); font-feature-settings: 'tnum'; flex-shrink: 0; }
        .task-item .tki-btn {
            background: linear-gradient(135deg, var(--success), var(--success-2));
            color: #021a14;
            border: none; border-radius: 10px;
            padding: 8px 14px;
            font-size: 12px; font-weight: 800;
            cursor: pointer; flex-shrink: 0;
            box-shadow: 0 4px 12px var(--success-glow);
            transition: transform .15s var(--ease-spring);
        }
        .task-item .tki-btn:active { transform: scale(0.92); }
        .task-item.completed .tki-btn { display: none; }
        /* شبکه کارت‌های حساب کاربری */
        .account-grid {
            display: grid;
            grid-template-columns: 1fr;
            gap: 8px;
            margin-top: 4px;
        }
        .account-tile {
            display: flex;
            flex-direction: row;
            align-items: center;
            gap: 14px;
            padding: 14px 16px;
            background: #0a0a0a;
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            cursor: pointer;
            transition: transform .15s var(--ease-spring), border-color .2s;
            position: relative; overflow: hidden;
            text-align: left;
        }
        .account-tile:active { transform: scale(0.95); }
        .account-tile::before {
            content: '';
            position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.06) 50%, transparent 70%);
            transform: translateX(-100%); transition: transform .8s;
            pointer-events: none;
        }
        .account-tile:active::before { transform: translateX(100%); }
        .account-tile .at-icon {
            width: 44px; height: 44px; border-radius: 14px;
            display: flex; align-items: center; justify-content: center; font-size: 18px;
        }
        .account-tile .at-icon.blue   { background: var(--accent-soft); color: var(--accent-3); }
        .account-tile .at-icon.gold   { background: rgba(255,210,74,0.12); color: var(--gold); }
        .account-tile .at-icon.green  { background: rgba(0,217,155,0.12); color: var(--success); }
        .account-tile .at-icon.purple { background: rgba(167,139,250,0.12); color: var(--purple); }
        .account-tile .at-icon.red    { background: rgba(255,77,109,0.12); color: var(--danger-2); }
        .account-tile .at-label {
            font-size: 14px; font-weight: 700; color: var(--fg-2);
            text-align: left; line-height: 1.4; flex: 1;
        }
        .account-tile .at-icon {
            width: 44px; height: 44px; border-radius: 12px;
            flex-shrink: 0;
        }
        .account-tile::after {
            content: '\f054';
            font-family: 'Font Awesome 6 Free';
            font-weight: 900;
            color: var(--muted-2);
            font-size: 12px;
            flex-shrink: 0;
        }
        @media (max-width: 380px) {
            .ttt-board { padding: 10px; gap: 4px; }
            .ttt-cell { border-radius: 8px; font-size: 22px; }
            .account-tile { padding: 12px 14px; gap: 12px; }
            .account-tile .at-icon { width: 40px; height: 40px; }
            .account-tile .at-label { font-size: 13px; }
        }

        /* ====== صفحه اسلات ماشین ====== */
        .slot-machine {
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            padding: 18px 12px;
            margin-bottom: 14px;
            position: relative;
            overflow: hidden;
        }
        .slot-machine::before {
            content: ''; position: absolute; top: -60px; left: 50%;
            transform: translateX(-50%);
            width: 220px; height: 220px; border-radius: 50%;
            background: radial-gradient(circle, rgba(255,210,74,0.18), transparent 70%);
            filter: blur(30px); pointer-events: none;
            transition: background .4s;
        }
        .slot-machine.spinning::before {
            background: radial-gradient(circle, rgba(45,112,255,0.28), transparent 70%);
        }
        .slot-machine.win::before {
            background: radial-gradient(circle, rgba(0,217,155,0.30), transparent 70%);
        }
        .slot-reels {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 8px;
            position: relative;
            z-index: 1;
        }
        .slot-reel {
            background: linear-gradient(180deg, #050505, #000000);
            border: 2px solid rgba(255,210,74,0.3);
            border-radius: 14px;
            height: 140px;
            overflow: hidden;
            position: relative;
            box-shadow: inset 0 4px 12px rgba(0,0,0,0.5), 0 0 14px rgba(255,210,74,0.15);
            transition: border-color .3s, box-shadow .3s;
        }
        .slot-strip {
            display: flex;
            flex-direction: column;
            will-change: transform;
        }
        .slot-symbol {
            height: 40px;
            line-height: 40px;
            text-align: center;
            font-size: 28px;
            flex-shrink: 0;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .slot-symbol svg {
            width: 28px;
            height: 28px;
            display: block;
        }
        /* خط پرداخت (payline) */
        .slot-payline {
            position: absolute;
            left: 0; right: 0;
            top: 50%;
            transform: translateY(-50%);
            height: 2px;
            background: linear-gradient(90deg, transparent, var(--gold), transparent);
            pointer-events: none;
            z-index: 5;
            box-shadow: 0 0 12px var(--gold-glow);
            opacity: 0.7;
        }
        .slot-payline::before, .slot-payline::after {
            content: '◆';
            color: var(--gold);
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            font-size: 10px;
            text-shadow: 0 0 6px var(--gold-glow);
        }
        .slot-payline::before { left: -2px; }
        .slot-payline::after { right: -2px; }
        /* حالت برنده - هایلایت گردونه */
        .slot-reel.winning {
            border-color: var(--success);
            box-shadow: inset 0 4px 12px rgba(0,0,0,0.5), 0 0 24px var(--success-glow);
            animation: slotWinPulse 0.6s ease-in-out infinite;
        }
        @keyframes slotWinPulse {
            0%, 100% { box-shadow: inset 0 4px 12px rgba(0,0,0,0.5), 0 0 18px var(--success-glow); }
            50% { box-shadow: inset 0 4px 12px rgba(0,0,0,0.5), 0 0 36px var(--success-glow); }
        }
        /* وضعیت بازی */
        .slot-status {
            text-align: center;
            font-size: 17px;
            font-weight: 800;
            color: var(--fg-2);
            margin: 14px 0 12px;
            min-height: 28px;
            line-height: 1.4;
            transition: all .3s;
        }
        .slot-status.win {
            color: var(--success);
            text-shadow: 0 0 14px var(--success-glow);
        }
        .slot-status.loss { color: var(--muted); }
        .slot-status .sub {
            display: block; font-size: 12px; font-weight: 600;
            color: var(--muted); margin-top: 4px; text-shadow: none;
        }
        .slot-status.win .sub { color: var(--success); }
        /* دکمه چرخش */
        .slot-spin-btn {
            width: 100%;
            min-height: 54px;
            background: linear-gradient(135deg, var(--gold-2), var(--gold));
            color: #1a1100;
            border: none;
            border-radius: var(--radius-md);
            font-size: 17px;
            font-weight: 900;
            cursor: pointer;
            box-shadow: 0 8px 22px var(--gold-glow);
            transition: transform .15s var(--ease-spring), opacity .2s;
            position: relative;
            overflow: hidden;
            display: flex; align-items: center; justify-content: center; gap: 8px;
            font-family: inherit;
            -webkit-touch-callout: none; user-select: none; touch-action: manipulation;
        }
        .slot-spin-btn:active { transform: scale(0.97); }
        .slot-spin-btn.spinning {
            opacity: 0.5;
            pointer-events: none;
            filter: grayscale(0.5);
        }
        .slot-spin-btn::before {
            content: '';
            position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.25) 50%, transparent 70%);
            background-size: 200% 200%;
            animation: shimmer 3s ease-in-out infinite;
            pointer-events: none;
        }
        .slot-spin-btn i {
            font-size: 18px;
            position: relative; z-index: 1;
        }
        .slot-spin-btn.spinning i {
            animation: slotSpinIcon 0.8s linear infinite;
        }
        @keyframes slotSpinIcon {
            0% { transform: rotate(0); }
            100% { transform: rotate(360deg); }
        }
        .slot-spin-btn span {
            position: relative; z-index: 1;
        }
        /* جدول جوایز */
        .slot-paytable {
            background: rgba(10, 10, 10, 0.7);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            padding: 12px;
            margin-top: 14px;
        }
        .slot-paytable-title {
            font-size: 12px;
            font-weight: 700;
            color: var(--fg-2);
            margin-bottom: 10px;
            text-align: center;
            display: flex; align-items: center; justify-content: center; gap: 6px;
        }
        .slot-paytable-title i { color: var(--gold); font-size: 13px; }
        .slot-paytable-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 6px;
        }
        .slot-paytable-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 10px;
            background: rgba(10, 10, 10, 0.85);
            border-radius: 8px;
            font-size: 11px;
            border: 1px solid var(--border);
        }
        .slot-paytable-symbols {
            display: flex;
            align-items: center;
            gap: 2px;
        }
        .slot-paytable-symbols svg {
            width: 16px;
            height: 16px;
            display: block;
        }
        .slot-paytable-multi {
            color: var(--gold);
            font-weight: 800;
            font-feature-settings: 'tnum';
            font-size: 12px;
        }
        /* ریسپانسیو اسلات */
        @media (max-width: 380px) {
            .slot-machine { padding: 14px 8px; }
            .slot-reel { height: 125px; }
            .slot-symbol { height: 36px; line-height: 36px; }
            .slot-symbol svg { width: 24px; height: 24px; }
            .slot-paytable-grid { grid-template-columns: 1fr; }
            .slot-status { font-size: 15px; min-height: 24px; }
            .slot-spin-btn { min-height: 48px; font-size: 15px; }
        }
        @media (max-width: 340px) {
            .slot-reel { height: 112px; }
            .slot-symbol { height: 32px; line-height: 32px; }
            .slot-symbol svg { width: 22px; height: 22px; }
        }
        @media (max-height: 600px) and (orientation: landscape) {
            .slot-machine { padding: 10px; margin-bottom: 8px; }
            .slot-reel { height: 112px; }
            .slot-symbol { height: 32px; line-height: 32px; }
            .slot-symbol svg { width: 22px; height: 22px; }
            .slot-status { font-size: 14px; margin: 8px 0 6px; min-height: 22px; }
            .slot-spin-btn { min-height: 44px; font-size: 14px; }
        }

        /* ====== صفحه مین‌یاب (Mines) ====== */
        .mines-grid {
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 7px;
            margin-bottom: 14px;
            padding: 14px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            position: relative;
            overflow: hidden;
        }
        .mines-grid::before {
            content: ''; position: absolute; top: -50px; left: 50%;
            transform: translateX(-50%);
            width: 200px; height: 200px; border-radius: 50%;
            background: radial-gradient(circle, rgba(255,77,109,0.10), transparent 70%);
            filter: blur(28px); pointer-events: none;
            transition: background .4s;
        }
        .mines-grid.win::before {
            background: radial-gradient(circle, rgba(0,217,155,0.30), transparent 70%);
        }
        .mines-grid.loss::before {
            background: radial-gradient(circle, rgba(255,77,109,0.32), transparent 70%);
        }
        .mines-cell {
            aspect-ratio: 1;
            background: linear-gradient(145deg, #0d0d0d, #000000);
            border: 1px solid var(--border-strong);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            cursor: pointer;
            transition: transform .15s var(--ease-spring), background .2s, border-color .2s;
            user-select: none;
            -webkit-tap-highlight-color: transparent;
            position: relative;
            overflow: hidden;
        }
        .mines-cell::before {
            content: '';
            position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.08) 50%, transparent 70%);
            transform: translateX(-100%);
            transition: transform .5s;
            pointer-events: none;
        }
        .mines-cell:not(.revealed):active::before {
            transform: translateX(100%);
        }
        .mines-cell:not(.revealed):active {
            transform: scale(0.92);
            background: linear-gradient(145deg, #1a1a1a, #0a0a0a);
        }
        .mines-cell.revealed {
            cursor: default;
            animation: cellReveal .35s var(--ease-spring);
        }
        @keyframes cellReveal {
            0%   { transform: scale(0.7) rotateY(180deg); opacity: 0.5; }
            60%  { transform: scale(1.08) rotateY(0deg); opacity: 1; }
            100% { transform: scale(1) rotateY(0deg); opacity: 1; }
        }
        .mines-cell.revealed.safe {
            background: linear-gradient(145deg, rgba(0,217,155,0.18), rgba(0,217,155,0.06));
            border-color: rgba(0,217,155,0.45);
            box-shadow: inset 0 0 12px rgba(0,217,155,0.10);
        }
        .mines-cell.revealed.mine {
            background: linear-gradient(145deg, rgba(255,77,109,0.28), rgba(255,77,109,0.10));
            border-color: rgba(255,77,109,0.55);
            box-shadow: inset 0 0 14px rgba(255,77,109,0.15);
            animation: cellReveal .35s var(--ease-spring), mineShake .5s cubic-bezier(0.36, 0.07, 0.19, 0.97);
        }
        @keyframes mineShake {
            0%, 100% { transform: scale(1) translateX(0); }
            15% { transform: scale(1.05) translateX(-3px); }
            30% { transform: scale(1.05) translateX(3px); }
            45% { transform: scale(1.05) translateX(-2px); }
            60% { transform: scale(1.05) translateX(2px); }
            75% { transform: scale(1.03) translateX(-1px); }
            90% { transform: scale(1.03) translateX(1px); }
        }
        .mines-cell.revealed.mine-exploded {
            background: linear-gradient(145deg, rgba(255,77,109,0.55), rgba(255,77,109,0.25));
            border-color: var(--danger);
            box-shadow: 0 0 22px var(--danger-glow), inset 0 0 18px rgba(255,77,109,0.3);
        }
        .mines-cell.disabled {
            pointer-events: none;
        }
        .mines-cell.locked {
            opacity: 0.55;
            filter: grayscale(0.3);
            pointer-events: none;
        }
        .mines-cell .cell-icon {
            font-size: 22px;
            line-height: 1;
            position: relative;
            z-index: 1;
        }
        .mines-cell.revealed.safe .cell-icon {
            color: var(--success);
            filter: drop-shadow(0 0 8px rgba(0,217,155,0.5));
        }
        .mines-cell.revealed.mine .cell-icon,
        .mines-cell.revealed.mine-exploded .cell-icon {
            color: var(--danger);
            filter: drop-shadow(0 0 8px rgba(255,77,109,0.6));
        }
        .mines-cell .cell-reward {
            position: absolute;
            bottom: 2px; left: 0; right: 0;
            font-size: 8px;
            font-weight: 800;
            color: var(--success);
            text-align: center;
            line-height: 1;
            font-feature-settings: 'tnum';
            pointer-events: none;
        }
        /* اطلاعات مرحله و برداشت */
        .mines-info {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 6px;
            margin-bottom: 12px;
        }
        .mines-info-box {
            background: rgba(10, 10, 10, 0.85);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            padding: 10px 8px;
            text-align: center;
        }
        .mines-info-box .mib-label {
            font-size: 10px;
            color: var(--muted);
            margin-bottom: 4px;
            font-weight: 600;
        }
        .mines-info-box .mib-value {
            font-size: 16px;
            font-weight: 800;
            color: #fff;
            font-feature-settings: 'tnum';
            line-height: 1.1;
        }
        .mines-info-box.highlight .mib-value {
            color: var(--success);
            text-shadow: 0 0 12px var(--success-glow);
        }
        .mines-info-box.danger .mib-value {
            color: var(--danger-2);
        }
        /* وضعیت بازی */
        .mines-status {
            text-align: center;
            font-size: 16px;
            font-weight: 800;
            color: var(--fg-2);
            margin: 10px 0 12px;
            min-height: 24px;
            transition: all .3s;
            line-height: 1.4;
        }
        .mines-status.win {
            color: var(--success);
            text-shadow: 0 0 14px var(--success-glow);
        }
        .mines-status.loss {
            color: var(--danger-2);
            text-shadow: 0 0 14px var(--danger-glow);
        }
        .mines-status .sub {
            display: block; font-size: 12px; font-weight: 500;
            color: var(--muted); margin-top: 4px; text-shadow: none;
        }
        .mines-status.win .sub { color: var(--success); }
        .mines-status.loss .sub { color: var(--danger-2); }
        /* دکمه‌های اکشن مخصوص مین‌یاب */
        .mines-actions {
            display: flex;
            gap: 8px;
            margin-bottom: 14px;
        }
        .mines-actions .btn { padding: 13px 8px; font-size: 14px; }
        .mines-cashout-btn {
            background: linear-gradient(135deg, var(--success), var(--success-2));
            color: #021a14;
            box-shadow: 0 8px 22px var(--success-glow);
            animation: pcash 1s ease-in-out infinite;
        }
        .mines-cashout-btn:disabled,
        .mines-cashout-btn[style*="display:none"] {
            animation: none;
        }
        /* ریسپانسیو */
        @media (max-width: 380px) {
            .mines-grid { padding: 10px; gap: 5px; }
            .mines-cell { border-radius: 8px; font-size: 18px; }
            .mines-cell .cell-icon { font-size: 18px; }
            .mines-cell .cell-reward { font-size: 7px; }
            .mines-info-box { padding: 8px 6px; }
            .mines-info-box .mib-value { font-size: 14px; }
            .mines-info-box .mib-label { font-size: 9px; }
            .mines-status { font-size: 14px; min-height: 20px; }
            #view-mines { padding: 8px 10px 16px; }
        }
        @media (max-width: 340px) {
            .mines-grid { padding: 8px; gap: 4px; }
            .mines-cell { border-radius: 7px; font-size: 16px; }
            .mines-cell .cell-icon { font-size: 16px; }
            .mines-info-box .mib-value { font-size: 13px; }
            .mines-status { font-size: 13px; }
        }
        @media (max-height: 600px) and (orientation: landscape) {
            .mines-grid { padding: 8px; gap: 4px; margin-bottom: 8px; }
            .mines-cell { border-radius: 7px; font-size: 16px; }
            .mines-cell .cell-icon { font-size: 16px; }
            .mines-status { margin: 6px 0 8px; font-size: 14px; min-height: 18px; }
            .mines-actions { margin-bottom: 8px; }
            .mines-actions .btn { padding: 10px 6px; font-size: 13px; }
        }

        /* ====== ★ صفحه بازی آرنا (Arena Battle) ====== */
        .game-card.arena .game-card-icon {
            background: linear-gradient(135deg, rgba(244,200,74,0.18), rgba(244,150,46,0.04));
            color: var(--gold-2);
            box-shadow: 0 0 22px var(--gold-glow);
        }
        .arena-canvas-wrap {
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            padding: 10px;
            margin-bottom: 12px;
            position: relative;
            overflow: hidden;
        }
        .arena-canvas-wrap::before {
            content: '';
            position: absolute; top: -50px; left: 50%;
            transform: translateX(-50%);
            width: 200px; height: 200px; border-radius: 50%;
            background: radial-gradient(circle, rgba(244,200,74,0.18), transparent 70%);
            filter: blur(28px); pointer-events: none;
        }
        #arenaCanvas {
            display: block;
            width: 100%;
            aspect-ratio: 1 / 1;
            border-radius: var(--radius-lg);
            background: #172225;
            touch-action: manipulation;
            position: relative;
            z-index: 1;
        }
        .arena-status {
            text-align: center;
            font-size: 15px;
            font-weight: 800;
            color: var(--fg-2);
            margin: 10px 0 2px;
            min-height: 22px;
            line-height: 1.4;
            transition: all .3s;
            position: relative;
            z-index: 1;
        }
        .arena-status.win {
            color: var(--success);
            text-shadow: 0 0 14px var(--success-glow);
        }
        .arena-status.loss {
            color: var(--danger-2);
            text-shadow: 0 0 14px var(--danger-glow);
        }
        .arena-status.waiting {
            color: var(--gold);
            text-shadow: 0 0 14px var(--gold-glow);
        }
        .arena-status.running {
            color: var(--accent-3);
            text-shadow: 0 0 14px var(--accent-glow);
        }
        .arena-status.countdown {
            color: var(--gold);
        }
        /* آیتم بازیکن آرنا */
        .arena-player-item {
            display: grid;
            grid-template-columns: 36px 1fr auto;
            align-items: center;
            gap: 10px;
            padding: 10px 12px;
            background: rgba(10, 10, 10, 0.8);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            transition: background .2s;
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .arena-player-item.me {
            background: rgba(255, 210, 74, 0.10);
            border-color: rgba(255, 210, 74, 0.3);
        }
        .arena-player-item.winner {
            background: rgba(0, 217, 155, 0.12);
            border-color: rgba(0, 217, 155, 0.35);
            box-shadow: 0 0 14px var(--success-glow);
        }
        .arena-player-avatar {
            width: 36px; height: 36px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            font-size: 13px; font-weight: 900; color: #fff;
            box-shadow: 0 3px 8px rgba(0,0,0,0.4);
            flex-shrink: 0;
        }
        .arena-player-body { flex: 1; min-width: 0; }
        .arena-player-name {
            font-size: 13px; font-weight: 700; color: #fff;
            overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
        }
        .arena-player-chance {
            font-size: 11px; color: var(--muted); margin-top: 2px;
        }
        .arena-player-bet {
            font-size: 13px; font-weight: 800; color: var(--gold);
            font-feature-settings: 'tnum'; flex-shrink: 0;
        }
        .arena-player-item.winner .arena-player-bet {
            color: var(--success);
        }
        @media (max-width: 380px) {
            .arena-canvas-wrap { padding: 6px; }
            #arenaCanvas { border-radius: var(--radius-md); }
            .arena-player-item { padding: 8px 10px; gap: 8px; }
            .arena-player-avatar { width: 32px; height: 32px; font-size: 11px; }
            .arena-player-name { font-size: 12px; }
            .arena-player-bet { font-size: 12px; }
            #view-arena { padding: 10px 12px 20px; }
        }

        /* ====== صفحه انتخاب بازی ====== */
        .games-grid {
            display: flex; flex-direction: column; gap: 12px;
            margin-top: 4px;
        }
        .game-card {
            display: flex; align-items: center; gap: 14px;
            padding: 18px 16px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            cursor: pointer;
            transition: transform .2s var(--ease-spring), border-color .2s, box-shadow .2s;
            position: relative; overflow: hidden;
            animation: staggerIn .55s var(--ease-smooth) backwards;
        }
        .game-card:nth-child(2) { animation-delay: 0.08s; }
        .game-card:active { transform: scale(0.98); }
        .game-card::before {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.06) 50%, transparent 70%);
            transform: translateX(-100%); transition: transform .8s;
            pointer-events: none;
        }
        .game-card:active::before { transform: translateX(100%); }
        .game-card-icon {
            width: 58px; height: 58px; border-radius: 16px;
            display: flex; align-items: center; justify-content: center;
            font-size: 26px; flex-shrink: 0;
            border: 1px solid var(--border);
        }
        .game-card.crash .game-card-icon {
            background: linear-gradient(135deg, var(--accent-soft), rgba(45,112,255,0.04));
            color: var(--accent-3);
            box-shadow: 0 0 22px var(--accent-glow);
        }
        .game-card.rps .game-card-icon {
            background: linear-gradient(135deg, rgba(167,139,250,0.18), rgba(167,139,250,0.04));
            color: var(--purple);
            box-shadow: 0 0 22px rgba(167,139,250,0.28);
        }
        .game-card.slot .game-card-icon {
            background: linear-gradient(135deg, rgba(255,210,74,0.18), rgba(255,180,46,0.04));
            color: var(--gold);
            box-shadow: 0 0 22px var(--gold-glow);
        }
        .game-card.mines .game-card-icon {
            background: linear-gradient(135deg, rgba(255,77,109,0.18), rgba(255,77,109,0.04));
            color: var(--danger-2);
            box-shadow: 0 0 22px var(--danger-glow);
        }
        /* ★ کارت بازی دوز ۵×۵ — رنگ نارنجی-طلایی */
        .game-card.ttt .game-card-icon {
            background: linear-gradient(135deg, rgba(255,180,46,0.18), rgba(255,140,46,0.04));
            color: var(--gold-2);
            box-shadow: 0 0 22px rgba(255,180,46,0.25);
        }
        .game-card-body { flex: 1; min-width: 0; }
        .game-card-title { font-size: 17px; font-weight: 800; color: #fff; }
        .game-card-desc { font-size: 12px; color: var(--muted); margin-top: 4px; line-height: 1.5; }
        .game-card-desc b { color: var(--gold); font-weight: 700; }
        .game-card-arrow { color: var(--muted-2); font-size: 14px; flex-shrink: 0; }

        /* ★★★ طرح جدید: کارت‌های مربعی ۲ در هر ردیف با عنوان گروه ★★★ */
        .games-container {
            display: flex; flex-direction: column; gap: 12px;
            margin-top: 4px;
        }
        .games-section-title {
            font-size: 13px; font-weight: 800; color: var(--fg-2);
            margin: 6px 2px 0; padding: 0;
            display: flex; align-items: center; gap: 8px;
            letter-spacing: 0.3px;
        }
        .games-section-title i {
            color: var(--accent-3); font-size: 12px;
            flex-shrink: 0;
        }
        .games-section-title::after {
            content: ''; flex: 1; height: 1px;
            background: linear-gradient(90deg, var(--border-strong), transparent);
            margin-right: 4px;
        }
        .games-grid-2col {
            display: grid; grid-template-columns: 1fr 1fr;
            gap: 10px;
        }
        /* ★ کارت مربعی کوچک‌تر با overlay متنی روی عکس */
        .game-card-compact {
            position: relative;
            aspect-ratio: 1.15 / 1;          /* مربعی‌تر از قبل */
            border-radius: 14px;              /* مربعی‌تر (قبل: 22px) */
            overflow: hidden;
            cursor: pointer;
            border: 1px solid var(--border);
            background: #0a0a0a;
            transition: transform .15s var(--ease-spring), border-color .2s, box-shadow .2s;
            -webkit-tap-highlight-color: transparent;
            user-select: none;
        }
        .game-card-compact:active {
            transform: scale(0.95);
            border-color: var(--accent);
        }
        .game-card-compact img {
            position: absolute; inset: 0;
            width: 100%; height: 100%;
            object-fit: cover;
            z-index: 0;
            pointer-events: none;
        }
        /* گرادیانت تیره پایین کارت برای خوانایی متن */
        .game-card-compact::after {
            content: ''; position: absolute; inset: 0;
            background: linear-gradient(to top,
                rgba(0,0,0,0.92) 0%,
                rgba(0,0,0,0.55) 35%,
                rgba(0,0,0,0.1) 65%,
                transparent 100%);
            z-index: 1;
            pointer-events: none;
        }
        .game-card-compact-body {
            position: absolute; left: 0; right: 0; bottom: 0;
            padding: 10px 12px;
            z-index: 2;
            display: flex; flex-direction: column; gap: 2px;
        }
        .game-card-compact-title {
            font-size: 14px; font-weight: 800; color: #fff;
            text-shadow: 0 2px 6px rgba(0,0,0,0.9);
            line-height: 1.2;
        }
        .game-card-compact-sub {
            font-size: 10px; color: var(--fg-2);
            text-shadow: 0 1px 4px rgba(0,0,0,0.9);
            font-weight: 500;
            opacity: 0.85;
        }
        /* ★ بadge «زنده» برای بازی‌های چندنفره */
        .game-card-live-badge {
            position: absolute; top: 8px; right: 8px;
            background: var(--danger);
            color: #fff;
            font-size: 9px; font-weight: 800;
            padding: 3px 7px 3px 6px;
            border-radius: 10px;
            z-index: 3;
            display: flex; align-items: center; gap: 4px;
            box-shadow: 0 2px 8px rgba(255,77,109,0.5);
            letter-spacing: 0.3px;
        }
        .game-card-live-badge::before {
            content: ''; width: 5px; height: 5px;
            background: #fff; border-radius: 50%;
            animation: livePulse 1.4s ease-in-out infinite;
        }
        @keyframes livePulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.4; transform: scale(0.8); }
        }
        /* ★ بadge «جدید» */
        .game-card-new-badge {
            position: absolute; top: 8px; right: 8px;
            background: linear-gradient(135deg, var(--gold-2), var(--gold));
            color: #1a1100;
            font-size: 9px; font-weight: 800;
            padding: 3px 7px;
            border-radius: 10px;
            z-index: 3;
            box-shadow: 0 2px 8px var(--gold-glow);
            letter-spacing: 0.3px;
        }
        /* ریسپانسیو: کارت‌ها کوچک‌تر در موبایل‌های خیلی کوچک */
        @media (max-width: 340px) {
            .game-card-compact { border-radius: 11px; }
            .game-card-compact-title { font-size: 12.5px; }
            .game-card-compact-sub { font-size: 9px; }
            .games-grid-2col { gap: 8px; }
            .games-section-title { font-size: 12px; }
        }
        /* حالت لندسکیپ */
        @media (max-height: 600px) and (orientation: landscape) {
            .game-card-compact { aspect-ratio: 1.4 / 1; }
            .games-grid-2col { gap: 8px; }
            .games-section-title { margin: 4px 2px 0; font-size: 12px; }
        }

        .games-info {
            display: flex; align-items: center; gap: 10px;
            padding: 12px 14px; margin-top: 4px;
            background: rgba(45, 112, 255, 0.06);
            border: 1px dashed var(--border-strong);
            border-radius: var(--radius-md);
            font-size: 12px; color: var(--muted); line-height: 1.6;
        }
        .games-info i { color: var(--accent-3); font-size: 16px; flex-shrink: 0; }
        .games-info b { color: var(--fg-2); }

        /* ====== ★ کارت‌های قرعه‌کشی (Lottery) ====== */
        .lottery-card {
            background: linear-gradient(145deg, rgba(255,210,74,0.08), #000000);
            border: 1px solid rgba(255,210,74,0.25);
            border-radius: var(--radius-lg);
            padding: 14px;
            position: relative;
            overflow: hidden;
            animation: staggerIn .55s var(--ease-smooth) backwards;
        }
        .lottery-card::before {
            content: '';
            position: absolute; top: -40px; right: -40px;
            width: 120px; height: 120px; border-radius: 50%;
            background: radial-gradient(circle, var(--gold-glow), transparent 70%);
            filter: blur(20px); pointer-events: none;
        }
        .lottery-card-header {
            display: flex; align-items: flex-start; justify-content: space-between;
            gap: 10px; margin-bottom: 10px; position: relative; z-index: 1;
        }
        .lottery-card-name {
            font-size: 15px; font-weight: 800; color: #fff;
            line-height: 1.4; flex: 1;
        }
        .lottery-card-prize-box {
            text-align: center; flex-shrink: 0;
            background: rgba(255,210,74,0.10);
            border: 1px solid rgba(255,210,74,0.30);
            border-radius: 12px;
            padding: 6px 12px;
        }
        .lottery-card-prize-label {
            font-size: 9px; color: var(--muted); font-weight: 600;
        }
        .lottery-card-prize-value {
            font-size: 18px; font-weight: 900; color: var(--gold);
            font-feature-settings: 'tnum';
            text-shadow: 0 0 12px var(--gold-glow);
        }
        .lottery-card-stats {
            display: grid; grid-template-columns: 1fr 1fr 1fr;
            gap: 6px; margin-bottom: 10px; position: relative; z-index: 1;
        }
        .lottery-stat-box {
            background: rgba(10,10,10,0.6);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 8px 6px;
            text-align: center;
        }
        .lottery-stat-label {
            font-size: 9px; color: var(--muted); margin-bottom: 2px; font-weight: 600;
        }
        .lottery-stat-value {
            font-size: 13px; font-weight: 800; color: #fff;
            font-feature-settings: 'tnum';
        }
        .lottery-stat-value.warn { color: var(--gold); }
        .lottery-stat-value.success { color: var(--success); }
        .lottery-progress-bar {
            height: 6px; background: #1a1a1a; border-radius: 3px;
            overflow: hidden; margin-bottom: 10px; position: relative; z-index: 1;
        }
        .lottery-progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--gold-2), var(--gold));
            box-shadow: 0 0 9px var(--gold-glow);
            border-radius: 3px;
            transition: width .4s var(--ease-smooth);
        }
        .lottery-buy-btn {
            width: 100%;
            background: linear-gradient(135deg, var(--gold-2), var(--gold));
            color: #1a1100;
            border: none; border-radius: var(--radius-md);
            padding: 12px;
            font-size: 14px; font-weight: 800;
            cursor: pointer;
            box-shadow: 0 6px 18px var(--gold-glow);
            transition: transform .15s var(--ease-spring);
            display: flex; align-items: center; justify-content: center; gap: 8px;
            font-family: inherit;
            position: relative; z-index: 1;
        }
        .lottery-buy-btn:active { transform: scale(0.97); }
        .lottery-buy-btn.disabled {
            opacity: 0.4; pointer-events: none; filter: grayscale(0.5);
        }
        /* آیتم بلیت من */
        .lottery-ticket-item {
            display: flex; align-items: center; gap: 12px;
            padding: 12px;
            background: rgba(10,10,10,0.7);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            animation: txIn .5s var(--ease-smooth) backwards;
        }
        .lottery-ticket-item.won {
            background: rgba(0,217,155,0.10);
            border-color: rgba(0,217,155,0.35);
            box-shadow: 0 0 14px var(--success-glow);
        }
        .lottery-ticket-item.lost {
            background: rgba(255,77,109,0.05);
            border-color: rgba(255,77,109,0.15);
        }
        .lottery-ticket-icon {
            width: 42px; height: 42px; border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            font-size: 18px; flex-shrink: 0;
            background: rgba(255,210,74,0.12); color: var(--gold);
        }
        .lottery-ticket-item.won .lottery-ticket-icon {
            background: rgba(0,217,155,0.15); color: var(--success);
        }
        .lottery-ticket-item.lost .lottery-ticket-icon {
            background: rgba(255,77,109,0.10); color: var(--danger-2);
        }
        .lottery-ticket-body { flex: 1; min-width: 0; }
        .lottery-ticket-name {
            font-size: 13px; font-weight: 700; color: #fff;
            overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
        }
        .lottery-ticket-number {
            font-size: 16px; font-weight: 900; color: var(--gold);
            font-feature-settings: 'tnum'; letter-spacing: 1px;
            margin-top: 2px;
        }
        .lottery-ticket-item.won .lottery-ticket-number { color: var(--success); }
        .lottery-ticket-status {
            display: inline-block; padding: 3px 8px;
            border-radius: 10px; font-size: 9px; font-weight: 800;
            margin-top: 4px;
        }
        .lottery-ticket-status.waiting {
            background: rgba(255,210,74,0.15); color: var(--gold);
        }
        .lottery-ticket-status.won {
            background: rgba(0,217,155,0.15); color: var(--success);
        }
        .lottery-ticket-status.lost {
            background: rgba(255,77,109,0.15); color: var(--danger-2);
        }
        .lottery-ticket-status.cancelled {
            background: rgba(115,143,190,0.15); color: var(--muted);
        }
        .lottery-ticket-prize {
            font-size: 12px; color: var(--muted); margin-top: 2px;
        }

/* ====== صفحه تاس (Dice) ====== */
.game-card.dice .game-card-icon {
    background: linear-gradient(135deg, rgba(255,255,255,0.15), rgba(255,255,255,0.04));
    color: #fff;
    box-shadow: 0 0 22px rgba(255,255,255,0.2);
}
.dice-arena {
    text-align: center; padding: 24px 14px; margin-bottom: 14px;
    background: linear-gradient(145deg, #0a0a0a, #000000);
    border: 1px solid var(--border);
    border-radius: var(--radius-xl);
    position: relative; overflow: hidden;
}
.dice-arena::before {
    content: ''; position: absolute; top: -60px; left: 50%;
    transform: translateX(-50%);
    width: 220px; height: 220px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.08), transparent 70%);
    filter: blur(30px); pointer-events: none;
}
.dice-wrap {
    display: flex; justify-content: center; gap: 20px;
    position: relative; z-index: 1; margin-bottom: 16px;
}
.dice-wrap .dice {
    width: 80px; height: 80px; border-radius: 16px;
    background: linear-gradient(145deg, #1a1a1a, #050505);
    border: 2px solid rgba(255,255,255,0.12);
    display: flex; align-items: center; justify-content: center;
    font-size: 48px; color: #fff;
    box-shadow: inset 0 4px 8px rgba(0,0,0,0.5), 0 4px 16px rgba(0,0,0,0.4);
    line-height: 1; will-change: transform;
    transition: border-color .3s;
}
.dice-wrap .dice.rolling {
    animation: diceRoll .6s cubic-bezier(0.4, 0, 0.6, 1);
    border-color: var(--gold);
    box-shadow: inset 0 4px 8px rgba(0,0,0,0.5), 0 0 20px var(--gold-glow);
}
@keyframes diceRoll {
    0%   { transform: rotate(0deg) scale(1); }
    25%  { transform: rotate(180deg) scale(1.1); }
    50%  { transform: rotate(360deg) scale(0.95); }
    75%  { transform: rotate(540deg) scale(1.05); }
    100% { transform: rotate(720deg) scale(1); }
}
.dice-wrap .dice.win {
    border-color: var(--success);
    box-shadow: inset 0 4px 8px rgba(0,0,0,0.5), 0 0 20px var(--success-glow);
    animation: tttWinPulse 0.8s ease-in-out infinite;
}
.dice-sum-box {
    display: inline-flex; flex-direction: column; align-items: center;
    gap: 2px; padding: 8px 24px;
    background: rgba(10,10,10,0.8); border-radius: 16px;
    border: 1px solid var(--border);
    position: relative; z-index: 1;
}
.dice-sum-label { font-size: 10px; color: var(--muted); }
.dice-sum-val { font-size: 28px; font-weight: 900; color: #fff; font-feature-settings: 'tnum'; }
.dice-sum-val.win { color: var(--success); }
.dice-predict-section { margin-bottom: 14px; }
.dice-predict-label { font-size: 12px; color: var(--muted); margin-bottom: 8px; text-align: center; }
.dice-predict-grid {
    display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px;
}
.dice-predict-btn {
    background: #161616; border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px; color: var(--fg-2);
    padding: 10px 4px; font-size: 14px; font-weight: 800; cursor: pointer;
    transition: all .15s var(--ease-spring);
    font-feature-settings: 'tnum';
}
.dice-predict-btn:active { transform: scale(0.94); }
.dice-predict-btn.sel {
    border-color: var(--accent); background: var(--accent-soft);
    color: var(--accent-3); box-shadow: 0 0 14px var(--accent-glow);
}
.dice-predict-btn.locked { opacity: 0.35; pointer-events: none; }
.dice-status {
    text-align: center; font-size: 15px; font-weight: 800;
    color: var(--fg-2); margin: 10px 0 12px;
    min-height: 22px; transition: all .3s;
}
.dice-status.win { color: var(--success); }
.dice-status.loss { color: var(--danger-2); }
.dice-paytable-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px;
}
.dice-paytable-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 10px; background: rgba(10,10,10,0.85);
    border-radius: 8px; font-size: 11px; border: 1px solid var(--border);
}
.dice-paytable-row b { color: var(--gold); font-feature-settings: 'tnum'; }
@media (max-width: 380px) {
   .dice-wrap .dice { width: 64px; height: 64px; font-size: 38px; }
    .dice-predict-grid { grid-template-columns: repeat(4, 1fr); }
    .dice-paytable-grid { grid-template-columns: repeat(2, 1fr); }
}
/* ====== ★ صفحه چالش ریاضی (Math Challenge) ====== */
.math-arena {
    text-align: center; padding: 28px 14px; margin-bottom: 14px;
    background: linear-gradient(145deg, #0a0a0a, #000000);
    border: 1px solid var(--border);
    border-radius: var(--radius-xl);
    position: relative; overflow: hidden;
}
.math-arena::before {
    content: ''; position: absolute; top: -60px; left: 50%;
    transform: translateX(-50%);
    width: 220px; height: 220px; border-radius: 50%;
    background: radial-gradient(circle, rgba(0,217,155,0.12), transparent 70%);
    filter: blur(30px); pointer-events: none;
}
.math-problem {
    font-size: clamp(34px, 7vw, 52px);
    font-weight: 900;
    color: var(--success);
    text-shadow: 0 0 20px var(--success-glow);
    margin-bottom: 22px;
    position: relative; z-index: 1;
    font-feature-settings: 'tnum';
    direction: ltr;
    min-height: 68px;
    display: flex; align-items: center; justify-content: center;
    transition: color .3s;
}
.math-problem.idle { color: var(--muted); text-shadow: none; }
.math-problem.correct { color: var(--success); animation: mathCorrect .5s var(--ease-spring); }
.math-problem.wrong { color: var(--danger-2); animation: mathWrong .5s cubic-bezier(0.36,0.07,0.19,0.97); }
@keyframes mathCorrect { 0%{transform:scale(.8)} 50%{transform:scale(1.15)} 100%{transform:scale(1)} }
@keyframes mathWrong { 0%,100%{transform:translateX(0)} 15%{transform:translateX(-8px)} 30%{transform:translateX(8px)} 45%{transform:translateX(-6px)} 60%{transform:translateX(6px)} 75%{transform:translateX(-3px)} 90%{transform:translateX(3px)} }
.math-options {
    display: flex; gap: 10px; justify-content: center; flex-wrap: wrap;
    position: relative; z-index: 1;
}
.math-option-btn {
    flex: 1; min-width: 80px; max-width: 130px;
    background: linear-gradient(145deg, #0d0d0d, #000000);
    border: 2px solid var(--border-strong);
    border-radius: var(--radius-md);
    padding: 16px 8px;
    font-size: 24px; font-weight: 900;
    color: var(--fg);
    cursor: pointer;
    transition: transform .15s var(--ease-spring), border-color .2s, box-shadow .2s, background .2s;
    font-feature-settings: 'tnum';
    direction: ltr;
    font-family: inherit;
    -webkit-tap-highlight-color: transparent;
    user-select: none;
}
.math-option-btn:active { transform: scale(0.92); }
.math-option-btn:disabled { opacity: 0.4; pointer-events: none; }
.math-option-btn.correct {
    border-color: var(--success);
    background: linear-gradient(145deg, rgba(0,217,155,0.20), rgba(0,217,155,0.06));
    color: var(--success);
    box-shadow: 0 0 18px var(--success-glow);
}
.math-option-btn.wrong {
    border-color: var(--danger);
    background: linear-gradient(145deg, rgba(255,77,109,0.20), rgba(255,77,109,0.06));
    color: var(--danger-2);
    box-shadow: 0 0 18px var(--danger-glow);
}
/* ★ شمارش معکوس ۳ ثانیه‌ای چالش ریاضی — بهینه‌سازی GPU برای موبایل */
.math-timer-wrap {
    position: relative; z-index: 2;
    margin-bottom: 16px;
    display: flex; align-items: center; justify-content: center;
    gap: 10px;
}
.math-timer-bar {
    flex: 1; max-width: 240px;
    height: 6px;
    background: rgba(255,255,255,0.08);
    border-radius: 999px;
    overflow: hidden;
}
.math-timer-fill {
    height: 100%; width: 100%;
    background: linear-gradient(90deg, var(--success), #6dffb0);
    border-radius: 999px;
    /* ★ استفاده از transform به جای width برای انیمیشن GPU-accelerated */
    transform-origin: right center;
    transform: scaleX(1);
    will-change: transform;
}
/* ★ انیمیشن CSS برای نوار — کاملاً روی compositor thread اجرا می‌شود */
.math-timer-fill.running {
    animation: mathTimerShrink var(--timer-dur, 3s) linear forwards;
}
@keyframes mathTimerShrink {
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
}
.math-timer-fill.warn { background: linear-gradient(90deg, #ffb627, #ffd866); }
.math-timer-fill.danger { background: linear-gradient(90deg, var(--danger), #ff8aa0); }
.math-timer-text {
    min-width: 30px; text-align: center;
    font-size: 17px; font-weight: 900;
    color: var(--fg);
    font-feature-settings: 'tnum';
    direction: ltr;
    line-height: 1;
}
.math-timer-text.warn { color: #ffb627; }
.math-timer-text.danger { color: var(--danger-2); animation: mathTimerPulse .5s infinite alternate; }
@keyframes mathTimerPulse { from { opacity: 1; transform: scale(1); } to { opacity: 0.55; transform: scale(1.15); } }
@media (max-width: 380px) {
    .math-problem { font-size: 30px; }
    .math-option-btn { font-size: 20px; padding: 12px 6px; min-width: 70px; }
}

/* ====== ★★★ بنر تبلیغاتی (Ad Banners) ★★★ ====== */
.banner-carousel {
    position: relative;
    width: 100%;
    aspect-ratio: 2 / 1;          /* تمام عرض، ارتفاع نصف عرض */
    border-radius: var(--radius-lg);
    overflow: hidden;
    margin-bottom: 14px;
    background: #0a0a0a;
    border: 1px solid var(--border);
    flex-shrink: 0;
}
.banner-slide {
    position: absolute;
    inset: 0;
    opacity: 0;
    transition: opacity 0.6s var(--ease-smooth);
    text-decoration: none;
    z-index: 1;
}
.banner-slide.active {
    opacity: 1;
    z-index: 2;
}
.banner-slide img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}
.banner-dots {
    position: absolute;
    bottom: 8px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    gap: 6px;
    z-index: 3;
}
.banner-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: rgba(255,255,255,0.3);
    transition: background 0.3s, transform 0.3s;
}
.banner-dot.active {
    background: #fff;
    transform: scale(1.3);
}

        /* ====== صفحه سنگ کاغذ قیچی ====== */
        .rps-arena {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            padding: 24px 14px; margin-bottom: 14px;
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            position: relative; overflow: hidden;
            min-height: 148px;
        }
        .rps-arena::before {
            content: ''; position: absolute; top: -60px; left: 50%;
            transform: translateX(-50%);
            width: 220px; height: 220px; border-radius: 50%;
            background: radial-gradient(circle, rgba(167,139,250,0.18), transparent 70%);
            filter: blur(30px); pointer-events: none;
            transition: background .4s;
        }
        .rps-arena.running::before {
            background: radial-gradient(circle, rgba(255,210,74,0.28), transparent 70%);
        }
        .rps-arena.win::before {
            background: radial-gradient(circle, rgba(0,217,155,0.30), transparent 70%);
        }
        .rps-arena.loss::before {
            background: radial-gradient(circle, rgba(255,77,109,0.30), transparent 70%);
        }
        .rps-side {
            flex: 1; min-width: 0;
            display: flex; flex-direction: column;
            align-items: center; justify-content: center;
            gap: 10px;
            position: relative; z-index: 1;
            transition: transform .3s var(--ease-spring);
        }
        .rps-label {
            font-size: 12px; color: var(--muted); font-weight: 700;
            letter-spacing: 0.5px;
            transition: all .3s;
        }
        .rps-label.system { color: var(--purple); }
        .rps-label.user { color: var(--accent-3); }
        .rps-label.thinking {
            color: var(--gold);
            animation: rpsLabelPulse 0.9s ease-in-out infinite;
        }
        @keyframes rpsLabelPulse {
            0%, 100% { opacity: 0.55; transform: translateY(0); }
            50% { opacity: 1; transform: translateY(-1px); }
        }
        .rps-choice {
            width: 84px; height: 84px; border-radius: 50%;
            background: rgba(10, 10, 10, 0.85);
            border: 2px solid var(--border-strong);
            display: flex; align-items: center; justify-content: center;
            font-size: 38px;
            transition: border-color .3s, box-shadow .3s, background .3s;
            line-height: 1;
            will-change: transform;
            position: relative;
            flex-shrink: 0;
        }
        /* حالت انتظار — چشمک خفیف */
        .rps-choice.idle {
            animation: rpsIdle 2.4s ease-in-out infinite;
        }
        @keyframes rpsIdle {
            0%, 100% { opacity: 0.85; transform: scale(1); }
            50% { opacity: 1; transform: scale(1.03); }
        }
        /* حالت چرخش سیستم — انیمیشن دراماتیک */
        .rps-choice.cycling {
            border-color: var(--gold);
            box-shadow: 0 0 22px var(--gold-glow), inset 0 0 18px rgba(255,210,74,0.10);
            animation: rpsCycle 0.55s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        }
        @keyframes rpsCycle {
            0%   { transform: scale(0.85) rotate(-8deg); filter: brightness(1); }
            25%  { transform: scale(1.05) rotate(0deg);  filter: brightness(1.2); }
            50%  { transform: scale(1.10) rotate(8deg);  filter: brightness(1.3); }
            75%  { transform: scale(1.05) rotate(0deg);  filter: brightness(1.2); }
            100% { transform: scale(0.85) rotate(-8deg); filter: brightness(1); }
        }
        .rps-choice.cycling .rps-emoji-anim {
            display: inline-block;
            animation: rpsEmojiFlip 0.22s ease-out;
        }
        @keyframes rpsEmojiFlip {
            0%   { transform: rotateY(0deg) scale(0.8); opacity: 0.4; }
            100% { transform: rotateY(360deg) scale(1); opacity: 1; }
        }
        /* حالت انتخاب‌شده کاربر (منتظر نتیجه) */
        .rps-choice.user-picked {
            border-color: var(--accent);
            box-shadow: 0 0 22px var(--accent-glow);
            animation: rpsUserPick .55s var(--ease-spring);
        }
        @keyframes rpsUserPick {
            0%   { transform: scale(0.4) translateY(8px); opacity: 0; }
            60%  { transform: scale(1.15) translateY(-3px); opacity: 1; }
            100% { transform: scale(1) translateY(0); opacity: 1; }
        }
        /* حالت آشکار شدن نتیجه */
        .rps-choice.revealed {
            border-color: var(--accent);
            box-shadow: 0 0 24px var(--accent-glow);
            animation: rpsReveal .55s var(--ease-spring);
        }
        .rps-choice.revealed.win {
            border-color: var(--success);
            box-shadow: 0 0 28px var(--success-glow), inset 0 0 18px rgba(0,217,155,0.15);
            background: rgba(0, 217, 155, 0.08);
        }
        .rps-choice.revealed.loss {
            border-color: var(--danger);
            box-shadow: 0 0 28px var(--danger-glow), inset 0 0 18px rgba(255,77,109,0.15);
            background: rgba(255, 77, 109, 0.06);
        }
        @keyframes rpsReveal {
            0%   { transform: scale(0.3) rotate(-200deg); opacity: 0; filter: brightness(2); }
            50%  { transform: scale(1.25) rotate(20deg);  opacity: 1; filter: brightness(1.5); }
            75%  { transform: scale(0.95) rotate(-5deg);  filter: brightness(1.2); }
            100% { transform: scale(1) rotate(0); opacity: 1; filter: brightness(1); }
        }
        /* ضربه نهایی — پسوند برای برنده */
        .rps-choice.revealed.win::after,
        .rps-choice.revealed.loss::after {
            content: ''; position: absolute; inset: -6px;
            border-radius: 50%;
            animation: rpsRing 1.2s ease-out;
            pointer-events: none;
        }
        .rps-choice.revealed.win::after  { box-shadow: 0 0 0 3px var(--success); }
        .rps-choice.revealed.loss::after { box-shadow: 0 0 0 3px var(--danger); }
        @keyframes rpsRing {
            0%   { transform: scale(1); opacity: 0.9; }
            100% { transform: scale(1.6); opacity: 0; }
        }
        .rps-vs {
            font-size: 18px; font-weight: 900; color: var(--gold);
            text-shadow: 0 0 14px var(--gold-glow);
            position: relative; z-index: 1; letter-spacing: 1px;
            transition: transform .3s var(--ease-spring);
            flex-shrink: 0;
        }
        .rps-arena.running .rps-vs {
            animation: rpsVsPulse 0.55s ease-in-out infinite;
        }
        @keyframes rpsVsPulse {
            0%, 100% { transform: scale(1); }
            50%      { transform: scale(1.18); }
        }
        .rps-status {
            text-align: center; font-size: 16px; font-weight: 800;
            color: var(--fg-2); margin-bottom: 14px;
            min-height: 26px; transition: all .3s;
            line-height: 1.4;
        }
        .rps-status.win { color: var(--success); text-shadow: 0 0 14px var(--success-glow); }
        .rps-status.loss { color: var(--danger-2); text-shadow: 0 0 14px var(--danger-glow); }
        .rps-status.tie { color: var(--gold); text-shadow: 0 0 14px var(--gold-glow); }
        .rps-status .sub { display: block; font-size: 12px; font-weight: 500;
            color: var(--muted); margin-top: 4px; text-shadow: none; }
        /* شمارش معکوس بصری */
        .rps-countdown {
            position: relative; height: 4px; background: #1a1a1a;
            border-radius: 3px; overflow: hidden;
            margin: 0 4px 14px;
            opacity: 0; transition: opacity .3s;
        }
        .rps-countdown.show { opacity: 1; }
        .rps-countdown-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--gold-2), var(--gold));
            box-shadow: 0 0 10px var(--gold-glow);
            border-radius: 3px;
            transform-origin: right center;
            transform: scaleX(1);
            transition: transform 1s linear;
        }
        .rps-buttons {
            display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
            margin-bottom: 14px;
            transition: opacity .3s;
        }
        .rps-buttons.disabled {
            opacity: 0.4; pointer-events: none; filter: grayscale(0.5);
        }
        .rps-btn {
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border-strong);
            border-radius: var(--radius-lg);
            padding: 14px 4px 10px;
            cursor: pointer; text-align: center;
            transition: transform .2s var(--ease-spring), border-color .2s, box-shadow .2s;
            color: var(--fg);
            font-size: 12px; font-weight: 700;
            font-family: inherit;
            position: relative; overflow: hidden;
        }
        .rps-btn:active { transform: scale(0.94); }
        .rps-btn.selected {
            border-color: var(--accent);
            box-shadow: 0 0 18px var(--accent-glow);
            background: linear-gradient(145deg, rgba(45,112,255,0.18), #000000);
        }
        .rps-emoji {
            font-size: 34px; margin-bottom: 4px; line-height: 1;
            display: block;
            transition: transform .2s var(--ease-spring);
        }
        .rps-btn:active .rps-emoji { transform: scale(1.15) rotate(-8deg); }
        /* بخش مبلغ شرط (مخصوص RPS) */
        .rps-bet-section {
            background: linear-gradient(145deg, #0a0a0a, #000000);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 10px;
            margin-bottom: 12px;
        }
        .rps-bet-label {
            font-size: 11px; color: var(--muted);
            margin-bottom: 6px; display: flex; align-items: center; gap: 5px;
            font-weight: 600;
        }
        .rps-bet-label i { color: var(--accent-3); font-size: 11px; }
        .rps-bet-label b { color: var(--gold); font-weight: 700; }
        .rps-bet-input-wrap { position: relative; margin-bottom: 6px; }
        .rps-bet-input {
            width: 100%; background: rgba(0, 0, 0, 0.6);
            border: 1px solid var(--border-strong); border-radius: 12px;
            padding: 9px 12px; color: #fff; font-size: 15px; font-weight: 800;
            text-align: center; outline: none; transition: all .2s;
            font-feature-settings: 'tnum';
        }
        .rps-bet-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
        .rps-bet-input.locked { opacity: 0.45; pointer-events: none; filter: grayscale(0.4); }
        .rps-quick-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-bottom: 4px; }
        .rps-hd-row { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; }
        .rps-payout-inline {
            color: var(--success); font-weight: 600;
            margin-right: auto;
        }
        .rps-payout-inline b { color: var(--success); font-weight: 800; }
        .rps-payout-card {
            display: flex; align-items: center; justify-content: space-between;
            padding: 10px 14px; margin-bottom: 12px;
            background: rgba(0, 217, 155, 0.06);
            border: 1px solid rgba(0,217,155,0.15);
            border-radius: var(--radius-md);
            font-size: 12px;
        }
        .rps-payout-card .po-label { color: var(--muted); font-weight: 600; }
        .rps-payout-card .po-label i { color: var(--success); margin-left: 4px; }
        .rps-payout-card .po-val { color: var(--success); font-weight: 800; font-size: 14px; font-feature-settings: 'tnum'; }
        .rps-result-info {
            text-align: center; font-size: 12px; color: var(--muted);
            margin-top: 8px; min-height: 20px; line-height: 1.6;
        }
        .rps-result-info b { color: var(--fg-2); }
        .rps-history {
            display: flex; gap: 6px; overflow-x: auto;
            padding: 3px 2px; margin-top: 4px;
            scrollbar-width: none; direction: ltr;
            min-height: 28px;
        }
        .rps-history::-webkit-scrollbar { display: none; }
        .rps-hist-chip {
            flex-shrink: 0; padding: 4px 10px; border-radius: 16px;
            font-size: 11px; font-weight: 800;
            background: #1a1a1a; color: #aab5c9;
            animation: chipIn .5s var(--ease-smooth);
        }
        .rps-hist-chip.w { background: rgba(0,217,155,0.15); color: var(--success); }
        .rps-hist-chip.l { background: rgba(255,77,109,0.12); color: var(--danger-2); }
        .rps-hist-chip.t { background: rgba(255,210,74,0.12); color: var(--gold); }
        .rps-hist-label {
            font-size: 11px; color: var(--muted-2); margin-top: 10px;
            margin-bottom: 4px; padding: 0 2px; font-weight: 600;
        }

        /* ====== ریسپانسیو RPS — موبایل ====== */
        @media (max-width: 380px) {
            .rps-arena { padding: 14px 10px; min-height: 118px; gap: 6px; margin-bottom: 10px; }
            .rps-choice { width: 70px; height: 70px; font-size: 32px; }
            .rps-vs { font-size: 15px; }
            .rps-label { font-size: 11px; }
            .rps-side { gap: 8px; }
            .rps-emoji { font-size: 28px; }
            .rps-btn { padding: 11px 4px 8px; font-size: 11.5px; }
            .rps-bet-section { padding: 8px; margin-bottom: 10px; }
            .rps-bet-input { padding: 8px 10px; font-size: 14px; }
            .rps-payout-card { padding: 8px 12px; font-size: 11.5px; margin-bottom: 10px; }
            .rps-status { font-size: 14px; min-height: 22px; margin-bottom: 10px; }
            .rps-buttons { gap: 6px; margin-bottom: 10px; }
            .rps-result-info { margin-top: 6px; }
            .rps-hist-label { margin-top: 8px; }
            #view-rps { padding: 8px 10px 16px; }
        }
        @media (max-width: 340px) {
            .rps-arena { padding: 12px 8px; min-height: 108px; gap: 4px; }
            .rps-choice { width: 62px; height: 62px; font-size: 28px; border-width: 2px; }
            .rps-vs { font-size: 13px; }
            .rps-label { font-size: 10.5px; }
            .rps-side { gap: 6px; }
            .rps-emoji { font-size: 26px; }
            .rps-btn { padding: 9px 3px 6px; font-size: 11px; }
            .rps-bet-input { padding: 7px 10px; font-size: 13px; }
            .rps-quick-row { gap: 3px; }
            .rps-hd-row { gap: 3px; }
            .rps-status { font-size: 13px; min-height: 20px; }
            #view-rps { padding: 6px 8px 14px; }
        }
        @media (max-width: 300px) {
            .rps-arena { padding: 10px 6px; min-height: 96px; }
            .rps-choice { width: 54px; height: 54px; font-size: 24px; }
            .rps-vs { font-size: 12px; }
            .rps-emoji { font-size: 22px; }
            .rps-btn { padding: 8px 2px 5px; font-size: 10px; }
        }
        /* لندسکیپ و ارتفاع کم */
        @media (max-height: 600px) and (orientation: landscape) {
            .rps-arena { padding: 10px 12px; min-height: 100px; margin-bottom: 8px; }
            .rps-choice { width: 58px; height: 58px; font-size: 26px; }
            .rps-bet-section { padding: 7px; margin-bottom: 6px; }
            .rps-payout-card { padding: 6px 10px; margin-bottom: 6px; }
            .rps-status { margin-bottom: 6px; }
            .rps-buttons { gap: 5px; margin-bottom: 6px; }
            .rps-btn { padding: 7px 3px 5px; }
            .rps-emoji { font-size: 22px; }
        }

        /* ====== ★ بهینه‌سازی موبایل — کاهش لگ ====== */
        @media (max-width: 768px), (max-height: 600px) {
            /* حذف blur سنگین backdrop-filter */
            .top-bar, .card, .bottom-nav, .sheet {
                backdrop-filter: none !important;
                -webkit-backdrop-filter: none !important;
            }
            .top-bar { background: #000000; }
            .card { background: #000000; }
            .bottom-nav { background: #000000; }
            .toast {
                backdrop-filter: none !important;
                -webkit-backdrop-filter: none !important;
            }
            .modal-bg, .sheet-bg {
                backdrop-filter: none !important;
                -webkit-backdrop-filter: none !important;
            }
            /* حذف blur از اورب‌های پس‌زمینه */
            .bg-orb { display: none; }
            .bg-grid { opacity: 0.08 !important; }
            /* ★ حذف کامل glow-orb و particles در موبایل برای بازی انفجار */
            .chart-glow-orb { display: none !important; }
            .chart-particles { display: none !important; }
            /* غیرفعال کردن shimmer روی دکمه‌ها */
            .btn-primary::before, .act-btn.bet::before, .act-btn.cashout::before,
            .slot-spin-btn::before {
                display: none !important;
            }
            /* غیرفعال کردن multBreath */
            .mult.run { animation: none !important; }
            /* کاهش شدت سایه‌ها */
            .btn-primary { box-shadow: 0 4px 12px var(--accent-glow); }
            .btn-success { box-shadow: 0 4px 12px var(--success-glow); }
            .btn-gold { box-shadow: 0 4px 12px var(--gold-glow); }
            .btn-danger { box-shadow: 0 4px 12px var(--danger-glow); }
            .act-btn.bet { box-shadow: 0 4px 12px var(--accent-glow); }
            .act-btn.cashout { box-shadow: 0 4px 12px var(--success-glow); animation: none !important; }
            .slot-spin-btn { box-shadow: 0 4px 12px var(--gold-glow); }
            /* حذف blur از عناصر تزئینی */
            .wallet-hero::before, .profile-head::after,
            .invite-hero::before, .arena-canvas-wrap::before,
            .slot-machine::before, .ttt-board::before, .mines-grid::before,
            .rps-arena::before {
                display: none !important;
            }
            /* ★ بهینه‌سازی سخت‌افزاری */
            .views-wrap { contain: layout style; }
            .view { contain: layout style; -webkit-overflow-scrolling: auto; }
            .card, .stat-box, .menu-row, .info-row, .tx-item,
            .task-item, .lb-item, .arena-player-item, .ttt-room-item,
            .account-tile, .dep-chip {
                transform: translateZ(0);
                will-change: transform;
                contain: layout style;
            }
            /* حذف transition های سنگین روی موبایل */
            .nav-item, .icon-btn, .bal-chip, .qbtn, .hdbtn,
            .dep-chip, .account-tile, .game-card {
                transition: transform .12s ease-out, background .15s ease-out, border-color .15s ease-out !important;
            }
            /* غیرفعال کردن stagger animation در موبایل */
            .stagger > * { animation: none !important; }
            .game-card { animation: none !important; }
            .account-tile { animation: none !important; }
            .tx-item, .task-item, .lb-item, .ttt-room-item, .arena-player-item { animation: none !important; }
            /* کاهش glow های canvas */
            #chartCanvas { filter: none !important; }
            #arenaCanvas { filter: none !important; }
            /* حذف text-shadow های سنگین */
            .mult.run { text-shadow: 0 0 12px rgba(45,112,255,0.35) !important; }
            .rps-status.win, .slot-status.win, .mines-status.win { text-shadow: 0 0 8px var(--success-glow) !important; }
        }
        /* ===== سوییچ تنظیمات (Toggle Switch) ===== */
.toggle-switch {
    position: relative;
    display: inline-block;
    width: 52px;
    height: 30px;
    flex-shrink: 0;
}
.toggle-switch input {
    opacity: 0;
    width: 0;
    height: 0;
}
.toggle-slider {
    position: absolute;
    cursor: pointer;
    top: 0; left: 0; right: 0; bottom: 0;
    background: #3a3a3a;
    border-radius: 30px;
    transition: background .3s var(--ease-smooth);
}
.toggle-slider::before {
    content: '';
    position: absolute;
    height: 24px;
    width: 24px;
    left: 3px;
    bottom: 3px;
    background: #fff;
    border-radius: 50%;
    transition: transform .3s var(--ease-spring);
    box-shadow: 0 2px 6px rgba(0,0,0,0.3);
}
.toggle-switch input:checked + .toggle-slider {
    background: linear-gradient(135deg, var(--success), var(--success-2));
    box-shadow: 0 0 12px var(--success-glow);
}
.toggle-switch input:checked + .toggle-slider::before {
    transform: translateX(22px);
}

/* ====== ★ صفحه بازی گرم یا سرد (Hot or Cold) ====== */
/* طراحی سبک و بهینه — بدون canvas، فقط DOM + transform
   تمام انیمیشن‌ها روی transform و opacity هستند (GPU-accelerated)
   تا روی موبایل هم روان اجرا شود */
.hc-arena {
    position: relative;
    height: 240px;
    border-radius: var(--radius-xl);
    overflow: hidden;
    background: #050a14;
    border: 1px solid var(--border);
    margin-bottom: 14px;
    direction: ltr;
    box-shadow: 0 8px 28px rgba(0,0,0,0.4), inset 0 0 30px rgba(0,0,0,0.5);
    /* GPU layer */
    transform: translateZ(0);
    will-change: transform;
}
/* دو ناحیه گرم و سرد — عرض بر اساس نسبت شرط‌ها (دينامیک)
   overflow:hidden برای اینکه ذرات شعله/برف داخل همان ناحیه بمانند */
.hc-zone {
    position: absolute;
    top: 0; bottom: 0;
    width: 50%;
    overflow: hidden;
    transition: width .4s cubic-bezier(.4,0,.2,1), filter .3s;
}
/* لایه‌ی درخشش پالسی روی ناحیه گرم — انیمیشن هیجان */
.hc-zone.hot::before {
    content: '';
    position: absolute;
    inset: -20%;
    background: radial-gradient(circle at 50% 60%, rgba(255,107,53,0.30), transparent 70%);
    animation: hcHotGlowPulse 2.4s ease-in-out infinite;
    pointer-events: none;
    z-index: 0;
}
.hc-zone.hot {
    left: 0;
    background:
        linear-gradient(135deg, rgba(255,77,77,0.18), rgba(255,107,77,0.06) 60%, transparent),
        radial-gradient(circle at 30% 50%, rgba(255,90,74,0.32), transparent 65%);
}
/* لایه‌ی درخشش پالسی روی ناحیه سرد — انیمیشن هیجان */
.hc-zone.cold::before {
    content: '';
    position: absolute;
    inset: -20%;
    background: radial-gradient(circle at 50% 40%, rgba(92,177,255,0.30), transparent 70%);
    animation: hcColdGlowPulse 2.6s ease-in-out infinite;
    pointer-events: none;
    z-index: 0;
}
.hc-zone.cold {
    right: 0;
    background:
        linear-gradient(135deg, rgba(45,139,255,0.18), rgba(92,177,255,0.06) 60%, transparent),
        radial-gradient(circle at 70% 50%, rgba(45,139,255,0.32), transparent 65%);
}
@keyframes hcHotGlowPulse {
    0%, 100% { opacity: 0.55; transform: scale(0.95); }
    50%      { opacity: 1;    transform: scale(1.12); }
}
@keyframes hcColdGlowPulse {
    0%, 100% { opacity: 0.55; transform: scale(0.95); }
    50%      { opacity: 1;    transform: scale(1.12); }
}
/* ★ لایه‌ی افکت‌ها (ذرات شعله/برف) — داخل هر ناحیه */
.hc-fx {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 1;
    overflow: hidden;
}
/* شعله‌های浮动 در ناحیه گرم — از پایین به بالا حرکت می‌کنند */
.hc-flame {
    position: absolute;
    bottom: -28px;
    left: var(--x, 50%);
    font-size: 18px;
    opacity: 0;
    animation: hcFlameRise 4.5s var(--d, 0s) infinite ease-in;
    text-shadow: 0 0 10px rgba(255,107,53,0.85), 0 0 18px rgba(255,77,77,0.55);
    will-change: transform, opacity;
}
@keyframes hcFlameRise {
    0%   { bottom: -28px; opacity: 0; transform: translateX(0) scale(0.7) rotate(-8deg); }
    12%  { opacity: 0.95; }
    35%  { transform: translateX(8px) scale(1.15) rotate(6deg); opacity: 1; }
    65%  { transform: translateX(-6px) scale(1.05) rotate(-4deg); opacity: 0.85; }
    90%  { opacity: 0.45; }
    100% { bottom: 115%; opacity: 0; transform: translateX(4px) scale(0.8) rotate(8deg); }
}
/* دانه‌های برف در ناحیه سرد — از بالا به پایین می‌افتند */
.hc-snowflake {
    position: absolute;
    top: -24px;
    left: var(--x, 50%);
    font-size: 16px;
    opacity: 0;
    animation: hcSnowFall 5.5s var(--d, 0s) infinite linear;
    text-shadow: 0 0 8px rgba(135,206,250,0.85), 0 0 14px rgba(92,177,255,0.5);
    will-change: transform, opacity;
}
@keyframes hcSnowFall {
    0%   { top: -24px; opacity: 0; transform: translateX(0) rotate(0deg) scale(0.8); }
    12%  { opacity: 0.95; }
    50%  { transform: translateX(12px) rotate(180deg) scale(1.05); opacity: 1; }
    88%  { opacity: 0.55; }
    100% { top: 115%; opacity: 0; transform: translateX(-10px) rotate(360deg) scale(0.85); }
}
/* برچسب‌های گرم/سرد */
.hc-label {
    position: absolute;
    top: 14px;
    font-size: 18px;
    font-weight: 900;
    color: #fff;
    text-shadow: 0 2px 8px rgba(0,0,0,0.8);
    z-index: 3;
    letter-spacing: 0.5px;
}
.hc-label.hot-l { left: 16px; }
.hc-label.cold-l { right: 16px; }
/* برچسب درصد — همیشه ۵۰٪ */
.hc-share {
    position: absolute;
    top: 44px;
    font-size: 28px;
    font-weight: 900;
    color: #fff;
    text-shadow: 0 3px 12px rgba(0,0,0,0.8);
    z-index: 3;
    font-feature-settings: 'tnum';
}
.hc-share.hot-l { left: 16px; }
.hc-share.cold-l { right: 16px; }
/* برچسب انتخاب کاربر */
.hc-pick-tag {
    position: absolute;
    top: 84px;
    font-size: 10px;
    font-weight: 800;
    color: var(--gold);
    background: rgba(255,210,74,0.15);
    border: 1px solid rgba(255,210,74,0.4);
    padding: 3px 8px;
    border-radius: 10px;
    z-index: 3;
    display: none;
    letter-spacing: 0.5px;
}
.hc-pick-tag.show { display: inline-block; }
.hc-pick-tag.hot-l { left: 16px; }
.hc-pick-tag.cold-l { right: 16px; }
/* توپ — transform-based برای GPU acceleration */
.hc-ball {
    position: absolute;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 25%, #fff, #ffe87d 35%, #ff9a1a 72%, #c46200);
    box-shadow:
        0 0 14px #ffb52c,
        0 0 28px rgba(255,138,28,0.55),
        inset 0 -2px 4px rgba(0,0,0,0.3);
    z-index: 6;
    left: 0; top: 0;
    transform: translate3d(110px, 110px, 0);
    will-change: transform;
    transition: none;
}
/* رد توپ — یک div که با delay توپ را دنبال می‌کند (سبک، بدون JS) */
.hc-trail {
    position: absolute;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,216,109,0.7), rgba(255,138,28,0));
    z-index: 5;
    pointer-events: none;
    will-change: transform, opacity;
    transition: opacity .8s ease-out;
    opacity: 0;
}
/* حالت توقف توپ — وقتی بازی تمام شد، توپ ها Highlight می‌شود */
.hc-arena.done .hc-ball {
    box-shadow:
        0 0 22px #ffb52c,
        0 0 50px rgba(255,138,28,0.8),
        0 0 80px rgba(255,210,74,0.4),
        inset 0 -2px 4px rgba(0,0,0,0.3);
    animation: hcBallPulse 1.2s ease-in-out infinite;
}
@keyframes hcBallPulse {
    0%, 100% { transform: translate3d(var(--bx,110px), var(--by,110px), 0) scale(1); }
    50%      { transform: translate3d(var(--bx,110px), var(--by,110px), 0) scale(1.18); }
}
/* لرزش آرنا هنگام برخورد */
.hc-arena.shake { animation: hcShake .12s; }
@keyframes hcShake {
    0%, 100% { transform: translateZ(0); }
    25%  { transform: translate3d(-2px, 1px, 0); }
    50%  { transform: translate3d(2px, -1px, 0); }
    75%  { transform: translate3d(-1px, -1px, 0); }
}
/* overlay برنده */
.hc-overlay {
    position: absolute;
    inset: 0;
    z-index: 8;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    background: radial-gradient(circle, rgba(0,0,0,0.4), rgba(0,0,0,0.7));
    opacity: 0;
    pointer-events: none;
    transition: opacity .35s;
}
.hc-overlay.show { opacity: 1; }
.hc-overlay .hc-ov-title {
    font-size: 26px; font-weight: 900;
    color: #fff;
    text-shadow: 0 4px 16px rgba(0,0,0,0.8);
    margin-bottom: 4px;
}
.hc-overlay .hc-ov-sub {
    font-size: 14px; font-weight: 700;
    padding: 4px 14px;
    border-radius: 12px;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
}
.hc-overlay.win .hc-ov-title { color: var(--success); }
.hc-overlay.loss .hc-ov-title { color: var(--danger-2); }
.hc-overlay.win .hc-ov-sub { color: var(--success); border-color: rgba(0,217,155,0.4); background: rgba(0,217,155,0.12); }
.hc-overlay.loss .hc-ov-sub { color: var(--danger-2); border-color: rgba(255,77,109,0.4); background: rgba(255,77,109,0.12); }

/* دکمه‌های انتخاب تیم */
.hc-team-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 14px;
}
.hc-team-btn {
    border: 1px solid var(--border-strong);
    background: linear-gradient(145deg, #0a0a0a, #050505);
    border-radius: var(--radius-lg);
    padding: 18px 10px;
    cursor: pointer;
    text-align: center;
    color: #fff;
    font-size: 16px;
    font-weight: 800;
    transition: transform .15s var(--ease-spring), border-color .2s, box-shadow .2s, background .2s;
    -webkit-tap-highlight-color: transparent;
    user-select: none;
    position: relative;
    overflow: hidden;
}
.hc-team-btn::before {
    content: '';
    position: absolute; inset: 0;
    background: linear-gradient(135deg, transparent 30%, rgba(255,255,255,0.06) 50%, transparent 70%);
    transform: translateX(-100%);
    transition: transform .6s;
    pointer-events: none;
}
.hc-team-btn:active::before { transform: translateX(100%); }
.hc-team-btn:active { transform: scale(0.96); }
.hc-team-btn.hot {
    border-color: rgba(255,77,109,0.25);
    background: linear-gradient(145deg, rgba(255,77,109,0.10), #050505);
}
.hc-team-btn.cold {
    border-color: rgba(45,139,255,0.25);
    background: linear-gradient(145deg, rgba(45,139,255,0.10), #050505);
}
.hc-team-btn.selected.hot {
    border-color: var(--danger);
    box-shadow: 0 0 22px rgba(255,77,109,0.4), inset 0 0 18px rgba(255,77,109,0.12);
}
.hc-team-btn.selected.cold {
    border-color: var(--accent);
    box-shadow: 0 0 22px var(--accent-glow), inset 0 0 18px rgba(45,112,255,0.12);
}
.hc-team-btn:disabled {
    opacity: 0.4; pointer-events: none;
    filter: grayscale(0.5);
}
.hc-team-btn .hc-team-emoji {
    font-size: 32px;
    display: block;
    margin-bottom: 4px;
    line-height: 1;
}
.hc-team-btn .hc-team-payout {
    display: block;
    font-size: 10px;
    font-weight: 700;
    color: var(--gold);
    margin-top: 4px;
}
/* وضعیت بازی */
.hc-status {
    text-align: center;
    font-size: 15px;
    font-weight: 800;
    color: var(--fg-2);
    margin: 8px 0 12px;
    min-height: 22px;
    transition: all .3s;
    line-height: 1.4;
}
.hc-status.win { color: var(--success); text-shadow: 0 0 14px var(--success-glow); }
.hc-status.loss { color: var(--danger-2); text-shadow: 0 0 14px var(--danger-glow); }
.hc-status.waiting { color: var(--gold); }
.hc-status.running { color: var(--accent-3); }
.hc-status .sub {
    display: block; font-size: 12px; font-weight: 500;
    color: var(--muted); margin-top: 4px; text-shadow: none;
}
.hc-status.win .sub { color: var(--success); }
.hc-status.loss .sub { color: var(--danger-2); }
/* ریسپانسیو موبایل */
@media (max-width: 380px) {
    .hc-arena { height: 200px; }
    .hc-ball { width: 18px; height: 18px; }
    .hc-label { font-size: 16px; top: 10px; }
    .hc-share { font-size: 22px; top: 36px; }
    .hc-pick-tag { top: 70px; font-size: 9px; }
    .hc-team-btn { padding: 14px 8px; font-size: 14px; }
    .hc-team-btn .hc-team-emoji { font-size: 26px; }
    #view-hotcold { padding: 10px 12px 20px; }
}
@media (max-height: 600px) and (orientation: landscape) {
    .hc-arena { height: 160px; }
    .hc-ball { width: 16px; height: 16px; }
    .hc-team-btn { padding: 12px 6px; font-size: 13px; }
    .hc-team-btn .hc-team-emoji { font-size: 22px; }
}
/* ★ بهینه‌سازی موبایل: حذف انیمیشن‌های سنگین */
@media (max-width: 768px), (max-height: 600px) {
    .hc-ball { will-change: transform; }
    .hc-trail { display: none; } /* رد توپ فقط روی دسکتاپ */
    /* کاهش تعداد ذرات شعله/برف روی موبایل برای حفظ کارایی */
    .hc-flame:nth-child(n+5),
    .hc-snowflake:nth-child(n+5) { display: none; }
    .hc-flame, .hc-snowflake { font-size: 14px; }
}
/* صفحه‌های خیلی کوچک: فقط ۳ ذره نمایش بده */
@media (max-width: 380px) {
    .hc-flame:nth-child(n+4),
    .hc-snowflake:nth-child(n+4) { display: none; }
    .hc-flame, .hc-snowflake { font-size: 12px; }
}
    </style>
</head>
<body>

<!-- لودر -->
<div id="loader">
    <div class="loader-orb"></div>
    <div class="loader-brand">Stars Bet</div>
    <div class="loader-bar"></div>
    <p data-i18n="loader_text">در حال بارگذاری...</p>
</div>

<!-- پس‌زمینه -->
<div class="bg-layer"></div>
<div class="bg-grid"></div>
<div class="bg-orb o1"></div>
<div class="bg-orb o2"></div>

<!-- توست -->
<div class="toast-c" id="toastC"></div>

<!-- اپ -->
<div id="app">
    <!-- نوار بالا -->
    <div class="top-bar">
        <div class="logo" onclick="navTo('game')">
            <div class="logo-icon"><i class="fas fa-bomb"></i></div>
            <div class="logo-text">
                <span class="name">Stars Bet</span>
                <span class="sub">CRASH GAME</span>
            </div>
        </div>
        <div class="top-right">
            <div class="bal-chip" onclick="navTo('wallet')">
              
                <span class="amt" id="balDisp">0</span>
                <span class="unit" data-i18n="unit_points">استارز</span>
            </div>
            <button class="lang-btn" id="langBtn" aria-label="Language" onclick="toggleLang()"><span class="lang-current" id="langCurrent">FA</span></button>
            <button class="icon-btn" id="closeBtn" aria-label="بستن" onclick="closeApp()"><i class="fas fa-xmark"></i></button>
        </div>
    </div>

    <!-- محتوای صفحه‌ها -->
    <div class="views-wrap">

        <!-- ===== صفحه انتخاب بازی ===== -->
        <div class="view active" id="view-game" data-view="game">

                        <!-- ★★★ بنر تبلیغاتی (Ad Banners) — جایگزین عنوان «انتخاب بازی» ★★★ -->
                        <div class="banner-carousel" id="bannerCarousel" style="display:none">
                            <div class="banner-slides" id="bannerSlides"></div>
                            <div class="banner-dots" id="bannerDots"></div>
                        </div>

                        <!-- ★★★ طرح جدید: ۶ بازی در ۳ ردیف (۲ در هر ردیف) با عنوان گروه ★★★ -->
                        <div class="games-container">

                            <!-- ★ گروه ۱: بازی‌های زنده و چندنفره (Crash + Arena) -->
                            <div class="games-section-title">
                                <i class="fas fa-tower-broadcast"></i>
                                <span data-i18n="live_games">بازی‌های زنده و چندنفره</span>
                            </div>
                            <div class="games-grid-2col">
                                <div class="game-card-compact" onclick="navTo('crash')">
                                    <span class="game-card-live-badge" data-i18n="live_badge">زنده</span>
                                    <img src="enfejar.png" alt="انفجار" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title" data-i18n="crash_title">انفجار</div>
                                        <div class="game-card-compact-sub" data-i18n="crash_sub_card">ضریب مشترک — زنده</div>
                                    </div>
                                </div>
                                <div class="game-card-compact" onclick="navTo('arena')">
                                    <span class="game-card-live-badge" data-i18n="live_badge">زنده</span>
                                    <img src="arena.png" alt="آرنا" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title" data-i18n="arena_title">نبرد آرنا</div>
                                        <div class="game-card-compact-sub" data-i18n="arena_sub_card">مسابقه چندنفره</div>
                                    </div>
                                </div>
                            </div>

                            <!-- ★ گروه ۲: بازی‌های کلاسیک (RPS + Slot) -->
                            <div class="games-section-title">
                                <i class="fas fa-dice-five"></i>
                                <span data-i18n="classic_games">بازی‌های کلاسیک</span>
                            </div>
                            <div class="games-grid-2col">
                                <div class="game-card-compact" onclick="navTo('rps')">
                                    <img src="sang.png" alt="سنگ کاغذ قیچی" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title" data-i18n="rps_title">سنگ کاغذ قیچی</div>
                                        <div class="game-card-compact-sub" data-i18n="rps_sub_card">سرعت + شانس</div>
                                    </div>
                                </div>
                                <div class="game-card-compact" onclick="navTo('slot')">
                                    <img src="slat.png" alt="اسلات ماشین" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title" data-i18n="slot_title">اسلات ماشین</div>
                                        <div class="game-card-compact-sub" data-i18n="slot_sub_card">سه گردونه — ۲×</div>
                                    </div>
                                </div>
                            </div>

                            <!-- ★ گروه ۳: بازی‌های هیجانی (Mines + Dice) -->
                            <div class="games-section-title">
                                <i class="fas fa-bolt"></i>
                                <span data-i18n="action_games">بازی‌های هیجانی</span>
                            </div>
                            <div class="games-grid-2col">
                                <div class="game-card-compact" onclick="navTo('mines')">
                                    <img src="min.png" alt="مین یاب" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title" data-i18n="mines_title">مین‌یاب</div>
                                        <div class="game-card-compact-sub" data-i18n="mines_sub_card">۵×۵ — تا ۵.۸×</div>
                                    </div>
                                </div>
                                <div class="game-card-compact" onclick="navTo('dice')">
                                    <span class="game-card-new-badge" data-i18n="new_badge">جدید</span>
                                    <img src="tas.png" alt="تاس" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title" data-i18n="dice_title">بازی تاس</div>
                                        <div class="game-card-compact-sub" data-i18n="dice_sub_card">پیش‌بینی مجموع — ۲×</div>
                                    </div>
                                </div>
                            </div>

                            <!-- ★ گروه ۴: بازی‌های فکری -->
                            <div class="games-section-title">
                                <i class="fas fa-brain"></i>
                                <span>بازی‌های فکری</span>
                            </div>
                            <div class="games-grid-2col">
                                <div class="game-card-compact" onclick="navTo('math')">
                                    <span class="game-card-new-badge">جدید</span>
                                    <img src="ramin.png" alt="چالش ریاضی" loading="lazy">
                                    <div class="game-card-compact-body">
                                        <div class="game-card-compact-title">چالش ریاضی</div>
                                        <div class="game-card-compact-sub">محاسبه سریع — تا ۵۰٪</div>
                                    </div>
                                </div>
                            </div>

                        </div>
            <div class="games-info">
                <i class="fas fa-circle-info"></i>
                <div><span data-i18n="games_info_1">برای شروع، روی یکی از بازی‌ها ضربه بزنید. موجودی شما به صورت</span> <b data-i18n="points">استارز</b> <span data-i18n="games_info_2">محاسبه می‌شود.</span></div>
            </div>

            <!-- ★★★ بخش قرعه‌کشی (Lottery) — زیر بازی‌ها ★★★ -->
            <div class="games-section-title" style="margin-top:18px">
                <i class="fas fa-trophy"></i>
                <span data-i18n="lottery_section_title">🎟 قرعه‌کشی‌های فعال</span>
            </div>
            <div id="lotteryHomeList" style="display:flex;flex-direction:column;gap:10px">
                <div class="empty-state" style="padding:20px 10px">
                    <i class="fas fa-trophy"></i>
                    <p style="font-size:12px" data-i18n="lottery_loading">در حال بارگذاری قرعه‌کشی‌ها...</p>
                </div>
            </div>
            <button class="btn btn-gold" style="margin-top:10px" onclick="navTo('lottery')">
                <i class="fas fa-ticket"></i> <span data-i18n="lottery_view_all">مشاهده همه قرعه‌کشی‌ها و بلیت‌های من</span>
            </button>
        </div>

        <!-- ★★★ صفحه قرعه‌کشی (Lottery) ★★★ -->
        <div class="view" id="view-lottery" data-view="lottery">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="lottery_title">🎟 قرعه‌کشی</div>
                    <div class="ph-sub" data-i18n="lottery_sub">بلیت بخر و برنده جایزه شو</div>
                </div>
            </div>

            <!-- بنر اطلاعات قیمت بلیت -->
            <div class="card" style="background:linear-gradient(145deg,rgba(255,210,74,0.10),#000000);border-color:rgba(255,210,74,0.25);text-align:center">
                <div style="font-size:13px;color:var(--muted);margin-bottom:6px" data-i18n="lottery_ticket_price_label">قیمت هر بلیت</div>
                <div style="font-size:24px;font-weight:900;color:var(--gold)" id="lotteryTicketPriceDisplay">۱ استارز</div>
                <div style="font-size:11px;color:var(--muted);margin-top:6px" data-i18n="lottery_ticket_format">شماره بلیت: ۷ رقمی یکتا</div>
            </div>

            <!-- لیست قرعه‌کشی‌های فعال -->
            <div class="games-section-title">
                <i class="fas fa-fire"></i>
                <span data-i18n="lottery_active">قرعه‌کشی‌های فعال</span>
            </div>
            <div id="lotteryActiveList" style="display:flex;flex-direction:column;gap:10px;margin-bottom:14px">
                <div class="empty-state" style="padding:20px 10px">
                    <i class="fas fa-spinner fa-spin"></i>
                    <p style="font-size:12px" data-i18n="lottery_loading">در حال بارگذاری...</p>
                </div>
            </div>

            <!-- بلیت‌های من -->
            <div class="games-section-title">
                <i class="fas fa-ticket"></i>
                <span data-i18n="lottery_my_tickets">بلیت‌های من</span>
            </div>
            <div id="lotteryMyTicketsList" style="display:flex;flex-direction:column;gap:8px;margin-bottom:14px">
                <div class="empty-state" style="padding:20px 10px">
                    <i class="fas fa-inbox"></i>
                    <p style="font-size:12px" data-i18n="lottery_no_tickets">شما هنوز بلیتی نخریده‌اید</p>
                </div>
            </div>

            <!-- قوانین قرعه‌کشی -->
            <div class="slot-paytable">
                <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> <span data-i18n="lottery_rules_title">قوانین قرعه‌کشی</span></div>
                <div style="font-size:12px;color:var(--muted);line-height:1.7;padding:4px 6px" id="lotteryRulesText">
                    • <span data-i18n="lottery_rule_1">هر بلیت قیمت ثابت ۱ استارز دارد.</span><br>
                    • <span data-i18n="lottery_rule_2">به هر کاربر یک شماره بلیت ۷ رقمی یکتا تعلق می‌گیرد.</span><br>
                    • <span data-i18n="lottery_rule_3">قرعه‌کشی در زمان مقرر به‌صورت خودکار انجام می‌شود.</span><br>
                    • <span data-i18n="lottery_rule_4">اگر همه بلیت‌ها قبل از زمان مقرر فروخته شوند، قرعه‌کشی زودتر انجام می‌شود.</span><br>
                    • <span data-i18n="lottery_rule_5">برنده به‌صورت تصادفی از بین تمام بلیت‌های فروخته‌شده انتخاب می‌شود.</span><br>
                    • <span data-i18n="lottery_rule_6">جایزه مستقیماً به موجودی برنده اضافه می‌شود.</span><br>
                    • <b style="color:var(--gold)" data-i18n="lottery_rule_7">سه وضعیت بلیت: در انتظار قرعه‌کشی / برنده شده / برنده نشده</b>
                </div>
            </div>
        </div>

        <!-- ===== صفحه بازی انفجار ===== -->
        <div class="view" id="view-crash" data-view="crash">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="crash_game">بازی انفجار</div>
                    <div class="ph-sub" data-i18n="cashout_before_crash">قبل از انفجار برداشت کنید</div>
                </div>
            </div>
            <div class="game-area" style="display:flex;flex-direction:column;flex:1;min-height:0">
                <div class="mult-box">
                    <div class="mult-badge" id="multBadge"><i class="fas fa-circle" style="font-size:6px"></i> در انتظار</div>
                    <div class="mult" id="multDisp">1.00<span class="x">x</span></div>
                </div>
                <div class="status-line" id="statusLine" data-i18n="waiting_start">در انتظار شروع</div>

                <div class="chart-wrap">
                    <div class="chart-particles" aria-hidden="true"></div>
                    <div class="chart-glow-orb" id="chartGlowOrb" aria-hidden="true"></div>
                    <canvas id="chartCanvas"></canvas>

                    <!-- ★ موشک کارتونی (الهام از کد نمونه) — در حالت running پرواز می‌کند -->
                    <div class="crash-rocket" id="crashRocket" aria-hidden="true">
                        <svg viewBox="0 0 240 250" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="موشک">
                            <g class="rocket-flame">
                                <path d="M103 189 Q88 216 120 248 Q152 216 137 189Z" fill="#ff924d" />
                                <path d="M110 192 Q102 218 120 237 Q138 218 130 192Z" fill="#ffe381" />
                            </g>
                            <ellipse cx="120" cy="226" rx="54" ry="9" fill="#1b143b" opacity=".25" />
                            <path d="M95 145 Q60 153 56 206 L95 191Z" fill="#ff759c" stroke="#953f79" stroke-width="4" stroke-linejoin="round" />
                            <path d="M145 145 Q180 153 184 206 L145 191Z" fill="#ff759c" stroke="#953f79" stroke-width="4" stroke-linejoin="round" />
                            <path d="M94 183 L94 205 Q120 219 146 205 L146 183Z" fill="#9c72b5" stroke="#694b87" stroke-width="4" />
                            <path d="M120 14 Q75 52 79 126 Q80 171 95 195 Q120 205 145 195 Q160 171 161 126 Q165 52 120 14Z" fill="#f8f0e7" stroke="#795f91" stroke-width="5" stroke-linejoin="round" />
                            <path d="M120 14 Q95 35 84 68 Q120 83 156 68 Q145 35 120 14Z" fill="#ff759c" stroke="#9b4d7d" stroke-width="4" />
                            <path d="M86 158 Q120 176 154 158 L146 195 Q120 205 95 195Z" fill="#ffd76f" opacity=".95" />
                            <circle cx="120" cy="111" r="29" fill="#56457c" stroke="#a586b2" stroke-width="5" />
                            <circle cx="120" cy="111" r="22" fill="#75d9ef" />
                            <path d="M105 101 Q118 87 134 98" fill="none" stroke="#eaffff" stroke-width="5" stroke-linecap="round" opacity=".8" />
                            <circle cx="111" cy="111" r="2.5" fill="#30455b" />
                            <circle cx="129" cy="111" r="2.5" fill="#30455b" />
                            <path d="M112 120 Q120 127 128 120" fill="none" stroke="#30455b" stroke-width="2.5" stroke-linecap="round" />
                            <path d="M72 78 L65 65 M169 85 L180 73 M54 122 L42 122" stroke="#ffd76f" stroke-width="4" stroke-linecap="round" />
                        </svg>
                    </div>

                    <div class="exp-ov" id="expOv">
                        <div class="exp-flash"></div>
                        <div class="exp-ring"></div>
                        <div class="exp-ring" style="animation-delay:.15s"></div>
                        <div class="exp-ring" style="animation-delay:.3s"></div>
                    </div>
                    <div class="win-banner" id="winBanner">
                        <div class="win-amount">+0</div>
                        <div class="win-label" data-i18n="win_banner_label">برداشت موفق</div>
                    </div>
                </div>

                <div class="hist-row" id="histRow"></div>

                <!-- ★ لیست بازیکنان این دور (زنده) — مثل بازی آرنا -->
              

                <div class="countdown-bar" id="cdBar" style="display:none"><div class="countdown-fill" id="cdFill"></div></div>

                <div class="bet-section">
                    <div class="bet-label"><i class="fas fa-wallet"></i> <span data-i18n="bet_amount_pts_min">مبلغ شرط (استارز) — حداقل:</span> <b>۱</b></div>
                    <div class="bet-input-wrap">
                        <input type="text" class="bet-input" id="betInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
                    </div>
                    <div class="quick-row" id="quickRow">
                        <button class="qbtn" onclick="setBet(1)">۱</button>
                        <button class="qbtn" onclick="setBet(5)">۵</button>
                        <button class="qbtn" onclick="setBet(10)">۱۰</button>
                        <button class="qbtn" onclick="setBet(50)">۵۰</button>
                    </div>
                    <div class="hd-row" id="hdRow">
                        <button class="hdbtn" onclick="halfBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
                        <button class="hdbtn" onclick="doubleBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
                        <button class="autobet-btn" id="autoBetBtn" onclick="toggleAutoBet()">
                            <i class="fas fa-robot"></i> <span id="autoBetLabel" data-i18n="auto_bet">شرط خودکار</span>
                        </button>
                    </div>
                    <!-- ★ برداشت خودکار (Auto-Cashout) -->
                    <div style="display:flex;align-items:center;gap:8px;margin-top:6px;padding:8px;background:rgba(0,217,155,0.06);border:1px solid rgba(0,217,155,0.15);border-radius:10px">
                        <label class="toggle-switch" style="flex-shrink:0">
                            <input type="checkbox" id="autoCashoutToggle" onchange="toggleAutoCashout()">
                            <span class="toggle-slider"></span>
                        </label>
                        <div style="flex:1;font-size:11px;color:var(--muted);font-weight:600">برداشت خودکار در ضریب:</div>
                        <input type="text" id="autoCashoutInput" value="2.00" inputmode="decimal" style="width:60px;background:rgba(0,0,0,0.6);border:1px solid var(--border-strong);border-radius:8px;padding:6px 8px;color:#fff;font-size:14px;font-weight:800;text-align:center;outline:none;font-feature-settings:'tnum'" onchange="updateAutoCashoutMult()">
                        <span style="font-size:12px;font-weight:800;color:var(--success)">×</span>
                    </div>
                </div>

                <div class="bottom-action">
                    <button class="act-btn bet" id="actBtn" type="button">
                        <span class="lbl" id="actLbl" data-i18n="place_bet">شرط‌بندی کنید</span>
                        <span class="sub" id="actSub">مبلغ: ۱ استارز</span>
                    </button>
                </div>
                  <div class="card" style="margin-bottom:8px;padding:10px 12px">
                    <div class="card-title" style="margin-bottom:8px">
                        <i class="fas fa-users"></i> <span data-i18n="crash_players_title">بازیکنان این دور</span>
                        <span id="crashPlayerCountBadge" style="margin-right:auto;color:var(--muted);font-size:11px">۰ بازیکن</span>
                    </div>
                    <div id="crashPlayersList" style="display:flex;flex-direction:column;gap:6px;max-height:200px;overflow-y:auto;scrollbar-width:none">
                        <div class="empty-state" style="padding:14px 10px">
                            <i class="fas fa-user"></i>
                            <p style="font-size:11px" data-i18n="no_players_yet">هنوز بازیکنی وارد نشده</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- ===== صفحه سنگ کاغذ قیچی ===== -->
        <div class="view" id="view-rps" data-view="rps">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="rps">سنگ کاغذ قیچی</div>
                    <div class="ph-sub" data-i18n="rps_sub">سیستم اول انتخاب می‌کند، سپس شما</div>
                </div>
            </div>

            <div class="rps-bet-section">
                <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b> <span class="rps-payout-inline">| سود برد: <b id="rpsPayoutVal">+۱</b></span></div>
                <div class="rps-bet-input-wrap">
                    <input type="text" class="rps-bet-input" id="rpsBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
                </div>
                <div class="rps-quick-row" id="rpsQuickRow">
                    <button class="qbtn" onclick="setRpsBet(1)">۱</button>
                    <button class="qbtn" onclick="setRpsBet(5)">۵</button>
                    <button class="qbtn" onclick="setRpsBet(10)">۱۰</button>
                    <button class="qbtn" onclick="setRpsBet(50)">۵۰</button>
                </div>
                <div class="rps-hd-row" id="rpsHdRow">
                    <button class="hdbtn" onclick="halfRpsBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
                    <button class="hdbtn" onclick="doubleRpsBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
                </div>
            </div>

            <div class="rps-arena" id="rpsArena">
                <div class="rps-side">
                    <div class="rps-label system" id="rpsSystemLabel" data-i18n="system">سیستم</div>
                    <div class="rps-choice idle" id="rpsSystemChoice">❓</div>
                </div>
                <div class="rps-vs">VS</div>
                <div class="rps-side">
                    <div class="rps-label user" id="rpsUserLabel" data-i18n="you">شما</div>
                    <div class="rps-choice idle" id="rpsUserChoice">❓</div>
                </div>
            </div>

            <div class="rps-countdown" id="rpsCountdown"><div class="rps-countdown-fill" id="rpsCountdownFill"></div></div>

            <div class="rps-status" id="rpsStatus" data-i18n="select_to_start">برای شروع، یکی را انتخاب کنید</div>

            <div class="rps-buttons" id="rpsButtons">
                <button class="rps-btn" data-choice="rock" onclick="playRps('rock', this)">
                    <span class="rps-emoji">🪨</span>
                    <span data-i18n="rock">سنگ</span>
                </button>
                <button class="rps-btn" data-choice="paper" onclick="playRps('paper', this)">
                    <span class="rps-emoji">📄</span>
                    <span data-i18n="paper">کاغذ</span>
                </button>
                <button class="rps-btn" data-choice="scissors" onclick="playRps('scissors', this)">
                    <span class="rps-emoji">✂️</span>
                    <span data-i18n="scissors">قیچی</span>
                </button>
            </div>

            <div class="rps-result-info" id="rpsResultInfo"></div>

            <button class="btn btn-primary" id="rpsPlayAgain" style="display:none;margin-top:14px" onclick="resetRps()">
                <i class="fas fa-rotate-right"></i> <span data-i18n="play_again">بازی مجدد</span>
            </button>

            <div class="rps-hist-label" data-i18n="game_history">تاریخچه بازی‌های اخیر</div>
            <div class="rps-history" id="rpsHistory"></div>
        </div>

        <!-- ===== صفحه اسلات ماشین ===== -->
        <div class="view" id="view-slot" data-view="slot">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="slot_machine">اسلات ماشین</div>
                    <div class="ph-sub" data-i18n="slot_sub">سه گردونه را بچرخان و برنده شو</div>
                </div>
            </div>

            <div class="rps-bet-section">
                <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b></div>
                <div class="rps-bet-input-wrap">
                    <input type="text" class="rps-bet-input" id="slotBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
                </div>
                <div class="rps-quick-row" id="slotQuickRow">
                    <button class="qbtn" onclick="setSlotBet(1)">۱</button>
                    <button class="qbtn" onclick="setSlotBet(5)">۵</button>
                    <button class="qbtn" onclick="setSlotBet(10)">۱۰</button>
                    <button class="qbtn" onclick="setSlotBet(50)">۵۰</button>
                </div>
                <div class="rps-hd-row" id="slotHdRow">
                    <button class="hdbtn" onclick="halfSlotBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
                    <button class="hdbtn" onclick="doubleSlotBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
                </div>
            </div>

            <div class="slot-machine" id="slotMachine">
                <div class="slot-payline"></div>
                <div class="slot-reels">
                    <div class="slot-reel" id="slotReel0"><div class="slot-strip" id="slotStrip0"></div></div>
                    <div class="slot-reel" id="slotReel1"><div class="slot-strip" id="slotStrip1"></div></div>
                    <div class="slot-reel" id="slotReel2"><div class="slot-strip" id="slotStrip2"></div></div>
                </div>
            </div>

            <div class="slot-status" id="slotStatus" data-i18n="spin">برای شروع، دکمه چرخش را بزن</div>

            <button class="slot-spin-btn" id="slotSpinBtn" onclick="spinSlots()">
                <i class="fas fa-rotate"></i> <span data-i18n="spin">چرخش</span>
            </button>

            <div class="rps-result-info" id="slotResultInfo"></div>

            <button class="btn btn-primary" id="slotPlayAgain" style="display:none;margin-top:14px" onclick="resetSlot()">
                <i class="fas fa-rotate-right"></i> <span data-i18n="play_again">بازی مجدد</span>
            </button>

            <div class="rps-hist-label" data-i18n="game_history">تاریخچه بازی‌های اخیر</div>
            <div class="rps-history" id="slotHistory"></div>

           <div class="slot-paytable">
    <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> ضریب پرداخت</div>
    <div class="dice-paytable-grid" id="dicePaytable"></div>
</div>
        </div>

        <!-- ★ ===== صفحه چالش ریاضی (Math Challenge) ===== -->
        <div class="view" id="view-math" data-view="math">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title">🧮 چالش ریاضی</div>
                    <div class="ph-sub">جواب درست بده و پاداش بگیر</div>
                </div>
            </div>

            <div class="rps-bet-section">
                <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b></div>
                <div class="rps-bet-input-wrap">
                    <input type="text" class="rps-bet-input" id="mathBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
                </div>
                <div class="rps-quick-row" id="mathQuickRow">
                    <button class="qbtn" onclick="setMathBet(1)">۱</button>
                    <button class="qbtn" onclick="setMathBet(5)">۵</button>
                    <button class="qbtn" onclick="setMathBet(10)">۱۰</button>
                    <button class="qbtn" onclick="setMathBet(50)">۵۰</button>
                </div>
                <div class="rps-hd-row" id="mathHdRow">
                    <button class="hdbtn" onclick="halfMathBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
                    <button class="hdbtn" onclick="doubleMathBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
                </div>
            </div>

            <div class="mines-info">
                <div class="mines-info-box">
                    <div class="mib-label" data-i18n="stage">مرحله</div>
                    <div class="mib-value" id="mathStage">۰</div>
                </div>
                <div class="mines-info-box highlight">
                    <div class="mib-label" data-i18n="total_cashout">جمع برداشت</div>
                    <div class="mib-value" id="mathReward">۰</div>
                </div>
                <div class="mines-info-box">
                    <div class="mib-label">پاداش مرحله بعد</div>
                    <div class="mib-value" id="mathStageReward">۰</div>
                </div>
            </div>

            <div class="math-arena" id="mathArena">
                <div class="math-timer-wrap" id="mathTimerWrap" style="display:none">
                    <div class="math-timer-bar"><div class="math-timer-fill" id="mathTimerFill"></div></div>
                    <div class="math-timer-text" id="mathTimerText">۳</div>
                </div>
                <div class="math-problem idle" id="mathProblem">؟</div>
                <div class="math-options" id="mathOptions">
                    <button class="math-option-btn" disabled>—</button>
                    <button class="math-option-btn" disabled>—</button>
                    <button class="math-option-btn" disabled>—</button>
                </div>
            </div>

            <div class="mines-status" id="mathStatus" data-i18n="start_mining">برای شروع، دکمه زیر را بزن</div>

            <div class="mines-actions">
                <button class="btn btn-primary" id="mathStartBtn" onclick="mathStartGame()">
                    <i class="fas fa-play"></i> <span data-i18n="start_game">شروع بازی</span>
                </button>
                <button class="btn mines-cashout-btn" id="mathCashoutBtn" style="display:none" onclick="mathCashOut()">
                    <i class="fas fa-hand-holding-dollar"></i> <span data-i18n="cashout_btn">برداشت</span> (<span id="mathCashoutAmount">۰</span>)
                </button>
            </div>

            <button class="btn btn-primary" id="mathPlayAgain" style="display:none;margin-bottom:14px" onclick="mathResetGame()">
                <i class="fas fa-rotate-right"></i> <span data-i18n="play_again">بازی مجدد</span>
            </button>

            <div class="rps-result-info" id="mathResultInfo"></div>

            <div class="rps-hist-label" data-i18n="game_history">تاریخچه بازی‌های اخیر</div>
            <div class="rps-history" id="mathHistory"></div>

            <div class="slot-paytable">
                <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> قوانین چالش ریاضی</div>
                <div style="font-size:12px;color:var(--muted);line-height:1.7;padding:4px 6px">
                    • یک مسئله ریاضی نمایش داده می‌شود با ۳ گزینه جواب.<br>
                    • جواب‌های غلط بسیار نزدیک به جواب درست هستند (اختلاف ۱ تا ۵).<br>
                    • هر جواب درست → مرحله بعد با سختی بیشتر.<br>
                    • <b style="color:var(--gold)">مراحل ۱-۵:</b> پاداش هر مرحله ۱۰٪ مبلغ شرط<br>
                    • <b style="color:var(--gold)">مراحل ۶-۱۰:</b> پاداش هر مرحله ۲۰٪ مبلغ شرط<br>
                    • <b style="color:var(--gold)">مراحل ۱۱+:</b> پاداش هر مرحله ۵۰٪ مبلغ شرط<br>
                    • می‌توانید هر زمان دکمه «برداشت» را بزنید و پاداش جمع‌شده را بگیرید.<br>
                    • <b style="color:var(--danger-2)">جواب غلط = باخت کل شرط.</b><br>
                    • <b style="color:var(--danger-2)">⏱ زمان پاسخ هر مرحله: ۳ ثانیه.</b> اگر در ۳ ثانیه جواب ندهید، باخت می‌کنید.<br>
                    • مراحل اول: اعداد ۲ رقمی با جمع و تفریق.<br>
                    • مراحل ۴-۶: اعداد ۲ رقمی با چهار عمل اصلی.<br>
                    • مراحل ۷-۱۰: اعداد ۳ رقمی با چهار عمل اصلی.<br>
                    • مراحل ۱۱+: اعداد ۴ رقمی با چهار عمل اصلی.
                </div>
            </div>
        </div>

        <!-- ===== صفحه مین‌یاب ===== -->
        <div class="view" id="view-mines" data-view="mines">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="mines">مین‌یاب</div>
                    <div class="ph-sub" data-i18n="mines_sub">خانه‌های امن را باز کن، هر مرحله استارز بیشتر</div>
                </div>
            </div>

            <div class="rps-bet-section">
                <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b> <span class="rps-payout-inline">| پاداش خانه: <b>۱۰٪</b> شرط</span></div>
                <div class="rps-bet-input-wrap">
                    <input type="text" class="rps-bet-input" id="minesBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
                </div>
                <div class="rps-quick-row" id="minesQuickRow">
                    <button class="qbtn" onclick="setMinesBet(1)">۱</button>
                    <button class="qbtn" onclick="setMinesBet(5)">۵</button>
                    <button class="qbtn" onclick="setMinesBet(10)">۱۰</button>
                    <button class="qbtn" onclick="setMinesBet(50)">۵۰</button>
                </div>
                <div class="rps-hd-row" id="minesHdRow">
                    <button class="hdbtn" onclick="halfMinesBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
                    <button class="hdbtn" onclick="doubleMinesBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
                </div>
            </div>

            <div class="mines-info">
                <div class="mines-info-box">
                    <div class="mib-label" data-i18n="stage">مرحله</div>
                    <div class="mib-value" id="minesStage">۰</div>
                </div>
                <div class="mines-info-box highlight">
                    <div class="mib-label" data-i18n="total_cashout">جمع برداشت</div>
                    <div class="mib-value" id="minesReward">۰</div>
                </div>
                <div class="mines-info-box danger">
                    <div class="mib-label" data-i18n="mines_left">مین‌های باقی‌مانده</div>
                    <div class="mib-value" id="minesCount">۵</div>
                </div>
            </div>

            <div class="mines-grid" id="minesGrid"></div>

            <div class="mines-status" id="minesStatus" data-i18n="start_mining">برای شروع، دکمه زیر را بزن</div>

            <div class="mines-actions">
                <button class="btn btn-primary" id="minesStartBtn" onclick="minesStartGame()">
                    <i class="fas fa-play"></i> <span data-i18n="start_game">شروع بازی</span>
                </button>
                <button class="btn mines-cashout-btn" id="minesCashoutBtn" style="display:none" onclick="minesCashOut()">
                    <i class="fas fa-hand-holding-dollar"></i> <span data-i18n="cashout_btn">برداشت</span> (<span id="minesCashoutAmount">۰</span>)
                </button>
            </div>

            <button class="btn btn-primary" id="minesPlayAgain" style="display:none;margin-bottom:14px" onclick="minesResetGame()">
                <i class="fas fa-rotate-right"></i> <span data-i18n="play_again">بازی مجدد</span>
            </button>

            <div class="rps-result-info" id="minesResultInfo"></div>

            <div class="rps-hist-label" data-i18n="game_history">تاریخچه بازی‌های اخیر</div>
            <div class="rps-history" id="minesHistory"></div>

            <div class="slot-paytable">
                <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> <span data-i18n="mines_rules">قوانین مین‌یاب</span></div>
                <div style="font-size:12px;color:var(--muted);line-height:1.7;padding:4px 6px">
                    • <span data-i18n="mines_rule_text_1">صفحه ۵×۵ (۲۵ خانه) با ۵ مین مخفی.</span><br>
                    • <span data-i18n="mines_rule_text_2">هر خانه امن = ۱۰٪ مبلغ شرط پاداش (هر مرحله ۲٪ بیشتر).</span><br>
                    • <span data-i18n="mines_rule_text_3">مثال شرط ۱۰۰: مرحله ۱ = ۱۰، مرحله ۲ = ۱۲، مرحله ۳ = ۱۴ استارز...</span><br>
                    • <span data-i18n="mines_rule_text_4">مثال شرط ۱۰۰۰: مرحله ۱ = ۱۰۰، مرحله ۲ = ۱۲۰، مرحله ۳ = ۱۴۰ استارز...</span><br>
                    • <span data-i18n="mines_rule_text_5">می‌توانید هر زمان دکمه «برداشت» را بزنید و استارز جمع‌شده را بگیرید.</span><br>
                    • <span data-i18n="mines_rule_text_6">اگر خانه مین را باز کنید، کل شرط را از دست می‌دهید.</span><br>
                    • <span data-i18n="mines_rule_text_7">اگر همه ۲۰ خانه امن را باز کنید، حداکثر پاداش (حدود ۵.۸ برابر شرط) را می‌برید.</span>
                </div>
            </div>
        </div>

        <!-- ★ ===== صفحه بازی دوز ۵×۵ ===== -->
        <div class="view" id="view-tictactoe" data-view="tictactoe">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="ttt">بازی دوز ۵×۵</div>
                    <div class="ph-sub" data-i18n="ttt_sub">آنلاین با حریف واقعی — ۴ مهره برای برد</div>
                </div>
            </div>

            <!-- ★ حالت لابی: انتخاب شرط + لیست اتاق‌های منتظر -->
            <div id="tttLobby">
                <div class="card" style="background:linear-gradient(145deg,#0c0a10,#000000)">
                    <div class="card-title"><i class="fas fa-coins"></i> ثبت شرط و ساخت اتاق</div>
                    <div class="bet-label" style="font-size:11px;color:var(--muted);margin-bottom:6px;font-weight:600">
                        مبلغ شرط (استارز) — حداقل: <b style="color:var(--gold)">۱</b>
                    </div>
                    <div class="input-wrap" style="margin-bottom:10px">
                        <input type="text" class="input" id="tttWagerInput" value="1" inputmode="decimal" placeholder="مثال: ۱" aria-label="مبلغ شرط">
                    </div>
                    <div class="quick-row" id="tttQuickRow" style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px">
                        <button class="qbtn" onclick="tttSetWager(1)">۱</button>
                        <button class="qbtn" onclick="tttSetWager(5)">۵</button>
                        <button class="qbtn" onclick="tttSetWager(10)">۱۰</button>
                        <button class="qbtn" onclick="tttSetWager(50)">۵۰</button>
                    </div>
                    <button class="btn btn-primary" onclick="tttCreateRoom()">
                        <i class="fas fa-plus-circle"></i> <span data-i18n="create_room">ساخت اتاق و منتظر حریف</span>
                    </button>
                </div>

                <!-- ★ نمایش اتاق خود کاربر (اگر دارد) -->
                <div class="card" id="tttMyRoomCard" style="display:none;background:linear-gradient(145deg,rgba(0,217,155,0.12),#000000);border-color:rgba(0,217,155,0.3)">
                    <div class="card-title" style="color:var(--success)"><i class="fas fa-hourglass-half"></i> اتاق شما در انتظار حریف</div>
                    <div style="font-size:13px;color:var(--fg-2);line-height:1.7;margin-bottom:12px">
                        شما با شرط <b style="color:var(--gold)" id="tttMyRoomWager">۱</b> استارز منتظر حریف هستید.
                        <br>به محض اینکه حریفی پیدا شود، بازی شروع می‌شود.
                        <br>⏱ اگر تا ۲ دقیقه حریفی پیدا نشد، اتاق به‌صورت خودکار لغو می‌شود.
                    </div>
                    <button class="btn btn-danger" onclick="tttCancelMyRoom()">
                        <i class="fas fa-times"></i> <span data-i18n="cancel_room">لغو اتاق</span>
                    </button>
                </div>

                <!-- ★ لیست اتاق‌های منتظر دیگران -->
                <div class="card">
                    <div class="card-title"><i class="fas fa-users"></i> اتاق‌های منتظر حریف</div>
                    <div id="tttRoomsList" style="display:flex;flex-direction:column;gap:8px">
                        <div class="empty-state" style="padding:20px 10px">
                            <i class="fas fa-search"></i>
                            <p style="font-size:12px">در حال بارگذاری اتاق‌ها...</p>
                        </div>
                    </div>
                    <button class="btn btn-ghost" style="margin-top:10px" onclick="tttRefreshRooms()">
                        <i class="fas fa-rotate"></i> <span data-i18n="refresh_list">به‌روزرسانی لیست</span>
                    </button>
                </div>

                <div class="card" style="background:rgba(45,112,255,0.06);border:1px dashed var(--border-strong)">
                    <div style="font-size:12px;color:var(--muted);line-height:1.7">
                        <b style="color:var(--fg-2)" data-i18n="ttt_rules">قوانین بازی دوز ۵×۵:</b><br>
                        • <span data-i18n="ttt_rule_text_1">تخته ۵×۵ (۲۵ خانه).</span><br>
                        • <span data-i18n="ttt_rule_text_2">برای برد باید ۴ مهره پشت سر هم (افقی، عمودی یا مورب) قرار دهید.</span><br>
                        • <span data-i18n="ttt_rule_text_3">بازیکن اول به‌صورت تصادفی انتخاب می‌شود.</span><br>
                        • <span data-i18n="ttt_rule_text_4">هر حرکت ۳۰ ثانیه وقت دارد — در غیر این صورت حریف برنده می‌شود.</span><br>
                        • <span data-i18n="ttt_rule_text_5">برنده کل شرط هر دو را می‌برد.</span><br>
                        • <span data-i18n="ttt_rule_text_6">در صورت مساوی، شرط‌ها به هر دو برگردانده می‌شود.</span>
                    </div>
                </div>
            </div>

            <!-- ★ حالت بازی: تخته + اطلاعات -->
            <div id="tttGame" style="display:none">
                <div class="card" style="background:linear-gradient(145deg,#0c0a10,#000000)">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
                        <div>
                            <div style="font-size:11px;color:var(--muted)">شرط کل بازی</div>
                            <div style="font-size:18px;font-weight:900;color:var(--gold)" id="tttWagerTotal">۰</div>
                        </div>
                        <div style="text-align:center">
                            <div style="font-size:11px;color:var(--muted)" id="tttTurnLabel">نوبت شما</div>
                            <div style="font-size:18px;font-weight:900;color:var(--accent-3)" id="tttTimerDisplay">۳۰</div>
                        </div>
                        <div style="text-align:left">
                            <div style="font-size:11px;color:var(--muted)">حریف</div>
                            <div style="display:flex;align-items:center;gap:6px;justify-content:flex-end">
                                <div id="tttOppAvatar" style="width:26px;height:26px;border-radius:50%;background:var(--card-3);display:flex;align-items:center;justify-content:center;font-size:11px;color:var(--muted);flex-shrink:0;overflow:hidden"><i class="fas fa-user"></i></div>
                                <div style="font-size:13px;font-weight:700;color:#fff" id="tttOpponentName">ناشناس</div>
                            </div>
                        </div>
                    </div>
                    <div style="height:3px;background:#1a1a1a;border-radius:3px;overflow:hidden;margin-bottom:10px">
                        <div id="tttTimerBar" style="height:100%;background:linear-gradient(90deg,var(--gold-2),var(--gold));box-shadow:0 0 9px var(--gold-glow);width:100%;transition:width 1s linear;border-radius:3px"></div>
                    </div>
                </div>

                <!-- تخته ۵×۵ -->
                <div class="ttt-board" id="tttBoard"></div>

                <div style="text-align:center;font-size:13px;font-weight:700;color:var(--fg-2);min-height:24px;margin:10px 0" id="tttStatus"></div>

                <button class="btn btn-danger" id="tttLeaveBtn" onclick="tttLeaveGame()">
                    <i class="fas fa-flag"></i> <span data-i18n="surrender">تسلیم شدن</span>
                </button>

                <button class="btn btn-primary" id="tttPlayAgainBtn" style="display:none;margin-top:10px" onclick="tttResetToLobby()">
                    <i class="fas fa-rotate-right"></i> <span data-i18n="back_to_lobby">بازگشت به لابی</span>
                </button>
            </div>
        </div>
<!-- ★ ===== صفحه بازی تاس (Dice) ===== -->
<div class="view" id="view-dice" data-view="dice">
    <div class="page-head">
        <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
        <div>
            <div class="ph-title" data-i18n="dice">🎲 بازی تاس</div>
            <div class="ph-sub" data-i18n="dice_sub">مجموع دو تاس را پیش‌بینی کن</div>
        </div>
    </div>

    <div class="rps-bet-section">
        <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b></div>
        <div class="rps-bet-input-wrap">
            <input type="text" class="rps-bet-input" id="diceBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
        </div>
        <div class="rps-quick-row" id="diceQuickRow">
            <button class="qbtn" onclick="setDiceBet(1)">۱</button>
            <button class="qbtn" onclick="setDiceBet(5)">۵</button>
            <button class="qbtn" onclick="setDiceBet(10)">۱۰</button>
            <button class="qbtn" onclick="setDiceBet(50)">۵۰</button>
        </div>
        <div class="rps-hd-row" id="diceHdRow">
            <button class="hdbtn" onclick="halfDiceBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
            <button class="hdbtn" onclick="doubleDiceBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
        </div>
    </div>

    <div class="dice-arena" id="diceArena">
        <div class="dice-wrap">
            <div class="dice die" id="die1">⚀</div>
            <div class="dice die" id="die2">⚀</div>
        </div>
        <div class="dice-sum-box">
            <div class="dice-sum-label">مجموع</div>
            <div class="dice-sum-val" id="diceSum">—</div>
        </div>
    </div>

    <div class="dice-predict-section">
        <div class="dice-predict-label" data-i18n="predict_sum">پیش‌بینی مجموع دو تاس (۲ تا ۱۲):</div>
        <div class="dice-predict-grid" id="dicePredictGrid"></div>
    </div>

    <button class="slot-spin-btn" id="diceRollBtn" onclick="rollDice()">
        <i class="fas fa-dice"></i> <span data-i18n="roll_dice">پرتاب تاس</span>
    </button>

    <div class="rps-result-info" id="diceResultInfo"></div>
    <div class="dice-status" id="diceStatus" data-i18n="predict_first">یک عدد را پیش‌بینی کنید و پرتاب کنید</div>

    <button class="btn btn-primary" id="dicePlayAgain" style="display:none;margin-top:14px" onclick="resetDice()">
        <i class="fas fa-rotate-right"></i> <span data-i18n="play_again">بازی مجدد</span>
    </button>

    <div class="rps-hist-label" data-i18n="game_history">تاریخچه بازی‌های اخیر</div>
    <div class="rps-history" id="diceHistory"></div>

    <div class="slot-paytable">
        <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> جدول ضریب‌ها</div>
        <div class="dice-paytable-grid" id="dicePaytable"></div>
    </div>
</div>
<!-- ★ ===== صفحه بازی گرم یا سرد چندنفره (Hot or Cold Multiplayer) ===== -->
<div class="view" id="view-hotcold" data-view="hotcold">
    <div class="page-head">
        <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
        <div>
            <div class="ph-title" data-i18n="hotcold">🔥 گرم یا سرد ❄️</div>
            <div class="ph-sub" data-i18n="hotcold_sub">تیم برنده کل استخر را می‌برد</div>
        </div>
    </div>

    <!-- بوم بازی (همیشه visible، محتوا عوض می‌شود) -->
    <div class="hc-arena" id="hcArena">
        <div class="hc-zone hot">
            <!-- افکت‌های ناحیه گرم: شعله‌های صعودی -->
            <div class="hc-fx hc-fx-hot">
                <span class="hc-flame" style="--d:0s;--x:8%">🔥</span>
                <span class="hc-flame" style="--d:0.7s;--x:22%">🔥</span>
                <span class="hc-flame" style="--d:1.4s;--x:38%">🔥</span>
                <span class="hc-flame" style="--d:0.4s;--x:55%">🔥</span>
                <span class="hc-flame" style="--d:2.1s;--x:70%">🔥</span>
                <span class="hc-flame" style="--d:1.1s;--x:85%">🔥</span>
                <span class="hc-flame" style="--d:1.8s;--x:95%">🔥</span>
            </div>
        </div>
        <div class="hc-zone cold">
            <!-- افکت‌های ناحیه سرد: بارش برف -->
            <div class="hc-fx hc-fx-cold">
                <span class="hc-snowflake" style="--d:0s;--x:8%">❄️</span>
                <span class="hc-snowflake" style="--d:0.9s;--x:25%">❄️</span>
                <span class="hc-snowflake" style="--d:1.7s;--x:42%">❄️</span>
                <span class="hc-snowflake" style="--d:0.5s;--x:58%">❄️</span>
                <span class="hc-snowflake" style="--d:2.3s;--x:72%">❄️</span>
                <span class="hc-snowflake" style="--d:1.3s;--x:88%">❄️</span>
                <span class="hc-snowflake" style="--d:2.8s;--x:96%">❄️</span>
            </div>
        </div>
        <div class="hc-label hot-l">🔥</div>
        <div class="hc-label cold-l">❄️</div>
        <div class="hc-share hot-l" id="hcHotShare">۰</div>
        <div class="hc-share cold-l" id="hcColdShare">۰</div>
        <div class="hc-pick-tag hot-l" id="hcPickTagHot" data-i18n="hotcold_pick_hot">🔥 انتخاب شما</div>
        <div class="hc-pick-tag cold-l" id="hcPickTagCold" data-i18n="hotcold_pick_cold">❄️ انتخاب شما</div>
        <div class="hc-ball" id="hcBall"></div>
        <div class="hc-overlay" id="hcOverlay">
            <div class="hc-ov-title" id="hcOvTitle">—</div>
            <div class="hc-ov-sub" id="hcOvSub">—</div>
        </div>
    </div>

    <div class="hc-status" id="hcStatus" data-i18n="hotcold_select_team">تیم را انتخاب کن و شرط بگذار</div>

    <!-- بخش شرط -->
    <div class="rps-bet-section" id="hcBetSection">
        <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b></div>
        <div class="rps-bet-input-wrap">
            <input type="text" class="rps-bet-input" id="hcBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
        </div>
        <div class="rps-quick-row" id="hcQuickRow">
            <button class="qbtn" onclick="setHcBet(1)">۱</button>
            <button class="qbtn" onclick="setHcBet(5)">۵</button>
            <button class="qbtn" onclick="setHcBet(10)">۱۰</button>
            <button class="qbtn" onclick="setHcBet(50)">۵۰</button>
        </div>
        <div class="rps-hd-row" id="hcHdRow">
            <button class="hdbtn" onclick="halfHcBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
            <button class="hdbtn" onclick="doubleHcBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
        </div>
    </div>

    <!-- انتخاب تیم -->
    <div class="hc-team-grid">
        <button class="hc-team-btn hot" id="hcPickHot" onclick="hcJoinMatch('hot')">
            <span class="hc-team-emoji">🔥</span>
            <span data-i18n="hotcold_team_hot">گرم</span>
            <span class="hc-team-payout" id="hcHotPayout">—</span>
        </button>
        <button class="hc-team-btn cold" id="hcPickCold" onclick="hcJoinMatch('cold')">
            <span class="hc-team-emoji">❄️</span>
            <span data-i18n="hotcold_team_cold">سرد</span>
            <span class="hc-team-payout" id="hcColdPayout">—</span>
        </button>
    </div>

    <!-- دکمه افزایش شرط (در countdown اگر قبلاً شرط گذاشته) -->
    <button class="btn btn-gold" id="hcRaiseBtn" style="display:none;margin-top:10px" onclick="hcRaiseBet()">
        <i class="fas fa-plus"></i> <span data-i18n="hotcold_raise_bet">افزایش شرط</span>
    </button>

    <!-- لیست بازیکنان -->
    <div class="card">
        <div class="card-title">
            <i class="fas fa-users"></i>
            <span data-i18n="hotcold_players">بازیکن</span>
            <span id="hcPlayerCountBadge" style="margin-right:auto;color:var(--muted);font-size:11px">۰</span>
        </div>
        <div id="hcPlayersList" style="display:flex;flex-direction:column;gap:6px">
            <div class="empty-state" style="padding:16px 10px">
                <i class="fas fa-user"></i>
                <p style="font-size:12px" data-i18n="no_players_yet">هنوز بازیکنی وارد نشده</p>
            </div>
        </div>
    </div>

    <!-- کارت جایزه برد (فقط در finished) -->
    <div class="rps-payout-card" id="hcPayoutCard" style="display:none">
        <div class="po-label"><i class="fas fa-trophy"></i> <span id="hcPayoutLabel">جایزه برد شما</span></div>
        <div class="po-val" id="hcPayoutVal">۰</div>
    </div>

    <!-- قوانین -->
    <div class="slot-paytable">
        <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> <span data-i18n="hotcold_rules">قوانین گرم یا سرد</span></div>
        <div style="font-size:12px;color:var(--muted);line-height:1.7;padding:4px 6px">
            • <span data-i18n="hotcold_rule_1">تیم گرم یا سرد را انتخاب کن و شرط بگذار.</span><br>
            • <span data-i18n="hotcold_rule_2">نواحی بر اساس نسبت شرط‌ها تقسیم می‌شود — شرط بیشتر = ناحیه بزرگ‌تر = شانس برد بیشتر.</span><br>
            • <span data-i18n="hotcold_rule_3">توپ ۵ ثانیه با سرعت بالا در زمین حرکت می‌کند.</span><br>
            • <span data-i18n="hotcold_rule_4">هر جا توپ متوقف شود، تیم آن ناحیه برنده است.</span><br>
            • <b style="color:var(--gold)" data-i18n="hotcold_rule_5">تیم برنده کل شرط‌های تیم بازنده را به نسبت شرط خود می‌برد.</b><br>
            • <span data-i18n="hotcold_rule_6">هرچه شرط بیشتر، سهم نسبی بیشتر از استخر بازنده.</span><br>
            • <span data-i18n="hotcold_rule_7">بعد از پایان مسابقه، دور جدید خودکار شروع می‌شود.</span><br>
            • <span data-i18n="hotcold_rule_8">حداقل شرط: ۱ استارز.</span>
        </div>
    </div>

    <!-- ★ تاریخچه ۱۰ بازی اخیر -->
    <div class="card" id="hcHistoryCard" style="margin-top:12px">
        <div class="card-title"><i class="fas fa-clock-rotate-left"></i> <span data-i18n="hotcold_history_title">تاریخچه ۱۰ بازی اخیر</span></div>
        <div id="hcHistoryList" style="display:flex;flex-direction:column;gap:6px">
            <div class="empty-state" style="padding:16px 10px">
                <i class="fas fa-spinner fa-spin"></i>
                <p style="font-size:12px" data-i18n="loading">در حال بارگذاری...</p>
            </div>
        </div>
    </div>
</div>
        <!-- ★ ===== صفحه بازی آرنا (Arena Battle) ===== -->
        <div class="view" id="view-arena" data-view="arena">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="arena">⚔️ نبرد آرنا</div>
                    <div class="ph-sub" data-i18n="arena_sub">قلمروها بر اساس شرط — توپ برنده را تعیین می‌کند</div>
                </div>
            </div>

            <!-- بوم بازی (همیشه-visible، محتوا عوض می‌شود) -->
            <div class="arena-canvas-wrap">
                <canvas id="arenaCanvas" width="900" height="900" aria-label="زمین نبرد آرنا"></canvas>
                <div class="arena-status" id="arenaStatus">برای شروع، شرط را تنظیم و دکمه زیر را بزن</div>
            </div>

            <!-- بخش شرط -->
            <div class="rps-bet-section" id="arenaBetSection">
                <div class="rps-bet-label"><i class="fas fa-coins"></i> مبلغ شرط (استارز) — حداقل: <b>۱</b></div>
                <div class="rps-bet-input-wrap">
                    <input type="text" class="rps-bet-input" id="arenaBetInput" value="1" inputmode="decimal" aria-label="مبلغ شرط">
                </div>
                <div class="rps-quick-row" id="arenaQuickRow">
                    <button class="qbtn" onclick="arenaSetBet(1)">۱</button>
                    <button class="qbtn" onclick="arenaSetBet(5)">۵</button>
                    <button class="qbtn" onclick="arenaSetBet(10)">۱۰</button>
                    <button class="qbtn" onclick="arenaSetBet(50)">۵۰</button>
                </div>
                <div class="rps-hd-row" id="arenaHdRow">
                    <button class="hdbtn" onclick="arenaHalfBet()"><i class="fas fa-scissors"></i> <span data-i18n="half">نصف</span></button>
                    <button class="hdbtn" onclick="arenaDoubleBet()"><i class="fas fa-angles-up"></i> <span data-i18n="double">دوبرابر</span></button>
                </div>
            </div>

            <!-- دکمه شروع/پیوستن به مسابقه -->
            <button class="btn btn-primary" id="arenaStartBtn" onclick="arenaJoinMatch()">
                <i class="fas fa-play"></i> <span data-i18n="start_match">شروع مسابقه</span>
            </button>

            <!-- دکمه افزایش شرط (فقط در countdown) -->
            <button class="btn btn-gold" id="arenaRaiseBtn" style="display:none;margin-top:10px" onclick="arenaRaiseBet()">
                <i class="fas fa-plus"></i> <span data-i18n="raise_bet">افزایش شرط</span> (+<span id="arenaRaiseAmt">۱</span>)
            </button>

            <!-- لیست بازیکنان -->
            <div class="card">
                <div class="card-title"><i class="fas fa-users"></i> بازیکنان مسابقه <span id="arenaPlayerCountBadge" style="margin-right:auto;color:var(--muted);font-size:11px">۰ بازیکن</span></div>
                <div id="arenaPlayersList" style="display:flex;flex-direction:column;gap:6px">
                    <div class="empty-state" style="padding:16px 10px">
                        <i class="fas fa-user"></i>
                        <p style="font-size:12px">هنوز بازیکنی وارد نشده</p>
                    </div>
                </div>
            </div>

            <!-- کارت جایزه برد (فقط در finished) -->
            <div class="rps-payout-card" id="arenaPayoutCard" style="display:none">
                <div class="po-label"><i class="fas fa-trophy"></i> <span id="arenaPayoutLabel">جایزه برد شما</span></div>
                <div class="po-val" id="arenaPayoutVal">۰</div>
            </div>

            <!-- دکمه بازی مجدد -->
            <button class="btn btn-primary" id="arenaPlayAgainBtn" style="display:none;margin-top:10px" onclick="arenaReset()">
                <i class="fas fa-rotate-right"></i> <span data-i18n="play_again">بازی مجدد</span>
            </button>

            <!-- قوانین -->
            <div class="slot-paytable">
                <div class="slot-paytable-title"><i class="fas fa-circle-info"></i> <span data-i18n="arena_rules">قوانین نبرد آرنا</span></div>
                <div style="font-size:12px;color:var(--muted);line-height:1.7;padding:4px 6px" id="arenaRulesText">
                    • <span data-i18n="arena_rule_1">این یک مسابقه مشترک است — همه کاربران یک بازی را می‌بینند.</span><br>
                    • <span data-i18n="arena_rule_2">شرط خود را تعیین کنید و «شروع مسابقه» را بزنید تا به مسابقه فعلی بپیوندید.</span><br>
                    • <span data-i18n="arena_rule_3">در زمان شمارش معکوس می‌توانید شرط خود را افزایش دهید یا بازیکنان دیگر اضافه شوند.</span><br>
                    • <span data-i18n="arena_rule_4">قلمروها بر اساس نسبت شرط‌ها تقسیم می‌شود — شرط بیشتر = قلمرو بزرگ‌تر.</span><br>
                    • <span data-i18n="arena_rule_5">توپ ۱۰ ثانیه حرکت می‌کند و هر جا متوقف شود، صاحب قلمرو برنده کل جایزه می‌شود.</span><br>
                    • <b style="color:var(--gold)" data-i18n="arena_rule_6">برنده به‌صورت کاملاً تصادفی انتخاب می‌شود — هر بازیکن شانس برابر برای برد دارد (بدون توجه به مبلغ شرط).</b><br>
                    • <span data-i18n="arena_rule_7">بعد از پایان مسابقه، دور جدید به‌طور خودکار شروع می‌شود.</span><br>
                    • <span data-i18n="arena_rule_8">حداقل شرط: ۱ استارز.</span>
                </div>
            </div>

            <!-- ★ تاریخچه ۱۰ بازی اخیر آرنا -->
            <div class="card" id="arenaHistoryCard" style="margin-top:12px">
                <div class="card-title"><i class="fas fa-clock-rotate-left"></i> <span data-i18n="arena_history_title">تاریخچه ۱۰ بازی اخیر</span></div>
                <div id="arenaHistoryList" style="display:flex;flex-direction:column;gap:6px">
                    <div class="empty-state" style="padding:16px 10px">
                        <i class="fas fa-spinner fa-spin"></i>
                        <p style="font-size:12px" data-i18n="loading">در حال بارگذاری...</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- ★ ===== صفحه تسک‌ها ===== -->
        <div class="view" id="view-tasks" data-view="tasks">
            <div class="page-head">
                <div>
                    <div class="ph-title" data-i18n="tasks">تسک‌ها</div>
                    <div class="ph-sub" data-i18n="tasks_sub">تسک‌ها را انجام دهید و استارز بگیرید</div>
                </div>
            </div>

            <div class="card" style="background:linear-gradient(145deg,rgba(0,217,155,0.10),#000000);border-color:rgba(0,217,155,0.25)">
                <div style="display:flex;align-items:center;gap:12px">
                    <div style="width:48px;height:48px;border-radius:14px;background:rgba(0,217,155,0.15);display:flex;align-items:center;justify-content:center;font-size:22px;color:var(--success)">
                        <i class="fas fa-check-circle"></i>
                    </div>
                    <div style="flex:1">
                        <div style="font-size:13px;color:var(--muted)">تسک‌های انجام‌شده</div>
                        <div style="font-size:22px;font-weight:900;color:var(--success)" id="tasksDoneCount">۰</div>
                    </div>
                </div>
            </div>

            <!-- ★★★ کارت پاداش نام پروفایل (Profile Username Reward) ★★★ -->
            <div class="card" id="profileUsernameCard" style="background:linear-gradient(145deg,rgba(255,210,74,0.10),#000000);border:1px solid rgba(255,210,74,0.30);position:relative;overflow:hidden">
                <!-- پس‌زمینه تزئینی -->
                <div style="position:absolute;top:-40px;right:-40px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,rgba(255,210,74,0.15),transparent 70%);filter:blur(20px);pointer-events:none"></div>
                <div style="position:relative;z-index:1">
                    <div class="card-title" style="margin-bottom:12px">
                        <i class="fas fa-user-tag" style="color:var(--gold)"></i>
                        <span style="color:var(--gold)">پاداش نام پروفایل</span>
                        <span style="margin-right:auto;background:rgba(255,210,74,0.15);color:var(--gold);padding:3px 10px;border-radius:10px;font-size:10px;font-weight:800">هر ۲۴ ساعت</span>
                    </div>

                    <!-- توضیحات -->
                    <div style="font-size:12px;color:var(--fg-2);line-height:1.7;margin-bottom:12px">
                        یوزرنیم ربات (<b style="color:var(--gold)" id="puBotUsername">@starsbetgame</b>) را در <b>نام نمایشی</b> تلگرام خود قرار دهید و هر ۲۴ ساعت <b style="color:var(--gold)" id="puRewardStars">۵</b> استارز پاداش بگیرید!
                    </div>

                    <!-- راهنمای تنظیم -->
                    <div style="background:rgba(10,10,10,0.6);border:1px solid var(--border);border-radius:10px;padding:10px;margin-bottom:12px">
                        <div style="font-size:11px;color:var(--muted);font-weight:700;margin-bottom:6px">
                            <i class="fas fa-circle-info" style="color:var(--accent-3)"></i> راهنما:
                        </div>
                        <div style="font-size:11px;color:var(--muted-2);line-height:1.7">
                            ۱. به تنظیمات تلگرام بروید<br>
                            ۲. نام (First Name) خود را ویرایش کنید<br>
                            ۳. یوزرنیم ربات را اضافه کنید (مثال: <code style="direction:ltr;color:var(--gold)">ali @starsbetgame</code>)<br>
                            ۴. ذخیره کنید و دکمه «بررسی و دریافت» را بزنید
                        </div>
                    </div>

                    <!-- وضعیت فعلی -->
                    <div id="puStatusBox" style="display:flex;align-items:center;gap:10px;padding:12px;background:rgba(10,10,10,0.7);border-radius:10px;margin-bottom:12px;border:1px solid var(--border)">
                        <div id="puStatusIcon" style="width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:18px;background:rgba(255,77,109,0.15);color:var(--danger-2);flex-shrink:0">
                            <i class="fas fa-times"></i>
                        </div>
                        <div style="flex:1;min-width:0">
                            <div style="font-size:12px;color:var(--muted);font-weight:600">وضعیت نام پروفایل</div>
                            <div id="puStatusText" style="font-size:13px;font-weight:700;color:var(--fg-2);margin-top:2px">در حال بررسی...</div>
                            <div id="puCurrentName" style="font-size:11px;color:var(--muted-2);margin-top:3px;direction:ltr;text-align:left"></div>
                        </div>
                    </div>

                    <!-- شمارش معکوس (اگر در cooldown است) -->
                    <div id="puCooldownBox" style="display:none;align-items:center;gap:10px;padding:10px 12px;background:rgba(255,210,74,0.08);border:1px solid rgba(255,210,74,0.20);border-radius:10px;margin-bottom:12px">
                        <i class="fas fa-clock" style="color:var(--gold);font-size:16px"></i>
                        <div style="flex:1">
                            <div style="font-size:11px;color:var(--muted)">زمان باقی‌مانده تا دریافت بعدی:</div>
                            <div id="puCooldownText" style="font-size:14px;font-weight:800;color:var(--gold);font-feature-settings:'tnum'">—</div>
                        </div>
                    </div>

                    <!-- دکمه بررسی و دریافت -->
                    <button class="btn btn-gold" id="puClaimBtn" onclick="claimProfileUsernameReward()" style="width:100%">
                        <i class="fas fa-gift"></i> <span id="puClaimBtnText">بررسی و دریافت پاداش</span>
                    </button>

                    <!-- آمار دریافت -->
                    <div id="puStatsBox" style="display:none;margin-top:10px;padding:8px 12px;background:rgba(0,217,155,0.06);border-radius:8px;font-size:11px;color:var(--muted)">
                        <i class="fas fa-check-circle" style="color:var(--success)"></i>
                        تعداد دریافت: <b id="puClaimCount" style="color:var(--success)">۰</b> بار
                        | آخرین دریافت: <b id="puLastClaim" style="color:var(--success)">—</b>
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="card-title"><i class="fas fa-list-check"></i> لیست تسک‌ها</div>
                <div id="tasksList" style="display:flex;flex-direction:column;gap:10px">
                    <div class="empty-state" style="padding:20px 10px">
                        <i class="fas fa-spinner fa-spin"></i>
                        <p style="font-size:12px">در حال بارگذاری...</p>
                    </div>
                </div>
            </div>

            <div class="card" style="background:rgba(167,139,250,0.06);border:1px dashed rgba(167,139,250,0.3)">
                <div style="font-size:12px;color:var(--muted);line-height:1.7" id="taskPageInviteNote">
                    <b style="color:var(--purple)">نکته درباره دعوت دوستان:</b><br>
                    <span id="taskPageInviteNoteText">در حال بارگذاری...</span>
                </div>
            </div>
        </div>

        <!-- ★ ===== صفحه برترین‌ها ===== -->
        <div class="view" id="view-leaderboard" data-view="leaderboard">
            <div class="page-head">
                <div>
                    <div class="ph-title" data-i18n="leaderboard">برترین‌ها</div>
                    <div class="ph-sub" data-i18n="leaderboard_sub">۱۰ کاربر برتر بر اساس گردش مالی</div>
                </div>
            </div>

            <!-- ★ کارت رتبه خود کاربر -->
            <div class="card" style="background:linear-gradient(145deg,rgba(255,210,74,0.10),#000000);border-color:rgba(255,210,74,0.25);position:relative;overflow:hidden">
                <div style="position:absolute;top:-30px;left:-30px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,var(--gold-glow),transparent 70%);filter:blur(20px);pointer-events:none"></div>
                <div style="display:flex;align-items:center;gap:14px;position:relative;z-index:1">
                    <div style="width:60px;height:60px;border-radius:50%;background:linear-gradient(135deg,var(--gold-2),var(--gold));display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:900;color:#1a1100;box-shadow:0 0 24px var(--gold-glow)" id="lbMyRankBadge">؟</div>
                    <div style="flex:1">
                        <div style="font-size:12px;color:var(--muted)">رتبه شما</div>
                        <div style="font-size:20px;font-weight:900;color:#fff" id="lbMyRankText">—</div>
                        <div style="font-size:11px;color:var(--muted);margin-top:3px">گردش مالی: <b style="color:var(--gold)" id="lbMyWagered">۰</b> استارز</div>
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="card-title"><i class="fas fa-trophy"></i> ۱۰ کاربر  برتر این هفته</div>
                <div id="lbList" style="display:flex;flex-direction:column;gap:8px">
                    <div class="empty-state" style="padding:20px 10px">
                        <i class="fas fa-spinner fa-spin"></i>
                        <p style="font-size:12px">در حال بارگذاری...</p>
                    </div>
                </div>
            </div>

            <div class="card" style="background:rgba(45,112,255,0.06);border:1px dashed var(--border-strong)">
                <div style="font-size:12px;color:var(--muted);line-height:1.7;display:flex;align-items:flex-start;gap:10px">
                    <i class="fas fa-circle-info" style="color:var(--accent-3);font-size:16px;flex-shrink:0;margin-top:2px"></i>
                    <div>
                        <b style="color:var(--fg-2)">گردش مالی چیست؟</b><br>
                        مجموع تمام مبلغ شرط‌های شما در بازی‌ها — چه برنده چه بازنده. هرچه بیشتر بازی کنید، رتبه بالاتری می‌گیرید.
                    </div>
                </div>
            </div>
        </div>

        <!-- ===== صفحه کیف پول ===== -->
        <div class="view" id="view-wallet" data-view="wallet">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('game')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="wallet">کیف پول</div>
                    <div class="ph-sub" data-i18n="wallet_sub">مدیریت استارز و استارز</div>
                </div>
            </div>

            <div class="wallet-hero">
                <div class="wh-icon"><i class="fas fa-wallet"></i></div>
                <div class="wh-label" data-i18n="current_balance">موجودی فعلی</div>
                <div class="wh-amount" id="walletBalance">0</div>
                <!-- ★ معادل استارز حذف شد — موجودی خودش استارزه -->
            </div>

            <!-- ★ نمایش موجودی قفل‌شده و قابل برداشت -->
            <div class="card" id="lockedBalanceCard" style="display:none;background:linear-gradient(145deg,rgba(255,210,74,0.06),#000000);border:1px solid rgba(255,210,74,0.15);padding:12px 14px;margin-bottom:10px">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
                    <div style="display:flex;align-items:center;gap:8px">
                        <i class="fas fa-lock" style="color:var(--gold);font-size:14px"></i>
                        <span style="font-size:12px;color:var(--muted);font-weight:600">موجودی قفل‌شده (کد هدیه/پاداش)</span>
                    </div>
                    <span style="font-size:14px;font-weight:800;color:var(--gold)" id="lockedBalanceDisplay">۰</span>
                </div>
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <div style="display:flex;align-items:center;gap:8px">
                        <i class="fas fa-unlock" style="color:var(--success);font-size:14px"></i>
                        <span style="font-size:12px;color:var(--muted);font-weight:600">قابل برداشت</span>
                    </div>
                    <span style="font-size:14px;font-weight:800;color:var(--success)" id="withdrawableBalanceDisplay">۰</span>
                </div>
                <div style="font-size:10px;color:var(--muted-2);margin-top:6px;line-height:1.5">
                    💡 موجودی قفل‌شده از کدهای هدیه، پاداش‌ها و کمیسیون‌ها است. برای باز کردن قفل، با آن بازی کنید.
                </div>
            </div>

            <!-- بنر قفل ۲۴ ساعته برداشت -->
            <div class="withdraw-lock-banner" id="withdrawLockBanner">
                <div class="wlb-icon"><i class="fas fa-clock"></i></div>
                <div class="wlb-title" id="wlbTitle">برداشت قفل است</div>
                <div class="wlb-text" id="wlbText">برای برداشت، ۲۴ ساعت پس از آخرین واریز باید بگذرد.</div>
                <div class="wlb-countdown" id="wlbCountdown"></div>
            </div>

            <div class="wallet-actions">
                <button class="btn btn-success" onclick="openDeposit()"><i class="fas fa-arrow-down"></i> <span data-i18n="deposit_stars">واریز استارز</span></button>
                <button class="btn btn-gold" id="withdrawBtn" onclick="openWithdraw()"><i class="fas fa-arrow-up"></i> <span data-i18n="withdraw_stars">برداشت استارز</span></button>
            </div>

            <!-- ★ نرخ تبدیل حذف شد — سیستم 1:1 -->

            <div class="card">
                <div class="card-title"><i class="fas fa-list"></i> میانبرها</div>
                <div class="menu-row" onclick="navTo('transactions')">
                    <div class="mr-icon blue"><i class="fas fa-receipt"></i></div>
                    <div class="mr-body">
                        <div class="mr-title">تراکنش‌ها</div>
                        <div class="mr-sub">مشاهده تاریخچه واریز و برداشت</div>
                    </div>
                    <i class="fas fa-chevron-left mr-arrow"></i>
                </div>
                <div class="menu-row" onclick="navTo('rules')">
                    <div class="mr-icon gold"><i class="fas fa-info-circle"></i></div>
                    <div class="mr-body">
                        <div class="mr-title">قوانین پرداخت</div>
                        <div class="mr-sub">حداقل واریز و برداشت</div>
                    </div>
                    <i class="fas fa-chevron-left mr-arrow"></i>
                </div>
            </div>
        </div>

        <!-- ===== صفحه حساب کاربری ===== -->
     <!-- ===== صفحه حساب کاربری ===== -->
<div class="view" id="view-account" data-view="account">
    <div class="page-head">
        <div>
            <div class="ph-title" data-i18n="account">حساب کاربری</div>
            <div class="ph-sub" data-i18n="account_sub">اطلاعات و آمار شما</div>
        </div>
    </div>

    <div class="profile-head">
        <div class="profile-avatar" id="profAvatar">?</div>
        <div class="profile-name" id="profName">کاربر</div>
        <div class="profile-username" id="profUsername">@نامشخص</div>
        <div class="profile-id-chip">
            <i class="fas fa-id-badge"></i>
            <code id="profId">0</code>
        </div>
    </div>

    <!-- ★ کارت رتبه کاربر -->
    <div class="card" style="background:linear-gradient(145deg,rgba(255,210,74,0.10),#000000);border:1px solid rgba(255,210,74,0.25);position:relative;overflow:hidden">
        <div style="position:absolute;top:-40px;right:-40px;width:140px;height:140px;border-radius:50%;background:radial-gradient(circle,var(--gold-glow),transparent 70%);filter:blur(25px);pointer-events:none"></div>
        <div style="display:flex;align-items:center;gap:14px;position:relative;z-index:1">
            <div id="accRankBadge" style="width:60px;height:60px;border-radius:50%;background:linear-gradient(135deg,var(--gold-2),var(--gold));display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:900;color:#1a1100;box-shadow:0 0 24px var(--gold-glow)">؟</div>
            <div style="flex:1">
                <div style="font-size:12px;color:var(--muted)">رتبه شما (بر اساس گردش مالی)</div>
                <div style="font-size:20px;font-weight:900;color:#fff" id="accRankText">—</div>
                <div style="font-size:11px;color:var(--muted);margin-top:3px">گردش مالی: <b style="color:var(--gold)" id="accWagered">۰</b> استارز</div>
            </div>
        </div>
    </div>

    <!-- ★ کارت آمار بازی (بدون تغییر، فقط ۴ باکس آماری) -->
    <div class="card">
        <div class="card-title"><i class="fas fa-chart-line"></i> <span data-i18n="game_stats">آمار بازی</span></div>
        <div class="stat-grid" id="statsGrid">
            <div class="stat-box">
                <div class="sb-icon green"><i class="fas fa-trophy"></i></div>
                <div class="sb-val" id="statWins">0</div>
                <div class="sb-label" data-i18n="wins">برد</div>
            </div>
            <div class="stat-box">
                <div class="sb-icon red"><i class="fas fa-heart-crack"></i></div>
                <div class="sb-val" id="statLosses">0</div>
                <div class="sb-label" data-i18n="losses">باخت</div>
            </div>
            <div class="stat-box">
                <div class="sb-icon blue"><i class="fas fa-gamepad"></i></div>
                <div class="sb-val" id="statGames">0</div>
                <div class="sb-label" data-i18n="total_games">کل بازی</div>
            </div>
            <div class="stat-box">
                <div class="sb-icon gold"><i class="fas fa-coins"></i></div>
                <div class="sb-val" id="statProfit">0</div>
                <div class="sb-label" data-i18n="profit_loss">سود/زیان</div>
            </div>
        </div>
    </div>

    <!-- ★★★ کارت تنظیمات پروفایل: به‌عنوان کارت مستقل، بعد از کارت آمار ★★★ -->
    <div class="card" id="profileSettingsCard">
        <div class="card-title"><i class="fas fa-user-gear"></i> تنظیمات پروفایل</div>
        
        <!-- نام نمایشی در بازی -->
        <div style="margin-bottom:14px">
            <div style="font-size:12px;color:var(--muted);margin-bottom:6px;font-weight:600">
                نام نمایشی در بازی (اختیاری)
            </div>
            <div class="input-wrap" style="margin-bottom:8px">
                <input type="text" class="input" id="displayNameInput" 
                       placeholder="نام دلخواه خود را وارد کنید" maxlength="50"
                       style="text-align:right">
            </div>
            <div style="font-size:10px;color:var(--muted-2);line-height:1.5">
                این نام به‌جای نام تلگرام شما در بازی‌ها (آرنا، انفجار، دوز) نمایش داده می‌شود
            </div>
        </div>

        <!-- تیک نمایش عکس پروفایل تلگرام -->
        <div style="display:flex;align-items:center;justify-content:space-between;padding:12px;background:rgba(10,10,10,0.7);border-radius:var(--radius-md);margin-bottom:12px;border:1px solid var(--border)">
            <div style="flex:1">
                <div style="font-size:13px;font-weight:700;color:#fff">نمایش عکس پروفایل تلگرام</div>
                <div style="font-size:11px;color:var(--muted);margin-top:2px;line-height:1.5">
                    اگر روشن باشد، عکس پروفایل تلگرامی شما در حساب نمایش داده می‌شود
                </div>
            </div>
            <label class="toggle-switch">
                <input type="checkbox" id="showPhotoToggle">
                <span class="toggle-slider"></span>
            </label>
        </div>

        <button class="btn btn-primary" onclick="saveProfileSettings()">
            <i class="fas fa-save"></i> ذخیره تنظیمات
        </button>
    </div>

    <!-- ★ شبکه کارت‌های منو (دسترسی سریع) -->
    <div class="card">
        <div class="card-title"><i class="fas fa-th-large"></i> <span data-i18n="quick_access">دسترسی سریع</span></div>
        <div class="account-grid">
            <div class="account-tile" onclick="navTo('transactions')">
                <div class="at-icon blue"><i class="fas fa-receipt"></i></div>
                <div class="at-label" data-i18n="transactions">تراکنش‌ها</div>
            </div>
            <div class="account-tile" onclick="navTo('invite')">
                <div class="at-icon purple"><i class="fas fa-user-plus"></i></div>
                <div class="at-label" data-i18n="invite_friends_pts">دعوت دوستان<br></div>
            </div>
            <div class="account-tile" onclick="navTo('gift')">
                <div class="at-icon gold"><i class="fas fa-gift"></i></div>
                <div class="at-label" data-i18n="gift_code">کد هدیه</div>
            </div>
            <div class="account-tile" onclick="navTo('support')">
                <div class="at-icon green"><i class="fas fa-headset"></i></div>
                <div class="at-label" data-i18n="support">پشتیبانی</div>
            </div>
            <div class="account-tile" onclick="navTo('rules')">
                <div class="at-icon red"><i class="fas fa-scroll"></i></div>
                <div class="at-label" data-i18n="rules">قوانین بازی</div>
            </div>
            <div class="account-tile" onclick="navTo('leaderboard')">
                <div class="at-icon gold"><i class="fas fa-trophy"></i></div>
                <div class="at-label" data-i18n="leaderboard">برترین‌ها</div>
            </div>
        </div>
    </div>
</div>

        <!-- ===== صفحه تراکنش‌ها ===== -->
        <div class="view" id="view-transactions" data-view="transactions">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('wallet')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="transactions">تراکنش‌ها</div>
                    <div class="ph-sub" data-i18n="transactions_sub">تاریخچه مالی شما</div>
                </div>
            </div>
            <div id="txList">
                <div class="card">
                    <div class="skeleton skel-line w90"></div>
                    <div class="skeleton skel-line w70"></div>
                    <div class="skeleton skel-line w50"></div>
                </div>
            </div>
        </div>

        <!-- ===== صفحه دعوت ===== -->
        <div class="view" id="view-invite" data-view="invite">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('account')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="invite_friends">دعوت دوستان</div>
                    <div class="ph-sub" data-i18n="invite_sub">دریافت هدیه برای هر دعوت</div>
                </div>
            </div>

            <div class="invite-hero">
                <div class="ih-icon">🎁</div>
                <div class="ih-title" data-i18n="invite_friends_btn">دوستانت رو دعوت کن!</div>
                <div class="ih-desc" id="inviteDescDynamic">در حال بارگذاری اطلاعات دعوت...</div>
            </div>

            <div class="card">
                <div class="card-title"><i class="fas fa-link"></i> <span data-i18n="your_ref_link">لینک دعوت شما</span></div>
                <div class="ref-card">
                    <div class="ref-link" id="refLink">https://t.me/...</div>
                    <button class="copy-btn" onclick="copyRef()"><i class="fas fa-copy"></i> <span data-i18n="copy">کپی</span></button>
                </div>
                <button class="btn btn-primary" onclick="shareRef()"><i class="fas fa-share-nodes"></i> <span data-i18n="share">اشتراک‌گذاری</span></button>
            </div>

            <!-- ★★★ اطلاعات دینامیک دعوت (روش فعال + پاداش + آمار) ★★★ -->
            <div class="card" id="referralInfoCard" style="background:linear-gradient(145deg,rgba(45,112,255,0.06),#000000);border:1px solid rgba(45,112,255,0.20)">
                <div class="card-title"><i class="fas fa-circle-info"></i> <span>اطلاعات پاداش دعوت</span></div>
                <div id="referralInfoBody" style="font-size:13px;color:var(--fg-2);line-height:1.8">
                    <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
                        <i class="fas fa-bullseye" style="color:var(--accent-3);font-size:14px"></i>
                        <span style="color:var(--muted);font-weight:600">روش فعال:</span>
                        <b id="referralModeLabel" style="color:var(--accent-3)">—</b>
                    </div>
                    <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
                        <i class="fas fa-gift" style="color:var(--gold);font-size:14px"></i>
                        <span style="color:var(--muted);font-weight:600">پاداش:</span>
                        <b id="referralRewardText" style="color:var(--gold)">—</b>
                    </div>
                    <div style="display:flex;align-items:flex-start;gap:8px;margin-bottom:8px">
                        <i class="fas fa-flag-checkered" style="color:var(--success);font-size:14px;margin-top:3px"></i>
                        <div>
                            <span style="color:var(--muted);font-weight:600">شرط اعتبار:</span>
                            <div id="referralConditionText" style="color:var(--fg-2);margin-top:2px">—</div>
                        </div>
                    </div>
                    <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
                        <i class="fas fa-lock" style="color:var(--gold);font-size:14px"></i>
                        <span style="color:var(--muted);font-weight:600">قفل برداشت:</span>
                        <b style="color:var(--gold)">ستاره‌های دعوت قابل برداشت نیستند (فقط با بازی آزاد می‌شوند)</b>
                    </div>
                </div>
            </div>

            <!-- ★★★ آمار دعوت کاربر ★★★ -->
            <div class="card" id="referralStatsCard">
                <div class="card-title"><i class="fas fa-chart-simple"></i> <span>آمار دعوت شما</span></div>
                <div class="stat-grid">
                    <div class="stat-box">
                        <div class="sb-icon blue"><i class="fas fa-user-plus"></i></div>
                        <div class="sb-val" id="myInvitesCount">۰</div>
                        <div class="sb-label">دعوت‌شده‌ها</div>
                    </div>
                    <div class="stat-box">
                        <div class="sb-icon gold"><i class="fas fa-coins"></i></div>
                        <div class="sb-val" id="myReferralRewards">۰</div>
                        <div class="sb-label">پاداش دریافتی</div>
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="card-title"><i class="fas fa-medal"></i> <span data-i18n="rewards">جوایز</span></div>
                <div class="reward-box">
                    <div class="rb-icon"><i class="fas fa-user-plus"></i></div>
                    <div class="rb-body">
                        <div class="rb-title" id="rewardBoxTitle">پاداش دعوت</div>
                        <div class="rb-sub" id="rewardBoxSub">با هر دعوت موفق</div>
                    </div>
                    <div class="rb-val" id="rewardBoxVal">—</div>
                </div>
                <div class="reward-box">
                    <div class="rb-icon" style="background:rgba(167,139,250,0.15);color:var(--purple)"><i class="fas fa-infinity"></i></div>
                    <div class="rb-body">
                        <div class="rb-title">بدون محدودیت</div>
                        <div class="rb-sub">تا هر تعداد دعوت</div>
                    </div>
                    <div class="rb-val">∞</div>
                </div>
            </div>
        </div>

        <!-- ===== صفحه کد هدیه ===== -->
        <div class="view" id="view-gift" data-view="gift">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('account')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="gift_code">کد هدیه</div>
                    <div class="ph-sub" data-i18n="gift_code_sub">استفاده از کد هدیه</div>
                </div>
            </div>

            <div class="invite-hero" style="background:linear-gradient(145deg,#0c0a10,#000000)">
                <div class="ih-icon">🎉</div>
                <div class="ih-title">کد هدیه دارید؟</div>
                <div class="ih-desc">کد هدیه خود را وارد کنید تا استارز هدیه به موجودی شما اضافه شود.</div>
            </div>

            <div class="card">
                <div class="card-title"><i class="fas fa-ticket"></i> وارد کردن کد</div>
                <div class="input-wrap" style="margin-bottom:12px">
                    <input type="text" class="input" id="giftInput" placeholder="مثال: ABC123" style="text-transform:uppercase;letter-spacing:2px">
                </div>
                <button class="btn btn-gold" onclick="redeemGift()"><i class="fas fa-gift"></i> <span data-i18n="gift_code_redeem">ثبت کد هدیه</span></button>
            </div>
        </div>

        <!-- ===== صفحه پشتیبانی ===== -->
        <div class="view" id="view-support" data-view="support">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('account')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="support">پشتیبانی</div>
                    <div class="ph-sub" data-i18n="support_sub">ما اینجام تا کمک کنیم</div>
                </div>
            </div>

            <div class="support-card">
                <div class="sc-icon"><i class="fas fa-headset"></i></div>
                <div class="sc-title" data-i18n="support_24h">پشتیبانی ۲۴ ساعته</div>
                <div class="sc-desc" data-i18n="support_sub">ما اینجام تا کمک کنیم</div>
            </div>

            <button class="btn btn-primary" style="margin-bottom:14px" onclick="openSupport()">
                <i class="fab fa-telegram"></i> <span data-i18n="contact_support">ارتباط با پشتیبانی</span>
            </button>

            <div class="card">
                <div class="card-title"><i class="fas fa-circle-question"></i> <span data-i18n="faq">سوالات متداول</span></div>
                <div class="faq-item" onclick="this.classList.toggle('open')">
                    <div class="faq-q"><span data-i18n="faq_q1">چطور شارژ کنم؟</span> <i class="fas fa-chevron-down"></i></div>
                    <div class="faq-a"><div class="faq-a-inner" data-i18n="faq_a1">به بخش کیف پول بروید، گزینه «واریز استارز» را بزنید، مقدار استارز را انتخاب کنید و فاکتور را پرداخت کنید. استارز به صورت خودکار اضافه می‌شود.</div></div>
                </div>
                <div class="faq-item" onclick="this.classList.toggle('open')">
                    <div class="faq-q"><span data-i18n="faq_q2">چطور برداشت کنم؟</span> <i class="fas fa-chevron-down"></i></div>
                    <div class="faq-a"><div class="faq-a-inner" data-i18n="faq_a2">از بخش کیف پول، «برداشت استارز» را بزنید، مقدار را وارد کنید و سپس لینک یکی از پست‌های خود در تلگرام را ارسال کنید. ادمین استارز را به همان لینک ارسال می‌کند. توجه: پس از هر واریز، ۲۴ ساعت باید بگذرد تا برداشت ممکن شود.</div></div>
                </div>
                <div class="faq-item" onclick="this.classList.toggle('open')">
                    <div class="faq-q"><span data-i18n="faq_q3">چرا نمی‌توانم برداشت کنم؟</span> <i class="fas fa-chevron-down"></i></div>
                    <div class="faq-a"><div class="faq-a-inner" data-i18n="faq_a3">دو دلیل ممکن است وجود داشته باشد: ۱. هیچ واریزی نکرده‌اید: برای فعال شدن گزینه برداشت، باید حداقل یک بار استارز واریز کرده باشید. ۲. واریز اخیر: اگر اخیراً واریز کرده‌اید، به دلیل قفل ۲۴ ساعته برداشت موقتاً غیرفعال است. در صفحه کیف پول، شمارش معکوس زنده‌ای نمایش داده می‌شود که نشان می‌دهد چند ساعت مانده تا فعال شدن برداشت.</div></div>
                </div>
                <div class="faq-item" onclick="this.classList.toggle('open')">
                    <div class="faq-q"><span data-i18n="faq_q4">حداقل واریز چقدر است؟</span> <i class="fas fa-chevron-down"></i></div>
                    <div class="faq-a"><div class="faq-a-inner" data-i18n="faq_a4">حداقل واریز ۵ استارز و حداقل برداشت ۵۰ استارز است.</div></div>
                </div>
                <div class="faq-item" onclick="this.classList.toggle('open')">
                    <div class="faq-q"><span data-i18n="faq_q5">بازی چطور کار می‌کند؟</span> <i class="fas fa-chevron-down"></i></div>
                    <div class="faq-a"><div class="faq-a-inner" data-i18n="faq_a5">شرط ثبت کنید و قبل از انفجار، دکمه «برداشت» را بزنید تا سود خود را دریافت کنید. هرچه ضریب بالاتر باشد، سود بیشتر اما ریسک انفجار هم بیشتر است.</div></div>
                </div>
            </div>
        </div>

        <!-- ===== صفحه قوانین ===== -->
        <div class="view" id="view-rules" data-view="rules">
            <div class="page-head">
                <button class="back-btn" onclick="navTo('account')"><i class="fas fa-arrow-right"></i></button>
                <div>
                    <div class="ph-title" data-i18n="rules">قوانین بازی</div>
                    <div class="ph-sub" data-i18n="rules_sub">مقررات و شرایط</div>
                </div>
            </div>

            <div class="card stagger">
                <div class="rule-item">
                    <div class="rl-num">1</div>
                    <div class="rl-body" data-i18n="rule_1">پرداخت و برداشت فقط از طریق Telegram Stars (⭐) انجام می‌شود.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">2</div>
                    <div class="rl-body" data-i18n="rule_2">حداقل واریز: ۵ استارز | حداقل برداشت: ۵ استارز.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">3</div>
                    <div class="rl-body" data-i18n="rule_3">سیستم با استارز کار می‌کند — نرخ ۱:۱.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">4</div>
                    <div class="rl-body" data-i18n="rule_4">موجودی شما به صورت «استارز» است و با استارز بازی می‌کنید.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">5</div>
                    <div class="rl-body" data-i18n="rule_5">⛔ شرط برداشت: برای فعال شدن گزینه برداشت، باید حداقل یک بار استارز واریز کرده باشید.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">6</div>
                    <div class="rl-body" data-i18n="rule_6">استفاده از ربات‌های اتوماتیک یا تقلب باعث مسدودی حساب می‌شود.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">7</div>
                    <div class="rl-body" data-i18n="rule_7">حداقل مبلغ شرط در هر بازی: ۱ استارز.</div>
                </div>
                <div class="rule-item">
                    <div class="rl-num">8</div>
                    <div class="rl-body" data-i18n="rule_8">تصمیمات ادمین نهایی است.</div>
                </div>
            </div>
        </div>

    </div>

    <!-- نوار پایین -->
    <!-- ★ نوار پایین ۵ آیتمی: بازی | تسک | کیف پول | برترین‌ها | حساب -->
    <nav class="bottom-nav bottom-nav-5" aria-label="منوی اصلی">
        <div class="nav-item active" data-nav="game" onclick="navTo('game')">
            <i class="fas fa-gamepad"></i><span data-i18n="nav_game">بازی</span>
        </div>
        <div class="nav-item" data-nav="tasks" onclick="navTo('tasks')">
            <i class="fas fa-check-circle"></i><span data-i18n="nav_tasks">تسک</span>
        </div>
        <div class="nav-item" data-nav="wallet" onclick="navTo('wallet')">
            <i class="fas fa-wallet"></i><span data-i18n="nav_wallet">کیف پول</span>
        </div>
        <div class="nav-item" data-nav="leaderboard" onclick="navTo('leaderboard')">
            <i class="fas fa-trophy"></i><span data-i18n="nav_leaderboard">برترین‌ها</span>
        </div>
        <div class="nav-item" data-nav="account" onclick="navTo('account')">
            <i class="fas fa-user"></i><span data-i18n="nav_account">حساب</span>
        </div>
    </nav>
</div>

<!-- ★ منو شیت قدیمی حذف شد - همه صفحات حالا از طریق نوار پایین قابل دسترس هستند -->

<!-- مودال واریز -->
<div class="sheet-bg" id="depBg" onclick="closeDeposit()"></div>
<div class="sheet" id="depSheet">
    <div class="sheet-handle"></div>
    <div class="sheet-title">⭐ <span data-i18n="deposit_stars">واریز استارز</span></div>
    <!-- ★ نرخ تبدیل حذف شد — سیستم 1:1 -->
    <div class="dep-grid" id="depGrid">
        <div class="dep-chip" data-stars="5" onclick="selDep(5)"><div class="dc-star">⭐</div><div class="dc-amt">5</div><div class="dc-pts">5 استارز</div></div>
        <div class="dep-chip" data-stars="10" onclick="selDep(10)"><div class="dc-star">⭐</div><div class="dc-amt">10</div><div class="dc-pts">10 استارز</div></div>
        <div class="dep-chip" data-stars="25" onclick="selDep(25)"><div class="dc-star">⭐</div><div class="dc-amt">25</div><div class="dc-pts">25 استارز</div></div>
        <div class="dep-chip" data-stars="50" onclick="selDep(50)"><div class="dc-star">⭐</div><div class="dc-amt">50</div><div class="dc-pts">50 استارز</div></div>
        <div class="dep-chip" data-stars="100" onclick="selDep(100)"><div class="dc-star">⭐</div><div class="dc-amt">100</div><div class="dc-pts">100 استارز</div></div>
        <div class="dep-chip" data-stars="200" onclick="selDep(200)"><div class="dc-star">⭐</div><div class="dc-amt">200</div><div class="dc-pts">200 استارز</div></div>
    </div>
    <div class="input-wrap" style="margin-bottom:12px">
        <input type="text" class="input" id="depCustom" placeholder="مقدار دلخواه (استارز)" inputmode="numeric">
    </div>
    <button class="btn btn-success" onclick="doDeposit()"><i class="fas fa-bolt"></i> <span data-i18n="pay_with_stars">پرداخت با استارز</span></button>
</div>

<!-- مودال برداشت -->
<div class="sheet-bg" id="wdBg" onclick="closeWithdraw()"></div>
<div class="sheet" id="wdSheet">
    <div class="sheet-handle"></div>
    <div class="sheet-title">⭐ <span data-i18n="withdraw_stars">برداشت استارز</span></div>
    <div class="rate-info">
        <i class="fas fa-wallet"></i>
        موجودی شما: <b><span id="wdBalance">0</span> استارز</b>
    </div>

    <!-- ★ مرحله ۱: وارد کردن مقدار استارز -->
    <div id="wdStep1">
        <div class="card-title" style="margin-bottom:8px"><i class="fas fa-coins"></i> مقدار استارز</div>
        <div class="input-wrap" style="margin-bottom:10px">
            <input type="text" class="input" id="wdAmount" placeholder="حداقل برداشت 50 استارز" inputmode="numeric">
        </div>
        <div id="wdEqInfo" style="font-size:12px;color:var(--muted);text-align:center;margin-bottom:12px"></div>
        <button class="btn btn-gold" onclick="wdNext()"><i class="fas fa-arrow-left"></i> ادامه</button>
    </div>

    <!-- ★ مرحله ۲: انتخاب روش برداشت (اگر روش‌های اضافی فعال هستند) -->
    <div id="wdStepMethod" style="display:none">
        <div class="card-title" style="margin-bottom:8px"><i class="fas fa-list"></i> انتخاب روش برداشت</div>
        <div id="wdMethodsList" style="display:flex;flex-direction:column;gap:8px;margin-bottom:12px"></div>
        <button class="btn btn-ghost" onclick="wdBackToAmount()"><i class="fas fa-arrow-right"></i> بازگشت</button>
    </div>

    <!-- ★ مرحله ۳: وارد کردن لینک پست یا یوزرنیم بر اساس روش انتخاب‌شده -->
    <div id="wdStep2" style="display:none">
        <div id="wdStep2Title" class="card-title" style="margin-bottom:8px"><i class="fas fa-link"></i> لینک پست شما</div>
        <div id="wdStep2Desc" style="font-size:11px;color:var(--muted);line-height:1.6;margin-bottom:10px">
            برای ارسال استارز، لینک یکی از <b>پست‌های خود</b> در تلگرام را ارسال کنید.<br>
            <span style="color:var(--gold)">مثال:</span> <code style="direction:ltr">https://t.me/c/1234567890/12</code>
        </div>
        <div class="input-wrap" style="margin-bottom:12px">
            <input type="text" class="input" id="wdPostLink" placeholder="https://t.me/..." style="direction:ltr;text-align:left">
        </div>
        <button class="btn btn-gold" onclick="doWithdraw()"><i class="fas fa-check"></i> ثبت درخواست برداشت</button>
        <button class="btn btn-ghost" style="margin-top:8px" onclick="wdBackToMethod()"><i class="fas fa-arrow-right"></i> بازگشت</button>
    </div>
</div>

<!-- مودال تأیید -->
<div class="modal-bg" id="modalBg">
    <div class="modal">
        <div class="modal-icon" id="modalIcon"><i class="fas fa-check"></i></div>
        <div class="modal-title" id="modalTitle">عنوان</div>
        <div class="modal-text" id="modalText">متن</div>
        <div class="modal-actions">
            <button class="btn btn-ghost" id="modalCancel" onclick="closeModal()">انصراف</button>
            <button class="btn btn-primary" id="modalOk">تأیید</button>
        </div>
    </div>
</div>

<script>
// ========== تنظیمات ==========
const API_URL = '<?=$API_URL?>';
const BOT_USERNAME = '<?=$BOT_USERNAME?>';
const SUPPORT_USERNAME = '<?=$SUPPORT_USERNAME?>';
const MIN_BET = 1;  // حداقل 1 استارز

// ========== تلگرام ==========
const tg = window.Telegram && window.Telegram.WebApp;
let initData = '';
let userId = 0;
let userObj = {};

function haptic(type = 'light') {
    try {
        if (tg && tg.HapticFeedback) {
       //     if (type === 'success') tg.HapticFeedback.notificationOccurred('success');
       //     else if (type === 'error') tg.HapticFeedback.notificationOccurred('error');
      //      else if (type === 'warning') tg.HapticFeedback.notificationOccurred('warning');
     //       else if (type === 'medium') tg.HapticFeedback.impactOccurred//('medium');
        //    else if (type === 'rigid') tg.HapticFeedback.impactOccurred('rigid'//);
      //      else tg.HapticFeedback.impactOccurred('light');
        }
    } catch(e) {}
}

// ========== متغیرهای بازی ==========
let balance = 0;
let lockedBalance = 0; // ★ موجودی قفل‌شده از کدهای هدیه/پاداش (قبل از بازی کردن قابل برداشت نیست)
let currentBet = 1;
let placedBet = 0;
let gameState = 'waiting';
let crashPoint = 1;
let currentMultiplier = 1;
let hasBet = false;
let hasCashedOut = false;
let cashedOutAt = 0;
let gameHistory = [];
let chartData = [];
let gameStartTime = 0;
let countdownStart = 0;
let animFrameId = null;
let isSending = false;
const CD_DUR = 1500;

let starsToPoints = 1;  // ★ نرخ 1:1 — دیگه تبدیل نداریم

// شرط خودکار
let autoBetEnabled = false;
let autoBetAmount = 1;

// ★ برداشت خودکار (Auto-Cashout)
let autoCashoutEnabled = false;
let autoCashoutMult = 2.0;  // ضریب پیش‌فرض

// ========== DOM ==========
const canvas = document.getElementById('chartCanvas');
const ctx = canvas.getContext('2d');
const multDisp = document.getElementById('multDisp');
const multBadge = document.getElementById('multBadge');
const statusLine = document.getElementById('statusLine');
const actBtn = document.getElementById('actBtn');
const balDisp = document.getElementById('balDisp');
const betInput = document.getElementById('betInput');
const histRow = document.getElementById('histRow');
const expOv = document.getElementById('expOv');
const cdBar = document.getElementById('cdBar');
const cdFill = document.getElementById('cdFill');
const quickRow = document.getElementById('quickRow');
const hdRow = document.getElementById('hdRow');
const autoBetBtn = document.getElementById('autoBetBtn');
const autoBetLabel = document.getElementById('autoBetLabel');
const winBanner = document.getElementById('winBanner');
const actLbl = document.getElementById('actLbl');
const actSubEl = document.getElementById('actSub');
const chartGlowOrb = document.getElementById('chartGlowOrb');

// ========== تبدیل اعداد ==========
function toEngNum(s) { return String(s).replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d)); }
function fmt(n) {
    n = Math.round(n * 100) / 100;
  if (n === Math.floor(n)) return Math.floor(n).toLocaleString('en-US');

    var parts = n.toFixed(2).split('.');
   var intPart = parseInt(parts[0]).toLocaleString('en-US');

    var decPart = parts[1].replace(/0+$/, '');
    return intPart + '.' + decPart;
}
function parseN(s) { const c = toEngNum(s).replace(/[^\d.]/g, ''); return parseFloat(c) || 0; }

// ========== ناوبری صفحات ==========
function navTo(view) {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active', 'exit-left'));
    const target = document.getElementById('view-' + view);
    if (target) target.classList.add('active');
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    // صفحات زیرمجموعه بازی → آیتم «بازی» را فعال کن
   const navView = (view === 'crash' || view === 'rps' || view === 'slot' || view === 'mines' || view === 'tictactoe' || view === 'arena' || view === 'dice' || view === 'hotcold' || view === 'math') ? 'game' : view;
    const navItem = document.querySelector('.nav-item[data-nav="' + navView + '"]');
    if (navItem) navItem.classList.add('active');
    haptic('light');

    // بارگذاری داده‌ها
    if (view === 'wallet') updateWalletView();
    if (view === 'account') loadAccount();
    if (view === 'transactions') loadTransactions();
    if (view === 'invite') updateInviteView();
    if (view === 'tasks') loadTasks();
    if (view === 'leaderboard') loadLeaderboard();
    if (view === 'tictactoe') {
        // ورود به صفحه دوز → ریست و بارگذاری لابی
        tttResetToLobby();
        setTimeout(() => {
            const v = document.getElementById('view-tictactoe');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    if (view === 'rps') {
        resetRps();
        setTimeout(() => {
            const v = document.getElementById('view-rps');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    if (view === 'slot') {
        resetSlot();
        setTimeout(() => {
            const v = document.getElementById('view-slot');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    if (view === 'mines') {
        minesResetGame();
        setTimeout(() => {
            const v = document.getElementById('view-mines');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    if (view === 'dice') {
    resetDice();
    setTimeout(() => {
        const v = document.getElementById('view-dice');
        if (v) v.scrollTop = 0;
    }, 50);
}
    if (view === 'math') {
        mathResetGame();
        setTimeout(() => {
            const v = document.getElementById('view-math');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    if (view === 'hotcold') {
        hcInit();
        setTimeout(() => {
            const v = document.getElementById('view-hotcold');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    if (view === 'arena') {
        arenaInit();
        setTimeout(() => {
            const v = document.getElementById('view-arena');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    // ★ راه‌اندازی صفحه قرعه‌کشی
    if (view === 'lottery') {
        lotteryInit();
        setTimeout(() => {
            const v = document.getElementById('view-lottery');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    // ★ راه‌اندازی بازی انفجار مشترک هنگام ورود به صفحه
    if (view === 'crash') {
        crashInit();
        setTimeout(() => {
            const v = document.getElementById('view-crash');
            if (v) v.scrollTop = 0;
        }, 50);
    }
    // ★ بارگذاری قرعه‌کشی‌های فعال هنگام ورود به صفحه بازی (نمایش در صفحه اصلی)
    if (view === 'game') {
        lotteryLoadHomeList();
        loadBanners(); // ★ بارگذاری بنرهای تبلیغاتی
    }
    
    // ★ توقف polling بازی دوز هنگام خروج از صفحه آن
    if (view !== 'tictactoe' && tttPollTimer) {
        clearInterval(tttPollTimer);
        tttPollTimer = null;
    }
    // ★ توقف polling آرنا هنگام خروج از صفحه آن
    if (view !== 'arena' && arenaPollTimer) {
        clearInterval(arenaPollTimer);
        arenaPollTimer = null;
    }
    if (view !== 'arena' && arenaAnimRaf) {
        cancelAnimationFrame(arenaAnimRaf);
        arenaAnimRaf = 0;
    }
    // ★ توقف polling انفجار هنگام خروج از صفحه آن
    if (view !== 'crash') {
        crashStop();
    }
    // ★ توقف polling بازی گرم یا سرد هنگام خروج از صفحه آن
    if (view !== 'hotcold') {
        hcStop();
    }
}

// ========== قفل/باز کردن UI شرط ==========
function lockBetUI() {
    betInput.classList.add('locked'); betInput.disabled = true;
    quickRow.querySelectorAll('.qbtn').forEach(b => b.classList.add('locked'));
    hdRow.querySelectorAll('.hdbtn').forEach(b => b.classList.add('locked'));
}
function unlockBetUI() {
    betInput.classList.remove('locked'); betInput.disabled = false;
    quickRow.querySelectorAll('.qbtn').forEach(b => b.classList.remove('locked'));
    hdRow.querySelectorAll('.hdbtn').forEach(b => b.classList.remove('locked'));
}

// ========== بنر برداشت ==========
function showWinBanner(amount) {
    const amtEl = winBanner.querySelector('.win-amount');
    amtEl.textContent = '+' + fmt(amount);
    winBanner.classList.remove('on');
    void winBanner.offsetWidth;
    winBanner.classList.add('on');
    setTimeout(() => winBanner.classList.remove('on'), 1300);
}

// ========== badge ضریب ==========
function updateMultBadge() {
    multBadge.classList.remove('run', 'crash');
    let icon = '<i class="fas fa-circle" style="font-size:6px"></i> ';
    if (gameState === 'running') {
        multBadge.classList.add('run');
        multBadge.innerHTML = icon + t('running', 'در حال اجرا');
    } else if (gameState === 'crashed') {
        multBadge.classList.add('crash');
        multBadge.innerHTML = '<i class="fas fa-bomb" style="font-size:9px"></i> ' + t('crashed', 'منفجر شد');
    } else if (gameState === 'countdown') {
        multBadge.innerHTML = '<i class="fas fa-hourglass-half" style="font-size:9px"></i> ' + t('preparing', 'آماده‌سازی');
    } else {
        multBadge.innerHTML = icon + t('waiting', 'در انتظار');
    }
}

// ========== شرط خودکار ==========
function toggleAutoBet() {
    if (autoBetEnabled) {
        autoBetEnabled = false;
    //    toast('🤖 شرط خودکار غیرفعال شد', 'inf');
        haptic('warning');
    } else {
        if (currentBet < MIN_BET) {
          //  toast('ابتدا مبلغ شرط معتبر تنظیم کنید (حداقل ' + fmt(MIN_BET) + ')', 'err');
            haptic('error');
            return;
        }
        autoBetAmount = currentBet;
        if (autoBetAmount > balance) {
       //     toast('موجودی فعلی برای شرط خودکار کافی نیست', 'err');
            haptic('error');
            return;
        }
        autoBetEnabled = true;
     //   toast('🤖 شرط خودکار فعال شد\nمبلغ: ' + fmt(autoBetAmount) + ' استارز', 'suc');
        haptic('success');
    }
    updateAutoBetBtn();
}

function updateAutoBetBtn() {
    if (autoBetEnabled) {
        autoBetBtn.classList.add('on');
        autoBetLabel.textContent = t('auto_bet_off', 'خاموش کردن') + ' (' + fmt(autoBetAmount) + ')';
    } else {
        autoBetBtn.classList.remove('on');
        autoBetLabel.textContent = t('auto_bet', 'شرط خودکار');
    }
}

function tryAutoBet() {
    if (!autoBetEnabled || hasBet) return;
    if (balance < autoBetAmount) {
        autoBetEnabled = false;
        toast('🤖 شرط خودکار به دلیل کمبود موجودی غیرفعال شد', 'err');
        updateAutoBetBtn();
        return;
    }
    currentBet = Math.min(autoBetAmount, balance);
    betInput.value = fmt(currentBet);
    // ★ شرط خودکار واقعی در سرور ثبت می‌شود (چون انفجار مشترک است)
    //   اگر در مرحله countdown هستیم، crashPlaceBet را صدا بزن
    if (crashStatus === 'countdown' && !crashHasBet) {
        crashPlaceBet();
    }
}

// ★★★ برداشت خودکار (Auto-Cashout) ★★★
// ★ ضریب حداکثر قابل دستیابی در بازی انفجار ~8.73x است.
//   اگر کاربر مقدار بالاتر تنظیم کند، به احتمال زیاد هرگز cashout نخواهد کرد.
const AUTO_CASHOUT_MAX = 8.50;
const AUTO_CASHOUT_MIN = 1.10;

function toggleAutoCashout() {
    autoCashoutEnabled = !autoCashoutEnabled;
    if (autoCashoutEnabled) {
        // ★ هنگام فعال‌سازی، مقدار را validate کن و در صورت نیاز اصلاح کن
        updateAutoCashoutMult();
        // ★ هشدار اگر مقدار غیرمنطقی است
        if (autoCashoutMult > 5.0) {
            toast('⚠️ ضریب بالا: شانس رسیدن به ' + autoCashoutMult.toFixed(2) + 'x کمتر از 5٪ است', 'gold');
        }
        haptic('success');
    } else {
        haptic('warning');
    }
}

function updateAutoCashoutMult() {
    const input = document.getElementById('autoCashoutInput');
    if (input) {
        let val = parseFloat(input.value) || 2.0;
        // ★ محدوده مجاز: حداقل 1.10x (تا به 1.0x نرسد) و حداکثر 8.50x (قابل دستیابی)
        if (val < AUTO_CASHOUT_MIN) val = AUTO_CASHOUT_MIN;
        if (val > AUTO_CASHOUT_MAX) {
            val = AUTO_CASHOUT_MAX;
            toast('حداکثر ضریب auto-cashout: ' + AUTO_CASHOUT_MAX.toFixed(2) + 'x', 'gold');
        }
        autoCashoutMult = val;
        input.value = val.toFixed(2);
    }
}

// ========== init ==========
async function init() {
    try {
        if (tg) {
            tg.ready();
            tg.expand();
            tg.setHeaderColor('#061329');
            tg.setBackgroundColor('#030b1b');
            initData = tg.initData || '';
            if (tg.initDataUnsafe && tg.initDataUnsafe.user) {
                userId = tg.initDataUnsafe.user.id;
                userObj = tg.initDataUnsafe.user;
            }
        }

        const formData = new FormData();
        formData.append('init_data', initData);
        if (!userId) formData.append('test_id', '123456');

        const res = await fetch(API_URL + '?action=init', { method: 'POST', body: formData });
        const data = await res.json();

        if (data.ok && data.user) {
            balance = parseFloat(data.user.balance);
            if (data.user.telegram_id) userId = data.user.telegram_id;
            // ★ نرخ همیشه 1 است — دیگه stars_to_points از سرور مهم نیست
            starsToPoints = 1;
            // ★ ذخیره موجودی قفل‌شده و قابل برداشت
            if (data.user.locked_balance !== undefined) {
                lockedBalance = parseFloat(data.user.locked_balance);
            }
            // ★ ذخیره تنظیمات پروفایل (نام نمایشی + نمایش عکس)
            if (data.user.display_name !== undefined) {
                profileDisplayName = data.user.display_name || '';
            }
            if (data.user.show_profile_photo !== undefined) {
                profileShowPhoto = data.user.show_profile_photo;
            }
            // ★ ذخیره عکس پروفایل کاربر فعلی (برای نمایش در صفحه حساب خودش)
            if (data.user.photo_url !== undefined && data.user.photo_url) {
                userObj.photo_url = data.user.photo_url;
            }
            updateBalance();
            updateRateDisplays();
            // ★ اعمال زبان ذخیره‌شده از سرور (اگر localStorage خالی است)
            if (data.user.lang) {
                try {
                    let savedLocal = null;
                    try { savedLocal = localStorage.getItem('starsbet_lang'); } catch(e) {}
                    // اگر localStorage خالی است یا با سرور متفاوت است، از سرور استفاده کن
                    if (!savedLocal && (data.user.lang === 'fa' || data.user.lang === 'en')) {
                        applyLang(data.user.lang);
                    }
                } catch(e) {}
            }
        } else if (data.error === 'blocked') {
            // ★ کاربر مسدود — به جای بارگذاری بازی، صفحه مسدودی نمایش بده
            showBlockedScreen();
            return;
        } else {
            balance = 10;
            updateBalance();
            updateRateDisplays();
        }
    } catch (e) {
        console.warn('API error, offline mode:', e);
        balance = 10;
        updateBalance();
        updateRateDisplays();
    }

    document.getElementById('loader').classList.add('hide');
    document.getElementById('app').classList.add('show');
    setTimeout(() => document.getElementById('loader').style.display = 'none', 500);

    drawChart();
    // ★ بازی انفجار دیگر در init شروع نمی‌شود — فقط هنگام ورود به صفحه crash
    //   با crashInit() polling از سرور شروع می‌شود
}

function updateRateDisplays() {
    // ★ نرخ حذف شد — سیستم 1:1
    // فقط مقادیر dep-grid رو آپدیت کن (نشان دادن استارز)
    document.querySelectorAll('.dep-chip').forEach(c => {
        const s = parseInt(c.dataset.stars, 10);
        const pts = c.querySelector('.dc-pts');
        if (pts) pts.textContent = fmt(s) + ' استارز';
    });
}

// ========== موجودی ==========
function updateBalance() {
    balDisp.textContent = fmt(balance);
    balDisp.classList.remove('g', 'r');
}
function flashBal(type) {
    balDisp.classList.remove('g', 'r');
    void balDisp.offsetWidth;
    balDisp.classList.add(type === 'win' ? 'g' : 'r');
    setTimeout(() => balDisp.classList.remove('g', 'r'), 700);
}

// ========== مبلغ شرط ==========
function setBet(a) {
    if (hasBet) return;
    a = Math.max(MIN_BET, a);
    currentBet = Math.min(a, balance > 0 ? balance : a);
    if (currentBet < MIN_BET) currentBet = MIN_BET;
    betInput.value = fmt(currentBet);
    updateActBtn();
    haptic('light');
}
function halfBet() { if (!hasBet) setBet(Math.max(currentBet / 2, MIN_BET)); }
function doubleBet() { if (!hasBet) setBet(currentBet * 2); }

betInput.addEventListener('input', function() {
    if (hasBet) return;
    currentBet = Math.max(1, parseN(this.value));
    updateActBtn();
});
betInput.addEventListener('blur', function() {
    if (hasBet) return;
    if (currentBet < MIN_BET) currentBet = MIN_BET;
    if (balance > 0 && currentBet > balance) currentBet = balance;
    if (currentBet < MIN_BET) currentBet = MIN_BET;
    this.value = fmt(currentBet);
    updateActBtn();
});

// ========== دکمه اکشن ==========
function updateActBtn() {
    let newClass = 'act-btn ';
    let lblText = '', subText = '';
    if (gameState === 'running' && hasBet && !hasCashedOut) {
        newClass += 'cashout';
        const p = Math.round(placedBet * (currentMultiplier - 1) * 100) / 100;
        lblText = 'برداشت';
        subText = 'سود: ' + fmt(p) + ' استارز';
    } else if (gameState === 'running') {
        newClass += 'dis';
        lblText = 'در حال بازی...';
        subText = 'صبر کنید';
    } else if (gameState === 'countdown') {
        if (hasBet) {
            newClass += 'dis';
            lblText = 'شرط ثبت شد';
            subText = 'مبلغ: ' + fmt(placedBet) + ' استارز';
        } else {
            newClass += 'bet';
            lblText = 'شرط‌بندی';
            subText = 'مبلغ: ' + fmt(currentBet) + ' استارز';
        }
    } else {
        newClass += 'bet';
        lblText = 'شرط‌بندی';
        subText = 'مبلغ: ' + fmt(currentBet) + ' استارز';
    }
    if (actBtn.className !== newClass) actBtn.className = newClass;
    if (actLbl.textContent !== lblText) actLbl.textContent = lblText;
    if (actSubEl.textContent !== subText) actSubEl.textContent = subText;
}

// ================================================================
//  ★★★ بازی انفجار مشترک (Crash Multiplayer) ★★★
//  همه کاربران یک ضریب می‌بینند — سرور وضعیت را مدیریت می‌کند
//  کلاینت فقط برای انیمیشن روان ضریب، polling می‌کند
// ================================================================

// ★ متغیرهای بازی مشترک انفجار
const CRASH_COUNTDOWN_SEC = 6;     // باید با ثابت سرور یکی باشد
const CRASH_RUNNING_SEC = 14;       // باید با ثابت سرور یکی باشد
const CRASH_FINISHED_SEC = 5;
// ★ polling تطبیقی: هر وضعیت فاصله زمانی متفاوتی دارد
//   - countdown: 1000ms (برای ثبت شرط — خیلی سریع نیست تا سرور شلوغ نشود)
//   - running:   2500ms (انیمیشن ضریب محلی است، polling فقط برای همگام‌سازی)
//   - finished:  1200ms (برای تشخیص سریع دور جدید)
//   - idle:      1500ms
// ★ نکته: در حالت running، انیمیشن محلی ضریب را نمایش می‌دهد، پس نیاز به polling
//   سریع نیست. فقط هر چند ثانیه برای همگام‌سازی و کشف تغییرات سرور کافی است.
const CRASH_POLL_INTERVALS = {
    idle:      1500,
    countdown: 1000,
    running:   2500,
    finished:  1200
};
const CRASH_POLL_INTERVAL = 1500;  // پیش‌فرض

let crashMatchId = 0;
let crashStatus = 'idle';           // idle | countdown | running | finished
let crashServerPoint = 1;           // ضریب انفجار از سرور
let crashMyBet = 0;
let crashHasBet = false;
let crashHasCashedOut = false;
let crashCashedOutAt = 0;
let crashPollTimer = null;
let crashAnimRaf = 0;
let crashGameStartTime = 0;         // timestamp شروع running (محلی، همگام با سرور)
let crashCountdownStart = 0;        // timestamp شروع countdown
let crashPlayers = [];
let crashPrevStatus = '';
let crashRenderedMatchId = 0;       // جلوگیری از رندر تکراری

// ★ راه‌اندازی بازی انفجار هنگام ورود به صفحه
function crashInit() {
    if (crashPollTimer) { clearInterval(crashPollTimer); crashPollTimer = null; }
    if (crashAnimRaf) { cancelAnimationFrame(crashAnimRaf); crashAnimRaf = 0; }
    // ★ لغو درخواست‌های در حال انجام برای جلوگیری از انباشت
    if (crashAbortController) { try { crashAbortController.abort(); } catch(e) {} crashAbortController = null; }
    crashStatus = 'idle';
    crashPrevStatus = '';
    crashHasBet = false;
    crashHasCashedOut = false;
    crashCashedOutAt = 0;
    crashMyBet = 0;
    crashPlayers = [];
    crashRenderedMatchId = 0;
    _crashPlayersSig = ''; // ریست امضا برای رندر اولیه
    // ریست UI
    gameState = 'waiting';
    hasBet = false;
    hasCashedOut = false;
    placedBet = 0;
    chartData = [];
    currentMultiplier = 1;
    multDisp.className = 'mult';
    multDisp.innerHTML = '1.00<span class="x">x</span>';
    cdBar.style.display = 'none';
    statusLine.textContent = t('loading', 'در حال دریافت وضعیت...');
    if (chartGlowOrb) chartGlowOrb.classList.remove('run', 'crash');
    updateMultBadge();
    unlockBetUI();
    updateActBtn();
    drawChart(true);
    crashRenderPlayers();
    // شروع polling تطبیقی
    crashPollState();
    crashPollTimer = setInterval(crashPollState, CRASH_POLL_INTERVALS.idle);
}

// ★ به‌روزرسانی فاصله polling بر اساس وضعیت فعلی
function crashAdjustPollInterval() {
    if (!crashPollTimer) return;
    const newInterval = CRASH_POLL_INTERVALS[crashStatus] || CRASH_POLL_INTERVAL;
    // ★ فقط اگر فاصله واقعاً تغییر کرده، interval را بازسازی کن
    if (crashPollTimer._interval !== newInterval) {
        clearInterval(crashPollTimer);
        crashPollTimer = setInterval(crashPollState, newInterval);
        crashPollTimer._interval = newInterval;
    }
}

// ★ توقف polling هنگام خروج از صفحه
function crashStop() {
    if (crashPollTimer) { clearInterval(crashPollTimer); crashPollTimer = null; }
    if (crashAnimRaf) { cancelAnimationFrame(crashAnimRaf); crashAnimRaf = 0; }
    // ★ لغو درخواست‌های در حال انجام
    if (crashAbortController) { try { crashAbortController.abort(); } catch(e) {} crashAbortController = null; }
}

// ★ متغیر AbortController برای لغو درخواست‌های stale
let crashAbortController = null;
let crashPollInFlight = false;

// ★ polling وضعیت از سرور
async function crashPollState() {
    // ★ جلوگیری از انباشت درخواست: اگر درخواست قبلی هنوز تمام نشده، skip کن
    if (crashPollInFlight) return;
    crashPollInFlight = true;
    // ★ لغو درخواست قبلی (اگر هنوز در حال انجام است)
    if (crashAbortController) { try { crashAbortController.abort(); } catch(e) {} }
    crashAbortController = new AbortController();
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=crash_state', {
            method: 'POST',
            body: fd,
            signal: crashAbortController.signal
        });
        const data = await res.json();
        if (!data.ok) return;

        const prevStatus = crashStatus;
        const prevMatchId = crashMatchId;
        crashStatus = data.status;
        crashMatchId = data.match_id || 0;
        crashServerPoint = data.crash_point || 1;
        crashMyBet = data.my_bet || 0;
        crashCashedOutAt = data.my_cashed_out_at || 0;
        crashHasBet = crashMyBet > 0;
        crashHasCashedOut = crashCashedOutAt > 0;
        crashPlayers = data.players || [];

        // همگام‌سازی متغیرهای قدیمی برای updateActBtn و drawChart
        placedBet = crashMyBet;
        hasBet = crashHasBet;
        hasCashedOut = crashHasCashedOut;
        cashedOutAt = crashCashedOutAt;
        crashPoint = crashServerPoint;

        // ★ رفرش موجودی از سرور در پایان هر دور (برای همگام‌سازی)
        if (crashStatus === 'finished' && prevStatus === 'running') {
            refreshBalance();
        }

        // ★ اگر match_id عوض شده → دور جدید شروع شده، ریست کن
        if (prevMatchId !== crashMatchId && crashMatchId !== 0 && prevStatus === 'finished') {
            // ریست برای دور جدید
            if (crashAnimRaf) { cancelAnimationFrame(crashAnimRaf); crashAnimRaf = 0; }
            chartData = [];
            currentMultiplier = 1;
            hasCashedOut = false;
            cashedOutAt = 0;
            crashHasCashedOut = false;
            crashCashedOutAt = 0;
        }

        // ★ رندر لیست بازیکنان
        crashRenderPlayers();

        // ★ مدیریت تغییرات وضعیت
        if (crashStatus === 'idle') {
            gameState = 'waiting';
            cdBar.style.display = 'none';
            statusLine.textContent = t('waiting_new_round', 'در حال آماده‌سازی دور جدید...');
            multDisp.className = 'mult';
            multDisp.innerHTML = '1.00<span class="x">x</span>';
            if (chartGlowOrb) chartGlowOrb.classList.remove('run', 'crash');
            // ★ ریست موشک و chart-wrap
            const wrap0 = getChartWrapEl();
            if (wrap0) wrap0.classList.remove('is-running', 'is-crashed', 'is-high');
            const rocket0 = getRocketEl();
            if (rocket0) rocket0.style.transform = 'translateX(-50%) translateY(0) rotate(0deg)';
            updateMultBadge();
            unlockBetUI();
            updateActBtn();
            if (crashAnimRaf) { cancelAnimationFrame(crashAnimRaf); crashAnimRaf = 0; }
        }
        else if (crashStatus === 'countdown') {
            if (prevStatus !== 'countdown' || prevMatchId !== crashMatchId) {
                // ★ شروع countdown جدید
                if (crashAnimRaf) { cancelAnimationFrame(crashAnimRaf); crashAnimRaf = 0; }
                gameState = 'countdown';
                currentMultiplier = 1;
                chartData = [];
                hasCashedOut = false;
                cashedOutAt = 0;
                hasBet = crashHasBet;
                placedBet = crashMyBet;
                // ★ همگام‌سازی زمان countdown با سرور
                const elapsedServer = CRASH_COUNTDOWN_SEC - data.countdown_left;
                crashCountdownStart = performance.now() - elapsedServer * 1000;
                cdBar.style.display = 'block';
                multDisp.className = 'mult';
                multDisp.innerHTML = '1.00<span class="x">x</span>';
                if (chartGlowOrb) chartGlowOrb.classList.remove('run', 'crash');
                // ★ ریست موشک و chart-wrap
                const wrap1 = getChartWrapEl();
                if (wrap1) wrap1.classList.remove('is-running', 'is-crashed', 'is-high');
                const rocket1 = getRocketEl();
                if (rocket1) rocket1.style.transform = 'translateX(-50%) translateY(0) rotate(0deg)';
                statusLine.textContent = t('round_ready', 'دور جدید آماده می‌شود...');
                updateMultBadge();
                unlockBetUI();
                if (crashHasBet) lockBetUI();
                updateActBtn();
                drawChart(true);
                // ★ شرط خودکار
                tryAutoBet();
                crashAnimRaf = requestAnimationFrame(crashCdLoop);
            } else {
                // در حال countdown — فقط نوار را آپدیت کن
                const elapsedServer = CRASH_COUNTDOWN_SEC - data.countdown_left;
                crashCountdownStart = performance.now() - elapsedServer * 1000;
            }
        }
        else if (crashStatus === 'running') {
            if (prevStatus !== 'running') {
                // ★ شروع running
                if (crashAnimRaf) { cancelAnimationFrame(crashAnimRaf); crashAnimRaf = 0; }
                gameState = 'running';
                // ★ همگام‌سازی زمان شروع با سرور
                const elapsedServer = CRASH_RUNNING_SEC - data.running_left;
                crashGameStartTime = performance.now() - elapsedServer * 1000;
                cdBar.style.display = 'none';
                statusLine.textContent = t('game_running', 'بازی در حال اجراست');
                multDisp.className = 'mult run';
                if (chartGlowOrb) {
                    chartGlowOrb.classList.remove('crash');
                    chartGlowOrb.classList.add('run');
                }
                // ★ اضافه کردن کلاس is-running به chart-wrap برای فعال کردن انیمیشن موشک
                const wrap2 = getChartWrapEl();
                if (wrap2) {
                    wrap2.classList.remove('is-crashed');
                    wrap2.classList.add('is-running');
                }
                updateMultBadge();
                if (crashHasBet) lockBetUI();
                updateActBtn();
                crashAnimRaf = requestAnimationFrame(crashGLoop);
            }
        }
        else if (crashStatus === 'finished') {
            if (prevStatus !== 'finished') {
                // ★ انفجار
                crashExplode();
            }
        }

        crashPrevStatus = crashStatus;
        // ★ به‌روزرسانی فاصله polling بر اساس وضعیت جدید
        crashAdjustPollInterval();
    } catch (e) {
        // ★ خطای AbortController ناشی از لغو خودمان است — نادیده بگیر
        if (e && e.name === 'AbortError') return;
        console.warn('Crash poll error:', e);
    } finally {
        crashPollInFlight = false;
    }
}

// ★ حلقه شمارش معکوس (countdown)
function crashCdLoop(now) {
    if (crashStatus !== 'countdown') { crashAnimRaf = 0; return; }
    const p = Math.min((now - crashCountdownStart) / (CRASH_COUNTDOWN_SEC * 1000), 1);
    cdFill.style.width = ((1 - p) * 100) + '%';
    if (p >= 1) {
        cdBar.style.display = 'none';
        // سرور به‌زودی به running تغییر می‌کند — صبر کن
        crashAnimRaf = 0;
        return;
    }
    crashAnimRaf = requestAnimationFrame(crashCdLoop);
}

// ★ حلقه running — محاسبه ضریب محلی برای انیمیشن روان
// ★ بهینه‌سازی: فقط اگر ضریب 0.01 یا بیشتر تغییر کرده، به chartData اضافه کن و drawChart کن
let _lastDrawnMult = 1;
// ★ المان موشک برای انیمیشن پرواز
let _rocketEl = null;
function getRocketEl() {
    if (!_rocketEl) _rocketEl = document.getElementById('crashRocket');
    return _rocketEl;
}
// ★ المان chart-wrap برای اضافه/حذف کلاس‌های is-running, is-crashed, is-high
let _chartWrapEl = null;
function getChartWrapEl() {
    if (!_chartWrapEl) _chartWrapEl = document.querySelector('#view-crash .chart-wrap');
    return _chartWrapEl;
}
function crashGLoop(now) {
    if (crashStatus !== 'running') { crashAnimRaf = 0; return; }
    const t = (now - crashGameStartTime) / 1000;
    currentMultiplier = Math.max(1, Math.pow(Math.E, 0.16 * t));
    // ★★★ برداشت خودکار — بررسی FIRST قبل از هر عملیات سنگین
    //   این کار تاخیر را حداقل می‌کند: اگر ضریب به حد نصاب رسید،
    //   قبل از drawChart و بقیه عملیات، crashCashOut صدا زده می‌شود
    if (crashHasBet && !crashHasCashedOut && !_crashCashoutInFlight) {
        if (autoCashoutEnabled && currentMultiplier >= autoCashoutMult) {
            // ★ ارسال TARGET multiplier (autoCashoutMult) نه currentMultiplier
            //   چون currentMultiplier ممکن است به‌دلیل لگ frame از target بالاتر باشد
            crashCashOut(true);
        }
    }
    if (currentMultiplier >= crashServerPoint) {
        // ★ رسید به نقطه انفجار — صبر کن تا سرور هم به finished برسد
        currentMultiplier = crashServerPoint;
        multDisp.innerHTML = currentMultiplier.toFixed(2) + '<span class="x">x</span>';
        chartData.push({ time: t, mult: currentMultiplier });
        if (crashHasBet && !crashHasCashedOut) updateActBtn();
        drawChart(true);
        // انیمیشن انفجار محلی (سرور به‌زوری status را به finished تغییر می‌دهد)
        crashExplode();
        crashAnimRaf = 0;
        return;
    }
    // ★ بهینه‌سازی: فقط نقاط با تغییر معنی‌دار را به chartData اضافه کن
    //   این از رشد نامحدود آرایه و رسم بی‌مورد جلوگیری می‌کند
    const roundedMult = Math.round(currentMultiplier * 100) / 100;
    if (roundedMult !== _lastDrawnMult) {
        chartData.push({ time: t, mult: currentMultiplier });
        _lastDrawnMult = roundedMult;
    }
    multDisp.innerHTML = currentMultiplier.toFixed(2) + '<span class="x">x</span>';
    // ★ انیمیشن موشک: حرکت بالا و چپ با افزایش ضریب
    //   نرمالایز کردن multiplier به محدوده 0-1 برای انیمیشن
    //   استفاده از log برای توزیع طبیعی‌تر حرکت
    const progress = Math.min(1, Math.log(currentMultiplier) / Math.log(8.73)); // 8.73 = maxReachable
    const rocket = getRocketEl();
    if (rocket) {
        // حرکت موشک به سمت بالا-چپ بر اساس progress
        const flyY = -progress * 180; // حداکثر 180px بالا
        const flyX = -progress * 60;  // کمی به چپ (برای گراف صعودی)
        const tilt = -8 - progress * 12; // چرخش به سمت بالا
        rocket.style.transform = `translateX(calc(-50% + ${flyX}px)) translateY(${flyY}px) rotate(${tilt}deg)`;
    }
    // ★ کلاس is-high برای افکت‌های بصری هنگام ضریب بالا
    const wrap = getChartWrapEl();
    if (wrap) {
        if (currentMultiplier >= 3.0 && !wrap.classList.contains('is-high')) {
            wrap.classList.add('is-high');
        }
    }
    if (crashHasBet && !crashHasCashedOut) {
        updateActBtn();
    }
    drawChart();
    crashAnimRaf = requestAnimationFrame(crashGLoop);
}

// ★ انفجار (هنگام رسیدن به crash_point یا تغییر status به finished)
function crashExplode() {
    if (gameState === 'crashed') return; // جلوگیری از اجرای دوگانه
    gameState = 'crashed';
    currentMultiplier = crashServerPoint;
    multDisp.className = 'mult crash';
    multDisp.innerHTML = crashServerPoint.toFixed(2) + '<span class="x">x</span>';
    statusLine.textContent = 'منفجار در ' + crashServerPoint.toFixed(2) + 'x!';
    if (chartGlowOrb) {
        chartGlowOrb.classList.remove('run');
        chartGlowOrb.classList.add('crash');
    }
    // ★ اضافه کردن کلاس is-crashed به chart-wrap برای انیمیشن سقوط موشک
    const wrap = getChartWrapEl();
    if (wrap) {
        wrap.classList.remove('is-running', 'is-high');
        wrap.classList.add('is-crashed');
    }
    expOv.classList.add('on');
    updateMultBadge();
    haptic('error');
    setTimeout(() => expOv.classList.remove('on'), 950);

    // ★ تاریخچه
    gameHistory.unshift(crashServerPoint);
    if (gameHistory.length > 15) gameHistory.pop();
    renderHist();

    // ★ اگر شرط داشت و cashout نکرد → باخت (سرور قبلاً ثبت کرده، فقط نمایش بصری)
    if (crashHasBet && !crashHasCashedOut) {
        flashBal('lose');
    }
    drawChart(true);
    updateActBtn();
}

// ★ ثبت شرط (API call به سرور)
// ★ فلگ جلوگیری از درخواست‌های تکراری
let _crashPlaceBetInFlight = false;
async function crashPlaceBet() {
    if (currentBet < MIN_BET) {
        toast('حداقل مبلغ شرط ' + fmt(MIN_BET) + ' استارز است', 'err');
        currentBet = MIN_BET;
        if (currentBet > balance) {
            toast('موجودی کافی نیست', 'err');
            haptic('error');
            return;
        }
        betInput.value = fmt(currentBet);
        updateActBtn();
        return;
    }
    if (currentBet > balance) {
        toast('موجودی کافی نیست', 'err');
        haptic('error');
        return;
    }
    // ★ جلوگیری از double-tap: اگر درخواستی در حال انجام است، صبر کن
    if (_crashPlaceBetInFlight) return;
    _crashPlaceBetInFlight = true;
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('wager', String(currentBet));
        const res = await fetch(API_URL + '?action=crash_join', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            crashHasBet = true;
            hasBet = true;
            placedBet = currentBet;
            crashMyBet = currentBet;
            lockBetUI();
            updateActBtn();
            toast('شرط ' + fmt(placedBet) + ' استارز ثبت شد', 'suc');
            haptic('success');
            // رفرش فوری وضعیت
            crashPollState();
        } else {
            const errMap = {
                'invalid_bet': 'حداقل شرط ' + fmt(data.min_bet || MIN_BET) + ' استارز است',
                'insufficient_balance': 'موجودی کافی نیست',
                'match_in_progress': 'دور در حال اجراست — صبر کنید',
                'already_joined': 'شما قبلاً شرط ثبت کرده‌اید',
                'blocked': 'حساب شما مسدود شده است',
                'account_suspended': 'حساب شما به‌دلیل فعالیت مشکوک مسدود شده است',
                'rate_limited': 'نرخ بازی شما بیش از حد مجاز است — کمی صبر کنید',
                'no_active_match': 'هیچ دور فعالی نیست — کمی صبر کنید',
                'user_not_found': 'کاربر یافت نشد — صفحه را رفرش کنید',
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
            // ★ اگر موجودی کافی نیست، موجودی محلی را آپدیت کن
            if (data.error === 'insufficient_balance' && data.balance !== undefined) {
                balance = data.balance;
                updateBalance();
            }
        }
    } catch (e) {
        console.warn('crash_join error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    } finally {
        _crashPlaceBetInFlight = false;
    }
}

// ★ برداشت (Cash Out — API call به سرور)
// ★ فلگ جلوگیری از درخواست‌های تکراری — اگر درخواست قبلی هنوز تمام نشده، صبر کن
let _crashCashoutInFlight = false;
// ★ isAuto = true → برداشت خودکار: ضریب TARGET ارسال می‌شود (autoCashoutMult)
//   isAuto = false/undefined → برداشت دستی: ضریب فعلی که کاربر دیده ارسال می‌شود
async function crashCashOut(isAuto) {
    if (crashHasCashedOut || !crashHasBet) return;
    // ★ جلوگیری از double-tap: اگر درخواستی در حال انجام است، صبر کن
    if (_crashCashoutInFlight) return;
    _crashCashoutInFlight = true;
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        // ★★★ FIX: برای برداشت خودکار، TARGET multiplier ارسال می‌شود
        //   کاربر تنظیم کرده «در ۱.۲۰ برداشت کن» → ما ۱.۲۰ ارسال می‌کنیم
        //   نه currentMultiplier که ممکن است به‌دلیل لگ frame به ۱.۳۰ رسیده باشد
        //   سرور با tolerance 5٪ این را قبول می‌کند و min(client, server) اعمال می‌کند
        const multToSend = isAuto ? autoCashoutMult : currentMultiplier;
        fd.append('client_mult', String(multToSend.toFixed(4)));
        const res = await fetch(API_URL + '?action=crash_cashout', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            crashHasCashedOut = true;
            hasCashedOut = true;
            // ★ استفاده از multiplier برگشتی از سرور (که ممکن است کمی متفاوت باشد)
            cashedOutAt = data.multiplier;
            crashCashedOutAt = data.multiplier;
            const profit = data.profit || 0;
            // ★ سرور کل (شرط + سود) را به موجودی اضافه کرده، پس ما فقط profit را به موجودی محلی اضافه می‌کنیم
            //   (چون شرط قبلاً در crash_join از موجودی کسر شده)
            balance += profit;
            updateBalance();
            flashBal('win');
            showWinBanner(profit);
            // ★ نمایش دقیق multiplier که سرور قبول کرده (نه چیزی که کلاینت فکر می‌کرد)
            toast('برداشت در ' + data.multiplier.toFixed(2) + 'x — سود: +' + fmt(profit) + ' استارز', 'suc');
            haptic('success');
            updateActBtn();
            crashPollState();
        } else {
            const errMap = {
                'not_running': 'بازی در حال اجرا نیست',
                'no_bet': 'شما شرطی ثبت نکرده‌اید',
                'already_cashed_out': 'شما قبلاً برداشت کرده‌اید',
                'already_crashed': 'دیر شد! دور منفجر شد',
                'blocked': 'حساب شما مسدود شده است',
                'account_suspended': 'حساب شما به‌دلیل فعالیت مشکوک مسدود شده است',
                'rate_limited': 'نرخ بازی شما بیش از حد مجاز است — کمی صبر کنید',
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
        }
    } catch (e) {
        console.warn('crash_cashout error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    } finally {
        _crashCashoutInFlight = false;
    }
}

// ★ رندر لیست بازیکنان این دور (زنده)
// ★ بهینه‌سازی: فقط وقتی امضای داده تغییر کرد DOM بازسازی شود
let _crashPlayersSig = '';
function crashRenderPlayers() {
    const listEl = document.getElementById('crashPlayersList');
    const badgeEl = document.getElementById('crashPlayerCountBadge');
    if (!listEl) return;
    // ★ ساخت امضا برای تشخیص تغییر — اگر تغییری نبوده، از بازسازی DOM جلوگیری کن
    let sig = crashPlayers.length + '|';
    for (let i = 0; i < crashPlayers.length; i++) {
        const p = crashPlayers[i];
        sig += p.telegram_id + ':' + p.bet + ':' + (p.cashed_out_at || 0).toFixed(2) + ':' + (p.profit || 0).toFixed(2) + ':' + (p.show_photo || 0) + ':' + (p.photo_url || '') + '|';
    }
    if (sig === _crashPlayersSig) {
        // داده تغییر نکرده — فقط badge را آپدیت کن (ارزان)
        if (badgeEl) badgeEl.textContent = fmt(crashPlayers.length) + ' بازیکن';
        return;
    }
    _crashPlayersSig = sig;

    if (!crashPlayers.length) {
        listEl.innerHTML = '<div class="empty-state" style="padding:14px 10px"><i class="fas fa-user"></i><p style="font-size:11px">هنوز بازیکنی وارد نشده</p></div>';
        if (badgeEl) badgeEl.textContent = '۰ بازیکن';
        return;
    }
    // ★ ساخت HTML با DocumentFragment برای کاهش reflow
    const frag = document.createDocumentFragment();
    crashPlayers.forEach(function(p, i) {
        const item = document.createElement('div');
        let cls = 'arena-player-item';
        if (p.is_me) cls += ' me';
        if (p.cashed_out_at > 0) cls += ' winner';
        item.className = cls;
        const avatar = (p.name || '?').slice(0, 2);
        const meTag = p.is_me ? ' (شما)' : '';
        const winIcon = p.cashed_out_at > 0 ? ' 🏆' : '';
        let cashoutInfo;
        if (p.cashed_out_at > 0) {
            cashoutInfo = 'برداشت در ' + p.cashed_out_at.toFixed(2) + 'x — سود: +' + fmt(p.profit);
        } else {
            cashoutInfo = 'منتظر...';
        }
        // ★ آواتار: اگر show_photo روشن است و photo_url موجود، عکس نشون بده؛ در غیر این‌صورت حروف اول نام
        let avatarHtml;
        if (p.show_photo === 1 && p.photo_url) {
            avatarHtml = '<img src="' + escapeHtml(p.photo_url) + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="" onerror="this.style.display=\'none\';this.parentNode.textContent=\'' + escapeHtml(avatar).replace(/'/g, "\\'") + '\'">';
        } else {
            avatarHtml = escapeHtml(avatar);
        }
        item.innerHTML =
            '<div class="arena-player-avatar">' + avatarHtml + '</div>' +
            '<div class="arena-player-body">' +
                '<div class="arena-player-name">' + escapeHtml(p.name) + meTag + winIcon + '</div>' +
                '<div class="arena-player-chance">' + cashoutInfo + '</div>' +
            '</div>' +
            '<div class="arena-player-bet">' + fmt(p.bet) + '</div>';
        frag.appendChild(item);
    });
    listEl.innerHTML = '';
    listEl.appendChild(frag);
    if (badgeEl) badgeEl.textContent = fmt(crashPlayers.length) + ' بازیکن';
}

// ========== توست ==========
function toast(msg, type = 'inf') {
    const c = document.getElementById('toastC');
    const t = document.createElement('div');
    t.className = 'toast ' + ({suc:'suc',err:'err',inf:'inf',gold:'gold'}[type] || 'inf');
    t.textContent = msg;
    c.appendChild(t);
    setTimeout(() => t.remove(), 2800);
}

// ========== مودال ==========
function showModal(opts) {
    return new Promise(resolve => {
        const bg = document.getElementById('modalBg');
        document.getElementById('modalTitle').textContent = opts.title || '';
        document.getElementById('modalText').textContent = opts.text || '';
        const ic = document.getElementById('modalIcon');
        ic.className = 'modal-icon ' + (opts.icon || 'warn');
        ic.innerHTML = '<i class="fas ' + (opts.iconClass || 'fa-circle-question') + '"></i>';
        const okBtn = document.getElementById('modalOk');
        const cancelBtn = document.getElementById('modalCancel');
        okBtn.className = 'btn ' + (opts.okClass || 'btn-primary');
        okBtn.textContent = opts.okText || 'تأیید';
        if (opts.cancelText) {
            cancelBtn.style.display = '';
            cancelBtn.textContent = opts.cancelText;
        } else {
            cancelBtn.style.display = opts.single ? 'none' : '';
        }
        okBtn.onclick = () => { closeModal(); resolve(true); haptic('success'); };
        cancelBtn.onclick = () => { closeModal(); resolve(false); };
        bg.classList.add('on');
    });
}
function closeModal() { document.getElementById('modalBg').classList.remove('on'); }

// ========== ارسال نتیجه ==========
// ★ این تابع فقط برای بازی‌های تک‌نفره استفاده می‌شود (RPS, Slot, Mines, Dice)
//   بازی انفجار مشترک از endpoints مخصوص crash_join و crash_cashout استفاده می‌کند
async function sendResult(type, amount, profit, multiplier) {
    if (isSending) return;
    isSending = true;
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('type', type);
        fd.append('amount', String(amount));
        fd.append('profit', String(profit));
        fd.append('multiplier', String(multiplier));
        const res = await fetch(API_URL + '?action=game_result', { method: 'POST', body: fd });
        if (!res.ok) { isSending = false; return; }
        const text = await res.text();
        try {
            const data = JSON.parse(text);
            if (data.ok && data.user) {
                balance = parseFloat(data.user.balance);
                if (data.user.locked_balance !== undefined) {
                    lockedBalance = parseFloat(data.user.locked_balance);
                }
                updateBalance();
            } else if (data.error === 'blocked') {
                toast('حساب شما مسدود شده است', 'err');
            } else if (data.error === 'invalid_bet') {
                toast('❌ حداقل مبلغ شرط ' + fmt(data.min_bet || MIN_BET) + ' استارز است', 'err');
            } else if (data.error === 'account_suspended') {
                toast(data.message || 'حساب شما به‌دلیل فعالیت مشکوک مسدود شده است', 'err');
                showBlockedScreen();
            } else if (data.error === 'rate_limited') {
                toast(data.message || 'نرخ بازی شما بیش از حد مجاز است. کمی صبر کنید.', 'gold');
            }
        } catch(e) { console.error('Invalid JSON:', text); }
    } catch(e) { console.warn('API send error:', e); }
    isSending = false;
}

// ========== اکشن اصلی انفجار ==========
// ★ این تابع توسط دکمه actBtn صدا زده می‌شود
function handleAction() {
    if (crashStatus === 'running' && crashHasBet && !crashHasCashedOut) {
        crashCashOut();
    } else if (crashStatus === 'countdown' && !crashHasBet) {
        crashPlaceBet();
    }
}

// ========== تاریخچه ==========
function renderHist() {
    histRow.innerHTML = '';
    gameHistory.forEach((cp, idx) => {
        const c = document.createElement('span');
        c.className = 'hist-chip ' + (cp >= 2 ? 'g' : 'r');
        if (idx === 0 && cp >= 2) c.classList.add('hl');
        c.textContent = cp.toFixed(2) + 'x';
        histRow.appendChild(c);
    });
}

// ========== رسم نمودار ==========
// محور افقی پایین = ضرایب (1.0x, 1.5x, 2.0x, ...)
// محور عمودی چپ = ثانیه‌ها (0s, 1s, 2s, ...)
// ★ بهینه‌سازی: throttle به 30fps با skip-frame + cache canvas dimensions
let _chartLastDraw = 0;
let _chartCanvasW = 0, _chartCanvasH = 0, _chartDpr = 1;
const CHART_THROTTLE_MS = 50; // ★ ~20fps — سبک‌تر برای موبایل
function drawChart(force) {
    // ★ throttle: اگر کمتر از 33ms از آخرین رسم گذشته، skip کن
    const now = performance.now();
    if (!force && _chartLastDraw && (now - _chartLastDraw) < CHART_THROTTLE_MS) return;
    _chartLastDraw = now;

    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return;
    // ★ فقط اگر اندازه canvas تغییر کرده، width/height را آپدیت کن (بازسازی canvas گران است)
    if (_chartCanvasW !== rect.width * dpr || _chartCanvasH !== rect.height * dpr || _chartDpr !== dpr) {
        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        _chartCanvasW = canvas.width;
        _chartCanvasH = canvas.height;
        _chartDpr = dpr;
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.scale(dpr, dpr);
    const W = rect.width, H = rect.height;
    // pad.l برای ثانیه‌ها (سمت چپ)، pad.b برای ضرایب (پایین)
    const pad = { t: 12, r: 16, b: 30, l: 30 };
    const cW = W - pad.l - pad.r, cH = H - pad.t - pad.b;
    ctx.clearRect(0, 0, W, H);

    let mxM = 2, mxT = 3;
    if (chartData.length > 0) {
        mxM = Math.max(2, ...chartData.map(d => d.mult)) * 1.18;
        mxT = Math.max(3, chartData[chartData.length - 1].time * 1.1);
    }
    // ★ swap: x بر اساس ضریب، y بر اساس زمان
    const toX = m => pad.l + ((m - 1) / (mxM - 1)) * cW;
    const toY = t => pad.t + cH - (t / mxT) * cH;

    const crashed = gameState === 'crashed';
    const labelColor = 'rgba(174,193,224,0.95)';
    const labelColorStrong = '#dce5f5';
    const lineColor = 'rgba(115,143,190,0.10)';
    const labelFont = '700 10.5px Vazirmatn';

    // ===== مرحله ۱: خطوط شبکه سبک =====
    ctx.strokeStyle = lineColor;
    ctx.lineWidth = 1;
    const ms = mxM <= 5 ? 0.5 : mxM <= 20 ? 2 : 10;
    for (let m = 1; m <= mxM; m += ms) {
        const x = toX(m);
        ctx.beginPath(); ctx.moveTo(x, pad.t); ctx.lineTo(x, pad.t + cH); ctx.stroke();
    }
    const ts = mxT <= 5 ? 1 : mxT <= 15 ? 2 : 5;
    for (let t = 0; t <= mxT; t += ts) {
        const y = toY(t);
        ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
    }

    // ===== خط 1x نقطه‌چین =====
    ctx.strokeStyle = 'rgba(115,143,190,0.28)';
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(toX(1), pad.t); ctx.lineTo(toX(1), pad.t + cH); ctx.stroke();
    ctx.setLineDash([]);

    // ===== مرحله ۲: منحنی و پر شدن زیر منحنی =====
    if (chartData.length >= 2) {
        const lineGrad = ctx.createLinearGradient(pad.l, 0, pad.l + cW, 0);
        if (crashed) {
            lineGrad.addColorStop(0, '#ff6b85');
            lineGrad.addColorStop(1, '#ff4d6d');
        } else {
            lineGrad.addColorStop(0, '#5590ff');
            lineGrad.addColorStop(1, '#2d70ff');
        }

        // پر شدن زیر منحنی (swap شده)
        const last = chartData[chartData.length - 1];
        const fp = new Path2D();
        fp.moveTo(toX(1), toY(chartData[0].time));
        fp.lineTo(toX(chartData[0].mult), toY(chartData[0].time));
        for (let i = 1; i < chartData.length; i++) {
            const p = chartData[i - 1], c = chartData[i];
            const cy = toY((p.time + c.time) / 2);
            fp.bezierCurveTo(toX(p.mult), cy, toX(c.mult), cy, toX(c.mult), toY(c.time));
        }
        fp.lineTo(toX(last.mult), toY(chartData[0].time));
        fp.closePath();
        const fg = ctx.createLinearGradient(pad.l, 0, pad.l + cW, 0);
        fg.addColorStop(0, crashed ? 'rgba(255,77,109,0.01)' : 'rgba(45,112,255,0.01)');
        fg.addColorStop(1, crashed ? 'rgba(255,77,109,0.22)' : 'rgba(45,112,255,0.20)');
        ctx.fillStyle = fg; ctx.fill(fp);

        // خط منحنی با glow (swap شده)
        ctx.beginPath();
        ctx.moveTo(toX(chartData[0].mult), toY(chartData[0].time));
        for (let i = 1; i < chartData.length; i++) {
            const p = chartData[i - 1], c = chartData[i];
            const cy = toY((p.time + c.time) / 2);
            ctx.bezierCurveTo(toX(p.mult), cy, toX(c.mult), cy, toX(c.mult), toY(c.time));
        }
        ctx.strokeStyle = lineGrad; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        ctx.shadowColor = crashed ? 'rgba(255,77,109,0.5)' : 'rgba(45,112,255,0.5)';
        ctx.shadowBlur = 10;
        ctx.stroke();
        ctx.shadowBlur = 0;

        // نقطه آخر (cursor) - در swap، x = mult آخر، y = time آخر
        const ex = toX(last.mult), ey = toY(last.time);
        if (!crashed) {
            const pulseR = 18 + Math.sin(performance.now() / 200) * 3;
            const gg = ctx.createRadialGradient(ex, ey, 0, ex, ey, pulseR);
            gg.addColorStop(0, 'rgba(45,112,255,0.55)');
            gg.addColorStop(0.6, 'rgba(45,112,255,0.15)');
            gg.addColorStop(1, 'rgba(45,112,255,0)');
            ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(ex, ey, pulseR, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#5590ff'; ctx.beginPath(); ctx.arc(ex, ey, 5, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(ex, ey, 2, 0, Math.PI * 2); ctx.fill();
        } else {
            ctx.strokeStyle = '#ff4d6d'; ctx.lineWidth = 3; ctx.lineCap = 'round';
            const s = 9;
            ctx.shadowColor = 'rgba(255,77,109,0.6)'; ctx.shadowBlur = 10;
            ctx.beginPath();
            ctx.moveTo(ex - s, ey - s); ctx.lineTo(ex + s, ey + s);
            ctx.moveTo(ex + s, ey - s); ctx.lineTo(ex - s, ey + s);
            ctx.stroke();
            ctx.shadowBlur = 0;
            const gg = ctx.createRadialGradient(ex, ey, 0, ex, ey, 28);
            gg.addColorStop(0, 'rgba(255,77,109,0.4)');
            gg.addColorStop(1, 'rgba(255,77,109,0)');
            ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(ex, ey, 28, 0, Math.PI * 2); ctx.fill();
        }
    }

    // ===== مرحله ۳: رسم برچسب‌ها (ضرایب در پایین، ثانیه‌ها در چپ) در بالاترین لایه =====
    // پس‌زمینه نیمه‌تیره برای محورها تا متن همیشه خوانا باشد
    ctx.fillStyle = 'rgba(3, 11, 27, 0.78)';
    ctx.fillRect(0, 0, pad.l - 2, H);          // نوار سمت چپ (برای ثانیه‌ها)
    ctx.fillRect(0, H - pad.b + 2, W, pad.b);  // نوار پایین (برای ضرایب)

    // ★ ضرایب در محور افقی پایین (محور X)
    ctx.font = labelFont;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let m = 1; m <= mxM; m += ms) {
        const x = toX(m);
        // خط تیک روی محور پایین
        ctx.strokeStyle = 'rgba(115,143,190,0.22)';
        ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(x, pad.t + cH); ctx.lineTo(x, pad.t + cH + 3); ctx.stroke();
        // متن برچسب ضرایب
        ctx.fillStyle = (m === 1) ? labelColorStrong : labelColor;
        ctx.fillText(m.toFixed(1) + 'x', x, H - 18);
    }

    // ثانیه‌ها در محور عمودی سمت چپ (محور Y)
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (let t = 0; t <= mxT; t += ts) {
        const y = toY(t);
        // خط تیک روی محور چپ
        ctx.strokeStyle = 'rgba(115,143,190,0.22)';
        ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(pad.l - 3, y); ctx.lineTo(pad.l, y); ctx.stroke();
        // متن ثانیه
        ctx.fillStyle = labelColor;
        ctx.fillText(t.toFixed(0) + 's', pad.l - 5, y);
    }

    // خط 1x نقطه‌چین رو دوباره رسم کنم تا روی نمودار باشه (حالا عمودی چون 1x روی محور x است)
    ctx.strokeStyle = 'rgba(174,193,224,0.35)';
    ctx.setLineDash([4, 4]);
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(toX(1), pad.t); ctx.lineTo(toX(1), pad.t + cH); ctx.stroke();
    ctx.setLineDash([]);
}

// ========== بستن اپ ==========
function closeApp() {
    haptic('light');
    if (tg) tg.close();
}

// ========== منو شیت (حذف شد - همه صفحات از طریق نوار پایین) ==========
// نگه داشتن closeMenu به‌عنوان تابع خالی برای جلوگیری از خطای مراجعات قبلی
function openMenu() { navTo('account'); }
function closeMenu() { /* no-op */ }

// ========== کیف پول ==========
function updateWalletView() {
    document.getElementById('walletBalance').textContent = fmt(balance);
    // ★ نمایش موجودی قفل‌شده اگر وجود دارد
    var lockedCard = document.getElementById('lockedBalanceCard');
    if (lockedCard) {
        if (lockedBalance > 0) {
            lockedCard.style.display = '';
            updateLockedBalanceDisplay();
        } else {
            lockedCard.style.display = 'none';
        }
    }
    // ★ دریافت وضعیت قفل برداشت
    fetchWithdrawStatus();
}

// ========== واریز ==========
let selectedStars = 0;
function openDeposit() {
    document.getElementById('depBg').classList.add('on');
    document.getElementById('depSheet').style.transform = 'translateY(0)';
    document.getElementById('depSheet').classList.add('show');
    haptic('light');
}
function closeDeposit() {
    document.getElementById('depBg').classList.remove('on');
    document.getElementById('depSheet').style.transform = 'translateY(100%)';
    document.getElementById('depSheet').classList.remove('show');
    selectedStars = 0;
    document.querySelectorAll('.dep-chip').forEach(c => c.classList.remove('sel'));
    document.getElementById('depCustom').value = '';
}
function selDep(n) {
    selectedStars = n;
    document.querySelectorAll('.dep-chip').forEach(c => c.classList.remove('sel'));
    document.querySelector('.dep-chip[data-stars="' + n + '"]').classList.add('sel');
    document.getElementById('depCustom').value = '';
    haptic('light');
}
async function doDeposit() {
    let stars = selectedStars;
    const custom = parseN(document.getElementById('depCustom').value);
    if (custom > 0) stars = custom;
    if (stars < 5) { toast('حداقل واریز ۵ استارز است', 'err'); haptic('error'); return; }

    haptic('medium');
    toast('⭐ در حال ایجاد فاکتور...', 'inf');

    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('stars', String(stars));
        const res = await fetch(API_URL + '?action=create_invoice', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok && data.invoice_link && tg && tg.openInvoice) {
            closeDeposit();
            tg.openInvoice(data.invoice_link, (status) => {
                if (status === 'paid') {
                    toast('✅ پرداخت موفق! استارز اضافه شد', 'suc');
                    haptic('success');
                    refreshBalance();
                    // ★ واریز جدید → قفل 24 ساعت فعال می‌شه، بنر را به‌روز کن
                    setTimeout(() => fetchWithdrawStatus(), 1500);
                } else if (status === 'failed') {
                    toast('❌ پرداخت ناموفق', 'err');
                    haptic('error');
                }
            });
        } else if (data.error) {
            toast('❌ ' + (data.error === 'unknown_action' ? 'این قابلیت به‌زودی فعال می‌شود' : data.error), 'err');
            haptic('error');
        } else {
            // fallback: باز کردن ربات
            toast('برای واریز به ربات مراجعه کنید', 'inf');
            if (tg && tg.openTelegramLink) tg.openTelegramLink('https://t.me/' + BOT_USERNAME);
        }
    } catch(e) {
        console.warn('Deposit error:', e);
        toast('خطا در ارتباط با سرور. به ربات مراجعه کنید.', 'err');
        if (tg && tg.openTelegramLink) tg.openTelegramLink('https://t.me/' + BOT_USERNAME);
    }
}

// ========== برداشت ==========
let wdStars = 0;
let withdrawLockInfo = { locked: false, secondsLeft: 0, reason: null, isAdmin: false };
let withdrawCountdownTimer = null;

// ★ محاسبه نمایش زمان باقی‌مانده (HH:MM:SS) برای بنر
function fmtCountdownHMS(seconds) {
    if (seconds <= 0) return '00:00:00';
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    const pad = n => String(n).padStart(2, '0');
    return pad(h) + ':' + pad(m) + ':' + pad(s);
}

// ★ به‌روزرسانی بنر قفل برداشت
// منطق:
//   - اگه ادمین هست یا قفل فعاله نیست → بنر مخفی، دکمه برداشت فعال
//   - اگه قفل no_deposit فعاله → بنر با پیام «اول واریز کن»
//   - اگه قفل cooldown فعاله → بنر با شمارش معکوس زنده
function updateWithdrawLockBanner(lockInfo) {
    const banner = document.getElementById('withdrawLockBanner');
    const wdBtn = document.getElementById('withdrawBtn');
    if (!banner || !wdBtn) return;

    // ★ ادمین: همیشه آزاد
    if (lockInfo && lockInfo.is_admin) {
        banner.classList.remove('show');
        wdBtn.classList.remove('locked');
        withdrawLockInfo.locked = false;
        withdrawLockInfo.isAdmin = true;
        withdrawLockInfo.secondsLeft = 0;
        withdrawLockInfo.reason = null;
        if (withdrawCountdownTimer) { clearInterval(withdrawCountdownTimer); withdrawCountdownTimer = null; }
        return;
    }

    if (lockInfo && lockInfo.locked) {
        banner.classList.add('show');
        wdBtn.classList.add('locked');
        withdrawLockInfo.locked = true;
        withdrawLockInfo.reason = lockInfo.reason || 'cooldown';
        withdrawLockInfo.isAdmin = false;

        if (lockInfo.reason === 'no_deposit') {
            // ★ کاربر هیچ واریزی نکرده → پیام «اول واریز کن»
            document.getElementById('wlbTitle').textContent = 'برای برداشت، ابتدا واریز کنید';
            document.getElementById('wlbText').textContent = 'برای فعال شدن گزینه برداشت، باید حداقل یک بار استارز واریز کنید. پس از اولین واریز، ۲۴ ساعت صبر کنید تا برداشت فعال شود.';
            document.getElementById('wlbCountdown').textContent = '⬇️ روی «واریز استارز» بزنید';
            withdrawLockInfo.secondsLeft = 0;
            if (withdrawCountdownTimer) { clearInterval(withdrawCountdownTimer); withdrawCountdownTimer = null; }
        } else {
            // ★ حالت cooldown: شمارش معکوس زنده
            document.getElementById('wlbTitle').textContent = '۲۴ ساعت تا فعال شدن برداشت';
            document.getElementById('wlbText').textContent = 'به دلیل واریز اخیر، برداشت موقتاً قفل است. پس از گذشت ۲۴ ساعت از آخرین واریز، برداشت فعال خواهد شد.';
            withdrawLockInfo.secondsLeft = Math.max(0, lockInfo.seconds_left || 0);
            // شمارش معکوس را همین الان یه بار اجرا کن تا فوری نمایش بده
            tickWithdrawCountdown();
            if (withdrawCountdownTimer) clearInterval(withdrawCountdownTimer);
            withdrawCountdownTimer = setInterval(tickWithdrawCountdown, 1000);
        }
    } else {
        // ★ قفل نیست → بنر را مخفی کن و دکمه را فعال کن
        banner.classList.remove('show');
        wdBtn.classList.remove('locked');
        withdrawLockInfo.locked = false;
        withdrawLockInfo.isAdmin = false;
        withdrawLockInfo.secondsLeft = 0;
        withdrawLockInfo.reason = null;
        if (withdrawCountdownTimer) { clearInterval(withdrawCountdownTimer); withdrawCountdownTimer = null; }
    }
}

function tickWithdrawCountdown() {
    const el = document.getElementById('wlbCountdown');
    if (!el) return;
    if (withdrawLockInfo.secondsLeft > 0) {
        el.textContent = '⏱ ' + fmtCountdownHMS(withdrawLockInfo.secondsLeft) + ' تا فعال شدن برداشت';
        withdrawLockInfo.secondsLeft--;
    } else {
        el.textContent = '✅ اکنون می‌توانید برداشت کنید';
        if (withdrawCountdownTimer) { clearInterval(withdrawCountdownTimer); withdrawCountdownTimer = null; }
        // رفرش خودکار وضعیت برای فعال کردن دکمه
        setTimeout(() => fetchWithdrawStatus(), 800);
    }
}

// ★ دریافت وضعیت قفل برداشت از سرور
async function fetchWithdrawStatus() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=withdraw_status', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            updateWithdrawLockBanner(data);
        }
    } catch(e) { console.warn('withdraw_status error:', e); }
}

function openWithdraw() {
    // ★ اگر قفل است، به کاربر اطلاع بده و شیت را باز نکن
    if (withdrawLockInfo.locked && !withdrawLockInfo.isAdmin) {
        if (withdrawLockInfo.reason === 'no_deposit') {
            toast('⛔ برای برداشت ابتدا باید حداقل یک بار واریز کنید', 'gold');
        } else if (withdrawLockInfo.secondsLeft > 0) {
            toast('⏱ برداشت تا ' + fmtCountdownHMS(withdrawLockInfo.secondsLeft) + ' دیگر فعال می‌شود', 'gold');
        } else {
            toast('برداشت موقتاً قفل است', 'gold');
        }
        haptic('warning');
        return;
    }
    document.getElementById('wdBg').classList.add('on');
    document.getElementById('wdSheet').style.transform = 'translateY(0)';
    document.getElementById('wdSheet').classList.add('show');
    document.getElementById('wdBalance').textContent = fmt(balance);
    document.getElementById('wdStep1').style.display = '';
    document.getElementById('wdStepMethod').style.display = 'none';
    document.getElementById('wdStep2').style.display = 'none';
    document.getElementById('wdAmount').value = '';
    document.getElementById('wdPostLink').value = '';
    document.getElementById('wdEqInfo').textContent = '';
    wdStars = 0;
    wdSelectedMethod = 'post_link';
    haptic('light');
}
function closeWithdraw() {
    document.getElementById('wdBg').classList.remove('on');
    document.getElementById('wdSheet').style.transform = 'translateY(100%)';
    document.getElementById('wdSheet').classList.remove('show');
}
document.getElementById('wdAmount').addEventListener('input', function() {
    wdStars = parseN(this.value);
    if (wdStars > 0) {
        document.getElementById('wdEqInfo').innerHTML = '<b style="color:var(--gold)">' + fmt(wdStars) + '</b> استارز کسر می‌شود';
    } else {
        document.getElementById('wdEqInfo').textContent = '';
    }
});

// ★ متغیر روش انتخاب‌شده
let wdSelectedMethod = 'post_link';
let wdSelectedMethodType = 'post_link';
let wdSelectedMethodName = 'ارسال پست';

// ★ مرحله بعد: دریافت لیست روش‌ها و نمایش انتخاب
async function wdNext() {
    if (wdStars < 50) { toast('حداقل برداشت ۵۰ استارز است', 'err'); haptic('error'); return; }
    // ★ بررسی موجودی قابل برداشت (کل - قفل‌شده)
    var withdrawable = Math.max(0, balance - lockedBalance);
    if (wdStars > withdrawable) {
        if (lockedBalance > 0) {
            toast('موجودی قابل برداشت: ' + fmt(withdrawable) + ' استارز (موجودی قفل‌شده از کد هدیه/پاداش: ' + fmt(lockedBalance) + ' — برای باز کردن قفل بازی کنید)', 'gold');
        } else {
            toast('موجودی کافی نیست. شما ' + fmt(balance) + ' استارز دارید', 'err');
        }
        haptic('error');
        return;
    }
    haptic('light');
    // دریافت لیست روش‌های برداشت از سرور
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('stars', String(wdStars));
        const res = await fetch(API_URL + '?action=withdraw_methods_list', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok && data.methods) {
            // فقط روش پیش‌فرض موجود است → مستقیم به مرحله ورودی
            if (data.methods.length <= 1) {
                wdSelectedMethod = 'post_link';
                wdSelectedMethodType = 'post_link';
                wdSelectedMethodName = 'ارسال پست';
                wdShowInputStep();
                return;
            }
            // چند روش موجود → نمایش لیست انتخاب
            const listEl = document.getElementById('wdMethodsList');
            listEl.innerHTML = '';
            data.methods.forEach((m, i) => {
                const item = document.createElement('div');
                item.className = 'menu-row';
                item.style.opacity = m.available ? '1' : '0.4';
                item.style.pointerEvents = m.available ? 'auto' : 'none';
                const icon = m.type === 'post_link' ? 'fa-link' : 'fa-user';
                const minText = m.min_stars > 0 ? ' (حداقل ' + fmt(m.min_stars) + '⭐)' : '';
                const availText = m.available ? '' : ' — نیاز به ' + fmt(m.min_stars) + ' استارز';
                item.innerHTML =
                    '<div class="mr-icon blue"><i class="fas ' + icon + '"></i></div>' +
                    '<div class="mr-body">' +
                        '<div class="mr-title">' + escapeHtml(m.name) + minText + '</div>' +
                        '<div class="mr-sub">' + (m.type === 'post_link' ? 'ارسال لینک پست' : 'ارسال یوزرنیم') + availText + '</div>' +
                    '</div>' +
                    '<i class="fas fa-chevron-left mr-arrow"></i>';
                if (m.available) {
                    item.onclick = function() { wdSelectMethod(m); };
                }
                listEl.appendChild(item);
            });
            document.getElementById('wdStep1').style.display = 'none';
            document.getElementById('wdStepMethod').style.display = '';
        } else {
            // خطا → مستقیم به روش پیش‌فرض
            wdSelectedMethod = 'post_link';
            wdSelectedMethodType = 'post_link';
            wdSelectedMethodName = 'ارسال پست';
            wdShowInputStep();
        }
    } catch (e) {
        console.warn('Methods list error:', e);
        wdSelectedMethod = 'post_link';
        wdSelectedMethodType = 'post_link';
        wdSelectedMethodName = 'ارسال پست';
        wdShowInputStep();
    }
}

// ★ انتخاب روش
function wdSelectMethod(method) {
    wdSelectedMethod = method.id;
    wdSelectedMethodType = method.type;
    wdSelectedMethodName = method.name;
    haptic('light');
    wdShowInputStep();
}

// ★ نمایش مرحله ورودی (لینک پست یا یوزرنیم)
function wdShowInputStep() {
    document.getElementById('wdStep1').style.display = 'none';
    document.getElementById('wdStepMethod').style.display = 'none';
    document.getElementById('wdStep2').style.display = '';
    document.getElementById('wdPostLink').value = '';
    // آپدیت عنوان و توضیحات بر اساس نوع روش
    const titleEl = document.getElementById('wdStep2Title');
    const descEl = document.getElementById('wdStep2Desc');
    const inputEl = document.getElementById('wdPostLink');
    if (wdSelectedMethodType === 'post_link') {
        titleEl.innerHTML = '<i class="fas fa-link"></i> لینک پست شما';
        descEl.innerHTML = 'برای ارسال استارز، لینک یکی از <b>پست‌های خود</b> در تلگرام را ارسال کنید.<br><span style="color:var(--gold)">مثال:</span> <code style="direction:ltr">https://t.me/c/1234567890/12</code>';
        inputEl.placeholder = 'https://t.me/...';
    } else {
        titleEl.innerHTML = '<i class="fas fa-user"></i> یوزرنیم شما (' + escapeHtml(wdSelectedMethodName) + ')';
        descEl.innerHTML = 'یوزرنیم تلگرام خود را با @ ارسال کنید.<br><span style="color:var(--gold)">مثال:</span> <code style="direction:ltr">@my_username</code>';
        inputEl.placeholder = '@username';
    }
}

// ★ بازگشت به مرحله مقدار
function wdBackToAmount() {
    document.getElementById('wdStep1').style.display = '';
    document.getElementById('wdStepMethod').style.display = 'none';
    document.getElementById('wdStep2').style.display = 'none';
}

// ★ بازگشت به مرحله انتخاب روش
function wdBackToMethod() {
    document.getElementById('wdStep1').style.display = 'none';
    document.getElementById('wdStepMethod').style.display = '';
    document.getElementById('wdStep2').style.display = 'none';
}

async function doWithdraw() {
    const inputValue = document.getElementById('wdPostLink').value.trim();
    // اعتبارسنجی بر اساس نوع روش
    if (wdSelectedMethodType === 'post_link') {
        if (!/^https?:\/\/t\.me\//i.test(inputValue)) {
            toast('لینک باید با https://t.me/ شروع شود', 'err');
            haptic('error');
            return;
        }
    } else {
        // یوزرنیم
        const cleanU = inputValue.replace(/^@/, '').replace(/\s/g, '');
        if (cleanU.length < 5) {
            toast('یوزرنیم نامعتبر است (حداقل ۵ کاراکتر)', 'err');
            haptic('error');
            return;
        }
    }
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('stars', String(wdStars));
        if (wdSelectedMethodType === 'post_link') {
            fd.append('post_link', inputValue);
            fd.append('withdraw_username', '');
        } else {
            fd.append('post_link', '');
            fd.append('withdraw_username', inputValue);
            fd.append('withdraw_method_id', String(wdSelectedMethod));
        }
        if (wdSelectedMethod !== 'post_link') {
            fd.append('withdraw_method_id', String(wdSelectedMethod));
        } else {
            fd.append('withdraw_method_id', 'post_link');
        }
        const res = await fetch(API_URL + '?action=withdraw_request', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            closeWithdraw();
            balance = Math.max(0, balance - wdStars);
            updateBalance();
            toast('✅ درخواست برداشت ثبت شد\n⭐ ' + wdStars + ' استارز — روش: ' + wdSelectedMethodName, 'suc');
            haptic('success');
        } else if (data.error === 'withdraw_locked') {
            closeWithdraw();
            if (data.reason === 'no_deposit') {
                toast('⛔ برای برداشت ابتدا باید حداقل یک بار واریز کنید', 'gold');
            } else {
                const sec = data.seconds_left || 0;
                toast('⏱ برداشت قفل است — تا ' + fmtCountdownHMS(sec) + ' دیگر فعال می‌شود', 'gold');
            }
            fetchWithdrawStatus();
            haptic('warning');
        } else if (data.error === 'insufficient_balance') {
            toast('موجودی کافی نیست', 'err');
            haptic('error');
        } else if (data.error === 'insufficient_withdrawable_balance') {
            // ★ موجودی قابل برداشت کافی نیست (موجی قفل‌شده از کد هدیه/پاداش)
            closeWithdraw();
            var msg = data.message || ('موجودی قابل برداشت کافی نیست. موجودی قفل‌شده: ' + fmt(data.locked_balance || 0) + ' — برای باز کردن قفل بازی کنید');
            toast(msg, 'gold');
            haptic('warning');
            refreshBalance();
        } else if (data.error === 'method_min_not_met') {
            toast('این روش نیاز به حداقل ' + fmt(data.min_stars) + ' استارز دارد', 'err');
            haptic('error');
        } else if (data.error === 'invalid_username') {
            toast('یوزرنیم نامعتبر است', 'err');
            haptic('error');
        } else if (data.error === 'unknown_action') {
            toast('این قابلیت به‌زودی فعال می‌شود. به ربات مراجعه کنید.', 'inf');
            if (tg && tg.openTelegramLink) tg.openTelegramLink('https://t.me/' + BOT_USERNAME);
            closeWithdraw();
        } else {
            toast('خطا: ' + (data.error || 'نامشخص'), 'err');
            haptic('error');
        }
    } catch(e) {
        console.warn('Withdraw error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ========== تراکنش‌ها ==========
async function loadTransactions() {
    const list = document.getElementById('txList');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=transactions', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok && data.transactions && data.transactions.length > 0) {
            list.innerHTML = '';
            data.transactions.forEach((tx, i) => {
                const item = document.createElement('div');
                item.className = 'tx-item';
                item.style.animationDelay = (i * 0.05) + 's';
                let icon, iconClass, sign, amountClass;
                if (tx.type === 'win') { icon = 'fa-trophy'; iconClass = 'win'; sign = '+'; amountClass = 'pos'; }
                else if (tx.type === 'loss') { icon = 'fa-heart-crack'; iconClass = 'loss'; sign = '-'; amountClass = 'neg'; }
                else if (tx.type === 'deposit') { icon = 'fa-arrow-down'; iconClass = 'dep'; sign = '+'; amountClass = 'pos'; }
                else if (tx.type === 'withdraw') { icon = 'fa-arrow-up'; iconClass = 'wd'; sign = '-'; amountClass = 'neg'; }
                else if (tx.type === 'gift_code') { icon = 'fa-gift'; iconClass = 'dep'; sign = '+'; amountClass = 'pos'; }
                else if (tx.type === 'referral') { icon = 'fa-user-plus'; iconClass = 'dep'; sign = '+'; amountClass = 'pos'; }
                else { icon = 'fa-circle'; iconClass = 'dep'; sign = ''; amountClass = 'pos'; }

                let statusHtml = '';
                if (tx.status) {
                    const st = tx.status;
                    let cls = 'pending', label = 'در انتظار';
                    if (['approved', 'completed', 'paid'].includes(st)) { cls = 'approved'; label = 'تأیید شد'; }
                    else if (['rejected', 'failed', 'canceled'].includes(st)) { cls = 'rejected'; label = 'رد شد'; }
                    else if (st === 'pending_withdraw') { cls = 'pending'; label = 'در انتظار برداشت'; }
                    statusHtml = '<span class="tx-status ' + cls + '">' + label + '</span>';
                }

                // ★ نمایش دلیل رد در صورت وجود
                let rejectHtml = '';
                if (tx.reject_reason) {
                    // escape HTML برای امنیت
                    const safeReason = String(tx.reject_reason)
                        .replace(/&/g, '&amp;')
                        .replace(/</g, '&lt;')
                        .replace(/>/g, '&gt;')
                        .replace(/"/g, '&quot;');
                    rejectHtml = '<div class="tx-reject-reason"><b>✏️ دلیل رد:</b> ' + safeReason + '</div>';
                }

                item.innerHTML =
                    '<div class="tx-icon ' + iconClass + '"><i class="fas ' + icon + '"></i></div>' +
                    '<div class="tx-body">' +
                        '<div class="tx-title">' + (tx.description || tx.type) + '</div>' +
                        '<div class="tx-date">' + (tx.created_at || '') + '</div>' +
                        statusHtml +
                        rejectHtml +
                    '</div>' +
                    '<div class="tx-amount ' + amountClass + '">' + sign + fmt(tx.amount) + '</div>';
                list.appendChild(item);
            });
        } else if (data.ok) {
            list.innerHTML = '<div class="empty-state"><i class="fas fa-receipt"></i><p>هنوز تراکنشی ثبت نشده است</p></div>';
        } else if (data.error === 'unknown_action') {
            list.innerHTML = '<div class="empty-state"><i class="fas fa-circle-info"></i><p>برای مشاهده تراکنش‌ها، به ربات مراجعه کنید</p></div>';
        } else {
            list.innerHTML = '<div class="empty-state"><i class="fas fa-triangle-exclamation"></i><p>خطا در بارگذاری</p></div>';
        }
    } catch(e) {
        console.warn('TX error:', e);
        list.innerHTML = '<div class="empty-state"><i class="fas fa-wifi"></i><p>اتصال برقرار نیست</p></div>';
    }
}

// ========== حساب کاربری ==========
async function loadAccount() {
    // اطلاعات پایه از تلگرام
    const name = userObj.first_name || userObj.username || 'کاربر';
    const initials = (userObj.first_name || userObj.username || '؟').charAt(0).toUpperCase();
  //  document.getElementById('profAvatar').textContent = initials;
 //   document.getElementById('profName').textContent = name;
    document.getElementById('profUsername').textContent = '@' + (userObj.username || 'نامشخص');
    document.getElementById('profId').textContent = userId || 'نامشخص';

    // آمار از سرور
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=stats', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok && data.stats) {
            const s = data.stats;
            document.getElementById('statWins').textContent = fmt(s.wins || 0);
            document.getElementById('statLosses').textContent = fmt(s.losses || 0);
            document.getElementById('statGames').textContent = fmt(s.games || ((s.wins||0) + (s.losses||0)));
            const profit = s.profit || 0;
            const profitEl = document.getElementById('statProfit');
            profitEl.textContent = (profit >= 0 ? '+' : '') + fmt(profit);
            profitEl.style.color = profit >= 0 ? 'var(--success)' : 'var(--danger-2)';

            // ★ نمایش رتبه بر اساس گردش مالی
            const rankBadge = document.getElementById('accRankBadge');
            const rankText = document.getElementById('accRankText');
            const wageredEl = document.getElementById('accWagered');
            const totalWagered = s.total_wagered || 0;
            const rank = s.rank || 0;
            const totalUsers = s.total_users || 0;
            wageredEl.textContent = fmt(totalWagered);
            if (rank > 0) {
                rankBadge.textContent = fmt(rank);
             rankText.textContent = 'رتبه شما ' + fmt(rank);
            } else {
                rankBadge.textContent = '—';
                rankText.textContent = 'هنوز بازی نکرده‌اید';
                
            }
        }
        // ★ بارگذاری تنظیمات پروفایل (نام نمایشی + نمایش عکس)
loadProfileSettings();
    } catch(e) { console.warn('Stats error:', e); }
}
// ================================================================
//  ★★★ تنظیمات پروفایل: نام نمایشی + نمایش عکس تلگرام ★★★
// ================================================================
let profileDisplayName = '';
let profileShowPhoto = 1;

// ★ بارگذاری تنظیمات پروفایل از سرور
async function loadProfileSettings() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=get_profile', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            profileDisplayName = data.display_name || '';
            profileShowPhoto = data.show_profile_photo !== undefined ? data.show_profile_photo : 1;
            const nameInput = document.getElementById('displayNameInput');
            if (nameInput) nameInput.value = profileDisplayName;
            const photoToggle = document.getElementById('showPhotoToggle');
            if (photoToggle) photoToggle.checked = (profileShowPhoto === 1);
            // ★ به‌روزرسانی نام نمایشی در صفحه حساب
            updateProfileDisplay();
        }
    } catch(e) {
        console.warn('Profile settings load error:', e);
    }
}

// ★ به‌روزرسانی نمایش نام و عکس در صفحه حساب
function updateProfileDisplay() {
    const profNameEl = document.getElementById('profName');
    const profAvatarEl = document.getElementById('profAvatar');
    
    // ★ نام: اول display_name، سپس first_name تلگرام
    const displayName = profileDisplayName || userObj.first_name || userObj.username || 'کاربر';
    if (profNameEl) profNameEl.textContent = displayName;
    
    // ★ عکس پروفایل: اگر showPhoto روشن است و photo_url موجود، عکس نشون بده
    if (profAvatarEl) {
        if (profileShowPhoto === 1 && userObj.photo_url) {
            profAvatarEl.innerHTML = '<img src="' + userObj.photo_url + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="پروفایل">';
            profAvatarEl.style.background = 'none';
        } else {
            // ★ خاموش: فقط حرف اول نام
            const initials = (displayName || '؟').charAt(0).toUpperCase();
            profAvatarEl.innerHTML = initials;
            profAvatarEl.style.background = 'linear-gradient(135deg, var(--accent), var(--accent-2))';
        }
    }
}

// ★ ذخیره تنظیمات پروفایل
async function saveProfileSettings() {
    const displayName = document.getElementById('displayNameInput').value.trim();
    const showPhoto = document.getElementById('showPhotoToggle').checked ? 1 : 0;
    
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('display_name', displayName);
        fd.append('show_profile_photo', String(showPhoto));
        const res = await fetch(API_URL + '?action=update_profile', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            toast('✅ تنظیمات ذخیره شد', 'suc');
            haptic('success');
            profileDisplayName = data.display_name || '';
            profileShowPhoto = data.show_profile_photo;
            // ★ به‌روزرسانی عکس پروفایل کاربر فعلی
            if (data.photo_url) {
                userObj.photo_url = data.photo_url;
            }
            updateProfileDisplay();
        } else {
            toast('❌ خطا در ذخیره تنظیمات', 'err');
            haptic('error');
        }
    } catch(e) {
        console.warn('Save profile error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}
// ========== دعوت ==========
// ★★★ اطلاعات سیستم دعوت از سرور گرفته می‌شود (روش فعال + پاداش + آمار) ★★★
let referralInfoCache = null;

function updateInviteView() {
    // لینک دعوت فوری تنظیم شود
    const refLink = 'https://t.me/' + BOT_USERNAME + '?start=' + (userId || '0');
    document.getElementById('refLink').textContent = refLink;
    // بارگذاری اطلاعات دینامیک از سرور
    loadReferralInfo();
}

// ★ بارگذاری اطلاعات دعوت از endpoint جدید referral_info
async function loadReferralInfo() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=referral_info', { method: 'POST', body: fd });
        const data = await res.json();
        if (!data.ok) {
            // fallback به متن پیش‌فرض
            const descEl = document.getElementById('inviteDescDynamic');
            if (descEl) descEl.textContent = 'با دعوت دوستان پاداش دریافت کنید!';
            return;
        }
        referralInfoCache = data;
        renderReferralInfo(data);
    } catch(e) {
        console.warn('Referral info error:', e);
        const descEl = document.getElementById('inviteDescDynamic');
        if (descEl) descEl.textContent = 'با دعوت دوستان پاداش دریافت کنید!';
    }
}

// ★ رندر اطلاعات دعوت در صفحه
function renderReferralInfo(data) {
    // ★ توضیح بالا (ih-desc)
    const descEl = document.getElementById('inviteDescDynamic');
    if (descEl) {
        // متن توضیحی بر اساس روش فعال
        if (data.mode === 'per_invite') {
            descEl.textContent = 'با هر دعوت موفق، ' + fmt(data.per_invite_stars) + ' استارز هدیه بگیرید! دوست شما باید در کانال‌ها عضو شود.';
        } else {
            descEl.textContent = 'با هر واریز دوست دعوت‌شده، ' + data.commission_percent + '٪ مبلغ واریز به‌عنوان کمیسیون به شما اضافه می‌شود.';
        }
    }

    // ★ اطلاعات پاداش (card اطلاعات)
    const modeLabelEl = document.getElementById('referralModeLabel');
    const rewardTextEl = document.getElementById('referralRewardText');
    const conditionTextEl = document.getElementById('referralConditionText');
    if (modeLabelEl) modeLabelEl.textContent = data.mode_label || '—';
    if (rewardTextEl) rewardTextEl.textContent = data.reward_text || '—';
    if (conditionTextEl) conditionTextEl.textContent = data.condition_text || '—';

    // ★ آمار کاربر
    const invitesEl = document.getElementById('myInvitesCount');
    const rewardsEl = document.getElementById('myReferralRewards');
    if (invitesEl) invitesEl.textContent = fmt(data.my_invites_count || 0);
    if (rewardsEl) rewardsEl.textContent = fmt(data.my_rewards_total || 0);

    // ★ کارت جوایز (در پایین)
    const rewardBoxTitleEl = document.getElementById('rewardBoxTitle');
    const rewardBoxSubEl = document.getElementById('rewardBoxSub');
    const rewardBoxValEl = document.getElementById('rewardBoxVal');
    if (rewardBoxTitleEl && rewardBoxSubEl && rewardBoxValEl) {
        if (data.mode === 'per_invite') {
            rewardBoxTitleEl.textContent = 'هدیه به ازای هر دعوت';
            rewardBoxSubEl.textContent = 'با هر دعوت موفق (با عضویت در کانال)';
            rewardBoxValEl.textContent = '+' + fmt(data.per_invite_stars);
        } else {
            rewardBoxTitleEl.textContent = 'کمیسیون دعوت';
            rewardBoxSubEl.textContent = 'با هر واریز دوست دعوت‌شده';
            rewardBoxValEl.textContent = data.commission_percent + '٪';
        }
    }
}

function copyRef() {
    const link = document.getElementById('refLink').textContent;
    if (navigator.clipboard) {
        navigator.clipboard.writeText(link).then(() => {
            toast('لینک کپی شد', 'suc');
            haptic('success');
        });
    } else {
        const ta = document.createElement('textarea');
        ta.value = link; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); toast('لینک کپی شد', 'suc'); haptic('success'); }
        catch(e) { toast('کپی ناموفق بود', 'err'); }
        document.body.removeChild(ta);
    }
}
function shareRef() {
    const link = document.getElementById('refLink').textContent;
    const text = '🎁 به بازی Stars Bet بپیوند!\n' + link;
    if (navigator.share) {
        navigator.share({ title: 'Stars Bet', text: text, url: link }).catch(() => {});
    } else if (tg && tg.switchInlineQuery) {
        tg.switchInlineQuery(text);
    } else {
        copyRef();
    }
}

// ========== کد هدیه ==========
async function redeemGift() {
    const code = document.getElementById('giftInput').value.trim().toUpperCase();
    if (code.length < 4) { toast('کد باید حداقل ۴ کاراکتر باشد', 'err'); haptic('error'); return; }
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('code', code);
        const res = await fetch(API_URL + '?action=redeem_gift', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            // ★ نمایش پیام با اطلاعات قفل‌شده
            var giftMsg = '🎉 کد هدیه تایید شد!\n+' + fmt(data.amount) + ' استارز';
            if (data.locked_balance && data.locked_balance > 0) {
                giftMsg += '\n\n⚠️ این مبلغ قفل‌شده است — برای برداشت باید با آن بازی کنید.';
            }
            toast(giftMsg, 'gold');
            haptic('success');
            balance = data.balance || (balance + (data.amount || 0));
            if (data.locked_balance !== undefined) {
                lockedBalance = parseFloat(data.locked_balance);
            }
            updateBalance();
            document.getElementById('giftInput').value = '';
        } else if (data.error === 'invalid_code') {
            toast('❌ کد نامعتبر یا استفاده شده', 'err');
            haptic('error');
        } else if (data.error === 'unknown_action') {
            toast('این قابلیت از داخل ربات قابل استفاده است', 'inf');
            if (tg && tg.openTelegramLink) tg.openTelegramLink('https://t.me/' + BOT_USERNAME);
        } else {
            toast('❌ ' + (data.error || 'خطا'), 'err');
            haptic('error');
        }
    } catch(e) {
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ========== پشتیبانی ==========
function openSupport() {
    haptic('light');
    if (tg && tg.openTelegramLink) {
        tg.openTelegramLink('https://t.me/' + SUPPORT_USERNAME);
    } else {
        window.open('https://t.me/' + SUPPORT_USERNAME, '_blank');
    }
}

// ========== رفرش موجودی ==========
async function refreshBalance() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=init', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok && data.user) {
            balance = parseFloat(data.user.balance);
            if (data.user.locked_balance !== undefined) {
                lockedBalance = parseFloat(data.user.locked_balance);
            }
            updateBalance();
        }
    } catch(e) {}
}

// ★ نمایش صفحه مسدودی برای کاربران مسدود شده
function showBlockedScreen() {
    const loader = document.getElementById('loader');
    if (loader) {
        loader.innerHTML = '<div style="text-align:center;padding:40px 20px;color:#ff4d6d;">'
            + '<div style="font-size:64px;margin-bottom:20px;">🚫</div>'
            + '<div style="font-size:20px;font-weight:800;margin-bottom:12px;color:#ff4d6d;">حساب شما مسدود شده است</div>'
            + '<div style="font-size:14px;color:#8794ad;line-height:1.7;">برای پیگیری و رفع مسدودی به پشتیبانی مراجعه کنید.<br><br>'
            + 'Support: @' + SUPPORT_USERNAME + '</div>'
            + '<div style="margin-top:20px;font-size:13px;color:#66748e;">Your account has been blocked.<br>Please contact support.</div>'
            + '</div>';
    }
}

// ★ به‌روزرسانی نمایش موجودی قابل برداشت در صفحه کیف پول
function updateLockedBalanceDisplay() {
    var withdrawable = Math.max(0, balance - lockedBalance);
    var heroEl = document.getElementById('walletBalance');
    if (heroEl) {
        heroEl.textContent = fmt(balance);
    }
    // اگر عنصر نمایش موجودی قفل‌شده وجود دارد، آپدیت کن
    var lockedEl = document.getElementById('lockedBalanceDisplay');
    if (lockedEl) {
        lockedEl.textContent = fmt(lockedBalance);
    }
    var withdrawableEl = document.getElementById('withdrawableBalanceDisplay');
    if (withdrawableEl) {
        withdrawableEl.textContent = fmt(withdrawable);
    }
}

// ========== بازی سنگ کاغذ قیچی ==========
const RPS_MIN_BET = 1;           // حداقل مبلغ شرط
const RPS_WAIT_MS = 3000;          // مدت انتظار قبل از اعلام نتیجه
const RPS_CHOICES = ['rock', 'paper', 'scissors'];

let rpsCurrentBet = 1;            // مبلغ شرط فعلی (قابل تنظیم توسط کاربر)
let rpsGameState = 'idle';         // idle | playing | result
let rpsSystemChoice = null;
let rpsUserChoice = null;
let rpsCycleInterval = null;
let rpsCountdownInterval = null;
let rpsHistory = [];               // [{r: 'w'|'l'|'t', u, s}]

// در صورت برد: کاربر دو برابر مبلغ شرط را می‌گیرد → سود خالص = مبلغ شرط
function rpsPrize() { return rpsCurrentBet * 2; }
function rpsNetProfit() { return rpsCurrentBet; }

function rpsEmoji(c) {
    return { rock: '🪨', paper: '📄', scissors: '✂️' }[c] || '❓';
}
function rpsFaName(c) {
    return { rock: 'سنگ', paper: 'کاغذ', scissors: 'قیچی' }[c] || '؟';
}
function rpsDetermineWinner(user, system) {
    if (user === system) return 'tie';
    if (
        (user === 'rock' && system === 'scissors') ||
        (user === 'paper' && system === 'rock') ||
        (user === 'scissors' && system === 'paper')
    ) return 'win';
    return 'loss';
}

// مقداردهی ایموجی داخل دایره با span قابل انیمیشن
function setRpsEmoji(el, emoji, withFlip) {
    if (!el) return;
    if (withFlip) {
        el.innerHTML = '<span class="rps-emoji-anim">' + emoji + '</span>';
    } else {
        el.textContent = emoji;
    }
}

// ===== مدیریت مبلغ شرط =====
function updateRpsPayout() {
    const el = document.getElementById('rpsPayoutVal');
    if (el) el.textContent = '+' + fmt(rpsNetProfit());
}

function setRpsBet(a) {
    if (rpsGameState !== 'idle') return;
    a = Math.max(RPS_MIN_BET, a);
    rpsCurrentBet = Math.min(a, balance > 0 ? balance : a);
    if (rpsCurrentBet < RPS_MIN_BET) rpsCurrentBet = RPS_MIN_BET;
    const input = document.getElementById('rpsBetInput');
    if (input) input.value = fmt(rpsCurrentBet);
    updateRpsPayout();
    haptic('light');
}
function halfRpsBet() { if (rpsGameState === 'idle') setRpsBet(Math.max(rpsCurrentBet / 2, RPS_MIN_BET)); }
function doubleRpsBet() { if (rpsGameState === 'idle') setRpsBet(rpsCurrentBet * 2); }

function lockRpsBetUI() {
    const input = document.getElementById('rpsBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#rpsQuickRow .qbtn, #rpsHdRow .hdbtn').forEach(b => b.classList.add('locked'));
}
function unlockRpsBetUI() {
    const input = document.getElementById('rpsBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#rpsQuickRow .qbtn, #rpsHdRow .hdbtn').forEach(b => b.classList.remove('locked'));
}

function resetRps() {
    // پاکسازی هرگونه تایمر فعلی
    if (rpsCycleInterval) { clearInterval(rpsCycleInterval); rpsCycleInterval = null; }
    if (rpsCountdownInterval) { clearInterval(rpsCountdownInterval); rpsCountdownInterval = null; }

    rpsGameState = 'idle';
    rpsSystemChoice = null;
    rpsUserChoice = null;

    const sysEl = document.getElementById('rpsSystemChoice');
    const usrEl = document.getElementById('rpsUserChoice');
    const sysLabel = document.getElementById('rpsSystemLabel');
    const usrLabel = document.getElementById('rpsUserLabel');
    const arena = document.getElementById('rpsArena');
    const cd = document.getElementById('rpsCountdown');

    if (sysEl) {
        sysEl.textContent = '❓';
        sysEl.classList.remove('revealed', 'win', 'loss', 'cycling', 'user-picked');
        sysEl.classList.add('idle');
    }
    if (usrEl) {
        usrEl.textContent = '❓';
        usrEl.classList.remove('revealed', 'win', 'loss', 'cycling', 'user-picked');
        usrEl.classList.add('idle');
    }
    if (sysLabel) sysLabel.classList.remove('thinking');
    if (usrLabel) usrLabel.classList.remove('thinking');
    if (arena) arena.classList.remove('running', 'win', 'loss', 'tie');
    if (cd) cd.classList.remove('show');

    const buttonsEl = document.getElementById('rpsButtons');
    if (buttonsEl) {
        buttonsEl.classList.remove('disabled');
        buttonsEl.querySelectorAll('.rps-btn').forEach(b => b.classList.remove('selected'));
    }
    const statusEl = document.getElementById('rpsStatus');
    if (statusEl) {
        statusEl.textContent = t('select_to_start', 'برای شروع، یکی را انتخاب کنید');
        statusEl.className = 'rps-status';
    }
    const infoEl = document.getElementById('rpsResultInfo');
    if (infoEl) infoEl.textContent = '';
    const againBtn = document.getElementById('rpsPlayAgain');
    if (againBtn) againBtn.style.display = 'none';

    unlockRpsBetUI();
    // اگر موجودی فعلی کمتر از شرط باشد، شرط را به موجودی تنظیم کن
    if (balance > 0 && rpsCurrentBet > balance) {
        rpsCurrentBet = Math.max(RPS_MIN_BET, balance);
        const input = document.getElementById('rpsBetInput');
        if (input) input.value = fmt(rpsCurrentBet);
    }
    updateRpsPayout();
}

function renderRpsHistory() {
    const row = document.getElementById('rpsHistory');
    if (!row) return;
    row.innerHTML = '';
    if (rpsHistory.length === 0) {
        const empty = document.createElement('span');
        empty.className = 'rps-hist-chip';
        empty.style.opacity = '0.5';
        empty.textContent = 'هنوز بازی‌ای انجام نشده';
        row.appendChild(empty);
        return;
    }
    rpsHistory.forEach(h => {
        const chip = document.createElement('span');
        chip.className = 'rps-hist-chip ' + (h.r === 'win' ? 'w' : h.r === 'loss' ? 'l' : 't');
        const sign = h.r === 'win' ? 'برد' : h.r === 'loss' ? 'باخت' : 'مساوی';
        chip.textContent = rpsEmoji(h.u) + ' ' + sign;
        chip.title = 'شما: ' + rpsFaName(h.u) + ' | سیستم: ' + rpsFaName(h.s);
        row.appendChild(chip);
    });
}

function playRps(userChoice, btnEl) {
    if (rpsGameState !== 'idle') return;
    // اعتبارسنجی مبلغ شرط
    if (rpsCurrentBet < RPS_MIN_BET) {
        rpsCurrentBet = RPS_MIN_BET;
        const input = document.getElementById('rpsBetInput');
        if (input) input.value = fmt(rpsCurrentBet);
        updateRpsPayout();
    }
    if (balance < rpsCurrentBet) {
        toast('موجودی کافی نیست — حداقل ' + fmt(RPS_MIN_BET) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }

    // ★ مرحله ۱: سیستم اول انتخاب می‌کند (مخفی)
    rpsSystemChoice = RPS_CHOICES[Math.floor(Math.random() * 3)];
    rpsUserChoice = userChoice;
    rpsGameState = 'playing';
    lockRpsBetUI();

    // توجه: موجودی در اینجا کم نمی‌شود (مشابه بازی انفجار).
    // در صورت باخت، مقدار شرط کسر می‌شود؛ در صورت برد، سود اضافه می‌شود.

    const arena = document.getElementById('rpsArena');
    const sysEl = document.getElementById('rpsSystemChoice');
    const usrEl = document.getElementById('rpsUserChoice');
    const sysLabel = document.getElementById('rpsSystemLabel');
    const usrLabel = document.getElementById('rpsUserLabel');
    const statusEl = document.getElementById('rpsStatus');
    const buttonsEl = document.getElementById('rpsButtons');
    const cd = document.getElementById('rpsCountdown');
    const cdFill = document.getElementById('rpsCountdownFill');

    // نمایش انتخاب کاربر با انیمیشن «انتخاب‌شده»
    usrEl.classList.remove('idle');
    setRpsEmoji(usrEl, rpsEmoji(userChoice), false);
    // ریست انیمیشن برای اجرای مجدد
    usrEl.classList.remove('user-picked');
    void usrEl.offsetWidth;
    usrEl.classList.add('user-picked');

    // برچسب‌ها: سیستم در حال فکر کردن است
    sysLabel.classList.add('thinking');
    usrLabel.classList.remove('thinking');

    // مارک کردن دکمه انتخاب‌شده و قفل دکمه‌ها
    if (btnEl) btnEl.classList.add('selected');
    buttonsEl.classList.add('disabled');

    // ★ مرحله ۲: انیمیشن چرخش انتخاب سیستم (مخفی نگه‌داشته می‌شود)
    arena.classList.add('running');
    sysEl.classList.remove('idle');
    sysEl.classList.add('cycling');
    let idx = 0;
    rpsCycleInterval = setInterval(() => {
        setRpsEmoji(sysEl, rpsEmoji(RPS_CHOICES[idx % 3]), true);
        idx++;
    }, 130);

    // ★ مرحله ۳: شمارش ۳ ثانیه + نوار پیشرفت
    let remaining = Math.floor(RPS_WAIT_MS / 1000);
    statusEl.className = 'rps-status';
    statusEl.innerHTML = 'سیستم در حال انتخاب... <span class="sub">' + remaining + '</span>';

    // نوار شمارش معکوس: از ۱۰۰٪ به ۰٪ در ۳ ثانیه
    cd.classList.add('show');
    cdFill.style.transition = 'none';
    cdFill.style.transform = 'scaleX(1)';
    void cdFill.offsetWidth; // force reflow
    cdFill.style.transition = 'transform ' + RPS_WAIT_MS + 'ms linear';
    cdFill.style.transform = 'scaleX(0)';

    rpsCountdownInterval = setInterval(() => {
        remaining--;
        if (remaining > 0) {
            statusEl.innerHTML = 'سیستم در حال انتخاب... <span class="sub">' + remaining + '</span>';
        } else {
            clearInterval(rpsCountdownInterval);
            rpsCountdownInterval = null;
            clearInterval(rpsCycleInterval);
            rpsCycleInterval = null;
            revealRpsResult();
        }
    }, 1000);

    haptic('medium');
}

function revealRpsResult() {
    const arena = document.getElementById('rpsArena');
    const sysEl = document.getElementById('rpsSystemChoice');
    const usrEl = document.getElementById('rpsUserChoice');
    const sysLabel = document.getElementById('rpsSystemLabel');
    const statusEl = document.getElementById('rpsStatus');
    const infoEl = document.getElementById('rpsResultInfo');
    const againBtn = document.getElementById('rpsPlayAgain');
    const cd = document.getElementById('rpsCountdown');

    // توقف چرخش و آشکارسازی انتخاب سیستم
    sysEl.classList.remove('cycling', 'idle');
    setRpsEmoji(sysEl, rpsEmoji(rpsSystemChoice), false);
    // ریست انیمیشن revealed برای اجرای مجدد
    sysEl.classList.remove('revealed');
    void sysEl.offsetWidth;
    sysEl.classList.add('revealed');

    // حذف کلاس user-picked و idle قبل از افزودن revealed (جلوگیری از تداخل انیمیشن)
    usrEl.classList.remove('user-picked', 'idle');
    void usrEl.offsetWidth;
    usrEl.classList.add('revealed');

    sysLabel.classList.remove('thinking');
    arena.classList.remove('running');

    const result = rpsDetermineWinner(rpsUserChoice, rpsSystemChoice);
    const userFa = rpsFaName(rpsUserChoice);
    const sysFa = rpsFaName(rpsSystemChoice);
    const betAmount = rpsCurrentBet;
    const netProfit = rpsNetProfit();

    if (result === 'win') {
        arena.classList.add('win');
        statusEl.innerHTML = '🎉 شما بردید! <span class="sub">+' + fmt(netProfit) + ' استارز سود</span>';
        statusEl.className = 'rps-status win';
        sysEl.classList.add('loss');
        usrEl.classList.add('win');
        infoEl.innerHTML = 'شما <b>' + userFa + '</b>، سیستم <b>' + sysFa + '</b> — ' +
            userFa + ' ' + rpsBeatsVerb(rpsUserChoice) + ' ' + sysFa + '.';
        // ثبت در سرور: type=win، amount=مبلغ شرط، profit=سود خالص
        sendResult('win', betAmount, netProfit, 2.0);
        // نمایش فوری سود در موجودی (سرور بعداً جایگزین می‌کند)
        balance += netProfit;
        updateBalance();
        flashBal('win');
        haptic('success');
    } else if (result === 'loss') {
        arena.classList.add('loss');
        statusEl.innerHTML = '💔 شما باختید <span class="sub">-' + fmt(betAmount) + ' استارز</span>';
        statusEl.className = 'rps-status loss';
        sysEl.classList.add('win');
        usrEl.classList.add('loss');
        infoEl.innerHTML = 'شما <b>' + userFa + '</b>، سیستم <b>' + sysFa + '</b> — ' +
            sysFa + ' ' + rpsBeatsVerb(rpsSystemChoice) + ' ' + userFa + '.';
        // ثبت در سرور: type=loss، amount=مبلغ شرط
        sendResult('loss', betAmount, 0, 0);
        // کسر هزینه از موجودی (سرور بعداً جایگزین می‌کند)
        balance = Math.max(0, balance - betAmount);
        updateBalance();
        flashBal('lose');
        haptic('error');
    } else {
        arena.classList.add('tie');
        statusEl.innerHTML = '🤝 مساوی! <span class="sub">استارز شما برگشت</span>';
        statusEl.className = 'rps-status tie';
        infoEl.innerHTML = 'هر دو <b>' + userFa + '</b> انتخاب کردید — استارزی کسر یا اضافه نشد.';
        // در صورت مساوی، موجودی تغییر نمی‌کند و نیازی به ثبت نتیجه در سرور نیست.
        haptic('warning');
    }

    // مخفی کردن نوار شمارش معکوس
    setTimeout(() => { if (cd) cd.classList.remove('show'); }, 400);

    // افزودن به تاریخچه
    rpsHistory.unshift({ r: result, u: rpsUserChoice, s: rpsSystemChoice });
    if (rpsHistory.length > 15) rpsHistory.pop();
    renderRpsHistory();

    againBtn.style.display = '';
    rpsGameState = 'result';
}

// فعل مناسب برای توضیح نتیجه: سنگ ← قیچی را می‌شکند، کاغذ ← سنگ را می‌پوشاند، قیچی ← کاغذ را می‌برد
function rpsBeatsVerb(choice) {
    return { rock: 'را می‌شکند', paper: 'را می‌پوشاند', scissors: 'را می‌برد' }[choice];
}

// راه‌اندازی event listener های ورودی مبلغ شرط
(function initRpsBetInput() {
    function setup() {
        const input = document.getElementById('rpsBetInput');
        if (!input) { setTimeout(setup, 100); return; }
        input.addEventListener('input', function() {
            if (rpsGameState !== 'idle') return;
            rpsCurrentBet = Math.max(1, parseN(this.value));
            updateRpsPayout();
        });
        input.addEventListener('blur', function() {
            if (rpsGameState !== 'idle') return;
            if (rpsCurrentBet < RPS_MIN_BET) rpsCurrentBet = RPS_MIN_BET;
            if (balance > 0 && rpsCurrentBet > balance) rpsCurrentBet = balance;
            if (rpsCurrentBet < RPS_MIN_BET) rpsCurrentBet = RPS_MIN_BET;
            this.value = fmt(rpsCurrentBet);
            updateRpsPayout();
        });
        updateRpsPayout();
    }
    setup();
})();

// ========== بازی اسلات ماشین (Slot Machine) ==========
const SLOT_MIN_BET = 1;
// نمادهای اسلات با SVG آیکون‌های رنگی (نمایش صحیح در همه دستگاه‌ها)
// همه ضرایب برابر 2× هستند → هر برد = دو برابر شرط
const SLOT_SYMBOLS = [
    { id: 'cherry',  svg: '<svg viewBox="0 0 24 24" fill="none"><circle cx="9" cy="15" r="5" fill="#dc2626"/><circle cx="15" cy="15" r="5" fill="#dc2626"/><circle cx="7" cy="13" r="1.5" fill="#fca5a5"/><path d="M12 10 Q14 6 17 4" stroke="#16a34a" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M9 11 Q7 7 5 5" stroke="#16a34a" stroke-width="2" fill="none" stroke-linecap="round"/></svg>', weight: 30 },
    { id: 'lemon',   svg: '<svg viewBox="0 0 24 24" fill="none"><ellipse cx="12" cy="12" rx="6" ry="8" fill="#facc15" transform="rotate(20 12 12)"/><ellipse cx="10" cy="9" rx="2" ry="3" fill="#fde047" transform="rotate(20 10 9)"/><path d="M6 6 L4 4 M18 6 L20 4" stroke="#15803d" stroke-width="1.5" stroke-linecap="round"/></svg>', weight: 22 },
    { id: 'orange',  svg: '<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="13" r="6" fill="#f97316"/><circle cx="10" cy="11" r="1.5" fill="#fdba74"/><path d="M12 7 L11 4 M12 7 L13 4" stroke="#15803d" stroke-width="1.5" stroke-linecap="round"/></svg>', weight: 16 },
    { id: 'grape',   svg: '<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="9" r="3" fill="#7c3aed"/><circle cx="9" cy="13" r="3" fill="#7c3aed"/><circle cx="15" cy="13" r="3" fill="#7c3aed"/><circle cx="11" cy="17" r="3" fill="#7c3aed"/><circle cx="10" cy="8" r="1" fill="#c4b5fd"/><path d="M12 6 L11 3" stroke="#15803d" stroke-width="1.5" stroke-linecap="round"/></svg>', weight: 11 },
    { id: 'bell',    svg: '<svg viewBox="0 0 24 24" fill="none"><path d="M12 3 C9 3 7 5 7 8 L7 14 L5 17 L19 17 L17 14 L17 8 C17 5 15 3 12 3 Z" fill="#f59e0b"/><path d="M12 3 C9 3 7 5 7 8 L7 10 C7 10 9 9 12 9 C15 9 17 10 17 10 L17 8 C17 5 15 3 12 3 Z" fill="#fbbf24"/><circle cx="12" cy="19" r="1.5" fill="#b45309"/></svg>', weight: 7 },
    { id: 'diamond', svg: '<svg viewBox="0 0 24 24" fill="none"><path d="M12 2 L20 10 L12 22 L4 10 Z" fill="#06b6d4"/><path d="M12 2 L16 10 L12 22 L8 10 Z" fill="#67e8f9"/><path d="M4 10 L20 10" stroke="#0e7490" stroke-width="0.5"/></svg>', weight: 3 },
    { id: 'seven',   svg: '<svg viewBox="0 0 24 24" fill="none"><rect x="3" y="3" width="18" height="18" rx="3" fill="#dc2626"/><path d="M7 8 L17 8 L13 18" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>', weight: 1 },
];
const SLOT_PAYOUT = 2; // ضریب ثابت: هر برد = 2 برابر شرط
// ★ طول نوار هر گردونه (تعداد نمادها در هر strip)
// نماد هدف در اینکس SLOT_TARGET_INDEX قرار می‌گیرد (نزدیک انتها) تا
// در طول چرخش، نمادهای کافی از بالا به پایین حرکت کنند و در نهایت
// نماد هدف در مرکز دید (روی خط پرداخت) متوقف شود.
const SLOT_STRIP_LENGTH = 30;
const SLOT_TARGET_INDEX = 25;        // نماد هدف در اینکس 25 (نزدیک انتها)
const SLOT_INITIAL_VISIBLE_INDEX = 1; // نماد اولیه‌ای که در مرکز دید قرار می‌گیرد هنگام لود
const SLOT_SPIN_BASE_MS = 1200;      // مدت چرخش گردونه اول
const SLOT_SPIN_STAGGER_MS = 400;    // تأخیر بین توقف هر گردونه

let slotCurrentBet = 1;
let slotGameState = 'idle';          // idle | spinning | result
let slotReelsSymbols = [null, null, null]; // نماد نهایی هر گردونه (وسط)
let slotHistory = [];                // [{r: 'win'|'loss', mult, bet, sym}]
let slotReelPositions = [0, 0, 0];   // موقعیت نهایی translateY هر گردونه

// ★ تشخیص ابعاد واقعی گردونه و نماد بر اساس viewport
// این مقادیر باید با media query های CSS مطابقت داشته باشند:
//   default:          reel=140px, symbol=40px
//   max-width:380px:  reel=125px, symbol=36px
//   max-width:340px:  reel=112px, symbol=32px
//   landscape h<=600: reel=112px, symbol=32px
// اگر JS همیشه از 40px استفاده کند، در موبایل (که CSS از 36 یا 32 استفاده می‌کند)
// محاسبات اشتباه می‌شود و نمادها کج و ناقص نمایش داده می‌شوند.
function getSlotMetrics() {
    const w = window.innerWidth || 360;
    const h = window.innerHeight || 640;
    const isLandscape = w > h;
    if (isLandscape && h <= 600) {
        return { reelHeight: 112, symbolHeight: 32 };
    }
    if (w <= 340) {
        return { reelHeight: 112, symbolHeight: 32 };
    }
    if (w <= 380) {
        return { reelHeight: 125, symbolHeight: 36 };
    }
    return { reelHeight: 140, symbolHeight: 40 };
}

// انتخاب نماد با وزن
function slotPickWeighted() {
    const total = SLOT_SYMBOLS.reduce((s, x) => s + x.weight, 0);
    let r = Math.random() * total;
    for (const s of SLOT_SYMBOLS) {
        r -= s.weight;
        if (r <= 0) return s;
    }
    return SLOT_SYMBOLS[0];
}

// ★ ساخت strip برای یک گردونه
// نماد هدف در اینکس SLOT_TARGET_INDEX (نزدیک انتها) قرار می‌گیرد.
// به این ترتیب، وقتی strip از موقعیت ابتدایی (نماد 1 در مرکز) به موقعیت
// نهایی (نماد هدف در مرکز) متحرک می‌شود، حدود 24 نماد از بالا به پایین
// حرکت می‌کنند که افکت چرخش طبیعی می‌سازد و در پایان نماد هدف قابل دید است.
function slotBuildStrip(targetSymbol) {
    const strip = [];
    for (let i = 0; i < SLOT_STRIP_LENGTH; i++) {
        if (i === SLOT_TARGET_INDEX) {
            strip.push(targetSymbol);
        } else {
            strip.push(SLOT_SYMBOLS[Math.floor(Math.random() * SLOT_SYMBOLS.length)]);
        }
    }
    return strip;
}

// رندر strip در عنصر DOM
function slotRenderStrip(reelIdx, strip) {
    const el = document.getElementById('slotStrip' + reelIdx);
    if (!el) return;
    el.innerHTML = '';
    strip.forEach(sym => {
        const div = document.createElement('div');
        div.className = 'slot-symbol';
        div.innerHTML = sym.svg;
        el.appendChild(div);
    });
}

// ★ محاسبه آفست translateY برای قرار دادن نماد targetIdx در مرکز دید
// (دقیقاً روی خط پرداخت)
// منطق:
//   مرکز دید در reel coords = reelHeight / 2 (محل خط پرداخت)
//   مرکز نماد target در strip coords = targetIdx * symbolHeight + symbolHeight/2
//   پس برای هم‌تراز کردن: translateY = reelHeight/2 - targetIdx*symbolHeight - symbolHeight/2
function slotGetCenteredOffset(targetIdx, metrics) {
    const reelHeight = metrics.reelHeight;
    const symbolHeight = metrics.symbolHeight;
    return (reelHeight / 2) - (targetIdx * symbolHeight) - (symbolHeight / 2);
}

// ★ موقعیت‌دهی strip با منطق صحیح
// - در حالت static (animate=false): نماد targetIdx در مرکز دید قرار می‌گیرد
// - در حالت animate: از موقعیتی که نماد ابتدایی در مرکز است، به موقعیتی
//   که نماد هدف در مرکز است، انیمیشن می‌شود. در پایان نماد هدف قابل دید است.
function slotPositionStrip(reelIdx, targetIdx, animate, duration) {
    const el = document.getElementById('slotStrip' + reelIdx);
    if (!el) return;
    const metrics = getSlotMetrics();
    // آفست نهایی: نماد هدف در مرکز دید
    const finalOffset = slotGetCenteredOffset(targetIdx, metrics);
    if (animate) {
        // شروع از موقعیتی که نماد ابتدایی (اینکس 1) در مرکز است
        const startOffset = slotGetCenteredOffset(SLOT_INITIAL_VISIBLE_INDEX, metrics);
        el.style.transition = 'none';
        el.style.transform = 'translateY(' + startOffset + 'px)';
        // force reflow برای اجرای صحیح انیمیشن
        void el.offsetHeight;
        // اعمال انیمیشن به آفست نهایی
        el.style.transition = 'transform ' + duration + 'ms cubic-bezier(0.25, 0.1, 0.25, 1)';
        el.style.transform = 'translateY(' + finalOffset + 'px)';
        slotReelPositions[reelIdx] = finalOffset;
    } else {
        el.style.transition = 'none';
        el.style.transform = 'translateY(' + finalOffset + 'px)';
        slotReelPositions[reelIdx] = finalOffset;
    }
}

// مدیریت مبلغ شرط
function setSlotBet(a) {
    if (slotGameState !== 'idle') return;
    a = Math.max(SLOT_MIN_BET, a);
    slotCurrentBet = Math.min(a, balance > 0 ? balance : a);
    if (slotCurrentBet < SLOT_MIN_BET) slotCurrentBet = SLOT_MIN_BET;
    const input = document.getElementById('slotBetInput');
    if (input) input.value = fmt(slotCurrentBet);
    haptic('light');
}
function halfSlotBet() { if (slotGameState === 'idle') setSlotBet(Math.max(slotCurrentBet / 2, SLOT_MIN_BET)); }
function doubleSlotBet() { if (slotGameState === 'idle') setSlotBet(slotCurrentBet * 2); }

function lockSlotBetUI() {
    const input = document.getElementById('slotBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#slotQuickRow .qbtn, #slotHdRow .hdbtn').forEach(b => b.classList.add('locked'));
}
function unlockSlotBetUI() {
    const input = document.getElementById('slotBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#slotQuickRow .qbtn, #slotHdRow .hdbtn').forEach(b => b.classList.remove('locked'));
}

// ساخت جدول جوایز
function slotRenderPaytable() {
    const el = document.getElementById('slotPaytable');
    if (!el) return;
    el.innerHTML = '';
    // همه نمادها ضریب یکسان 2× دارند
    SLOT_SYMBOLS.forEach(sym => {
        const row = document.createElement('div');
        row.className = 'slot-paytable-row';
        row.innerHTML =
            '<div class="slot-paytable-symbols">' + sym.svg + sym.svg + sym.svg + '</div>' +
            '<div class="slot-paytable-multi">' + SLOT_PAYOUT + '×</div>';
        el.appendChild(row);
    });
}

// ریست صفحه اسلات
function resetSlot() {
    slotGameState = 'idle';
    slotReelsSymbols = [null, null, null];

    const machine = document.getElementById('slotMachine');
    if (machine) machine.classList.remove('spinning', 'win');

    // ریست گردونه‌ها به حالت اولیه (نماد تصادفی در مرکز)
    for (let i = 0; i < 3; i++) {
        const randomSym = SLOT_SYMBOLS[Math.floor(Math.random() * SLOT_SYMBOLS.length)];
        const strip = slotBuildStrip(randomSym);
        slotRenderStrip(i, strip);
        // نمایش نماد هدف (اینکس SLOT_TARGET_INDEX) در مرکز دید
        slotPositionStrip(i, SLOT_TARGET_INDEX, false, 0);
        // پاک کردن حالت برنده
        const reelEl = document.getElementById('slotReel' + i);
        if (reelEl) reelEl.classList.remove('winning');
    }

    const statusEl = document.getElementById('slotStatus');
    if (statusEl) {
        statusEl.textContent = t('spin', 'برای شروع، دکمه چرخش را بزن');
        statusEl.className = 'slot-status';
    }
    const infoEl = document.getElementById('slotResultInfo');
    if (infoEl) infoEl.textContent = '';
    const againBtn = document.getElementById('slotPlayAgain');
    if (againBtn) againBtn.style.display = 'none';

    const spinBtn = document.getElementById('slotSpinBtn');
    if (spinBtn) spinBtn.classList.remove('spinning');

    unlockSlotBetUI();
    // اگر موجودی فعلی کمتر از شرط باشد، شرط را به موجودی تنظیم کن
    if (balance > 0 && slotCurrentBet > balance) {
        slotCurrentBet = Math.max(SLOT_MIN_BET, balance);
        const input = document.getElementById('slotBetInput');
        if (input) input.value = fmt(slotCurrentBet);
    }
    slotRenderPaytable();
    renderSlotHistory();
}

// رندر تاریخچه
function renderSlotHistory() {
    const row = document.getElementById('slotHistory');
    if (!row) return;
    row.innerHTML = '';
    if (slotHistory.length === 0) {
        const empty = document.createElement('span');
        empty.className = 'rps-hist-chip';
        empty.style.opacity = '0.5';
        empty.textContent = 'هنوز بازی‌ای انجام نشده';
        row.appendChild(empty);
        return;
    }
    slotHistory.forEach(h => {
        const chip = document.createElement('span');
        chip.className = 'rps-hist-chip ' + (h.r === 'win' ? 'w' : 'l');
        const sign = h.r === 'win' ? ('+' + fmt(h.mult) + '×') : 'باخت';
        chip.innerHTML = '<span style="display:inline-flex;align-items:center;width:14px;height:14px;vertical-align:middle">' + h.svg + '</span> ' + sign;
        const svg = chip.querySelector('svg');
        if (svg) { svg.style.width = '14px'; svg.style.height = '14px'; }
        row.appendChild(chip);
    });
}

// تابع اصلی چرخش
function spinSlots() {
    if (slotGameState !== 'idle') return;
    // اعتبارسنجی مبلغ شرط
    if (slotCurrentBet < SLOT_MIN_BET) {
        slotCurrentBet = SLOT_MIN_BET;
        const input = document.getElementById('slotBetInput');
        if (input) input.value = fmt(slotCurrentBet);
    }
    if (balance < slotCurrentBet) {
        toast('موجودی کافی نیست — حداقل ' + fmt(SLOT_MIN_BET) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }

    slotGameState = 'spinning';
    lockSlotBetUI();
    const spinBtn = document.getElementById('slotSpinBtn');
    if (spinBtn) spinBtn.classList.add('spinning');
    const machine = document.getElementById('slotMachine');
    if (machine) machine.classList.add('spinning');

    // ★ تعیین نماد نهایی هر گردونه (تصادفی با وزن)
    // برای جلوگیری از تقلب، نتیجه از قبل تعیین می‌شود
    slotReelsSymbols = [
        slotPickWeighted(),
        slotPickWeighted(),
        slotPickWeighted()
    ];

    // پاک کردن حالت برنده قبلی
    for (let i = 0; i < 3; i++) {
        const reelEl = document.getElementById('slotReel' + i);
        if (reelEl) reelEl.classList.remove('winning');
    }

    const statusEl = document.getElementById('slotStatus');
    if (statusEl) {
        statusEl.textContent = 'در حال چرخش...';
        statusEl.className = 'slot-status';
    }
    const infoEl = document.getElementById('slotResultInfo');
    if (infoEl) infoEl.textContent = '';

    haptic('medium');

    // ★ ساخت و چرخش هر گردونه با تأخیر متوالی
    let allStopped = 0;
    for (let i = 0; i < 3; i++) {
        const strip = slotBuildStrip(slotReelsSymbols[i]);
        slotRenderStrip(i, strip);
        const duration = SLOT_SPIN_BASE_MS + (i * SLOT_SPIN_STAGGER_MS);
        // چرخش با انیمیشن: نماد هدف (اینکس SLOT_TARGET_INDEX) در مرکز متوقف می‌شود
        slotPositionStrip(i, SLOT_TARGET_INDEX, true, duration);

        // بعد از پایان انیمیشن، گردونه بعدی متوقف می‌شود
        setTimeout(() => {
            allStopped++;
            haptic('light');
            if (allStopped === 3) {
                // همه گردونه‌ها متوقف شدند → ارزیابی نتیجه
                setTimeout(() => evaluateSlotResult(), 150);
            }
        }, duration);
    }
}

// ارزیابی نتیجه
function evaluateSlotResult() {
    const machine = document.getElementById('slotMachine');
    const statusEl = document.getElementById('slotStatus');
    const infoEl = document.getElementById('slotResultInfo');
    const againBtn = document.getElementById('slotPlayAgain');
    const spinBtn = document.getElementById('slotSpinBtn');

    if (machine) machine.classList.remove('spinning');
    if (spinBtn) spinBtn.classList.remove('spinning');

    const s0 = slotReelsSymbols[0];
    const s1 = slotReelsSymbols[1];
    const s2 = slotReelsSymbols[2];
    const betAmount = slotCurrentBet;

    // بررسی برد: هر سه نماد مشابه
    if (s0.id === s1.id && s1.id === s2.id) {
        // برد!
        const multiplier = SLOT_PAYOUT;
        const prize = betAmount * multiplier;
        const netProfit = prize - betAmount; // سود خالص (برداشتن شرط + سود)

        // هایلایت گردونه‌ها
        for (let i = 0; i < 3; i++) {
            const reelEl = document.getElementById('slotReel' + i);
            if (reelEl) reelEl.classList.add('winning');
        }
        if (machine) machine.classList.add('win');

        if (statusEl) {
            statusEl.innerHTML = '🎉 برد! ' + s0.svg + s0.svg + s0.svg +
                ' <span class="sub">+' + fmt(netProfit) + ' استارز سود (' + multiplier + '×)</span>';
            statusEl.className = 'slot-status win';
        }
        if (infoEl) {
            infoEl.innerHTML = 'سه نماد مشابه — ضریب <b>' + multiplier + '×</b> — جایزه: <b>' + fmt(prize) + '</b> استارز';
        }

        // ثبت در سرور: type=win، amount=مبلغ شرط، profit=سود خالص، multiplier=ضریب جایزه
        sendResult('win', betAmount, netProfit, multiplier);
        // نمایش فوری سود در موجودی (سرور بعداً جایگزین می‌کند)
        balance += netProfit;
        updateBalance();
        flashBal('win');
        haptic('success');

        // افزودن به تاریخچه
        slotHistory.unshift({ r: 'win', mult: multiplier, bet: betAmount, symId: s0.id, svg: s0.svg });
    } else {
        // باخت
        if (statusEl) {
            statusEl.innerHTML = '💔 باختید <span class="sub">-' + fmt(betAmount) + ' استارز</span>';
            statusEl.className = 'slot-status loss';
        }
        if (infoEl) {
          infoEl.innerHTML = 'برای برد، هر سه نماد باید مشابه باشند.';

        }
        // ثبت در سرور: type=loss، amount=مبلغ شرط
        sendResult('loss', betAmount, 0, 0);
        // کسر هزینه از موجودی
        balance = Math.max(0, balance - betAmount);
        updateBalance();
        flashBal('lose');
        haptic('error');

        slotHistory.unshift({ r: 'loss', mult: 0, bet: betAmount, symId: s0.id, svg: s0.svg });
    }

    if (slotHistory.length > 15) slotHistory.pop();
    renderSlotHistory();

    if (againBtn) againBtn.style.display = '';
    slotGameState = 'result';
    unlockSlotBetUI();
}

// راه‌اندازی event listener های ورودی مبلغ شرط اسلات
(function initSlotBetInput() {
    function setup() {
        const input = document.getElementById('slotBetInput');
        if (!input) { setTimeout(setup, 100); return; }
        input.addEventListener('input', function() {
            if (slotGameState !== 'idle') return;
            slotCurrentBet = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (slotGameState !== 'idle') return;
            if (slotCurrentBet < SLOT_MIN_BET) slotCurrentBet = SLOT_MIN_BET;
            if (balance > 0 && slotCurrentBet > balance) slotCurrentBet = balance;
            if (slotCurrentBet < SLOT_MIN_BET) slotCurrentBet = SLOT_MIN_BET;
            this.value = fmt(slotCurrentBet);
        });
        // ساخت جدول جوایز هنگام لود اولیه
        slotRenderPaytable();
        // ساخت گردونه‌های اولیه (نماد تصادفی در مرکز)
        for (let i = 0; i < 3; i++) {
            const randomSym = SLOT_SYMBOLS[Math.floor(Math.random() * SLOT_SYMBOLS.length)];
            const strip = slotBuildStrip(randomSym);
            slotRenderStrip(i, strip);
            slotPositionStrip(i, SLOT_TARGET_INDEX, false, 0);
        }
    }
    setup();
})();

// ========== بازی مین‌یاب (Mines) ==========
// طراحی بازی:
//   - صفحه ۵×۵ (۲۵ خانه) با ۵ مین مخفی (۲۰ خانه امن)
//   - حداقل شرط: ۱۰۰ استارز
//   - پاداش هر خانه امن = درصدی از مبلغ شرط (تصاعدی):
//       مرحله ۱ = ۱۰٪ شرط، مرحله ۲ = ۱۲٪، مرحله ۳ = ۱۴٪، ... (هر مرحله ۲٪ بیشتر)
//       مثال برای شرط ۱۰۰: مرحله ۱ = ۱۰، مرحله ۲ = ۱۲، ... مرحله ۲۰ = ۴۸
//       مثال برای شرط ۱۰۰۰: مرحله ۱ = ۱۰۰، مرحله ۲ = ۱۲۰، ... مرحله ۲۰ = ۴۸۰
//       جمع کل در صورت باز کردن همه ۲۰ خانه ≈ ۵.۸ برابر شرط
//   - کاربر هر زمان می‌تواند «برداشت» کند و پاداش تجمعی را بگیرد
//   - اگر به مین بخورد، کل شرط را از دست می‌دهد
const MINES_MIN_BET = 1;
const MINES_GRID_SIZE = 5;
const MINES_TOTAL_CELLS = MINES_GRID_SIZE * MINES_GRID_SIZE; // ۲۵
const MINES_COUNT = 10;  // تعداد مین‌ها
const MINES_SAFE_CELLS = MINES_TOTAL_CELLS - MINES_COUNT;  // ۱۵
const MINES_REWARD_PERCENT = 10;        // پاداش مرحله ۱ = ۱۰٪ از شرط
const MINES_REWARD_PERCENT_INCREMENT = 2; // هر مرحله ۲٪ بیشتر از قبلی

let minesCurrentBet = 1;
let minesGameState = 'idle';        // idle | playing | ended
let minesGrid = [];                 // ۲۵ خانه: {isMine, revealed, reward}
let minesRevealedCount = 0;         // تعداد خانه‌های امن باز شده
let minesAccumulatedReward = 0;     // پاداش تجمعی فعلی
let minesHistory = [];              // [{r: 'win'|'loss', stage, reward, bet}]

// محاسبه پاداش هر مرحله بر اساس مبلغ شرط:
//   stage 1 = 10% of bet, stage 2 = 12%, stage 3 = 14%, ... (هر مرحله 2% بیشتر)
//   مثال: bet=100 → stage 1 = 10, stage 2 = 12, ...
//   مثال: bet=1000 → stage 1 = 100, stage 2 = 120, ...
function minesGetStageReward(stage, bet) {
    const percent = MINES_REWARD_PERCENT + (stage - 1) * MINES_REWARD_PERCENT_INCREMENT;
    return Math.round(bet * percent / 100 * 100) / 100;
}

// مدیریت مبلغ شرط
function setMinesBet(a) {
    if (minesGameState !== 'idle') return;
    a = Math.max(MINES_MIN_BET, a);
    minesCurrentBet = Math.min(a, balance > 0 ? balance : a);
    if (minesCurrentBet < MINES_MIN_BET) minesCurrentBet = MINES_MIN_BET;
    const input = document.getElementById('minesBetInput');
    if (input) input.value = fmt(minesCurrentBet);
    haptic('light');
}
function halfMinesBet() { if (minesGameState === 'idle') setMinesBet(Math.max(minesCurrentBet / 2, MINES_MIN_BET)); }
function doubleMinesBet() { if (minesGameState === 'idle') setMinesBet(minesCurrentBet * 2); }

function lockMinesBetUI() {
    const input = document.getElementById('minesBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#minesQuickRow .qbtn, #minesHdRow .hdbtn').forEach(b => b.classList.add('locked'));
}
function unlockMinesBetUI() {
    const input = document.getElementById('minesBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#minesQuickRow .qbtn, #minesHdRow .hdbtn').forEach(b => b.classList.remove('locked'));
}

// ساخت شبکه با ۵ مین تصادفی
function minesBuildGrid() {
    const cells = [];
    for (let i = 0; i < MINES_TOTAL_CELLS; i++) {
        cells.push({ isMine: false, revealed: false, reward: 0 });
    }
    // انتخاب ۵ موقعیت تصادفی برای مین‌ها
    const mineIndices = [];
    while (mineIndices.length < MINES_COUNT) {
        const idx = Math.floor(Math.random() * MINES_TOTAL_CELLS);
        if (!mineIndices.includes(idx)) mineIndices.push(idx);
    }
    mineIndices.forEach(idx => { cells[idx].isMine = true; });
    return cells;
}

// رندر شبکه در DOM
function minesRenderGrid() {
    const gridEl = document.getElementById('minesGrid');
    if (!gridEl) return;
    gridEl.innerHTML = '';
    for (let i = 0; i < MINES_TOTAL_CELLS; i++) {
        const cell = minesGrid[i];
        const div = document.createElement('div');
        div.className = 'mines-cell';
        if (cell.revealed) {
            div.classList.add('revealed');
            if (cell.isMine) {
                div.classList.add('mine');
                div.innerHTML = '<span class="cell-icon"><i class="fas fa-bomb"></i></span>';
            } else {
                div.classList.add('safe');
                div.innerHTML = '<span class="cell-icon"><i class="fas fa-gem"></i></span>' +
                    '<div class="cell-reward">+' + fmt(cell.reward) + '</div>';
            }
        } else {
            if (minesGameState === 'playing') {
                div.setAttribute('onclick', 'minesRevealCell(' + i + ')');
            } else {
                div.classList.add('locked');
            }
        }
        gridEl.appendChild(div);
    }
}

// به‌روزرسانی اطلاعات (مرحله، جمع برداشت)
function minesUpdateInfo() {
    const stageEl = document.getElementById('minesStage');
    const rewardEl = document.getElementById('minesReward');
    const countEl = document.getElementById('minesCount');
    if (stageEl) stageEl.textContent = fmt(minesRevealedCount);
    if (rewardEl) rewardEl.textContent = fmt(minesAccumulatedReward);
    if (countEl) countEl.textContent = fmt(MINES_COUNT);
}

// شروع بازی
function minesStartGame() {
    if (minesGameState !== 'idle') return;
    if (minesCurrentBet < MINES_MIN_BET) {
        minesCurrentBet = MINES_MIN_BET;
        const input = document.getElementById('minesBetInput');
        if (input) input.value = fmt(minesCurrentBet);
    }
    if (balance < minesCurrentBet) {
        toast('موجودی کافی نیست — حداقل ' + fmt(MINES_MIN_BET) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }

    minesGameState = 'playing';
    minesGrid = minesBuildGrid();
    minesRevealedCount = 0;
    minesAccumulatedReward = 0;
    lockMinesBetUI();

    const startBtn = document.getElementById('minesStartBtn');
    const cashoutBtn = document.getElementById('minesCashoutBtn');
    const playAgainBtn = document.getElementById('minesPlayAgain');
    const gridEl = document.getElementById('minesGrid');
    const statusEl = document.getElementById('minesStatus');
    const infoEl = document.getElementById('minesResultInfo');

    if (startBtn) startBtn.style.display = 'none';
    if (cashoutBtn) cashoutBtn.style.display = 'none';
    if (playAgainBtn) playAgainBtn.style.display = 'none';
    if (gridEl) gridEl.classList.remove('win', 'loss');
    if (statusEl) {
        statusEl.textContent = 'بازی شروع شد — خانه‌ها را باز کن';
        statusEl.className = 'mines-status';
    }
    if (infoEl) infoEl.textContent = '';

    minesUpdateInfo();
    minesRenderGrid();
    haptic('medium');
}

// باز کردن یک خانه
function minesRevealCell(idx) {
    if (minesGameState !== 'playing') return;
    if (idx < 0 || idx >= MINES_TOTAL_CELLS) return;
    const cell = minesGrid[idx];
    if (cell.revealed) return;

    cell.revealed = true;

    if (cell.isMine) {
        // ضربه به مین — پایان بازی
        cell.reward = 0;
        minesGameOver(false, idx);
    } else {
        // خانه امن — پاداش بده (نسبی به مبلغ شرط)
        minesRevealedCount++;
        const stage = minesRevealedCount;
        const reward = minesGetStageReward(stage, minesCurrentBet);
        cell.reward = reward;
        minesAccumulatedReward += reward;
        haptic('light');

        minesUpdateInfo();
        minesRenderGrid();

        // فعال کردن دکمه برداشت
        const cashoutBtn = document.getElementById('minesCashoutBtn');
        const cashoutAmt = document.getElementById('minesCashoutAmount');
        if (cashoutBtn) cashoutBtn.style.display = '';
        if (cashoutAmt) cashoutAmt.textContent = fmt(minesAccumulatedReward);

        const statusEl = document.getElementById('minesStatus');
        if (statusEl) {
            statusEl.innerHTML = '💎 مرحله ' + fmt(stage) + ' — پاداش این مرحله: +' + fmt(reward) + ' استارز';
            statusEl.className = 'mines-status';
        }

        // بررسی اتمام خانه‌های امن
        if (minesRevealedCount >= MINES_SAFE_CELLS) {
            // همه خانه‌های امن باز شد → برد خودکار (ماکزیمم پاداش)
            minesGameOver(true, -1);
        }
    }
}

// پایان بازی (برد یا باخت)
function minesGameOver(isWin, mineIdx) {
    minesGameState = 'ended';
    const gridEl = document.getElementById('minesGrid');
    const startBtn = document.getElementById('minesStartBtn');
    const cashoutBtn = document.getElementById('minesCashoutBtn');
    const playAgainBtn = document.getElementById('minesPlayAgain');
    const statusEl = document.getElementById('minesStatus');
    const infoEl = document.getElementById('minesResultInfo');
    const betAmount = minesCurrentBet;

    if (cashoutBtn) cashoutBtn.style.display = 'none';

    if (isWin) {
        // برد — همه خانه‌های امن باز شد
        if (gridEl) gridEl.classList.add('win');
        const totalReward = minesAccumulatedReward;
        const netProfit = totalReward;

        if (statusEl) {
            statusEl.innerHTML = '🎉 برد کامل! <span class="sub">+' + fmt(totalReward) + ' استارز سود (' + fmt(MINES_SAFE_CELLS) + ' خانه امن)</span>';
            statusEl.className = 'mines-status win';
        }
        if (infoEl) {
            infoEl.innerHTML = 'تمام ' + fmt(MINES_SAFE_CELLS) + ' خانه امن را باز کردید — حداکثر پاداش: <b>' + fmt(totalReward) + '</b> استارز';
        }

        // ثبت در سرور: type=win, amount=مبلغ شرط, profit=سود خالص, multiplier=مرحله
        sendResult('win', betAmount, netProfit, minesRevealedCount);
        balance += netProfit;
        updateBalance();
        flashBal('win');
        haptic('success');

        minesHistory.unshift({ r: 'win', stage: minesRevealedCount, reward: totalReward, bet: betAmount });
    } else {
        // باخت — ضربه به مین
        if (gridEl) gridEl.classList.add('loss');

        // نشان دادن همه مین‌های باقی‌مانده
        for (let i = 0; i < MINES_TOTAL_CELLS; i++) {
            if (minesGrid[i].isMine && !minesGrid[i].revealed) {
                minesGrid[i].revealed = true;
                minesGrid[i].reward = 0;
            }
        }

        if (statusEl) {
            statusEl.innerHTML = '💥 باخت! به مین خوردید <span class="sub">-' + fmt(betAmount) + ' استارز</span>';
            statusEl.className = 'mines-status loss';
        }
        if (infoEl) {
            infoEl.innerHTML = 'مرحله ' + fmt(minesRevealedCount) + ' از ' + fmt(MINES_SAFE_CELLS) + ' — شرط از دست رفت.';
        }

        // ثبت در سرور: type=loss, amount=مبلغ شرط
        sendResult('loss', betAmount, 0, minesRevealedCount);
        balance = Math.max(0, balance - betAmount);
        updateBalance();
        flashBal('lose');
        haptic('error');

        minesHistory.unshift({ r: 'loss', stage: minesRevealedCount, reward: 0, bet: betAmount });
    }

    if (minesHistory.length > 15) minesHistory.pop();
    minesRenderGrid();
    minesRenderHistory();

    // بعد از رندر، خانه مین زده شده را با کلاس mine-exploded نشون بده
    if (!isWin && mineIdx >= 0) {
        const cells = document.querySelectorAll('#minesGrid .mines-cell');
        if (cells[mineIdx]) cells[mineIdx].classList.add('mine-exploded');
    }

    if (playAgainBtn) playAgainBtn.style.display = '';
    if (startBtn) startBtn.style.display = 'none';
    unlockMinesBetUI();
}

// برداشت (Cash Out) — کاربر پاداش جمع شده را دریافت می‌کند
function minesCashOut() {
    if (minesGameState !== 'playing') return;
    if (minesAccumulatedReward <= 0) {
        toast('هنوز خانه‌ای باز نکرده‌اید', 'err');
        haptic('error');
        return;
    }

    minesGameState = 'ended';
    const totalReward = minesAccumulatedReward;
    const betAmount = minesCurrentBet;
    const stage = minesRevealedCount;

    const gridEl = document.getElementById('minesGrid');
    const cashoutBtn = document.getElementById('minesCashoutBtn');
    const playAgainBtn = document.getElementById('minesPlayAgain');
    const startBtn = document.getElementById('minesStartBtn');
    const statusEl = document.getElementById('minesStatus');
    const infoEl = document.getElementById('minesResultInfo');

    if (gridEl) gridEl.classList.add('win');
    if (cashoutBtn) cashoutBtn.style.display = 'none';

    // نشان دادن همه مین‌های باقی‌مانده (برای نمایش شفافیت)
    for (let i = 0; i < MINES_TOTAL_CELLS; i++) {
        if (minesGrid[i].isMine && !minesGrid[i].revealed) {
            minesGrid[i].revealed = true;
            minesGrid[i].reward = 0;
        }
    }
    minesRenderGrid();

    if (statusEl) {
        statusEl.innerHTML = '🎉 برداشت موفق! <span class="sub">+' + fmt(totalReward) + ' استارز در مرحله ' + fmt(stage) + '</span>';
        statusEl.className = 'mines-status win';
    }
    if (infoEl) {
        infoEl.innerHTML = 'در مرحله ' + fmt(stage) + ' از ' + fmt(MINES_SAFE_CELLS) + ' برداشتید — سود خالص: <b>+' + fmt(totalReward) + '</b> استارز';
    }

    // ثبت در سرور: type=win, amount=مبلغ شرط, profit=پاداش تجمعی, multiplier=مرحله
    sendResult('win', betAmount, totalReward, stage);
    balance += totalReward;
    updateBalance();
    flashBal('win');
    haptic('success');

    minesHistory.unshift({ r: 'win', stage: stage, reward: totalReward, bet: betAmount });
    if (minesHistory.length > 15) minesHistory.pop();
    minesRenderHistory();

    if (playAgainBtn) playAgainBtn.style.display = '';
    if (startBtn) startBtn.style.display = 'none';
    unlockMinesBetUI();
}

// ریست بازی به حالت اولیه
function minesResetGame() {
    minesGameState = 'idle';
    minesGrid = [];
    for (let i = 0; i < MINES_TOTAL_CELLS; i++) {
        minesGrid.push({ isMine: false, revealed: false, reward: 0 });
    }
    minesRevealedCount = 0;
    minesAccumulatedReward = 0;

    const gridEl = document.getElementById('minesGrid');
    if (gridEl) gridEl.classList.remove('win', 'loss');

    const startBtn = document.getElementById('minesStartBtn');
    const cashoutBtn = document.getElementById('minesCashoutBtn');
    const playAgainBtn = document.getElementById('minesPlayAgain');
    const statusEl = document.getElementById('minesStatus');
    const infoEl = document.getElementById('minesResultInfo');

    if (startBtn) startBtn.style.display = '';
    if (cashoutBtn) cashoutBtn.style.display = 'none';
    if (playAgainBtn) playAgainBtn.style.display = 'none';
    if (statusEl) {
        statusEl.textContent = t('start_mining', 'برای شروع، دکمه زیر را بزن');
        statusEl.className = 'mines-status';
    }
    if (infoEl) infoEl.textContent = '';

    unlockMinesBetUI();
    // اگر موجودی فعلی کمتر از شرط باشد، شرط را به موجودی تنظیم کن
    if (balance > 0 && minesCurrentBet > balance) {
        minesCurrentBet = Math.max(MINES_MIN_BET, balance);
        const input = document.getElementById('minesBetInput');
        if (input) input.value = fmt(minesCurrentBet);
    }
    minesUpdateInfo();
    minesRenderGrid();
    minesRenderHistory();
}

// رندر تاریخچه
function minesRenderHistory() {
    const row = document.getElementById('minesHistory');
    if (!row) return;
    row.innerHTML = '';
    if (minesHistory.length === 0) {
        const empty = document.createElement('span');
        empty.className = 'rps-hist-chip';
        empty.style.opacity = '0.5';
        empty.textContent = 'هنوز بازی‌ای انجام نشده';
        row.appendChild(empty);
        return;
    }
    minesHistory.forEach(h => {
        const chip = document.createElement('span');
        chip.className = 'rps-hist-chip ' + (h.r === 'win' ? 'w' : 'l');
        const icon = h.r === 'win' ? 'fa-gem' : 'fa-bomb';
        const sign = h.r === 'win' ? ('+' + fmt(h.reward)) : 'باخت';
        chip.innerHTML = '<i class="fas ' + icon + '"></i> مرحله ' + fmt(h.stage) + ' — ' + sign;
        row.appendChild(chip);
    });
}

// راه‌اندازی اولیه event listener های ورودی مبلغ شرط مین‌یاب
(function initMinesBetInput() {
    function setup() {
        const input = document.getElementById('minesBetInput');
        if (!input) { setTimeout(setup, 100); return; }
        input.addEventListener('input', function() {
            if (minesGameState !== 'idle') return;
            minesCurrentBet = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (minesGameState !== 'idle') return;
            if (minesCurrentBet < MINES_MIN_BET) minesCurrentBet = MINES_MIN_BET;
            if (balance > 0 && minesCurrentBet > balance) minesCurrentBet = balance;
            if (minesCurrentBet < MINES_MIN_BET) minesCurrentBet = MINES_MIN_BET;
            this.value = fmt(minesCurrentBet);
        });
        // ساخت شبکه اولیه (همه خانه‌های خالی)
        minesResetGame();
    }
    setup();
})();

// ========== رویدادها ==========
// ★ throttle resize برای جلوگیری از burst از drawChart
let _resizeRaf = 0;
window.addEventListener('resize', () => {
    if (_resizeRaf) cancelAnimationFrame(_resizeRaf);
    _resizeRaf = requestAnimationFrame(() => {
        _resizeRaf = 0;
        if (chartData.length > 0) drawChart(true);
    });
});
document.addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); handleAction(); } });

let actBtnTriggered = false, actBtnLastTrigger = 0;
function triggerAction() {
    const now = performance.now();
    if (actBtnTriggered && (now - actBtnLastTrigger) < 300) return;
    actBtnTriggered = true; actBtnLastTrigger = now;
    try { handleAction(); } catch(e) { console.error(e); }
    setTimeout(() => { actBtnTriggered = false; }, 250);
}
actBtn.addEventListener('touchend', function(e) { e.preventDefault(); e.stopPropagation(); triggerAction(); }, { passive: false });
actBtn.addEventListener('click', function(e) { e.preventDefault(); triggerAction(); });

// اسواتپ کارت‌ها برای بازگشت
let touchStartX = 0, touchStartY = 0;
document.querySelector('.views-wrap').addEventListener('touchstart', e => {
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
}, { passive: true });

// شروع
init();

// ================================================================
//  ★★★ بنرهای تبلیغاتی (Ad Banners) ★★★
//  بنرها از پنل مدیریت اضافه/حذف می‌شوند
//  اگر چند بنر فعال باشد، هر ۳ ثانیه یکی نمایش داده می‌شود
//  اندازه: تمام عرض × نصف عرض (aspect-ratio: 2/1)
// ================================================================
let bannerSlides = [];
let bannerCurrentIndex = 0;
let bannerInterval = null;

// ★ بارگذاری بنرها از سرور
async function loadBanners() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=get_banners', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok && data.banners && data.banners.length > 0) {
            renderBanners(data.banners);
        } else {
            // بنری وجود ندارد — کاروسل را مخفی کن
            const carousel = document.getElementById('bannerCarousel');
            if (carousel) carousel.style.display = 'none';
            stopBannerRotation();
        }
    } catch(e) {
        console.warn('Banner load error:', e);
        const carousel = document.getElementById('bannerCarousel');
        if (carousel) carousel.style.display = 'none';
    }
}

// ★ رندر بنرها در DOM
function renderBanners(banners) {
    const carousel = document.getElementById('bannerCarousel');
    if (!carousel) return;
    const slidesEl = document.getElementById('bannerSlides');
    const dotsEl = document.getElementById('bannerDots');
    if (!slidesEl || !dotsEl) return;

    slidesEl.innerHTML = '';
    dotsEl.innerHTML = '';
    bannerSlides = banners;
    bannerCurrentIndex = 0;

    banners.forEach(function(b, i) {
        // ★ ساخت اسلاید بنر (قابل کلیک)
        const slide = document.createElement('a');
        slide.className = 'banner-slide' + (i === 0 ? ' active' : '');
        slide.href = b.link_url;
        slide.target = '_blank';
        slide.rel = 'noopener noreferrer';
        // ★ اگر لینک تلگرامی است، با tg.openTelegramLink باز کن
        if (b.link_url && b.link_url.indexOf('https://t.me/') === 0) {
            slide.onclick = function(e) {
                e.preventDefault();
                if (tg && tg.openTelegramLink) {
                    tg.openTelegramLink(b.link_url);
                } else {
                    window.open(b.link_url, '_blank');
                }
            };
        }
        slide.innerHTML = '<img src="' + escapeHtml(b.image_url) + '" alt="بنر تبلیغاتی" loading="lazy">';
        slidesEl.appendChild(slide);

        // ★ نقطه نشانگر
        const dot = document.createElement('div');
        dot.className = 'banner-dot' + (i === 0 ? ' active' : '');
        dotsEl.appendChild(dot);
    });

    carousel.style.display = '';

    // ★ اگر بیش از یک بنر وجود دارد، چرخش هر ۳ ثانیه
    if (banners.length > 1) {
        startBannerRotation();
    } else {
        stopBannerRotation();
    }
}

// ★ شروع چرخش بنرها (هر ۳ ثانیه)
function startBannerRotation() {
    stopBannerRotation();
    bannerInterval = setInterval(function() {
        bannerCurrentIndex = (bannerCurrentIndex + 1) % bannerSlides.length;
        updateBannerSlide();
    }, 3000);
}

// ★ توقف چرخش بنرها
function stopBannerRotation() {
    if (bannerInterval) {
        clearInterval(bannerInterval);
        bannerInterval = null;
    }
}

// ★ آپدیت اسلاید فعال
function updateBannerSlide() {
    const slides = document.querySelectorAll('.banner-slide');
    const dots = document.querySelectorAll('.banner-dot');
    slides.forEach(function(s, i) {
        s.classList.toggle('active', i === bannerCurrentIndex);
    });
    dots.forEach(function(d, i) {
        d.classList.toggle('active', i === bannerCurrentIndex);
    });
}

// ================================================================
//  ★ ===== بازی دوز ۵×۵ چندنفره =====
// ================================================================
const TTT_MIN_BET = 1;
const TTT_BOARD_SIZE = 5;
const TTT_WIN_LENGTH = 4;
const TTT_MOVE_TIMEOUT = 30;       // ثانیه
const TTT_POLL_INTERVAL = 2000;    // هر ۲ ثانیه polling
const TTT_LOBBY_POLL_INTERVAL = 4000; // هر ۴ ثانیه برای لابی

let tttWager = 1;
let tttMyRoomId = 0;
let tttCurrentGameId = 0;
let tttMyPlayerNum = 0;
let tttPollTimer = null;
let tttLobbyPollTimer = null;
let tttTimerInterval = null;
let tttTimeLeft = 0;
let tttIsMoving = false;
// ★ ریست به حالت لابی (هنگام ورود به صفحه دوز)
function tttResetToLobby() {
    // پاکسازی تایمرها
    if (tttPollTimer) { clearInterval(tttPollTimer); tttPollTimer = null; }
    if (tttLobbyPollTimer) { clearInterval(tttLobbyPollTimer); tttLobbyPollTimer = null; }
    if (tttTimerInterval) { clearInterval(tttTimerInterval); tttTimerInterval = null; }
    tttCurrentGameId = 0;
    tttMyPlayerNum = 0;
    // نمایش لابی
    document.getElementById('tttLobby').style.display = '';
    document.getElementById('tttGame').style.display = 'none';
    document.getElementById('tttPlayAgainBtn').style.display = 'none';
    document.getElementById('tttLeaveBtn').style.display = '';
    // بارگذاری اتاق‌ها
    tttRefreshRooms();
    // شروع polling لابی
    tttLobbyPollTimer = setInterval(tttRefreshRooms, TTT_LOBBY_POLL_INTERVAL);
}

// ★ تنظیم مبلغ شرط دوز
function tttSetWager(a) {
    a = Math.max(TTT_MIN_BET, a);
    tttWager = a;
    const input = document.getElementById('tttWagerInput');
    if (input) input.value = fmt(tttWager);
    haptic('light');
}

// ★ ساخت اتاق
async function tttCreateRoom() {
    // اعتبارسنجی مبلغ
    const input = document.getElementById('tttWagerInput');
    if (input) {
        tttWager = Math.max(1, parseN(input.value));
    }
    if (tttWager < TTT_MIN_BET) {
        tttWager = TTT_MIN_BET;
        if (input) input.value = fmt(tttWager);
        toast('حداقل شرط ' + fmt(TTT_MIN_BET) + ' استارز است', 'err');
        haptic('error');
        return;
    }
    if (balance < tttWager) {
        toast('موجودی کافی نیست — موجودی: ' + fmt(balance), 'err');
        haptic('error');
        return;
    }
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('wager', String(tttWager));
        const res = await fetch(API_URL + '?action=tictactoe_create_room', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            tttMyRoomId = data.room_id;
            toast('✅ اتاق ساخته شد — منتظر حریف...', 'suc');
            haptic('success');
            tttRefreshRooms();
        } else {
            const errMap = {
                'invalid_bet': 'حداقل شرط ' + fmt(data.min_bet || TTT_MIN_BET) + ' استارز است',
                'insufficient_balance': 'موجودی کافی نیست',
                'blocked': 'حساب شما مسدود شده است',
                'account_suspended': 'حساب شما به‌دلیل فعالیت مشکوک مسدود شده است',
                'rate_limited': 'نرخ بازی شما بیش از حد مجاز است — کمی صبر کنید',
            };
            toast('❌ ' + (errMap[data.error] || data.error || 'خطا'), 'err');
            haptic('error');
        }
    } catch (e) {
        console.warn('TTT create_room error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ★ لغو اتاق خود
async function tttCancelMyRoom() {
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        await fetch(API_URL + '?action=tictactoe_cancel_room', { method: 'POST', body: fd });
        tttMyRoomId = 0;
        toast('اتاق لغو شد', 'inf');
        tttRefreshRooms();
    } catch (e) {
        toast('خطا در لغو اتاق', 'err');
    }
}

// ★ بارگذاری لیست اتاق‌ها
async function tttRefreshRooms() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=tictactoe_list_rooms', { method: 'POST', body: fd });
        const data = await res.json();
        if (!data.ok) return;

        // نمایش اتاق خود کاربر (اگر دارد)
        const myRoomCard = document.getElementById('tttMyRoomCard');
        const myRoomWagerEl = document.getElementById('tttMyRoomWager');
        if (data.my_room) {
            tttMyRoomId = data.my_room.id;
            myRoomCard.style.display = '';
            myRoomWagerEl.textContent = fmt(data.my_room.wager);
        } else {
            tttMyRoomId = 0;
            myRoomCard.style.display = 'none';
        }

        // ★ بررسی بازی فعال: اگر data.active_game_id وجود دارد، بازی را شروع کن
        if (data.active_game_id && data.active_game_id > 0) {
            tttCurrentGameId = data.active_game_id;
            toast('🎮 حریف پیدا شد! بازی شروع می‌شود...', 'suc');
            haptic('success');
            // توقف polling لابی
            if (tttLobbyPollTimer) { clearInterval(tttLobbyPollTimer); tttLobbyPollTimer = null; }
            // شروع بازی
            tttStartGameUi();
            return;
        }

        // رندر لیست اتاق‌های دیگران
        const listEl = document.getElementById('tttRoomsList');
        if (!data.rooms || data.rooms.length === 0) {
            listEl.innerHTML = '<div class="empty-state" style="padding:20px 10px"><i class="fas fa-inbox"></i><p style="font-size:12px">هیچ اتاق منتظری وجود ندارد.<br>شما می‌توانید اتاق بسازید!</p></div>';
        } else {
            listEl.innerHTML = '';
            data.rooms.forEach((r, i) => {
                const item = document.createElement('div');
                item.className = 'ttt-room-item';
                item.style.animationDelay = (i * 0.05) + 's';
                const name = r.first_name || ('کاربر ' + r.creator_id);
                const uname = r.username ? '@' + r.username : '';
                // ★ آواتار: اگر show_photo روشن است و photo_url موجود، عکس نشون بده؛ در غیر این‌صورت آیکون کاربر
                let iconHtml;
                if (r.show_photo === 1 && r.photo_url) {
                    iconHtml = '<img src="' + escapeHtml(r.photo_url) + '" style="width:100%;height:100%;border-radius:12px;object-fit:cover" alt="" onerror="this.style.display=\'none\';this.parentNode.innerHTML=\'<i class=\\\'fas fa-user\\\'></i>\'">';
                } else {
                    iconHtml = '<i class="fas fa-user"></i>';
                }
                item.innerHTML =
                    '<div class="tri-icon">' + iconHtml + '</div>' +
                    '<div class="tri-body">' +
                        '<div class="tri-title">' + escapeHtml(name) + '</div>' +
                        '<div class="tri-sub">شرط: ' + fmt(r.wager) + ' استارز' + (uname ? ' | ' + escapeHtml(uname) : '') + '</div>' +
                    '</div>' +
                    '<button class="tri-join" onclick="tttJoinRoom(' + r.id + ', ' + r.wager + ')">شرکت در بازی</button>';
                listEl.appendChild(item);
            });
        }
    } catch (e) {
        console.warn('TTT list_rooms error:', e);
    }
}

// ★ پیوستن به اتاق و شروع بازی
async function tttJoinRoom(roomId, wager) {
    if (balance < wager) {
        toast('موجودی کافی نیست — نیاز به ' + fmt(wager) + ' استارز', 'err');
        haptic('error');
        return;
    }
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('room_id', String(roomId));
        const res = await fetch(API_URL + '?action=tictactoe_join_room', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            tttCurrentGameId = data.game_id;
            toast('🎮 بازی شروع شد!', 'suc');
            haptic('success');
            // توقف polling لابی
            if (tttLobbyPollTimer) { clearInterval(tttLobbyPollTimer); tttLobbyPollTimer = null; }
            // شروع بازی
            tttStartGameUi();
        } else {
            const errMap = {
                'room_not_available': 'این اتاق دیگر فعال نیست',
                'cannot_join_own_room': 'نمی‌توانید به اتاق خودتان بپیوندید',
                'creator_insufficient': 'سازنده اتاق دیگر موجودی کافی ندارد',
                'insufficient_balance': 'موجودی کافی نیست (نیاز: ' + fmt(data.min_needed || 0) + ')',
            };
            toast('❌ ' + (errMap[data.error] || data.error || 'خطا'), 'err');
            haptic('error');
            tttRefreshRooms();
        }
    } catch (e) {
        console.warn('TTT join error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ★ شروع UI بازی (تخته + polling)
function tttStartGameUi() {
    document.getElementById('tttLobby').style.display = 'none';
    document.getElementById('tttGame').style.display = '';
    document.getElementById('tttPlayAgainBtn').style.display = 'none';
    document.getElementById('tttLeaveBtn').style.display = '';
    // ساخت تخته خالی اولیه
    tttRenderBoard('0000000000000000000000000', false);
    // شروع polling وضعیت بازی
    if (tttPollTimer) clearInterval(tttPollTimer);
    tttPollGame();
    tttPollTimer = setInterval(tttPollGame, TTT_POLL_INTERVAL);
}

// ★ polling وضعیت بازی

    async function tttPollGame() {
    if (!tttCurrentGameId) return;
    if (tttIsMoving) return;  // ★ در حین حرکت، polling انجام نشود
  
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('game_id', String(tttCurrentGameId));
        const res = await fetch(API_URL + '?action=tictactoe_game_state', { method: 'POST', body: fd });
        const data = await res.json();
        if (!data.ok) {
            // بازی پیدا نشد → بازگشت به لابی
            if (data.error === 'game_not_found' || data.error === 'not_in_game') {
                toast('بازی پایان یافت', 'inf');
                tttResetToLobby();
            }
            return;
        }
        tttMyPlayerNum = data.my_player;
        // به‌روزرسانی نمایش
        document.getElementById('tttWagerTotal').textContent = fmt(data.wager_total);
        const oppName = data.opponent.first_name || ('کاربر ' + data.opponent.telegram_id);
        document.getElementById('tttOpponentName').textContent = oppName;
        // ★ آواتار حریف (در صورت فعال بودن show_photo و وجود photo_url)
        var oppAvatarEl = document.getElementById('tttOppAvatar');
        if (oppAvatarEl) {
            if (data.opponent.show_photo === 1 && data.opponent.photo_url) {
                oppAvatarEl.innerHTML = '<img src="' + escapeHtml(data.opponent.photo_url) + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="" onerror="this.style.display=\'none\';this.parentNode.innerHTML=\'<i class=\\\'fas fa-user\\\'></i>\'">';
                oppAvatarEl.style.background = 'transparent';
            } else {
                oppAvatarEl.innerHTML = '<i class="fas fa-user"></i>';
            }
        }
        const turnLabel = document.getElementById('tttTurnLabel');
        const timerDisplay = document.getElementById('tttTimerDisplay');
        const statusEl = document.getElementById('tttStatus');
        const leaveBtn = document.getElementById('tttLeaveBtn');
        const playAgainBtn = document.getElementById('tttPlayAgainBtn');

        if (data.status === 'playing') {
            leaveBtn.style.display = '';
            playAgainBtn.style.display = 'none';
            if (data.is_my_turn) {
                turnLabel.textContent = 'نوبت شما';
                turnLabel.style.color = 'var(--success)';
                statusEl.innerHTML = '🎯 نوبت شماست — یک خانه خالی را انتخاب کنید';
                statusEl.style.color = 'var(--success)';
            } else {
                turnLabel.textContent = 'نوبت حریف';
                turnLabel.style.color = 'var(--muted)';
                statusEl.innerHTML = '⏳ در انتظار حرکت حریف...';
                statusEl.style.color = 'var(--muted)';
            }
            // تایمر
            tttTimeLeft = data.time_left;
            tttUpdateTimerDisplay();
            if (!tttTimerInterval) {
                tttTimerInterval = setInterval(tttTickTimer, 1000);
            }
            tttRenderBoard(data.board, data.is_my_turn);
        } else {
            // بازی تمام شده
            if (tttTimerInterval) { clearInterval(tttTimerInterval); tttTimerInterval = null; }
            leaveBtn.style.display = 'none';
            playAgainBtn.style.display = '';
            timerDisplay.textContent = '—';
            turnLabel.textContent = 'پایان بازی';
            turnLabel.style.color = 'var(--muted)';
            tttRenderBoard(data.board, false);
            if (data.winner === -1) {
                statusEl.innerHTML = '🤝 بازی مساوی شد — شرط‌ها برگردانده شد';
                statusEl.style.color = 'var(--gold)';
            } else if (data.winner === tttMyPlayerNum) {
                statusEl.innerHTML = '🎉 شما برنده شدید! +' + fmt(data.wager_total) + ' استارز';
                statusEl.style.color = 'var(--success)';
                haptic('success');
            } else {
                statusEl.innerHTML = '💔 شما باختید — ' + fmt(data.wager_total / 2) + ' استارز از دست رفت';
                statusEl.style.color = 'var(--danger-2)';
                haptic('error');
            }
            // رفرش موجودی
            refreshBalance();
            // توقف polling پس از مدتی
            if (tttPollTimer) {
                setTimeout(() => {
                    if (tttPollTimer) { clearInterval(tttPollTimer); tttPollTimer = null; }
                }, 3000);
            }
        }
    } catch (e) {
        console.warn('TTT poll error:', e);
    }
}

// ★ نمایش تایمر
function tttUpdateTimerDisplay() {
    const timerDisplay = document.getElementById('tttTimerDisplay');
    const timerBar = document.getElementById('tttTimerBar');
    if (timerDisplay) timerDisplay.textContent = fmt(Math.max(0, tttTimeLeft));
    if (timerBar) {
        const pct = (tttTimeLeft / TTT_MOVE_TIMEOUT) * 100;
        timerBar.style.width = pct + '%';
        // تغییر رنگ بر اساس زمان
        if (tttTimeLeft <= 5) {
            timerBar.style.background = 'linear-gradient(90deg, var(--danger), var(--danger-2))';
        } else if (tttTimeLeft <= 10) {
            timerBar.style.background = 'linear-gradient(90deg, var(--gold-2), var(--gold))';
        } else {
            timerBar.style.background = 'linear-gradient(90deg, var(--success), var(--success-2))';
        }
    }
}

function tttTickTimer() {
    if (tttTimeLeft > 0) {
        tttTimeLeft--;
        tttUpdateTimerDisplay();
    }
}

// ★ رندر تخته
function tttRenderBoard(boardStr, canMove) {
    const boardEl = document.getElementById('tttBoard');
    if (!boardEl) return;
    boardEl.innerHTML = '';
    const mySym = (tttMyPlayerNum === 1) ? '✕' : '◯';
    for (let i = 0; i < boardStr.length; i++) {
        const c = boardStr[i];
        const cell = document.createElement('div');
        cell.className = 'ttt-cell';
        if (c === '0') {
            if (canMove) {
                cell.setAttribute('onclick', 'tttMakeMove(' + i + ')');
            } else {
                cell.classList.add('disabled');
            }
        } else if (c === '1') {
            cell.classList.add('taken', 'player1');
            cell.textContent = '✕';
        } else if (c === '2') {
            cell.classList.add('taken', 'player2');
            cell.textContent = '◯';
        }
        boardEl.appendChild(cell);
    }
}

// ★ انجام حرکت
async function tttMakeMove(cellIdx) {
    if (!tttCurrentGameId || tttMyPlayerNum === 0) return;
    if (tttIsMoving) return;  // ★ جلوگیری از ارسال مکرر
    tttIsMoving = true;       // ★ قفع حرکت
    haptic('light');
    const boardEl = document.getElementById('tttBoard');
    const cells = boardEl.querySelectorAll('.ttt-cell');
    if (cells[cellIdx] && !cells[cellIdx].classList.contains('taken')) {
        cells[cellIdx].classList.add('taken', 'player' + tttMyPlayerNum);
        cells[cellIdx].textContent = (tttMyPlayerNum === 1) ? '✕' : '◯';
        cells.forEach(c => {
            if (!c.classList.contains('taken')) {
                c.classList.add('disabled');
                c.removeAttribute('onclick');
            }
        });
    }
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('game_id', String(tttCurrentGameId));
        fd.append('cell', String(cellIdx));
        const res = await fetch(API_URL + '?action=tictactoe_make_move', { method: 'POST', body: fd });
        const data = await res.json();
              if (!data.ok) {
            if (data.error === 'timeout') {
                toast('⏱ زمان شما به پایان رسید — حریف برنده شد', 'err');
                haptic('error');
            }
            setTimeout(tttPollGame, 100);
        } else {
            if (data._dbg) console.log('TTT move debug:', data._dbg);
            setTimeout(tttPollGame, 200);
        }
    } catch (e) {
        console.warn('TTT move error:', e);
        setTimeout(tttPollGame, 100);
    } finally {
        tttIsMoving = false;
    }
}
// ★ تسلیم شدن
async function tttLeaveGame() {
    if (!tttCurrentGameId) return;
    // تأیید
    const ok = await showModal({
        title: 'تسلیم شدن؟',
        text: 'اگر تسلیم شوید، حریف برنده می‌شود و کل شرط را می‌برد.',
        icon: 'warn',
        iconClass: 'fa-flag',
        okText: 'بله، تسلیم می‌شوم',
        okClass: 'btn-danger',
        cancelText: 'انصراف',
    });
    if (!ok) return;
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('game_id', String(tttCurrentGameId));
        await fetch(API_URL + '?action=tictactoe_leave_game', { method: 'POST', body: fd });
        toast('شما تسلیم شدید', 'inf');
        // رفرش موجودی
        refreshBalance();
        tttResetToLobby();
    } catch (e) {
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ================================================================
//  ★ ===== صفحه تسک‌ها =====
// ================================================================

// ★ به‌روزرسانی متن توضیح دعوت در صفحه تسک‌ها بر اساس روش فعال
async function updateTaskPageInviteNote() {
    const noteTextEl = document.getElementById('taskPageInviteNoteText');
    if (!noteTextEl) return;
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=referral_info', { method: 'POST', body: fd });
        const data = await res.json();
        if (!data.ok) {
            noteTextEl.innerHTML = 'با دعوت دوستان پاداش دریافت کنید!';
            return;
        }
        if (data.mode === 'per_invite') {
            noteTextEl.innerHTML =
                'با هر دعوت موفق، <b style="color:var(--gold)">' + fmt(data.per_invite_stars) + ' استارز</b> هدیه دریافت می‌کنید.<br>' +
                '📋 شرط: دوست دعوت‌شده باید در کانال‌های اجباری عضو شود.<br>' +
                '🔒 پاداش به موجودی قفل‌شده اضافه می‌شود — برای برداشت باید با آن بازی کنید (مثل کد هدیه).<br><br>' +
                'هیچ محدودیتی وجود ندارد — هر دعوت موفق، پاداش شما را به‌دنبال دارد.';
        } else {
            const pct = data.commission_percent;
            noteTextEl.innerHTML =
                'با هر واریز دوست دعوت‌شده، <b style="color:var(--gold)">' + pct + '٪ مبلغ واریز</b> به‌عنوان کمیسیون به شما اضافه می‌شود.<br>' +
                'مثال: اگر دوست شما ۱۰ استارز واریز کند، شما <b>' + fmt(Math.round(10 * pct / 100 * 100) / 100) + ' استارز</b> کمیسیون دریافت می‌کنید.<br>' +
                '🔒 کمیسیون به موجودی قفل‌شده اضافه می‌شود — برای برداشت باید با آن بازی کنید (مثل کد هدیه).<br><br>' +
                'هیچ محدودیتی وجود ندارد — هر بار واریز دوست شما، کمیسیون شما هم پرداخت می‌شود.';
        }
    } catch(e) {
        console.warn('Update task page invite note error:', e);
        noteTextEl.innerHTML = 'با دعوت دوستان پاداش دریافت کنید!';
    }
}

async function loadTasks() {
    const listEl = document.getElementById('tasksList');
    const doneCountEl = document.getElementById('tasksDoneCount');
    if (!listEl) return;
    listEl.innerHTML = '<div class="empty-state" style="padding:20px 10px"><i class="fas fa-spinner fa-spin"></i><p style="font-size:12px">در حال بارگذاری...</p></div>';
    // ★ بارگذاری متن توضیح دعوت (دینامیک بر اساس روش فعال)
    updateTaskPageInviteNote();
    // ★ بارگذاری وضعیت پاداش نام پروفایل
    loadProfileUsernameStatus();
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=tasks_list', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            doneCountEl.textContent = fmt(data.tasks_done || 0);
            if (!data.tasks || data.tasks.length === 0) {
                listEl.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i><p>هنوز تسکی تعریف نشده است.</p></div>';
                return;
            }
            listEl.innerHTML = '';
            data.tasks.forEach((t, i) => {
                const item = document.createElement('div');
                item.className = 'task-item' + (t.completed ? ' completed' : '');
                item.style.animationDelay = (i * 0.05) + 's';
                const iconClass = t.type === 'channel_join' ? 'fa-bullhorn' : 'fa-tasks';
                const targetText = t.type === 'channel_join' ? 'کانال: ' + escapeHtml(t.target) : '';
                // ★ نمایش تعداد دریافت‌ها اگر max_claims > 0
                const maxC = t.max_claims || 0;
                const claimsC = t.claims_count || 0;
                const remaining = maxC > 0 ? Math.max(0, maxC - claimsC) : 0;
                const claimsText = maxC > 0
                    ? targetText + ' | باقی‌مانده: ' + fmt(remaining) + ' نفر'
                    : targetText;
                item.innerHTML =
                    '<div class="tki-icon"><i class="fas ' + iconClass + '"></i></div>' +
                    '<div class="tki-body">' +
                        '<div class="tki-title">' + escapeHtml(t.title) + '</div>' +
                        '<div class="tki-sub">' + escapeHtml(claimsText) + '</div>' +
                    '</div>' +
                    '<div class="tki-reward">+' + fmt(t.reward) + '</div>' +
                    (t.completed
                        ? '<div style="color:var(--success);font-size:18px"><i class="fas fa-check-circle"></i></div>'
                        : '<button class="tki-btn" onclick="claimTask(' + t.id + ', \'' + t.type + '\', \'' + escapeHtml(t.target).replace(/'/g, "\\'") + '\')">دریافت پاداش</button>'
                    );
                listEl.appendChild(item);
            });
        } else if (data.error === 'unknown_action') {
            listEl.innerHTML = '<div class="empty-state"><i class="fas fa-circle-info"></i><p>برای مشاهده تسک‌ها، به ربات مراجعه کنید</p></div>';
        }
    } catch (e) {
        console.warn('Tasks error:', e);
        listEl.innerHTML = '<div class="empty-state"><i class="fas fa-wifi"></i><p>اتصال برقرار نیست</p></div>';
    }
}

async function claimTask(taskId, taskType, target) {
    haptic('medium');
    // برای channel_join: باز کردن لینک کانال
    if (taskType === 'channel_join' && target && tg && tg.openTelegramLink) {
        const username = target.replace('@', '');
        tg.openTelegramLink('https://t.me/' + username);
        toast('به کانال بپیوندید و سپس دوباره «دریافت پاداش» را بزنید', 'inf');
        // کمی صبر کن تا کاربر برگردد
        setTimeout(() => doClaimTask(taskId), 2500);
    } else {
        doClaimTask(taskId);
    }
}

async function doClaimTask(taskId) {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('task_id', String(taskId));
        const res = await fetch(API_URL + '?action=tasks_claim', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            var taskMsg = '🎉 پاداش تسک دریافت شد: +' + fmt(data.reward) + ' استارز';
            if (data.locked_balance && data.locked_balance > 0) {
                taskMsg += '\n\n⚠️ این مبلغ قفل‌شده است — برای برداشت باید با آن بازی کنید.';
            }
            toast(taskMsg, 'gold');
            haptic('success');
            balance = data.balance || (balance + (data.reward || 0));
            if (data.locked_balance !== undefined) {
                lockedBalance = parseFloat(data.locked_balance);
            }
            updateBalance();
            loadTasks();
        } else {
            const errMap = {
                'already_completed': 'این تسک قبلاً انجام شده',
                'not_joined': 'ابتدا در کانال عضو شوید',
                'task_not_found': 'تسک یافت نشد',
                'task_limit_reached': 'ظرفیت این تسک تکمیل شده است',
            };
            toast('❌ ' + (errMap[data.error] || data.error || 'خطا'), 'err');
            haptic('error');
        }
    } catch (e) {
        console.warn('Claim task error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ================================================================
//  ★★★ پاداش نام پروفایل (Profile Username Reward) ★★★
//  کاربر یوزرنیم ربات را در نام نمایشی تلگرام خود قرار می‌دهد
//  هر ۲۴ ساعت یک‌بار می‌تواند پاداش دریافت کند
// ================================================================

let _puCooldownTimer = null;  // تایمر شمارش معکوس
let _puSecondsLeft = 0;       // ثانیه‌های باقی‌مانده
let _puClaimInFlight = false; // جلوگیری از double-tap

// ★ بارگذاری وضعیت پاداش نام پروفایل از سرور
async function loadProfileUsernameStatus() {
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=profile_username_status', { method: 'POST', body: fd });
        const data = await res.json();
        if (!data.ok) {
            // اگر قابلیت غیرفعال است، کارت را مخفی کن
            const card = document.getElementById('profileUsernameCard');
            if (card && data.error === 'feature_disabled') {
                card.style.display = 'none';
            }
            return;
        }
        renderProfileUsernameStatus(data);
    } catch (e) {
        console.warn('Profile username status error:', e);
    }
}

// ★ رندر وضعیت در UI
function renderProfileUsernameStatus(data) {
    // ★ اگر قابلیت غیرفعال است، کارت را مخفی کن
    const card = document.getElementById('profileUsernameCard');
    if (!card) return;
    if (data.enabled === false) {
        card.style.display = 'none';
        return;
    }
    card.style.display = '';

    // ★ نمایش یوزرنیم ربات و مقدار پاداش
    const botUsernameEl = document.getElementById('puBotUsername');
    if (botUsernameEl) botUsernameEl.textContent = '@' + (data.bot_username || 'starsbetgame');
    const rewardStarsEl = document.getElementById('puRewardStars');
    if (rewardStarsEl) rewardStarsEl.textContent = fmt(data.reward_stars || 5);

    // ★ آیکون و متن وضعیت
    const statusIcon = document.getElementById('puStatusIcon');
    const statusText = document.getElementById('puStatusText');
    const currentNameEl = document.getElementById('puCurrentName');
    if (statusIcon && statusText) {
        if (data.has_username) {
            statusIcon.style.background = 'rgba(0,217,155,0.15)';
            statusIcon.style.color = 'var(--success)';
            statusIcon.innerHTML = '<i class="fas fa-check"></i>';
            statusText.textContent = '✓ یوزرنیم ربات در نام شما یافت شد';
            statusText.style.color = 'var(--success)';
        } else {
            statusIcon.style.background = 'rgba(255,77,109,0.15)';
            statusIcon.style.color = 'var(--danger-2)';
            statusIcon.innerHTML = '<i class="fas fa-times"></i>';
            statusText.textContent = '✗ یوزرنیم ربات در نام شما یافت نشد';
            statusText.style.color = 'var(--danger-2)';
        }
    }
    // ★ نمایش نام فعلی کاربر
    if (currentNameEl) {
        const name = data.current_full_name || data.current_first_name || '—';
        currentNameEl.textContent = 'نام فعلی: ' + name;
    }

    // ★ مدیریت شمارش معکوس
    const cooldownBox = document.getElementById('puCooldownBox');
    const cooldownText = document.getElementById('puCooldownText');
    const claimBtn = document.getElementById('puClaimBtn');
    const claimBtnText = document.getElementById('puClaimBtnText');
    // پاک کردن تایمر قبلی
    if (_puCooldownTimer) { clearInterval(_puCooldownTimer); _puCooldownTimer = null; }

    if (data.can_claim) {
        // ★ می‌تواند دریافت کند
        if (cooldownBox) cooldownBox.style.display = 'none';
        if (claimBtn) {
            claimBtn.disabled = false;
            claimBtn.classList.remove('disabled');
            claimBtn.style.opacity = '1';
            claimBtn.style.pointerEvents = 'auto';
        }
        if (claimBtnText) {
            if (data.has_username) {
                claimBtnText.textContent = 'بررسی و دریافت ' + fmt(data.reward_stars || 5) + ' استارز';
            } else {
                claimBtnText.textContent = 'بررسی و دریافت پاداش';
            }
        }
    } else if (data.seconds_until_next > 0) {
        // ★ در حالت cooldown
        _puSecondsLeft = data.seconds_until_next;
        if (cooldownBox) cooldownBox.style.display = 'flex';
        if (claimBtn) {
            claimBtn.disabled = true;
            claimBtn.classList.add('disabled');
            claimBtn.style.opacity = '0.5';
            claimBtn.style.pointerEvents = 'none';
        }
        if (claimBtnText) claimBtnText.textContent = 'در انتظار شمارش معکوس...';
        // شروع شمارش معکوس
        tickProfileUsernameCooldown();
        _puCooldownTimer = setInterval(tickProfileUsernameCooldown, 1000);
    } else if (!data.has_username) {
        // ★ یوزرنیم را قرار نداده
        if (cooldownBox) cooldownBox.style.display = 'none';
        if (claimBtn) {
            claimBtn.disabled = false;
            claimBtn.classList.remove('disabled');
            claimBtn.style.opacity = '1';
            claimBtn.style.pointerEvents = 'auto';
        }
        if (claimBtnText) claimBtnText.textContent = 'بررسی و دریافت پاداش';
    }

    // ★ نمایش آمار دریافت (اگر قبلاً دریافت کرده)
    const statsBox = document.getElementById('puStatsBox');
    const claimCountEl = document.getElementById('puClaimCount');
    const lastClaimEl = document.getElementById('puLastClaim');
    if (statsBox && claimCountEl && lastClaimEl) {
        if (data.claim_count > 0 && data.last_claim_at) {
            statsBox.style.display = '';
            claimCountEl.textContent = fmt(data.claim_count);
            // ★ فرمت تاریخ آخرین دریافت (ساده)
            try {
                const d = new Date(data.last_claim_at + 'Z');
                const now = new Date();
                const diffMs = now - d;
                const diffH = Math.floor(diffMs / 3600000);
                const diffM = Math.floor((diffMs % 3600000) / 60000);
                if (diffH > 24) {
                    lastClaimEl.textContent = new Date(d).toLocaleDateString('fa-IR');
                } else if (diffH > 0) {
                    lastClaimEl.textContent = diffH + ' ساعت پیش';
                } else {
                    lastClaimEl.textContent = diffM + ' دقیقه پیش';
                }
            } catch(e) {
                lastClaimEl.textContent = data.last_claim_at;
            }
        } else {
            statsBox.style.display = 'none';
        }
    }
}

// ★ شمارش معکوس پاداش نام پروفایل
function tickProfileUsernameCooldown() {
    const cooldownText = document.getElementById('puCooldownText');
    const claimBtn = document.getElementById('puClaimBtn');
    const claimBtnText = document.getElementById('puClaimBtnText');
    if (_puSecondsLeft > 0) {
        const h = Math.floor(_puSecondsLeft / 3600);
        const m = Math.floor((_puSecondsLeft % 3600) / 60);
        const s = _puSecondsLeft % 60;
        const pad = n => String(n).padStart(2, '0');
        if (cooldownText) cooldownText.textContent = pad(h) + ':' + pad(m) + ':' + pad(s);
        _puSecondsLeft--;
    } else {
        // ★ شمارش معکوس تمام شد → دکمه را فعال کن
        if (cooldownText) cooldownText.textContent = '✅ اکنون می‌توانید دریافت کنید';
        if (_puCooldownTimer) { clearInterval(_puCooldownTimer); _puCooldownTimer = null; }
        if (claimBtn) {
            claimBtn.disabled = false;
            claimBtn.classList.remove('disabled');
            claimBtn.style.opacity = '1';
            claimBtn.style.pointerEvents = 'auto';
        }
        if (claimBtnText) claimBtnText.textContent = 'بررسی و دریافت پاداش';
        // رفرش خودکار وضعیت پس از ۱ ثانیه
        setTimeout(() => loadProfileUsernameStatus(), 1000);
    }
}

// ★ دریافت پاداش نام پروفایل
async function claimProfileUsernameReward() {
    // ★ جلوگیری از double-tap
    if (_puClaimInFlight) return;
    _puClaimInFlight = true;
    haptic('medium');
    const claimBtn = document.getElementById('puClaimBtn');
    const claimBtnText = document.getElementById('puClaimBtnText');
    // ★ نمایش حالت loading
    if (claimBtn) { claimBtn.disabled = true; claimBtn.style.opacity = '0.6'; }
    if (claimBtnText) claimBtnText.textContent = 'در حال بررسی...';
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=claim_profile_username', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            // ★ نمایش پیام موفقیت
            var msg = data.message || ('🎉 پاداش دریافت شد! +' + fmt(data.reward) + ' استارز');
            toast(msg, 'gold');
            haptic('success');
            // ★ به‌روزرسانی موجودی
            if (data.balance !== undefined) {
                balance = parseFloat(data.balance);
            } else {
                balance += (data.reward || 0);
            }
            if (data.locked_balance !== undefined) {
                lockedBalance = parseFloat(data.locked_balance);
            }
            updateBalance();
            flashBal('win');
            // ★ رفرش وضعیت پس از ۱ ثانیه
            setTimeout(() => loadProfileUsernameStatus(), 1000);
        } else {
            // ★ نمایش خطا
            const errMap = {
                'username_not_set': 'یوزرنیم ربات در نام شما یافت نشد. ابتدا آن را اضافه کنید.',
                'cooldown_active': 'شما قبلاً دریافت کرده‌اید. صبر کنید تا پایان شمارش معکوس.',
                'feature_disabled': 'این قابلیت موقتاً غیرفعال است',
                'cannot_fetch_user': 'خطا در دریافت اطلاعات. ابتدا در ربات /start بزنید.',
            };
            toast(data.message || errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
            // ★ رفرش وضعیت برای نمایش به‌روزرسانی شده
            setTimeout(() => loadProfileUsernameStatus(), 1500);
        }
    } catch (e) {
        console.warn('Claim profile username error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    } finally {
        _puClaimInFlight = false;
        // ★ بازگرداندن دکمه به حالت عادی (اگر هنوز در cooldown نیست)
        if (claimBtn) { claimBtn.disabled = false; claimBtn.style.opacity = '1'; }
        if (claimBtnText) claimBtnText.textContent = 'بررسی و دریافت پاداش';
    }
}

// ================================================================
//  ★ ===== صفحه برترین‌ها =====
// ================================================================
async function loadLeaderboard() {
    const listEl = document.getElementById('lbList');
    const myRankBadge = document.getElementById('lbMyRankBadge');
    const myRankText = document.getElementById('lbMyRankText');
    const myWageredEl = document.getElementById('lbMyWagered');
    if (!listEl) return;
    listEl.innerHTML = '<div class="empty-state" style="padding:20px 10px"><i class="fas fa-spinner fa-spin"></i><p style="font-size:12px">در حال بارگذاری...</p></div>';
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=leaderboard', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            // نمایش رتبه خود کاربر
            if (data.my_rank > 0) {
                myRankBadge.textContent = fmt(data.my_rank);
                myRankText.textContent = 'رتبه ' + fmt(data.my_rank) + ' از کل کاربران';
                myWageredEl.textContent = fmt(data.my_wagered);
            } else {
                myRankBadge.textContent = '—';
                myRankText.textContent = 'هنوز بازی نکرده‌اید';
                myWageredEl.textContent = '۰';
            }
            // رندر لیست برترین‌ها
            if (!data.top_users || data.top_users.length === 0) {
                listEl.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i><p>هنوز کاربری در لیست برترین‌ها نیست.</p></div>';
                return;
            }
            listEl.innerHTML = '';
            data.top_users.forEach((u, i) => {
                const item = document.createElement('div');
                item.className = 'lb-item' + (u.telegram_id === userId ? ' me' : '');
                item.style.animationDelay = (i * 0.05) + 's';
                const rank = u.rank;
                let rankClass = '';
                let rankIcon = '';
                if (rank === 1) { rankClass = 'gold'; rankIcon = '🥇'; }
                else if (rank === 2) { rankClass = 'silver'; rankIcon = '🥈'; }
                else if (rank === 3) { rankClass = 'bronze'; rankIcon = '🥉'; }
                else { rankIcon = fmt(rank); }
                // ★ فقط نام کاربر نمایش داده می‌شود (آیدی و یوزرنیم حذف شدند)
                const name = u.first_name || 'کاربر ناشناس';
                // ★ آواتار: اگر show_photo روشن است و photo_url موجود، عکس نشون بده
                let avatarHtml = '';
                if (u.show_photo === 1 && u.photo_url) {
                    avatarHtml = '<div class="arena-player-avatar" style="margin-left:10px;width:34px;height:34px;background:var(--card-3)"><img src="' + escapeHtml(u.photo_url) + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="" onerror="this.style.display=\'none\'"></div>';
                }
                item.innerHTML =
                    '<div class="lbi-rank ' + rankClass + '">' + rankIcon + '</div>' +
                    avatarHtml +
                    '<div class="lbi-body">' +
                        '<div class="lbi-name">' + escapeHtml(name) + '</div>' +
                    '</div>' +
                    '<div class="lbi-amount">' + fmt(u.total_wagered) + '</div>';
                listEl.appendChild(item);
            });
        } else if (data.error === 'unknown_action') {
            listEl.innerHTML = '<div class="empty-state"><i class="fas fa-circle-info"></i><p>برای مشاهده برترین‌ها، به ربات مراجعه کنید</p></div>';
        }
    } catch (e) {
        console.warn('Leaderboard error:', e);
        listEl.innerHTML = '<div class="empty-state"><i class="fas fa-wifi"></i><p>اتصال برقرار نیست</p></div>';
    }
}

// ★ کمکی: escape HTML برای امنیت
function escapeHtml(s) {
    if (s === null || s === undefined) return '';
    return String(s)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// ★ راه‌اندازی event listener ورودی شرط دوز
(function initTttWagerInput() {
    function setup() {
        const input = document.getElementById('tttWagerInput');
        if (!input) { setTimeout(setup, 200); return; }
        input.addEventListener('input', function() {
            tttWager = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (tttWager < TTT_MIN_BET) tttWager = TTT_MIN_BET;
            if (balance > 0 && tttWager > balance) tttWager = balance;
            if (tttWager < TTT_MIN_BET) tttWager = TTT_MIN_BET;
            this.value = fmt(tttWager);
        });
        // مقدار اولیه
        input.value = fmt(tttWager);
    }
    setup();
})();
// ========== بازی تاس (Dice) ==========
const DICE_MIN_BET = 1;
const DICE_PIP = ['⚀','⚁','⚂','⚃','⚄','⚅'];
// ضریب بر اساس مجموع: مجموع‌های کم‌احتمال‌تر ضریب بالاتر
const DICE_PAYOUT = 2;   // ضریب ثابت برای همه


let diceCurrentBet = 1;
let diceGameState = 'idle';        // idle | rolling | result
let dicePrediction = 0;            // عدد پیش‌بینی کاربر (۲ تا ۱۲)
let diceHistory = [];              // [{r: 'win'|'loss', pred, sum, bet}]

function setDiceBet(a) {
    if (diceGameState !== 'idle') return;
    a = Math.max(DICE_MIN_BET, a);
    diceCurrentBet = Math.min(a, balance > 0 ? balance : a);
    if (diceCurrentBet < DICE_MIN_BET) diceCurrentBet = DICE_MIN_BET;
    const input = document.getElementById('diceBetInput');
    if (input) input.value = fmt(diceCurrentBet);
    haptic('light');
}
function halfDiceBet() { if (diceGameState === 'idle') setDiceBet(Math.max(diceCurrentBet / 2, DICE_MIN_BET)); }
function doubleDiceBet() { if (diceGameState === 'idle') setDiceBet(diceCurrentBet * 2); }

function lockDiceBetUI() {
    const input = document.getElementById('diceBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#diceQuickRow .qbtn, #diceHdRow .hdbtn').forEach(b => b.classList.add('locked'));
    document.querySelectorAll('.dice-predict-btn').forEach(b => b.classList.add('locked'));
}
function unlockDiceBetUI() {
    const input = document.getElementById('diceBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#diceQuickRow .qbtn, #diceHdRow .hdbtn').forEach(b => b.classList.remove('locked'));
    document.querySelectorAll('.dice-predict-btn').forEach(b => b.classList.remove('locked'));
}

// ساخت دکمه‌های پیش‌بینی (۲ تا ۱۲)
function diceRenderPredictGrid() {
    const el = document.getElementById('dicePredictGrid');
    if (!el) return;
    el.innerHTML = '';
    for (let i = 2; i <= 12; i++) {
        const btn = document.createElement('button');
        btn.className = 'dice-predict-btn';
        btn.textContent = i;
        btn.dataset.val = i;
        if (dicePrediction === i) btn.classList.add('sel');
        btn.onclick = function() { selectDicePredict(i); };
        el.appendChild(btn);
    }
}

function selectDicePredict(val) {
    if (diceGameState !== 'idle') return;
    dicePrediction = val;
    document.querySelectorAll('.dice-predict-btn').forEach(b => {
        b.classList.toggle('sel', parseInt(b.dataset.val) === val);
    });
    haptic('light');
    const statusEl = document.getElementById('diceStatus');
    if (statusEl) {
     statusEl.textContent = 'پیش‌بینی: مجموع = ' + val + ' (ضریب ثابت ۲×)';

        statusEl.className = 'dice-status';
    }
}

// ساخت جدول ضریب‌ها
function diceRenderPaytable() {
    const el = document.getElementById('dicePaytable');
    if (!el) return;
    el.innerHTML = '<div class="dice-paytable-row" style="justify-content:center">'
        + '<span>ضریب ثابت برای همه پیش‌بینی‌ها</span><b>۲×</b></div>';
}

function resetDice() {
    diceGameState = 'idle';
    dicePrediction = 0;
    const die1 = document.getElementById('die1');
    const die2 = document.getElementById('die2');
    if (die1) { die1.textContent = DICE_PIP[0]; die1.className = 'dice die'; }
    if (die2) { die2.textContent = DICE_PIP[0]; die2.className = 'dice die'; }
    const sumEl = document.getElementById('diceSum');
    if (sumEl) { sumEl.textContent = '—'; sumEl.className = 'dice-sum-val'; }
    const statusEl = document.getElementById('diceStatus');
    if (statusEl) {
        statusEl.textContent = t('predict_first', 'یک عدد را پیش‌بینی کنید و پرتاب کنید');
        statusEl.className = 'dice-status';
    }
    const infoEl = document.getElementById('diceResultInfo');
    if (infoEl) infoEl.textContent = '';
    const againBtn = document.getElementById('dicePlayAgain');
    if (againBtn) againBtn.style.display = 'none';
    const rollBtn = document.getElementById('diceRollBtn');
    if (rollBtn) rollBtn.classList.remove('spinning');
    unlockDiceBetUI();
    diceRenderPredictGrid();
    if (balance > 0 && diceCurrentBet > balance) {
        diceCurrentBet = Math.max(DICE_MIN_BET, balance);
        const input = document.getElementById('diceBetInput');
        if (input) input.value = fmt(diceCurrentBet);
    }
}

function renderDiceHistory() {
    const row = document.getElementById('diceHistory');
    if (!row) return;
    row.innerHTML = '';
    if (diceHistory.length === 0) {
        const empty = document.createElement('span');
        empty.className = 'rps-hist-chip';
        empty.style.opacity = '0.5';
        empty.textContent = 'هنوز بازی‌ای انجام نشده';
        row.appendChild(empty);
        return;
    }
    diceHistory.forEach(h => {
        const chip = document.createElement('span');
        chip.className = 'rps-hist-chip ' + (h.r === 'win' ? 'w' : 'l');
        chip.textContent = h.pred + '→' + h.sum;
        row.appendChild(chip);
    });
}

function rollDice() {
    if (diceGameState !== 'idle') return;
    if (dicePrediction < 2 || dicePrediction > 12) {
        toast('ابتدا یک عدد بین ۲ تا ۱۲ پیش‌بینی کنید', 'err');
        haptic('error');
        return;
    }
    if (diceCurrentBet < DICE_MIN_BET) {
        diceCurrentBet = DICE_MIN_BET;
        const input = document.getElementById('diceBetInput');
        if (input) input.value = fmt(diceCurrentBet);
    }
    if (balance < diceCurrentBet) {
        toast('موجودی کافی نیست — حداقل ' + fmt(DICE_MIN_BET) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }

    diceGameState = 'rolling';
    lockDiceBetUI();
    const rollBtn = document.getElementById('diceRollBtn');
    if (rollBtn) rollBtn.classList.add('spinning');
    const statusEl = document.getElementById('diceStatus');
    if (statusEl) {
        statusEl.textContent = '🎲 تاس در حال پرتاب...';
        statusEl.className = 'dice-status';
    }
    const infoEl = document.getElementById('diceResultInfo');
    if (infoEl) infoEl.textContent = '';

    haptic('medium');

    // انیمیشن چرخش
    const die1 = document.getElementById('die1');
    const die2 = document.getElementById('die2');
    die1.classList.add('rolling');
    die2.classList.add('rolling');

    // چرخش تصادفی در حین انیمیشن
    let rollInterval = setInterval(() => {
        die1.textContent = DICE_PIP[Math.floor(Math.random() * 6)];
        die2.textContent = DICE_PIP[Math.floor(Math.random() * 6)];
    }, 80);

    // نتیجه نهایی پس از ۶۰۰ms
    setTimeout(() => {
        clearInterval(rollInterval);
        const d1 = Math.floor(Math.random() * 6) + 1; // ۱ تا ۶
        const d2 = Math.floor(Math.random() * 6) + 1;
        const sum = d1 + d2;

        die1.classList.remove('rolling');
        die2.classList.remove('rolling');
        die1.textContent = DICE_PIP[d1 - 1];
        die2.textContent = DICE_PIP[d2 - 1];

        const sumEl = document.getElementById('diceSum');
        if (sumEl) sumEl.textContent = sum;

        const betAmount = diceCurrentBet;
        const isWin = (sum === dicePrediction);

        if (isWin) {
      const multiplier = DICE_PAYOUT;     // یعنی ۲
const prize = betAmount * multiplier;
const netProfit = prize - betAmount;

            die1.classList.add('win');
            die2.classList.add('win');
            if (sumEl) sumEl.classList.add('win');

            if (statusEl) {
                statusEl.innerHTML = '🎉 برد! مجموع = ' + sum + ' — ضریب ' + multiplier + '×';
                statusEl.className = 'dice-status win';
            }
            if (infoEl) {
                infoEl.innerHTML = 'سود خالص: <b>+' + fmt(netProfit) + '</b> استارز';
            }

            sendResult('win', betAmount, netProfit, multiplier);
            balance += netProfit;
            updateBalance();
            flashBal('win');
            haptic('success');

            diceHistory.unshift({ r: 'win', pred: dicePrediction, sum: sum, bet: betAmount });
        } else {
            if (statusEl) {
                statusEl.innerHTML = '💔 باخت! مجموع = ' + sum + ' (پیش‌بینی: ' + dicePrediction + ')';
                statusEl.className = 'dice-status loss';
            }
            if (infoEl) {
                infoEl.innerHTML = 'شرط از دست رفت: <b>-' + fmt(betAmount) + '</b> استارز';
            }

            sendResult('loss', betAmount, 0, 0);
            balance = Math.max(0, balance - betAmount);
            updateBalance();
            flashBal('lose');
            haptic('error');

            diceHistory.unshift({ r: 'loss', pred: dicePrediction, sum: sum, bet: betAmount });
        }

        if (diceHistory.length > 15) diceHistory.pop();
        renderDiceHistory();

        const againBtn = document.getElementById('dicePlayAgain');
        if (againBtn) againBtn.style.display = '';
        if (rollBtn) rollBtn.classList.remove('spinning');
        diceGameState = 'result';
        unlockDiceBetUI();
    }, 600);
}

// راه‌اندازی event listener ورودی شرط تاس
(function initDiceBetInput() {
    function setup() {
        const input = document.getElementById('diceBetInput');
        if (!input) { setTimeout(setup, 100); return; }
        input.addEventListener('input', function() {
            if (diceGameState !== 'idle') return;
            diceCurrentBet = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (diceGameState !== 'idle') return;
            if (diceCurrentBet < DICE_MIN_BET) diceCurrentBet = DICE_MIN_BET;
            if (balance > 0 && diceCurrentBet > balance) diceCurrentBet = balance;
            if (diceCurrentBet < DICE_MIN_BET) diceCurrentBet = DICE_MIN_BET;
            this.value = fmt(diceCurrentBet);
        });
        diceRenderPredictGrid();
        diceRenderPaytable();
    }
    setup();
})();

// ================================================================
//  ★★★ بازی چالش ریاضی (Math Challenge) ★★★
//  کاربر مسئله ریاضی را حل می‌کند — هر جواب درست، پاداش بیشتر
//  مراحل ۱-۵: ۱۰٪ | مراحل ۶-۱۰: ۲۰٪ | مراحل ۱۱+: ۵۰٪
//  جواب غلط = باخت کل شرط
// ================================================================
const MATH_MIN_BET = 1;

let mathCurrentBet = 1;
let mathGameState = 'idle';        // idle | playing | ended
let mathStage = 0;
let mathAccumulatedReward = 0;
let mathCurrentProblem = null;     // {num1, num2, operation, answer, options}
let mathHistory = [];              // [{r: 'win'|'loss', stage, reward, bet}]
// ★ شمارش معکوس ۳ ثانیه‌ای (قابل تغییر)
const MATH_TIMER_MS = 3000;
let mathTimerInterval = null;
let mathTimerRaf = 0;          // ★ requestAnimationFrame برای متن (سبک)
let mathTimerEnd = 0;

// ★ مدیریت مبلغ شرط
function setMathBet(a) {
    if (mathGameState !== 'idle') return;
    a = Math.max(MATH_MIN_BET, a);
    mathCurrentBet = Math.min(a, balance > 0 ? balance : a);
    if (mathCurrentBet < MATH_MIN_BET) mathCurrentBet = MATH_MIN_BET;
    const input = document.getElementById('mathBetInput');
    if (input) input.value = fmt(mathCurrentBet);
    haptic('light');
}
function halfMathBet() { if (mathGameState === 'idle') setMathBet(Math.max(mathCurrentBet / 2, MATH_MIN_BET)); }
function doubleMathBet() { if (mathGameState === 'idle') setMathBet(mathCurrentBet * 2); }

function lockMathBetUI() {
    const input = document.getElementById('mathBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#mathQuickRow .qbtn, #mathHdRow .hdbtn').forEach(b => b.classList.add('locked'));
}
function unlockMathBetUI() {
    const input = document.getElementById('mathBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#mathQuickRow .qbtn, #mathHdRow .hdbtn').forEach(b => b.classList.remove('locked'));
}

// ★ محاسبه پاداش هر مرحله
//   مراحل ۱-۵: ۱۰٪ مبلغ شرط
//   مراحل ۶-۱۰: ۲۰٪ مبلغ شرط
//   مراحل ۱۱+: ۵۰٪ مبلغ شرط
function mathGetStageReward(stage, bet) {
    let percent;
    if (stage <= 5) {
        percent = 10;
    } else if (stage <= 10) {
        percent = 20;
    } else {
        percent = 50;
    }
    return Math.round(bet * percent / 100 * 100) / 100;
}

// ★ تولید مسئله بر اساس مرحله (سختی تدریجی)
//   مراحل ۱-۳: اعداد ۲ رقمی، فقط جمع و تفریق
//   مراحل ۴-۶: اعداد ۲ رقمی، چهار عمل اصلی
//   مراحل ۷-۱۰: اعداد ۳ رقمی، چهار عمل اصلی
//   مراحل ۱۱+: اعداد ۴ رقمی، چهار عمل اصلی
function mathGenerateProblem(stage) {
    let num1, num2, operation, answer;
    let digits, operations;
    if (stage <= 3) {
        digits = 2;
        operations = ['+', '-'];
    } else if (stage <= 6) {
        digits = 2;
        operations = ['+', '-', '×', '÷'];
    } else if (stage <= 10) {
        digits = 3;
        operations = ['+', '-', '×', '÷'];
    } else {
        digits = 4;
        operations = ['+', '-', '×', '÷'];
    }
    const min = Math.pow(10, digits - 1);
    const max = Math.pow(10, digits) - 1;
    operation = operations[Math.floor(Math.random() * operations.length)];
    if (operation === '+') {
        num1 = Math.floor(Math.random() * (max - min + 1)) + min;
        num2 = Math.floor(Math.random() * (max - min + 1)) + min;
        answer = num1 + num2;
    } else if (operation === '-') {
        num1 = Math.floor(Math.random() * (max - min + 1)) + min;
        num2 = Math.floor(Math.random() * (num1 - min + 1)) + min;
        answer = num1 - num2;
    } else if (operation === '×') {
        // برای ضرب، اعداد کوچکتر استفاده می‌کنیم تا جواب معقول بماند
        const mulMax = digits === 2 ? 20 : (digits === 3 ? 50 : 99);
        const mulMin = digits === 2 ? 5 : (digits === 3 ? 10 : 20);
        num1 = Math.floor(Math.random() * (mulMax - mulMin + 1)) + mulMin;
        num2 = Math.floor(Math.random() * (mulMax - mulMin + 1)) + mulMin;
        answer = num1 * num2;
    } else { // ÷
        // برای تقسیم، مقسوم‌علیه و خارج قسمت تولید می‌کنیم تا جواب صحیح باشد
        const divMax = digits === 2 ? 15 : (digits === 3 ? 30 : 50);
        const divMin = 2;
        num2 = Math.floor(Math.random() * (divMax - divMin + 1)) + divMin;
        const quotientMax = digits === 2 ? 20 : (digits === 3 ? 50 : 99);
        const quotientMin = digits === 2 ? 5 : (digits === 3 ? 10 : 20);
        const quotient = Math.floor(Math.random() * (quotientMax - quotientMin + 1)) + quotientMin;
        num1 = num2 * quotient;
        answer = quotient;
    }
    return { num1, num2, operation, answer };
}

// ★ تولید ۳ گزینه (۱ درست + ۲ نزدیک ولی غلط)
//   اختلاف جواب‌های غلط از درست: ۱ تا ۵
function mathGenerateOptions(answer) {
    const options = [answer];
    while (options.length < 3) {
        const offset = Math.floor(Math.random() * 5) + 1; // ۱ تا ۵
        const sign = Math.random() < 0.5 ? -1 : 1;
        const wrong = answer + sign * offset;
        if (wrong > 0 && !options.includes(wrong)) {
            options.push(wrong);
        }
    }
    // مخلوط کردن گزینه‌ها
    for (let i = options.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [options[i], options[j]] = [options[j], options[i]];
    }
    return options;
}

// ★ شروع شمارش معکوس ۳ ثانیه‌ای برای مرحله فعلی
//   ★ بهینه‌سازی: نوار با CSS animation (GPU-composited)، متن با rAF (فقط وقتی ثانیه عوض می‌شود)
//   این روش روی موبایل خیلی روان‌تر است چون setInterval حذف شده و DOM update کمتر است
function mathStartTimer() {
    mathStopTimer();
    const wrap = document.getElementById('mathTimerWrap');
    const fill = document.getElementById('mathTimerFill');
    const text = document.getElementById('mathTimerText');
    if (!wrap || !fill || !text) return;
    wrap.style.display = '';
    // ★ ریست نوار: حذف کلاس running و انیمیشن، بازگشت به scaleX(1)
    fill.classList.remove('running');
    fill.style.animation = 'none';
    fill.className = 'math-timer-fill';
    text.className = 'math-timer-text';
    text.textContent = fmt(Math.ceil(MATH_TIMER_MS / 1000));
    // force reflow برای فعال شدن انیمیشن بعدی
    void fill.offsetWidth;
    // ★ شروع انیمیشن CSS روی نوار (compositor thread، بدون JS)
    fill.style.setProperty('--timer-dur', MATH_TIMER_MS + 'ms');
    fill.classList.add('running');
    // ★ rAF فقط برای آپدیت متن و رنگ + تشخیص اتمام زمان
    mathTimerEnd = performance.now() + MATH_TIMER_MS;
    let lastSec = Math.ceil(MATH_TIMER_MS / 1000);
    const tick = function() {
        const now = performance.now();
        const remaining = Math.max(0, mathTimerEnd - now);
        const secs = Math.ceil(remaining / 1000);
        // ★ فقط وقتی ثانیه عوض شد، DOM را آپدیت کن (بسیار سبک)
        if (secs !== lastSec) {
            text.textContent = fmt(secs);
            lastSec = secs;
            if (remaining <= 1000 && remaining > 0) {
                if (!fill.classList.contains('danger')) {
                    fill.classList.add('danger');
                    text.classList.add('danger');
                }
            } else if (remaining <= 2000 && remaining > 1000) {
                if (!fill.classList.contains('warn')) {
                    fill.classList.add('warn');
                    text.classList.add('warn');
                }
            }
        }
        if (remaining <= 0) {
            mathStopTimer();
            mathTimeout();
            return;
        }
        mathTimerRaf = requestAnimationFrame(tick);
    };
    mathTimerRaf = requestAnimationFrame(tick);
}

// ★ توقف شمارش معکوس
function mathStopTimer() {
    if (mathTimerInterval) {
        clearInterval(mathTimerInterval);
        mathTimerInterval = null;
    }
    if (mathTimerRaf) {
        cancelAnimationFrame(mathTimerRaf);
        mathTimerRaf = 0;
    }
}

// ★ زمان تمام شد — کاربر جواب نداد
function mathTimeout() {
    if (mathGameState !== 'playing' || !mathCurrentProblem) return;
    const problem = mathCurrentProblem;
    mathCurrentProblem = null; // جلوگیری از اجرای mathAnswer بعد از این
    // غیرفعال کردن دکمه‌ها و نمایش جواب درست
    const buttons = document.querySelectorAll('.math-option-btn');
    buttons.forEach(function(btn) {
        btn.disabled = true;
        if (parseInt(btn.textContent, 10) === problem.answer) {
            btn.classList.add('correct');
        }
    });
    const problemEl = document.getElementById('mathProblem');
    if (problemEl) {
        problemEl.classList.add('wrong');
        problemEl.textContent = problem.num1 + ' ' + problem.operation + ' ' + problem.num2 + ' = ' + problem.answer;
    }
    const wrap = document.getElementById('mathTimerWrap');
    if (wrap) wrap.style.display = 'none';
    haptic('error');
    mathGameOver(false, 'timeout');
}

// ★ نمایش مسئله در UI
function mathRenderProblem() {
    if (!mathCurrentProblem) return;
    const problemEl = document.getElementById('mathProblem');
    if (problemEl) {
        problemEl.textContent = mathCurrentProblem.num1 + ' ' + mathCurrentProblem.operation + ' ' + mathCurrentProblem.num2 + ' = ?';
        problemEl.className = 'math-problem';
    }
    const optionsEl = document.getElementById('mathOptions');
    if (optionsEl) {
        optionsEl.innerHTML = '';
        mathCurrentProblem.options.forEach(function(opt, i) {
            const btn = document.createElement('button');
            btn.className = 'math-option-btn';
            btn.textContent = opt;
            btn.setAttribute('onclick', 'mathAnswer(' + i + ')');
            optionsEl.appendChild(btn);
        });
    }
}

// ★ به‌روزرسانی اطلاعات (مرحله، جمع برداشت، پاداش مرحله بعد)
function mathUpdateInfo() {
    const stageEl = document.getElementById('mathStage');
    const rewardEl = document.getElementById('mathReward');
    const stageRewardEl = document.getElementById('mathStageReward');
    if (stageEl) stageEl.textContent = fmt(mathStage);
    if (rewardEl) rewardEl.textContent = fmt(mathAccumulatedReward);
    const nextStage = mathStage + 1;
    const nextReward = mathGetStageReward(nextStage, mathCurrentBet);
    if (stageRewardEl) stageRewardEl.textContent = '+' + fmt(nextReward);
}

// ★ شروع بازی
function mathStartGame() {
    if (mathGameState !== 'idle') return;
    if (mathCurrentBet < MATH_MIN_BET) {
        mathCurrentBet = MATH_MIN_BET;
        const input = document.getElementById('mathBetInput');
        if (input) input.value = fmt(mathCurrentBet);
    }
    if (balance < mathCurrentBet) {
        toast('موجودی کافی نیست — حداقل ' + fmt(MATH_MIN_BET) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }
    mathGameState = 'playing';
    mathStage = 0;
    mathAccumulatedReward = 0;
    lockMathBetUI();
    const startBtn = document.getElementById('mathStartBtn');
    const cashoutBtn = document.getElementById('mathCashoutBtn');
    const playAgainBtn = document.getElementById('mathPlayAgain');
    const statusEl = document.getElementById('mathStatus');
    const infoEl = document.getElementById('mathResultInfo');
    if (startBtn) startBtn.style.display = 'none';
    if (cashoutBtn) cashoutBtn.style.display = 'none';
    if (playAgainBtn) playAgainBtn.style.display = 'none';
    if (statusEl) {
        statusEl.textContent = 'بازی شروع شد — جواب درست را انتخاب کنید';
        statusEl.className = 'mines-status';
    }
    if (infoEl) infoEl.textContent = '';
    mathNextStage();
    haptic('medium');
}

// ★ مرحله بعد
function mathNextStage() {
    mathStage++;
    mathCurrentProblem = mathGenerateProblem(mathStage);
    mathCurrentProblem.options = mathGenerateOptions(mathCurrentProblem.answer);
    mathRenderProblem();
    mathUpdateInfo();
    const cashoutBtn = document.getElementById('mathCashoutBtn');
    const cashoutAmt = document.getElementById('mathCashoutAmount');
    if (cashoutBtn && mathAccumulatedReward > 0) cashoutBtn.style.display = '';
    if (cashoutAmt) cashoutAmt.textContent = fmt(mathAccumulatedReward);
    const statusEl = document.getElementById('mathStatus');
    if (statusEl) {
        let tierText = '';
        if (mathStage <= 5) tierText = ' (پاداش ۱۰٪)';
        else if (mathStage <= 10) tierText = ' (پاداش ۲۰٪)';
        else tierText = ' (پاداش ۵۰٪)';
        statusEl.innerHTML = '🎯 مرحله ' + fmt(mathStage) + tierText + ' — جواب درست را انتخاب کنید';
        statusEl.className = 'mines-status';
    }
    mathStartTimer(); // ★ شروع شمارش معکوس ۳ ثانیه‌ای
}

// ★ پاسخ کاربر
function mathAnswer(optionIndex) {
    if (mathGameState !== 'playing' || !mathCurrentProblem) return;
    mathStopTimer(); // ★ توقف تایمر هنگام پاسخ
    const selectedAnswer = mathCurrentProblem.options[optionIndex];
    const isCorrect = (selectedAnswer === mathCurrentProblem.answer);
    // ★ نشان دادن جواب درست و غلط
    const buttons = document.querySelectorAll('.math-option-btn');
    buttons.forEach(function(btn, i) {
        btn.disabled = true;
        if (mathCurrentProblem.options[i] === mathCurrentProblem.answer) {
            btn.classList.add('correct');
        } else if (i === optionIndex && !isCorrect) {
            btn.classList.add('wrong');
        }
    });
    const problemEl = document.getElementById('mathProblem');
    if (isCorrect) {
        // ★ جواب درست
        const timerWrap = document.getElementById('mathTimerWrap');
        if (timerWrap) timerWrap.style.display = 'none'; // ★ مخفی کردن تایمر
        const reward = mathGetStageReward(mathStage, mathCurrentBet);
        mathAccumulatedReward += reward;
        if (problemEl) {
            problemEl.classList.add('correct');
            problemEl.textContent = mathCurrentProblem.num1 + ' ' + mathCurrentProblem.operation + ' ' + mathCurrentProblem.num2 + ' = ' + mathCurrentProblem.answer;
        }
        haptic('success');
        mathUpdateInfo();
        const cashoutBtn = document.getElementById('mathCashoutBtn');
        const cashoutAmt = document.getElementById('mathCashoutAmount');
        if (cashoutBtn) cashoutBtn.style.display = '';
        if (cashoutAmt) cashoutAmt.textContent = fmt(mathAccumulatedReward);
        const statusEl = document.getElementById('mathStatus');
        if (statusEl) {
            statusEl.innerHTML = '✅ درست! +' + fmt(reward) + ' استارز — مرحله بعد...';
            statusEl.className = 'mines-status win';
        }
        // ★ مرحله بعد بعد از ۱ ثانیه
        setTimeout(function() {
            if (mathGameState === 'playing') {
                mathNextStage();
            }
        }, 1000);
    } else {
        // ★ جواب غلط — پایان بازی
        if (problemEl) {
            problemEl.classList.add('wrong');
            problemEl.textContent = mathCurrentProblem.num1 + ' ' + mathCurrentProblem.operation + ' ' + mathCurrentProblem.num2 + ' = ' + mathCurrentProblem.answer;
        }
        haptic('error');
        mathGameOver(false);
    }
}

// ★ پایان بازی (برد یا باخت)
function mathGameOver(isWin, reason) {
    mathStopTimer();
    const timerWrap = document.getElementById('mathTimerWrap');
    if (timerWrap) timerWrap.style.display = 'none';
    mathGameState = 'ended';
    const startBtn = document.getElementById('mathStartBtn');
    const cashoutBtn = document.getElementById('mathCashoutBtn');
    const playAgainBtn = document.getElementById('mathPlayAgain');
    const statusEl = document.getElementById('mathStatus');
    const infoEl = document.getElementById('mathResultInfo');
    const betAmount = mathCurrentBet;
    if (cashoutBtn) cashoutBtn.style.display = 'none';
    if (isWin) {
        // ★ برداشت موفق
        const totalReward = mathAccumulatedReward;
        if (statusEl) {
            statusEl.innerHTML = '🎉 برداشت موفق! <span class="sub">+' + fmt(totalReward) + ' استارز سود در مرحله ' + fmt(mathStage) + '</span>';
            statusEl.className = 'mines-status win';
        }
        if (infoEl) {
            infoEl.innerHTML = 'در مرحله ' + fmt(mathStage) + ' برداشتید — سود خالص: <b>+' + fmt(totalReward) + '</b> استارز';
        }
        sendResult('win', betAmount, totalReward, mathStage);
        balance += totalReward;
        updateBalance();
        flashBal('win');
        haptic('success');
        mathHistory.unshift({ r: 'win', stage: mathStage, reward: totalReward, bet: betAmount });
    } else {
        // ★ باخت — جواب غلط یا زمان تمام شد
        const isTimeout = (reason === 'timeout');
        if (statusEl) {
            statusEl.innerHTML = isTimeout
                ? '⏰ زمان تمام شد! <span class="sub">-' + fmt(betAmount) + ' استارز</span>'
                : '💔 باخت! جواب غلط <span class="sub">-' + fmt(betAmount) + ' استارز</span>';
            statusEl.className = 'mines-status loss';
        }
        if (infoEl) {
            infoEl.innerHTML = isTimeout
                ? 'مرحله ' + fmt(mathStage) + ' — زمان به پایان رسید.'
                : 'مرحله ' + fmt(mathStage) + ' — شرط از دست رفت.';
        }
        sendResult('loss', betAmount, 0, 0);
        balance = Math.max(0, balance - betAmount);
        updateBalance();
        flashBal('lose');
        haptic('error');
        mathHistory.unshift({ r: 'loss', stage: mathStage, reward: 0, bet: betAmount });
    }
    if (mathHistory.length > 15) mathHistory.pop();
    mathRenderHistory();
    if (playAgainBtn) playAgainBtn.style.display = '';
    if (startBtn) startBtn.style.display = 'none';
    unlockMathBetUI();
}

// ★ برداشت (Cash Out)
function mathCashOut() {
    if (mathGameState !== 'playing') return;
    if (mathAccumulatedReward <= 0) {
        toast('هنوز مرحله‌ای کامل نکرده‌اید', 'err');
        haptic('error');
        return;
    }
    mathGameOver(true);
}

// ★ ریست بازی
function mathResetGame() {
    mathStopTimer();
    const timerWrapHide = document.getElementById('mathTimerWrap');
    if (timerWrapHide) timerWrapHide.style.display = 'none';
    mathGameState = 'idle';
    mathStage = 0;
    mathAccumulatedReward = 0;
    mathCurrentProblem = null;
    const startBtn = document.getElementById('mathStartBtn');
    const cashoutBtn = document.getElementById('mathCashoutBtn');
    const playAgainBtn = document.getElementById('mathPlayAgain');
    const statusEl = document.getElementById('mathStatus');
    const infoEl = document.getElementById('mathResultInfo');
    const problemEl = document.getElementById('mathProblem');
    const optionsEl = document.getElementById('mathOptions');
    if (startBtn) startBtn.style.display = '';
    if (cashoutBtn) cashoutBtn.style.display = 'none';
    if (playAgainBtn) playAgainBtn.style.display = 'none';
    if (statusEl) {
        statusEl.textContent = t('start_mining', 'برای شروع، دکمه زیر را بزن');
        statusEl.className = 'mines-status';
    }
    if (infoEl) infoEl.textContent = '';
    if (problemEl) {
        problemEl.textContent = '؟';
        problemEl.className = 'math-problem idle';
    }
    if (optionsEl) {
        optionsEl.innerHTML =
            '<button class="math-option-btn" disabled>—</button>' +
            '<button class="math-option-btn" disabled>—</button>' +
            '<button class="math-option-btn" disabled>—</button>';
    }
    unlockMathBetUI();
    if (balance > 0 && mathCurrentBet > balance) {
        mathCurrentBet = Math.max(MATH_MIN_BET, balance);
        const input = document.getElementById('mathBetInput');
        if (input) input.value = fmt(mathCurrentBet);
    }
    mathUpdateInfo();
    mathRenderHistory();
}

// ★ رندر تاریخچه
function mathRenderHistory() {
    const row = document.getElementById('mathHistory');
    if (!row) return;
    row.innerHTML = '';
    if (mathHistory.length === 0) {
        const empty = document.createElement('span');
        empty.className = 'rps-hist-chip';
        empty.style.opacity = '0.5';
        empty.textContent = 'هنوز بازی‌ای انجام نشده';
        row.appendChild(empty);
        return;
    }
    mathHistory.forEach(function(h) {
        const chip = document.createElement('span');
        chip.className = 'rps-hist-chip ' + (h.r === 'win' ? 'w' : 'l');
        const icon = h.r === 'win' ? 'fa-check' : 'fa-times';
        const sign = h.r === 'win' ? ('+' + fmt(h.reward)) : 'باخت';
        chip.innerHTML = '<i class="fas ' + icon + '"></i> مرحله ' + fmt(h.stage) + ' — ' + sign;
        row.appendChild(chip);
    });
}

// ★ راه‌اندازی event listener ورودی شرط
(function initMathBetInput() {
    function setup() {
        const input = document.getElementById('mathBetInput');
        if (!input) { setTimeout(setup, 100); return; }
        input.addEventListener('input', function() {
            if (mathGameState !== 'idle') return;
            mathCurrentBet = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (mathGameState !== 'idle') return;
            if (mathCurrentBet < MATH_MIN_BET) mathCurrentBet = MATH_MIN_BET;
            if (balance > 0 && mathCurrentBet > balance) mathCurrentBet = balance;
            if (mathCurrentBet < MATH_MIN_BET) mathCurrentBet = MATH_MIN_BET;
            this.value = fmt(mathCurrentBet);
        });
        mathResetGame();
    }
    setup();
})();

// ================================================================
//  ★★★ بازی گرم یا سرد چندنفره (Hot or Cold Multiplayer) ★★★
//  همه کاربران یک مسابقه را می‌بینند
//  کاربر تیم گرم یا سرد را انتخاب می‌کند و شرط می‌گذارد
//  توپ ۵ ثانیه حرکت می‌کند و هر جا متوقف شود (بر اساس نسبت شرط‌ها) تیم برنده مشخص می‌شود
//  کل شرط‌های تیم بازنده بین برندگان تیم برنده به نسبت شرط تقسیم می‌شود
//
//  ★ بهینه‌سازی‌ها:
//    - polling تطبیقی (1500ms idle/countdown, 1000ms playing, 1500ms finished)
//    - throttle rendering
//    - cleanup کامل هنگام خروج از صفحه
//    - abort stale requests
// ================================================================
const HC_MIN_BET = 1;
const HC_POLL_INTERVAL = 1500;       // polling هر ۱.۵ ثانیه
const HC_DURATION = 7000;             // مدت حرکت توپ (ms) — باید با HOTCOLD_PLAYING_SEC برابر باشد
const HC_BALL_SPEED = 22;             // سرعت توپ (پیکسل/فریم)
const HC_BALL_RADIUS = 11;            // شعاع توپ
const HC_TRAIL_INTERVAL = 3;          // هر چند فریم یک رد بساز
const HC_MAX_TRAILS = 8;              // حداکثر رد همزمان

let hcCurrentBet = 1;
let hcPollTimer = null;
let hcAnimRaf = 0;
let hcAbortController = null;
let hcPollInFlight = false;
let hcPlayers = [];
let hcCurrentStatus = 'idle';
let hcCurrentMatchId = 0;
let hcMyBet = 0;
let hcMyTeam = '';
let hcMyProfit = 0;
let hcWinnerTeam = '';
let hcResultProcessed = false;
let hcPrevStatus = '';
let hcLastBounce = 0;
let hcTrailCounter = 0;
let hcTrails = [];
let hcRenderedMatchId = 0;
let _hcPlayersSig = '';
let hcPlayingStartTs = 0;  // زمان شروع playing محلی (برای انیمیشن توپ)

// ★ راه‌اندازی بازی هنگام ورود به صفحه
function hcInit() {
    if (hcPollTimer) { clearInterval(hcPollTimer); hcPollTimer = null; }
    if (hcAnimRaf) { cancelAnimationFrame(hcAnimRaf); hcAnimRaf = 0; }
    if (hcAbortController) { try { hcAbortController.abort(); } catch(e) {} hcAbortController = null; }
    hcCurrentStatus = 'idle';
    hcPrevStatus = '';
    hcMyBet = 0;
    hcMyTeam = '';
    hcMyProfit = 0;
    hcWinnerTeam = '';
    hcResultProcessed = false;
    hcPlayers = [];
    hcRenderedMatchId = 0;
    _hcPlayersSig = '';
    // ریست UI
    const arena = document.getElementById('hcArena');
    if (arena) arena.classList.remove('done', 'shake');
    const ball = document.getElementById('hcBall');
    if (ball) {
        ball.style.transition = 'none';
        ball.style.transform = 'translate3d(110px, 110px, 0)';
    }
    const overlay = document.getElementById('hcOverlay');
    if (overlay) overlay.classList.remove('show', 'win', 'loss');
    const hot = document.getElementById('hcPickHot');
    const cold = document.getElementById('hcPickCold');
    if (hot) { hot.classList.remove('selected'); hot.disabled = false; }
    if (cold) { cold.classList.remove('selected'); cold.disabled = false; }
    const tagHot = document.getElementById('hcPickTagHot');
    const tagCold = document.getElementById('hcPickTagCold');
    if (tagHot) tagHot.classList.remove('show');
    if (tagCold) tagCold.classList.remove('show');
    hcUnlockBetUI();
    if (balance > 0 && hcCurrentBet > balance) {
        hcCurrentBet = Math.max(HC_MIN_BET, balance);
        const input = document.getElementById('hcBetInput');
        if (input) input.value = fmt(hcCurrentBet);
    }
    // شروع polling
    hcPollState();
    hcPollTimer = setInterval(hcPollState, HC_POLL_INTERVAL);
    // بارگذاری تاریخچه
    hcLoadHistory();
}

// ★ توقف polling هنگام خروج از صفحه
function hcStop() {
    if (hcPollTimer) { clearInterval(hcPollTimer); hcPollTimer = null; }
    if (hcAnimRaf) { cancelAnimationFrame(hcAnimRaf); hcAnimRaf = 0; }
    if (hcAbortController) { try { hcAbortController.abort(); } catch(e) {} hcAbortController = null; }
    // پاکسازی رد توپ‌ها
    hcTrails.forEach(t => { if (t.parentNode) t.parentNode.removeChild(t); });
    hcTrails = [];
}

// ★ مدیریت مبلغ شرط
function setHcBet(a) {
    a = Math.max(HC_MIN_BET, a);
    hcCurrentBet = Math.min(a, balance > 0 ? balance : a);
    if (hcCurrentBet < HC_MIN_BET) hcCurrentBet = HC_MIN_BET;
    const input = document.getElementById('hcBetInput');
    if (input) input.value = fmt(hcCurrentBet);
    haptic('light');
}
function halfHcBet() { setHcBet(Math.max(hcCurrentBet / 2, HC_MIN_BET)); }
function doubleHcBet() { setHcBet(hcCurrentBet * 2); }

// ★ قفل/باز کردن UI
function hcLockBetUI() {
    const input = document.getElementById('hcBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#hcQuickRow .qbtn, #hcHdRow .hdbtn').forEach(b => b.classList.add('locked'));
    const hot = document.getElementById('hcPickHot');
    const cold = document.getElementById('hcPickCold');
    if (hot) hot.disabled = true;
    if (cold) cold.disabled = true;
}
function hcUnlockBetUI() {
    const input = document.getElementById('hcBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#hcQuickRow .qbtn, #hcHdRow .hdbtn').forEach(b => b.classList.remove('locked'));
    const hot = document.getElementById('hcPickHot');
    const cold = document.getElementById('hcPickCold');
    if (hot) hot.disabled = false;
    if (cold) cold.disabled = false;
}

// ★ پیوستن به مسابقه با تیم انتخاب‌شده
async function hcJoinMatch(team) {
    if (hcCurrentStatus !== 'countdown' && hcCurrentStatus !== 'idle') {
        toast('مسابقه در حال انجام است — صبر کنید', 'err');
        haptic('error');
        return;
    }
    if (hcCurrentBet < HC_MIN_BET) {
        hcCurrentBet = HC_MIN_BET;
        const input = document.getElementById('hcBetInput');
        if (input) input.value = fmt(hcCurrentBet);
    }
    if (balance < hcCurrentBet) {
        toast('موجودی کافی نیست — حداقل ' + fmt(HC_MIN_BET) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }
    haptic('medium');
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('wager', String(hcCurrentBet));
        fd.append('team', team);
        const res = await fetch(API_URL + '?action=hotcold_join', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            toast('شرط ثبت شد — تیم ' + (team === 'hot' ? '🔥 گرم' : '❄️ سرد'), 'suc');
            haptic('success');
            hcPollState();
        } else {
            const errMap = {
                'invalid_bet': 'حداقل شرط ' + fmt(data.min_bet || HC_MIN_BET) + ' استارز است',
                'insufficient_balance': 'موجودی کافی نیست',
                'match_in_progress': 'مسابقه در حال انجام است — صبر کنید',
                'blocked': 'حساب شما مسدود شده است',
                'account_suspended': 'حساب شما به‌دلیل فعالیت مشکوک مسدود شده است',
                'rate_limited': 'نرخ بازی شما بیش از حد مجاز است — کمی صبر کنید',
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
        }
    } catch (e) {
        console.warn('hotcold_join error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ★ افزایش شرط (در countdown)
async function hcRaiseBet() {
    if (hcCurrentStatus !== 'countdown') return;
    if (balance < hcCurrentBet) {
        toast('موجودی کافی نیست', 'err');
        haptic('error');
        return;
    }
    haptic('medium');
    // ★ کاربر قبلاً شرط گذاشته — با همان تیم قبلی افزایش می‌دهیم
    const team = hcMyTeam || 'hot';
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('wager', String(hcCurrentBet));
        fd.append('team', team);
        const res = await fetch(API_URL + '?action=hotcold_join', { method: 'POST', body: fd });
        const data = await res.json();
        if (data.ok) {
            toast('شرط افزایش یافت', 'suc');
            haptic('success');
            hcPollState();
        } else {
            const errMap = {
                'insufficient_balance': 'موجودی کافی نیست',
                'match_in_progress': 'مسابقه شروع شده — نمی‌توان افزایش داد',
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
        }
    } catch (e) {
        console.warn('hcRaiseBet error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ★ polling وضعیت مسابقه
async function hcPollState() {
    if (hcPollInFlight) return;
    hcPollInFlight = true;
    if (hcAbortController) { try { hcAbortController.abort(); } catch(e) {} }
    hcAbortController = new AbortController();
    try {
        const fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        const res = await fetch(API_URL + '?action=hotcold_state', {
            method: 'POST',
            body: fd,
            signal: hcAbortController.signal
        });
        const data = await res.json();
        if (!data.ok) return;

        const prevStatus = hcCurrentStatus;
        const prevMatchId = hcCurrentMatchId;
        hcCurrentStatus = data.status;
        hcCurrentMatchId = data.match_id || 0;
        hcPlayers = data.players || [];
        hcMyBet = data.my_bet || 0;
        hcMyTeam = data.my_team || '';
        hcWinnerTeam = data.winner_team || '';
        hcMyProfit = data.my_profit || 0;

        // ★ تشخیص شروع دور جدید
        if (prevMatchId !== 0 && hcCurrentMatchId !== 0 && prevMatchId !== hcCurrentMatchId) {
            hcResultProcessed = false;
            hcWinnerTeam = '';
            hcMyProfit = 0;
            // ★ ریست مختصات نرمالایز توپ
            hcBallNormX = 0.5; hcBallNormY = 0.5;
            hcBallNormVX = 0; hcBallNormVY = 0;
            hcBallFinalNormX = 0.5;
            if (hcAnimRaf) { cancelAnimationFrame(hcAnimRaf); hcAnimRaf = 0; }
            // پاکسازی رد توپ‌ها
            hcTrails.forEach(t => { if (t.parentNode) t.parentNode.removeChild(t); });
            hcTrails = [];
        }

        // ★ رفرش موجودی هنگام پایان مسابقه
        if (hcCurrentStatus === 'finished' && prevStatus === 'playing') {
            refreshBalance();
        }

        // ★ رندر بازیکنان
        hcRenderPlayers();
        // ★ آپدیت عرض نواحی گرم و سرد بر اساس نسبت شرط‌ها (مثل بازی آرنا)
        const hotPool = data.hot_pool || 0;
        const coldPool = data.cold_pool || 0;
        const totalPot = hotPool + coldPool;
        const hotRatio = totalPot > 0 ? hotPool / totalPot : 0.5;
        const hotZoneEl = document.querySelector('.hc-zone.hot');
        const coldZoneEl = document.querySelector('.hc-zone.cold');
        if (hotZoneEl) hotZoneEl.style.width = (hotRatio * 100) + '%';
        if (coldZoneEl) coldZoneEl.style.width = ((1 - hotRatio) * 100) + '%';
        // ★ آپدیت نمایش درصد نواحی
        const hotShareEl = document.getElementById('hcHotShare');
        const coldShareEl = document.getElementById('hcColdShare');
        if (hotShareEl) hotShareEl.textContent = Math.round(hotRatio * 100) + '%';
        if (coldShareEl) coldShareEl.textContent = Math.round((1 - hotRatio) * 100) + '%';
        // ★ آپدیت ضرایب (نسبت استخر بازنده به استخر برنده)
        const hotPayout = document.getElementById('hcHotPayout');
        const coldPayout = document.getElementById('hcColdPayout');
        if (hotPayout) {
            if (hotPool > 0 && coldPool > 0) {
                hotPayout.textContent = '+' + (coldPool / hotPool).toFixed(2) + '×';
            } else {
                hotPayout.textContent = '—';
            }
        }
        if (coldPayout) {
            if (hotPool > 0 && coldPool > 0) {
                coldPayout.textContent = '+' + (hotPool / coldPool).toFixed(2) + '×';
            } else {
                coldPayout.textContent = '—';
            }
        }

        // ★ مدیریت هر وضعیت
        if (hcCurrentStatus === 'idle') {
            hcUnlockBetUI();
            const hot = document.getElementById('hcPickHot');
            const cold = document.getElementById('hcPickCold');
            if (hot) { hot.classList.remove('selected'); hot.disabled = false; }
            if (cold) { cold.classList.remove('selected'); cold.disabled = false; }
            const tagHot = document.getElementById('hcPickTagHot');
            const tagCold = document.getElementById('hcPickTagCold');
            if (tagHot) tagHot.classList.remove('show');
            if (tagCold) tagCold.classList.remove('show');
            const raiseBtn = document.getElementById('hcRaiseBtn');
            if (raiseBtn) raiseBtn.style.display = 'none';
            const payoutCard = document.getElementById('hcPayoutCard');
            if (payoutCard) payoutCard.style.display = 'none';
            const arena = document.getElementById('hcArena');
            if (arena) arena.classList.remove('done', 'shake');
            const ball = document.getElementById('hcBall');
            if (ball) { ball.style.display = 'none'; ball.style.transform = 'translate3d(110px, 110px, 0)'; }
            const overlay = document.getElementById('hcOverlay');
            if (overlay) overlay.classList.remove('show', 'win', 'loss');
            // ★ ریست عرض نواحی به ۵۰/۵۰ در حالت idle
            const hotZoneReset = document.querySelector('.hc-zone.hot');
            const coldZoneReset = document.querySelector('.hc-zone.cold');
            if (hotZoneReset) hotZoneReset.style.width = '50%';
            if (coldZoneReset) coldZoneReset.style.width = '50%';
            const hotShareReset = document.getElementById('hcHotShare');
            const coldShareReset = document.getElementById('hcColdShare');
            if (hotShareReset) hotShareReset.textContent = '50%';
            if (coldShareReset) coldShareReset.textContent = '50%';
            hcSetStatus(t('hotcold_select_team', 'تیم را انتخاب کن و شرط بگذار'), '');
            if (hcAnimRaf) { cancelAnimationFrame(hcAnimRaf); hcAnimRaf = 0; }
        }
        else if (hcCurrentStatus === 'countdown') {
            hcUnlockBetUI();
            if (hcAnimRaf) { cancelAnimationFrame(hcAnimRaf); hcAnimRaf = 0; }
            const arena = document.getElementById('hcArena');
            if (arena) arena.classList.remove('done', 'shake');
            const ball = document.getElementById('hcBall');
            if (ball) ball.style.display = 'none';
            const overlay = document.getElementById('hcOverlay');
            if (overlay) overlay.classList.remove('show', 'win', 'loss');
            // ★ انتخاب تیم کاربر را نشان بده
            const hot = document.getElementById('hcPickHot');
            const cold = document.getElementById('hcPickCold');
            if (hot) { hot.disabled = (hcMyBet > 0); hot.classList.toggle('selected', hcMyTeam === 'hot'); }
            if (cold) { cold.disabled = (hcMyBet > 0); cold.classList.toggle('selected', hcMyTeam === 'cold'); }
            const tagHot = document.getElementById('hcPickTagHot');
            const tagCold = document.getElementById('hcPickTagCold');
            if (tagHot) tagHot.classList.toggle('show', hcMyTeam === 'hot');
            if (tagCold) tagCold.classList.toggle('show', hcMyTeam === 'cold');
            // ★ دکمه افزایش شرط
            const raiseBtn = document.getElementById('hcRaiseBtn');
            if (raiseBtn) raiseBtn.style.display = (hcMyBet > 0) ? '' : 'none';
            const payoutCard = document.getElementById('hcPayoutCard');
            if (payoutCard) payoutCard.style.display = 'none';
            // ★ نمایش وضعیت
            const totalPot = (data.hot_pool || 0) + (data.cold_pool || 0);
            hcSetStatus(
                t('hotcold_countdown', 'شمارش معکوس') + ': ' + (data.countdown_left || 0) +
                ' — ' + t('hotcold_pot', 'جایزه کل') + ': ' + fmt(totalPot) +
                ' — ' + (hcPlayers.length) + ' ' + t('hotcold_players', 'بازیکن'),
                'countdown'
            );
        }
        else if (hcCurrentStatus === 'playing') {
            hcLockBetUI();
            const raiseBtn = document.getElementById('hcRaiseBtn');
            if (raiseBtn) raiseBtn.style.display = 'none';
            const hot = document.getElementById('hcPickHot');
            const cold = document.getElementById('hcPickCold');
            if (hot) hot.disabled = true;
            if (cold) cold.disabled = true;
            // ★ شروع انیمیشن توپ اگر تازه وارد playing شده
            //   ball_final_x از سرور دریافت می‌شود (در زمان شروع playing از پیش محاسبه شده)
            //   این باعث می‌شود همه کلاینت‌ها توپ را به یک مقصد نهایی ببینند
            if (prevStatus !== 'playing') {
                hcStartBallAnimation(data.seed, data.playing_left, data.ball_final_x);
            }
            const totalPot = (data.hot_pool || 0) + (data.cold_pool || 0);
            hcSetStatus(
                t('hotcold_running', 'توپ در حال حرکت...') + ' — ' +
                t('hotcold_pot', 'جایزه کل') + ': ' + fmt(totalPot),
                'running'
            );
        }
        else if (hcCurrentStatus === 'finished') {
            // ★ پایان مسابقه — توقف توپ و اعلام فوری برنده
            //   دیگر از تاخیر setTimeout استفاده نمی‌کنیم — برنده بلافاصله اعلام می‌شود
            //   توپ در موقعیت نهایی سرور قرار می‌گیرد (بدون انیمیشن CSS)
            if (prevStatus !== 'finished' && !hcResultProcessed) {
                hcResultProcessed = true;
                hcStopBallAnimation();
                // ★ توپ را بلافاصله در موقعیت نهایی سرور قرار بده (بدون تاخیر)
                hcFinalizeBallPosition(data.ball_final_x);
                // ★ اعلام فوری برنده (بدون setTimeout)
                hcAnnounceWinner();
            }
            // ★ رفرش موجودی هنگام ورود به حالت finished
            if (prevStatus !== 'finished' && hcPrevStatus !== 'finished') {
                refreshBalance();
            }
        }

        hcPrevStatus = hcCurrentStatus;
    } catch (e) {
        if (e && e.name === 'AbortError') return;
        console.warn('HC poll error:', e);
    } finally {
        hcPollInFlight = false;
    }
}

// ★★★ متغیرهای فیزیک نرمالایز (0-1) — مثل نمونه حرفه‌ای ★★★
//   توپ از مرکز شروع می‌کند، با سرعت ثابت می‌چرخد، با انرژی کامل برخورد می‌کند
let hcBallNormX = 0.5;
let hcBallNormY = 0.5;
let hcBallNormVX = 0;
let hcBallNormVY = 0;
let hcBallFinalNormX = 0.5;
let hcBallPullStartX = 0.5; // موقعیت توپ هنگام شروع فاز کشش
let hcBallPullStartY = 0.5;
const HC_BALL_NORM_RADIUS = 0.04;
const HC_BALL_NORM_SPEED = 0.018; // سرعت ثابت (مثل نمونه — بدون کاهش)

// ★ شروع انیمیشن توپ — مثل نمونه حرفه‌ای
//   توپ از مرکز شروع می‌کند، با زاویه تصادفی (seed) حرکت می‌کند
//   سرعت ثابت است (بدون اصطکاک) و برخورد با انرژی کامل است
function hcStartBallAnimation(seed, playingLeft, ballFinalXPct) {
    const elapsedServer = (HC_DURATION / 1000) - (playingLeft || 0);
    hcPlayingStartTs = performance.now() - elapsedServer * 1000;
    hcBallFinalNormX = (ballFinalXPct && ballFinalXPct > 0) ? (ballFinalXPct / 100) : 0.5;
    // ★ توپ از مرکز شروع می‌کند (مثل نمونه)
    hcBallNormX = 0.5;
    hcBallNormY = 0.5;
    // ★ زاویه تصادفی بر اساس seed (یکسان برای همه کلاینت‌ها)
    const angle = ((seed * 7919) % 360) / 360 * Math.PI * 2;
    // ★ سرعت ثابت — بدون کاهش (مثل نمونه)
    hcBallNormVX = Math.cos(angle) * HC_BALL_NORM_SPEED;
    hcBallNormVY = Math.sin(angle) * HC_BALL_NORM_SPEED;
    hcLastBounce = 0;
    hcTrailCounter = 0;
    const ball = document.getElementById('hcBall');
    if (ball) {
        ball.style.display = 'block';
        ball.style.transition = 'none';
    }
    const arena = document.getElementById('hcArena');
    if (arena) arena.classList.remove('done');
    if (hcAnimRaf) cancelAnimationFrame(hcAnimRaf);
    hcAnimRaf = requestAnimationFrame(hcBallLoop);
}

// ★ حلقه انیمیشن توپ — سرعت ثابت، برخورد با انرژی کامل (مثل نمونه)
//   در ۵۰۰ms آخر، توپ به‌آرامی به موقعیت نهایی سرور منتقل می‌شود
function hcBallLoop(now) {
    if (hcCurrentStatus !== 'playing') { hcAnimRaf = 0; return; }
    const arenaEl = document.getElementById('hcArena');
    if (!arenaEl) { hcAnimRaf = 0; return; }
    const rect = arenaEl.getBoundingClientRect();
    const W = rect.width;
    const H = rect.height;
    const elapsed = now - hcPlayingStartTs;
    const progress = Math.min(1, elapsed / HC_DURATION);
    // ★ در ۵۰۰ms آخر (progress > ~0.93)، توپ به‌آرامی به موقعیت نهایی منتقل می‌شود
    //   این تضمین می‌کند که همه کلاینت‌ها توپ را در همان نقطه می‌بینند
    const pullStart = 0.93; // ۹۳٪ زمان = ۵۰۰ms قبل از پایان
    if (progress > pullStart) {
        const pullProgress = (progress - pullStart) / (1 - pullStart); // 0 تا 1
        // ★ ذخیره موقعیت اولیه فاز کشش (یک بار)
        if (pullProgress < 0.02) {
            hcBallPullStartX = hcBallNormX;
            hcBallPullStartY = hcBallNormY;
        }
        // ★ دراپ انتقال نرم (ease-out) به موقعیت نهایی
        const ease = 1 - Math.pow(1 - pullProgress, 3);
        hcBallNormX = hcBallPullStartX + (hcBallFinalNormX - hcBallPullStartX) * ease;
        hcBallNormY = hcBallPullStartY + (0.5 - hcBallPullStartY) * ease; // Y به وسط
    } else {
        // ★ فیزیک عادی — سرعت ثابت، بدون اصطکاک (مثل نمونه)
        hcBallNormX += hcBallNormVX;
        hcBallNormY += hcBallNormVY;
        // ★ برخورد با انرژی کامل (بدون کاهش — مثل نمونه)
        let bounced = false;
        if (hcBallNormX - HC_BALL_NORM_RADIUS < 0) {
            hcBallNormX = HC_BALL_NORM_RADIUS;
            hcBallNormVX = Math.abs(hcBallNormVX); // انرژی کامل
            bounced = true;
        } else if (hcBallNormX + HC_BALL_NORM_RADIUS > 1) {
            hcBallNormX = 1 - HC_BALL_NORM_RADIUS;
            hcBallNormVX = -Math.abs(hcBallNormVX); // انرژی کامل
            bounced = true;
        }
        if (hcBallNormY - HC_BALL_NORM_RADIUS < 0) {
            hcBallNormY = HC_BALL_NORM_RADIUS;
            hcBallNormVY = Math.abs(hcBallNormVY); // انرژی کامل
            bounced = true;
        } else if (hcBallNormY + HC_BALL_NORM_RADIUS > 1) {
            hcBallNormY = 1 - HC_BALL_NORM_RADIUS;
            hcBallNormVY = -Math.abs(hcBallNormVY); // انرژی کامل
            bounced = true;
        }
        // ★ لرزش آرنا هنگام برخورد (throttle)
        if (bounced && (now - hcLastBounce) > 80) {
            hcLastBounce = now;
            const arena = document.getElementById('hcArena');
            if (arena) {
                arena.classList.remove('shake');
                void arena.offsetWidth;
                arena.classList.add('shake');
                setTimeout(() => arena.classList.remove('shake'), 120);
            }
            haptic('light');
        }
    }
    // ★ رد توپ
    hcTrailCounter++;
    if (hcTrailCounter >= HC_TRAIL_INTERVAL) {
        hcTrailCounter = 0;
        hcSpawnTrail();
    }
    // ★ تبدیل نرمالایز به پیکسل و آپدیت DOM
    const ball = document.getElementById('hcBall');
    if (ball) {
        const pxX = hcBallNormX * W - HC_BALL_RADIUS;
        const pxY = hcBallNormY * H - HC_BALL_RADIUS;
        ball.style.transform = 'translate3d(' + pxX + 'px, ' + pxY + 'px, 0)';
    }
    // ★ توقف وقتی زمان تمام شد
    if (elapsed >= HC_DURATION) {
        hcStopBallAnimation();
        return;
    }
    hcAnimRaf = requestAnimationFrame(hcBallLoop);
}

// ★ توقف انیمیشن توپ
function hcStopBallAnimation() {
    if (hcAnimRaf) { cancelAnimationFrame(hcAnimRaf); hcAnimRaf = 0; }
}

// ★ تعیین محل نهایی توپ بر اساس موقعیت سرور
//   ★ توپ بلافاصله در موقعیت نهایی سرور قرار می‌گیرد (بدون انیمیشن CSS)
//   این باعث می‌شود همه کلاینت‌ها دقیقاً همان موقعیت را ببینند
function hcFinalizeBallPosition(ballFinalXPct) {
    const arenaEl = document.getElementById('hcArena');
    if (!arenaEl) return;
    const rect = arenaEl.getBoundingClientRect();
    const W = rect.width;
    const H = rect.height;
    // ★ استفاده از موقعیت توپ از سرور (درصد 0-100) — یکسان برای همه
    if (ballFinalXPct && ballFinalXPct > 0) {
        hcBallNormX = ballFinalXPct / 100;
    } else {
        // Fallback: اگر سرور موقعیت نفرستاد، بر اساس تیم برنده
        if (hcWinnerTeam === 'hot') {
            hcBallNormX = Math.random() * 0.4 + 0.05;
        } else {
            hcBallNormX = 0.6 + Math.random() * 0.35;
        }
    }
    // ★ موقعیت Y به وسط ارتفاع
    hcBallNormY = 0.5;
    // ★ تبدیل به پیکسل و قرار دادن توپ (بدون transition — بلافاصله)
    const ball = document.getElementById('hcBall');
    if (ball) {
        const bx = hcBallNormX * W - HC_BALL_RADIUS;
        const by = hcBallNormY * H - HC_BALL_RADIUS;
        ball.style.setProperty('--bx', bx + 'px');
        ball.style.setProperty('--by', by + 'px');
        ball.style.transition = 'none';
        ball.style.display = 'block';
        ball.style.transform = 'translate3d(' + bx + 'px, ' + by + 'px, 0)';
    }
    const arena = document.getElementById('hcArena');
    if (arena) arena.classList.add('done');
}

// ★ ساخت رد توپ — استفاده از مختصات نرمالایز
function hcSpawnTrail() {
    const arena = document.getElementById('hcArena');
    if (!arena) return;
    const rect = arena.getBoundingClientRect();
    const W = rect.width;
    const H = rect.height;
    if (hcTrails.length >= HC_MAX_TRAILS) {
        const old = hcTrails.shift();
        if (old && old.parentNode) old.parentNode.removeChild(old);
    }
    const trail = document.createElement('div');
    trail.className = 'hc-trail';
    // ★ تبدیل نرمالایز به پیکسل برای رد توپ
    const pxX = hcBallNormX * W - 6;
    const pxY = hcBallNormY * H - 6;
    trail.style.transform = 'translate3d(' + pxX + 'px, ' + pxY + 'px, 0)';
    trail.style.opacity = '0.6';
    arena.appendChild(trail);
    hcTrails.push(trail);
    setTimeout(() => {
        trail.style.opacity = '0';
        setTimeout(() => {
            if (trail.parentNode) trail.parentNode.removeChild(trail);
            const idx = hcTrails.indexOf(trail);
            if (idx >= 0) hcTrails.splice(idx, 1);
        }, 800);
    }, 50);
}

// ★ اعلام برنده
function hcAnnounceWinner() {
    const overlay = document.getElementById('hcOverlay');
    const statusEl = document.getElementById('hcStatus');
    const payoutCard = document.getElementById('hcPayoutCard');
    const payoutLabel = document.getElementById('hcPayoutLabel');
    const payoutVal = document.getElementById('hcPayoutVal');
    const arena = document.getElementById('hcArena');
    if (arena) arena.classList.add('done');
    const ball = document.getElementById('hcBall');
    if (ball) ball.style.display = 'block';

    if (hcMyBet > 0) {
        if (hcMyTeam === hcWinnerTeam) {
            const profit = hcMyProfit || 0;
            hcSetStatus('🎉 ' + t('you_won', 'شما برنده شدید!') + ' +' + fmt(profit) + ' ' + t('unit_points', 'استارز'), 'win');
            flashBal('win');
            haptic('success');
            if (payoutCard) payoutCard.style.display = '';
            if (payoutLabel) payoutLabel.textContent = t('profit', 'سود') + ' — ' + (hcWinnerTeam === 'hot' ? '🔥 گرم' : '❄️ سرد');
            if (payoutVal) { payoutVal.textContent = '+' + fmt(profit) + ' ' + t('unit_points', 'استارز'); payoutVal.style.color = ''; }
            if (overlay) {
                overlay.classList.add('show', 'win');
                const ovT = document.getElementById('hcOvTitle');
                const ovS = document.getElementById('hcOvSub');
                if (ovT) ovT.textContent = '🎉 ' + t('win_msg', 'شما بردید!');
                if (ovS) ovS.textContent = '+' + fmt(profit) + ' استارز';
            }
        } else {
            hcSetStatus('💔 ' + t('you_lost_arena', 'باختید') + ' — ' + (hcWinnerTeam === 'hot' ? '🔥 گرم' : '❄️ سرد') + ' ' + t('win', 'برد'), 'loss');
            flashBal('lose');
            haptic('error');
            if (payoutCard) payoutCard.style.display = '';
            if (payoutLabel) payoutLabel.textContent = t('loss', 'باخت');
            if (payoutVal) { payoutVal.textContent = '-' + fmt(hcMyBet) + ' ' + t('unit_points', 'استارز'); payoutVal.style.color = 'var(--danger-2)'; }
            if (overlay) {
                overlay.classList.add('show', 'loss');
                const ovT = document.getElementById('hcOvTitle');
                const ovS = document.getElementById('hcOvSub');
                if (ovT) ovT.textContent = '💔 ' + t('loss_msg', 'شما باختید');
                if (ovS) ovS.textContent = '-' + fmt(hcMyBet) + ' استارز';
            }
        }
    } else {
        // کاربر شرط نگذاشته — فقط نمایش برنده
        hcSetStatus((hcWinnerTeam === 'hot' ? '🔥 گرم' : '❄️ سرد') + ' ' + t('win', 'برد') + ' — ' + t('hotcold_new_round', 'دور جدید به‌زودی شروع می‌شود'), 'waiting');
        if (payoutCard) payoutCard.style.display = 'none';
        if (overlay) {
            overlay.classList.add('show');
            const ovT = document.getElementById('hcOvTitle');
            const ovS = document.getElementById('hcOvSub');
            if (ovT) ovT.textContent = hcWinnerTeam === 'hot' ? '🔥 گرم' : '❄️ سرد';
            if (ovS) ovS.textContent = t('win', 'برد');
        }
    }
    // رفرش موجودی
    refreshBalance();
    // بارگذاری مجدد تاریخچه پس از پایان مسابقه
    setTimeout(function() { hcLoadHistory(); }, 1500);
    // آپدیت لیست بازیکنان
    hcRenderPlayers();
}

// ★ تنظیم متن وضعیت
function hcSetStatus(text, type) {
    const el = document.getElementById('hcStatus');
    if (!el) return;
    el.textContent = text;
    el.className = 'hc-status' + (type ? ' ' + type : '');
}

// ★ رندر لیست بازیکنان
function hcRenderPlayers() {
    const listEl = document.getElementById('hcPlayersList');
    const badgeEl = document.getElementById('hcPlayerCountBadge');
    if (!listEl) return;
    // ★ ساخت امضا برای تشخیص تغییر
    let sig = hcPlayers.length + '|';
    for (let i = 0; i < hcPlayers.length; i++) {
        const p = hcPlayers[i];
        sig += p.telegram_id + ':' + p.bet + ':' + p.team + ':' + (p.show_photo || 0) + ':' + (p.photo_url || '') + '|';
    }
    if (sig === _hcPlayersSig) {
        if (badgeEl) badgeEl.textContent = fmt(hcPlayers.length) + ' ' + t('hotcold_players', 'بازیکن');
        return;
    }
    _hcPlayersSig = sig;
    if (!hcPlayers.length) {
        listEl.innerHTML = '<div class="empty-state" style="padding:16px 10px"><i class="fas fa-user"></i><p style="font-size:12px">' + t('no_players_yet', 'هنوز بازیکنی وارد نشده') + '</p></div>';
        if (badgeEl) badgeEl.textContent = '۰';
        return;
    }
    // ★ مرتب‌سازی بر اساس مبلغ شرط نزولی
    const sortedPlayers = hcPlayers.slice().sort(function(a, b) { return b.bet - a.bet; });
    const frag = document.createDocumentFragment();
    sortedPlayers.forEach(function(p, i) {
        const item = document.createElement('div');
        let cls = 'arena-player-item';
        if (p.is_me) cls += ' me';
        if (p.team === hcWinnerTeam && hcCurrentStatus === 'finished') cls += ' winner';
        item.className = cls;
        item.style.animationDelay = (i * 0.04) + 's';
        const meTag = p.is_me ? ' (' + t('you', 'شما') + ')' : '';
        const winTag = (p.team === hcWinnerTeam && hcCurrentStatus === 'finished') ? ' 🏆' : '';
        const teamIcon = p.team === 'hot' ? '🔥' : '❄️';
        let avatarInner;
        if (p.show_photo === 1 && p.photo_url) {
            avatarInner = '<img src="' + escapeHtml(p.photo_url) + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="" onerror="this.style.display=\'none\';this.parentNode.textContent=\'' + escapeHtml((p.name || '?').slice(0, 2)).replace(/'/g, "\\'") + '\'">';
        } else {
            avatarInner = escapeHtml((p.name || '?').slice(0, 2));
        }
        const avatarBg = p.team === 'hot' ? 'var(--danger)' : 'var(--accent)';
        item.innerHTML =
            '<div class="arena-player-avatar" style="background:' + avatarBg + '">' + avatarInner + '</div>' +
            '<div class="arena-player-body">' +
                '<div class="arena-player-name">' + teamIcon + ' ' + escapeHtml(p.name) + meTag + winTag + '</div>' +
                '<div class="arena-player-chance">' + (p.team === 'hot' ? '🔥 گرم' : '❄️ سرد') + '</div>' +
            '</div>' +
            '<div class="arena-player-bet">' + fmt(p.bet) + '</div>';
        frag.appendChild(item);
    });
    listEl.innerHTML = '';
    listEl.appendChild(frag);
    if (badgeEl) badgeEl.textContent = fmt(hcPlayers.length) + ' ' + t('hotcold_players', 'بازیکن');
}

// ★ بارگذاری تاریخچه ۱۰ بازی اخیر
async function hcLoadHistory() {
    var listEl = document.getElementById('hcHistoryList');
    if (!listEl) return;
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        var res = await fetch(API_URL + '?action=hotcold_history', { method: 'POST', body: fd });
        var data = await res.json();
        if (!data.ok || !data.history || data.history.length === 0) {
            listEl.innerHTML = '<div class="empty-state" style="padding:16px 10px"><i class="fas fa-inbox"></i><p style="font-size:12px">' + t('no_games_yet', 'هنوز بازی‌ای انجام نشده') + '</p></div>';
            return;
        }
        listEl.innerHTML = '';
        data.history.forEach(function(h, i) {
            var item = document.createElement('div');
            var cls = 'arena-player-item';
            if (h.my_bet > 0) cls += ' me';
            if (h.my_won) cls += ' winner';
            item.className = cls;
            item.style.animationDelay = (i * 0.04) + 's';
            var myResultText = '';
            var myResultColor = 'var(--muted)';
            if (h.status === 'cancelled') {
                myResultText = t('hotcold_hist_cancelled', 'لغو شد');
                myResultColor = 'var(--danger-2)';
            } else if (h.my_bet === 0) {
                myResultText = t('hotcold_hist_no_part', 'شرط نگذاشتید');
            } else if (h.my_won) {
                myResultText = '+' + fmt(h.my_profit) + ' (' + t('hotcold_hist_you_won', 'بردید') + ')';
                myResultColor = 'var(--success)';
            } else {
                myResultText = '-' + fmt(h.my_bet) + ' (' + t('hotcold_hist_you_lost', 'باختید') + ')';
                myResultColor = 'var(--danger-2)';
            }
            var winnerText = h.winner_team === 'hot' ? '🔥 گرم' : '❄️ سرد';
            var avatar = h.winner_team === 'hot' ? '🔥' : '❄️';
            item.innerHTML =
                '<div class="arena-player-avatar" style="background:' + (h.winner_team === 'hot' ? 'var(--danger)' : 'var(--accent)') + ';font-size:16px">' + avatar + '</div>' +
                '<div class="arena-player-body">' +
                    '<div class="arena-player-name">' + t('hotcold_hist_round', 'دور') + ' ' + fmt(h.round_num) + ' — ' + winnerText + '</div>' +
                    '<div class="arena-player-chance">' + t('hotcold_hist_pot', 'جایزه') + ': ' + fmt(h.total_pot) + ' | ' + fmt(h.players_count) + ' ' + t('hotcold_hist_players', 'بازیکن') + '</div>' +
                '</div>' +
                '<div class="arena-player-bet" style="color:' + myResultColor + '">' + myResultText + '</div>';
            listEl.appendChild(item);
        });
    } catch (e) {
        console.warn('HC history error:', e);
        listEl.innerHTML = '<div class="empty-state" style="padding:16px 10px"><i class="fas fa-wifi"></i><p style="font-size:12px">' + t('no_connection', 'اتصال برقرار نیست') + '</p></div>';
    }
}

// ★ راه‌اندازی event listener ورودی شرط
(function initHcBetInput() {
    function setup() {
        const input = document.getElementById('hcBetInput');
        if (!input) { setTimeout(setup, 100); return; }
        input.addEventListener('input', function() {
            hcCurrentBet = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (hcCurrentBet < HC_MIN_BET) hcCurrentBet = HC_MIN_BET;
            if (balance > 0 && hcCurrentBet > balance) hcCurrentBet = balance;
            if (hcCurrentBet < HC_MIN_BET) hcCurrentBet = HC_MIN_BET;
            this.value = fmt(hcCurrentBet);
        });
        input.value = fmt(hcCurrentBet);
    }
    setup();
})();
// ================================================================
//  ★★★ بازی آرنا (Arena Wheel) — گردونه شرطی چندنفره ★★★
//  هر بازیکن سهمی از گردونه متناسب با شرطش دارد
//  گردونه می‌چرخد و برنده کل جایزه (مجموع شرط همه) را می‌برد
// ================================================================
const ARENA_W = 900, ARENA_H = 900;
const ARENA_MIN_BET = 1;
const ARENA_COLORS = ['#376fe0','#f06460','#a45bd0','#d49b35','#28a7a0','#c45a85','#238765','#82943c'];
const ARENA_POLL_INTERVAL = 1500;
// ★ چرخش دو مرحله‌ای:
//   مرحله ۱ (playing): چرخش سریع با سرعت ثابت (ARENA_FAST_SPEED دور/ثانیه)
//   مرحله ۲ (finished): کند شدن تدریجی روی سهم برنده (ARENA_DECEL_DURATION ثانیه)
//   برنده از سرور دریافت می‌شود (نه محلی محاسبه) → همیشه روی سهم درست توقف می‌کند
const ARENA_FAST_SPEED = 4.0;     // سرعت چرخش سریع: ~۴ دور در ثانیه (روان‌تر)
const ARENA_DECEL_DURATION = 3000; // مدت کند شدن: ۳ ثانیه (سریع‌تر و روان‌تر)

let arenaBet = 1;
let arenaPollTimer = null;
let arenaAnimRaf = 0;
let arenaPlayers = [];
let arenaRng = Math.random;
let arenaCurrentStatus = 'idle';
let arenaCurrentMatchId = 0;
let arenaCurrentSeed = 0;
let arenaWinnerId = 0;
let arenaWinAngle = 0;        // زاویه برنده از سرور (در ball_final_x ذخیره می‌شود)
let arenaMyBet = 0;
let arenaMyColorIndex = 0;
let arenaMyProfit = 0;       // ★ سود/زیان کاربر (از سرور در finished دریافت می‌شود)
let arenaResultProcessed = false;
let arenaWinnerAnnounced = false;  // ★ آیا برنده اعلام شده؟ (پس از توقف گردونه)
let arenaCanvasEl, arenaCtxEl;
let arenaPrevStatus = '';
let arenaRotation = 0;        // چرخش فعلی گردونه (رادیان)
let arenaSpinStartTs = 0;     // زمان شروع انیمیشن فعلی
let arenaSpinFromRot = 0;     // چرخش در شروع انیمیشن
let arenaSpinToRot = 0;       // چرخش هدف (نهایی)
let arenaSpinTotalRot = 0;    // کل چرخش مورد نیاز در مرحله decel
let arenaSpinMode = 'idle';   // 'idle' | 'fast' | 'decel' | 'done'

arenaCanvasEl = document.getElementById('arenaCanvas');
arenaCtxEl = arenaCanvasEl ? arenaCanvasEl.getContext('2d') : null;

// ===== Seeded PRNG (mulberry32) — برای انیمیشن deterministic =====
function arenaMakeRng(seed) {
    var s = (seed >>> 0) || 1;
    return function() {
        s = (s + 0x6D2B79F5) >>> 0;
        var t = s;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}

// ===== محاسبه سهم‌های گردونه =====
// خروجی: آرایه‌ای از {player, startAngle, span, midAngle}
// زاویه‌ها از بالا (-π/2) در جهت ساعت‌گرد اندازه‌گیری می‌شوند
function arenaGetSlices() {
    var slices = [];
    var total = 0;
    for (var i = 0; i < arenaPlayers.length; i++) total += arenaPlayers[i].bet;
    if (total <= 0) return slices;
    var angle = -Math.PI / 2; // شروع از بالا
    for (var i = 0; i < arenaPlayers.length; i++) {
        var span = Math.PI * 2 * arenaPlayers[i].bet / total;
        slices.push({
            player: arenaPlayers[i],
            startAngle: angle,
            span: span,
            midAngle: angle + span / 2
        });
        angle += span;
    }
    return slices;
}

// ===== رسم گردونه =====
function arenaDraw() {
    if (!arenaCtxEl) return;
    var ctx = arenaCtxEl;
    var W = ARENA_W, H = ARENA_H;
    var cx = W / 2, cy = H / 2;
    var r = Math.min(W, H) / 2 - 55;

    ctx.clearRect(0, 0, W, H);

    // پس‌زمینه
    ctx.fillStyle = '#1b2829';
    ctx.fillRect(0, 0, W, H);

    if (arenaPlayers.length === 0) {
        ctx.fillStyle = '#ffffffcc';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.font = 'bold 36px Vazirmatn';
        ctx.fillText(t('arena_waiting', 'برای شروع، شرط را تنظیم و دکمه زیر را بزن'), cx, cy);
        // حلقه خالی
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.strokeStyle = '#d9ad5255';
        ctx.lineWidth = 8;
        ctx.stroke();
        return;
    }

    var slices = arenaGetSlices();
    if (slices.length === 0) return;

    // رسم سهم‌های گردونه (با چرخش)
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(arenaRotation);

    for (var i = 0; i < slices.length; i++) {
        var s = slices[i];
        // سهم (پای)
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.arc(0, 0, r, s.startAngle, s.startAngle + s.span);
        ctx.closePath();
        ctx.fillStyle = s.player.color;
        ctx.fill();
        ctx.strokeStyle = '#0d1419';
        ctx.lineWidth = 4;
        ctx.stroke();

        // برچسب‌ها (آواتار + مبلغ شرط)
        if (s.span > 0.10) {
            ctx.save();
            ctx.rotate(s.midAngle);
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillStyle = '#fff';
            ctx.shadowColor = 'rgba(0,0,0,0.7)';
            ctx.shadowBlur = 6;
            // آواتار بازیکن (دو حرف اول نام)
            if (s.span > 0.35) {
                ctx.font = 'bold 30px Vazirmatn';
                ctx.fillText(s.player.avatar, r * 0.72, 0);
            }
            // مبلغ شرط
            ctx.font = 'bold 24px Vazirmatn';
            ctx.fillText(fmt(s.player.bet), r * 0.45, 0);
            ctx.restore();
        }
    }
    ctx.restore();

    // حلقه طلایی بیرونی
    ctx.beginPath();
    ctx.arc(cx, cy, r + 10, 0, Math.PI * 2);
    ctx.strokeStyle = '#d9ad52';
    ctx.lineWidth = 14;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.strokeStyle = '#ffffff33';
    ctx.lineWidth = 3;
    ctx.stroke();

    // نقاط تزئینی روی لبه
    for (var i = 0; i < 24; i++) {
        var a = i * Math.PI * 2 / 24;
        ctx.beginPath();
        ctx.arc(cx + Math.cos(a) * (r - 3), cy + Math.sin(a) * (r - 3), 5, 0, Math.PI * 2);
        ctx.fillStyle = '#fff';
        ctx.fill();
    }

    // هاب مرکزی
    ctx.beginPath();
    ctx.arc(cx, cy, 58, 0, Math.PI * 2);
    ctx.fillStyle = '#111a27';
    ctx.fill();
    ctx.strokeStyle = '#e8b84f';
    ctx.lineWidth = 5;
    ctx.stroke();

    ctx.fillStyle = '#e8b84f';
    ctx.font = 'bold 22px Vazirmatn';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('ARENA', cx, cy);

    // نشانگر (پوینتر) در بالا — ثابت، به سمت پایین اشاره می‌کند
    var ptrTip = r + 5;
    var ptrBase = r + 40;
    ctx.beginPath();
    ctx.moveTo(cx, ptrTip);
    ctx.lineTo(cx - 26, ptrBase);
    ctx.lineTo(cx + 26, ptrBase);
    ctx.closePath();
    ctx.fillStyle = '#ffd166';
    ctx.strokeStyle = '#1a1100';
    ctx.lineWidth = 4;
    ctx.fill();
    ctx.stroke();
    // سایه نشانگر
    ctx.shadowColor = 'rgba(0,0,0,0.4)';
    ctx.shadowBlur = 8;
    ctx.shadowOffsetY = 3;

    // اوورلی برنده (فقط در حالت finished و پس از توقف گردونه)
    if (arenaCurrentStatus === 'finished' && arenaWinnerId && arenaSpinMode === 'done') {
        var winner = null;
        for (var w = 0; w < arenaPlayers.length; w++) {
            if (arenaPlayers[w].telegram_id === arenaWinnerId) { winner = arenaPlayers[w]; break; }
        }
        if (winner) {
            ctx.shadowBlur = 0;
            ctx.shadowOffsetY = 0;
            ctx.fillStyle = 'rgba(7, 16, 17, 0.55)';
            ctx.fillRect(0, 0, W, H);
            ctx.fillStyle = '#fff';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = 'bold 34px Vazirmatn';
            ctx.fillText(t('arena_winner', 'برنده') + ':', cx, cy - 55);
            ctx.font = 'bold 52px Vazirmatn';
            ctx.fillStyle = winner.is_me ? '#00d99b' : '#f4c84a';
            ctx.fillText(winner.name, cx, cy + 10);
            if (winner.is_me) {
                ctx.font = 'bold 26px Vazirmatn';
                ctx.fillStyle = '#00d99b';
                ctx.fillText(t('you_win_arena', 'شما برنده شدید!'), cx, cy + 65);
            } else {
                ctx.font = 'bold 22px Vazirmatn';
                ctx.fillStyle = '#ff6b85';
                ctx.fillText(t('you_lost_arena', 'شما باختید'), cx, cy + 65);
            }
        }
    }
    ctx.shadowBlur = 0;
    ctx.shadowOffsetY = 0;
}

// ===== شروع چرخش سریع (در فاز playing) =====
// گردونه با سرعت ثابت ARENA_FAST_SPEED دور/ثانیه می‌چرخد
// تا زمانی که سرور به finished تغییر کند و برنده را ارسال کند
function arenaStartFastSpin(seed) {
    arenaRng = arenaMakeRng(seed);
    arenaSpinMode = 'fast';
    arenaSpinStartTs = performance.now();
    arenaSpinFromRot = arenaRotation;
    if (arenaAnimRaf) cancelAnimationFrame(arenaAnimRaf);
    arenaAnimate();
}

// ===== کند شدن و توقف روی سهم برنده (هنگام رسیدن به finished) =====
// ★ فلش در یک نقطه رندوم داخل سهم برنده متوقف می‌شود (نه همیشه دقیقاً وسط)
// منطق بازی: گردونه رندوم می‌چرخد، برنده توسط سرور تعیین می‌شود
// هر بازیکن شانس برد متناسب با مبلغ شرطش دارد (سهم بزرگ‌تر = شانس بیشتر)
// فلش در یک نقطه تصادفی داخل سهم برنده متوقف می‌شود — مثل گردونه واقعی
// گاهی وسط، گاهی یکم این‌ورتر، گاهی یکم اون‌ورتر (ولی همیشه داخل سهم برنده)
function arenaDecelToWinner() {
    var slices = arenaGetSlices();
    if (slices.length === 0) {
        arenaDraw();
        return;
    }

    // ★ پیدا کردن سهم برنده (از winner_id سرور)
    var winnerSlice = slices[0];
    for (var i = 0; i < slices.length; i++) {
        if (slices[i].player.telegram_id === arenaWinnerId) {
            winnerSlice = slices[i];
            break;
        }
    }

    // ★ انتخاب یک نقطه رندوم داخل سهم برنده
    // از 15% تا 85% طول سهم استفاده می‌کنیم تا فلش همیشه داخل سهم بمونه
    // و خیلی نزدیک به لبه‌ها (مرز با سهم‌های مجاور) نشه
    // این باعث می‌شه هر بار فلش در جای متفاوتی از سهم برنده بایسته
    var randomFraction = 0.15 + arenaRng() * 0.70; // بین ۰.۱۵ تا ۰.۸۵
    var winnerMid = winnerSlice.startAngle + winnerSlice.span * randomFraction;

    // می‌خواهیم: winnerMid + arenaRotation ≡ -π/2 (mod 2π)
    // (تا نقطه انتخاب‌شده زیر نشانگر بالایی قرار گیرد)
    var targetBase = -Math.PI / 2 - winnerMid;
    var currentMod = ((arenaRotation % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    var targetMod = ((targetBase % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    var delta = targetMod - currentMod;
    if (delta < 0) delta += Math.PI * 2;
    // ★ اضافه کردن ۲-۳ دور کامل برای انتقال نرم از چرخش سریع به توقف
    var extra = 2 + Math.floor(arenaRng() * 2); // ۲-۳ دور اضافه
    arenaSpinFromRot = arenaRotation;
    arenaSpinToRot = arenaRotation + extra * Math.PI * 2 + delta;
    arenaSpinTotalRot = arenaSpinToRot - arenaSpinFromRot;
    arenaSpinStartTs = performance.now();
    arenaSpinMode = 'decel';
    if (arenaAnimRaf) cancelAnimationFrame(arenaAnimRaf);
    arenaAnimate();
}

// ===== حلقه انیمیشن =====
// دو حالت:
//   'fast': چرخش با سرعت ثابت ARENA_FAST_SPEED دور/ثانیه (در فاز playing)
//   'decel': کند شدن تدریجی با ease-out cubic روی سهم برنده (در فاز finished)
function arenaAnimate() {
    var now = performance.now();

    if (arenaSpinMode === 'fast') {
        // چرخش با سرعت ثابت (ARENA_FAST_SPEED دور/ثانیه)
        var t = (now - arenaSpinStartTs) / 1000;
        arenaRotation = arenaSpinFromRot + t * Math.PI * 2 * ARENA_FAST_SPEED;
        arenaDraw();
        // تا زمان رسیدن status به finished ادامه می‌دهیم
        arenaAnimRaf = requestAnimationFrame(arenaAnimate);
    } else if (arenaSpinMode === 'decel') {
        var dt = Math.min(1, (now - arenaSpinStartTs) / ARENA_DECEL_DURATION);
        // ★ ease-out quintic: 1 - (1-t)^5 — کند شدن بسیار نرم و طبیعی
        var ease = 1 - Math.pow(1 - dt, 5);
        arenaRotation = arenaSpinFromRot + arenaSpinTotalRot * ease;
        arenaDraw();
        if (dt >= 1) {
            arenaSpinMode = 'done';
            arenaRotation = arenaSpinToRot;
            arenaDraw();
            arenaAnimRaf = 0;
            // ★ حالا که گردونه متوقف شد، برنده را اعلام کن
            arenaAnnounceWinner();
            return;
        }
        arenaAnimRaf = requestAnimationFrame(arenaAnimate);
    } else {
        arenaAnimRaf = 0;
    }
}

// ===== اعلام برنده (پس از توقف کامل گردونه) =====
// این تابع فقط یک‌بار پس از اتمام انیمیشن decel صدا زده می‌شود
// تا کاربر اول ببیند گردونه کند شده و متوقف شده، بعد نتیجه اعلام شود
function arenaAnnounceWinner() {
    if (arenaWinnerAnnounced) return;  // جلوگیری از اجرای دوگانه
    arenaWinnerAnnounced = true;

    var payoutCard3 = document.getElementById('arenaPayoutCard');
    var payoutLabel = document.getElementById('arenaPayoutLabel');
    var payoutVal = document.getElementById('arenaPayoutVal');
    var againBtn3 = document.getElementById('arenaPlayAgainBtn');

    if (arenaMyBet > 0) {
        if (arenaWinnerId === userId) {
            var profit = arenaMyProfit || 0;
            arenaSetStatus(t('you_win_arena', 'شما برنده شدید!') + ' +' + fmt(profit) + ' ' + t('unit_points', 'استارز') + ' ' + t('profit', 'سود'), 'win');
            flashBal('win');
            haptic('success');
            if (payoutCard3) payoutCard3.style.display = '';
            if (payoutLabel) payoutLabel.textContent = t('profit', 'سود') + ' ' + t('you_won', 'شما برنده شدید!');
            if (payoutVal) { payoutVal.textContent = '+' + fmt(profit) + ' ' + t('unit_points', 'استارز'); payoutVal.style.color = ''; }
        } else {
            arenaSetStatus(t('you_lost_arena', 'باختید') + ' — ' + t('loss', 'باخت'), 'loss');
            flashBal('lose');
            haptic('error');
            if (payoutCard3) payoutCard3.style.display = '';
            if (payoutLabel) payoutLabel.textContent = t('loss', 'باخت');
            if (payoutVal) { payoutVal.textContent = '-' + fmt(arenaMyBet) + ' ' + t('unit_points', 'استارز'); payoutVal.style.color = 'var(--danger-2)'; }
        }
    } else {
        // کاربر شرط نگذاشته — فقط تماشا
        var winnerName = '';
        for (var wn = 0; wn < arenaPlayers.length; wn++) {
            if (arenaPlayers[wn].telegram_id === arenaWinnerId) { winnerName = arenaPlayers[wn].name; break; }
        }
        arenaSetStatus(t('arena_winner', 'برنده') + ': ' + winnerName + ' — ' + t('new_round_soon', 'دور جدید به‌زودی شروع می‌شود'), 'waiting');
        if (payoutCard3) payoutCard3.style.display = 'none';
    }

    if (againBtn3) againBtn3.style.display = 'none';

    // ★ رفرش موجودی
    refreshBalance();
    // ★ بارگذاری مجدد تاریخچه پس از پایان مسابقه
    setTimeout(function() { arenaLoadHistory(); }, 1500);
    // ★ آپدیت لیست بازیکنان برای نمایش برنده
    arenaRenderPlayers();
    // ★ رسم مجدد canvas برای نمایش اوورلی برنده
    arenaDraw();
}

// ===== رندر لیست بازیکنان =====
// ★ بازیکنان بر اساس مبلغ شرط (امتیاز) از بیشتر به کمتر مرتب می‌شوند
function arenaRenderPlayers() {
    var listEl = document.getElementById('arenaPlayersList');
    var badgeEl = document.getElementById('arenaPlayerCountBadge');
    if (!listEl) return;
    if (!arenaPlayers.length) {
        listEl.innerHTML = '<div class="empty-state" style="padding:16px 10px"><i class="fas fa-user"></i><p style="font-size:12px">هنوز بازیکنی وارد نشده</p></div>';
        if (badgeEl) badgeEl.textContent = '۰ بازیکن';
        return;
    }
    var total = 0;
    for (var i = 0; i < arenaPlayers.length; i++) total += arenaPlayers[i].bet;
    // ★ مرتب‌سازی بازیکنان بر اساس مبلغ شرط نزولی (بیشترین شرط اول)
    var sortedPlayers = arenaPlayers.slice().sort(function(a, b) {
        return b.bet - a.bet;
    });
    listEl.innerHTML = '';
    sortedPlayers.forEach(function(p, i) {
        var item = document.createElement('div');
        var cls = 'arena-player-item';
        if (p.is_me) cls += ' me';
        if (p.telegram_id === arenaWinnerId && arenaCurrentStatus === 'finished') cls += ' winner';
        item.className = cls;
        item.style.animationDelay = (i * 0.04) + 's';
        var meTag = p.is_me ? ' (' + t('you', 'شما') + ')' : '';
        var winTag = (p.telegram_id === arenaWinnerId && arenaCurrentStatus === 'finished') ? ' \uD83C\uDFC6' : '';
        // شانس برد = نسبت شرط بازیکن به کل شرط‌ها
        var chance = total > 0 ? (p.bet / total * 100).toFixed(1) : '0.0';
        // ★ آواتار: اگر show_photo روشن است و photo_url موجود، عکس نشون بده؛ در غیر این‌صورت حروف اول نام با رنگ
        var avatarInner;
        if (p.show_photo === 1 && p.photo_url) {
            avatarInner = '<img src="' + escapeHtml(p.photo_url) + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="" onerror="this.style.display=\'none\';this.parentNode.textContent=\'' + escapeHtml(p.avatar || '').replace(/'/g, "\\'") + '\'">';
        } else {
            avatarInner = escapeHtml(p.avatar);
        }
        item.innerHTML =
            '<div class="arena-player-avatar" style="background:' + p.color + '">' + avatarInner + '</div>' +
            '<div class="arena-player-body">' +
                '<div class="arena-player-name">' + escapeHtml(p.name) + meTag + winTag + '</div>' +
                '<div class="arena-player-chance">' + chance + '% ' + t('arena_chance', 'شانس برد') + '</div>' +
            '</div>' +
            '<div class="arena-player-bet">' + fmt(p.bet) + '</div>';
        listEl.appendChild(item);
    });
    if (badgeEl) badgeEl.textContent = fmt(arenaPlayers.length) + ' ' + t('players_count', 'بازیکن');
}

function arenaSetStatus(text, type) {
    var el = document.getElementById('arenaStatus');
    if (!el) return;
    el.textContent = text;
    el.className = 'arena-status' + (type ? ' ' + type : '');
}

// ===== مدیریت مبلغ شرط =====
function arenaSetBet(a) {
    a = Math.max(ARENA_MIN_BET, a);
    arenaBet = Math.min(a, balance > 0 ? balance : a);
    if (arenaBet < ARENA_MIN_BET) arenaBet = ARENA_MIN_BET;
    var input = document.getElementById('arenaBetInput');
    if (input) input.value = fmt(arenaBet);
    haptic('light');
}
function arenaHalfBet() { arenaSetBet(Math.max(arenaBet / 2, ARENA_MIN_BET)); }
function arenaDoubleBet() { arenaSetBet(arenaBet * 2); }

// ===== قفل/باز کردن UI شرط =====
function arenaLockBetUI() {
    var input = document.getElementById('arenaBetInput');
    if (input) { input.classList.add('locked'); input.disabled = true; }
    document.querySelectorAll('#arenaQuickRow .qbtn, #arenaHdRow .hdbtn').forEach(function(b) { b.classList.add('locked'); });
}
function arenaUnlockBetUI() {
    var input = document.getElementById('arenaBetInput');
    if (input) { input.classList.remove('locked'); input.disabled = false; }
    document.querySelectorAll('#arenaQuickRow .qbtn, #arenaHdRow .hdbtn').forEach(function(b) { b.classList.remove('locked'); });
}

// ===== راه‌اندازی و polling =====
function arenaInit() {
    if (arenaPollTimer) clearInterval(arenaPollTimer);
    if (arenaAnimRaf) { cancelAnimationFrame(arenaAnimRaf); arenaAnimRaf = 0; }
    arenaCurrentStatus = 'idle';
    arenaCurrentMatchId = 0;
    arenaWinnerId = 0;
    arenaWinAngle = 0;
    arenaPlayers = [];
    arenaResultProcessed = false;
    arenaWinnerAnnounced = false;  // ★ ریست برای دور بعدی
    arenaMyProfit = 0;
    arenaPrevStatus = '';
    arenaRotation = 0;
    arenaSpinMode = 'idle';
    arenaUnlockBetUI();
    arenaPollState();
    arenaPollTimer = setInterval(arenaPollState, ARENA_POLL_INTERVAL);
    // ★ بارگذاری تاریخچه ۱۰ بازی اخیر
    arenaLoadHistory();
}

// ★ بارگذاری تاریخچه ۱۰ بازی اخیر آرنا از سرور
async function arenaLoadHistory() {
    var listEl = document.getElementById('arenaHistoryList');
    if (!listEl) return;
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        var res = await fetch(API_URL + '?action=arena_history', { method: 'POST', body: fd });
        var data = await res.json();
        if (!data.ok || !data.history || data.history.length === 0) {
            listEl.innerHTML = '<div class="empty-state" style="padding:16px 10px"><i class="fas fa-inbox"></i><p style="font-size:12px">' + t('no_games_yet', 'هنوز بازی‌ای انجام نشده') + '</p></div>';
            return;
        }
        listEl.innerHTML = '';
        data.history.forEach(function(h, i) {
            var item = document.createElement('div');
            var cls = 'arena-player-item';
            if (h.my_participated) cls += ' me';
            if (h.my_won) cls += ' winner';
            item.className = cls;
            item.style.animationDelay = (i * 0.04) + 's';
            // ★ تعیین متن نتیجه کاربر
            var myResultText = '';
            var myResultColor = 'var(--muted)';
            if (h.status === 'cancelled') {
                myResultText = t('arena_hist_cancelled', 'لغو شد');
                myResultColor = 'var(--danger-2)';
            } else if (!h.my_participated) {
                myResultText = t('arena_hist_no_part', 'شرط نگذاشتید');
            } else if (h.my_won) {
                myResultText = '+' + fmt(h.my_profit) + ' (' + t('arena_hist_you_won', 'بردید') + ')';
                myResultColor = 'var(--success)';
            } else {
                myResultText = '-' + fmt(h.my_bet) + ' (' + t('arena_hist_you_lost', 'باختید') + ')';
                myResultColor = 'var(--danger-2)';
            }
            var winnerName = h.winner_name || ('User ' + h.winner_id);
            var winTag = h.my_won ? ' \uD83C\uDFC6' : '';
            var avatar = (winnerName || '?').slice(0, 2);
            // ★ آواتار برنده: اگر show_photo روشن است و winner_photo موجود، عکس نشون بده
            var histAvatarBg = h.my_won ? 'var(--success)' : 'var(--accent)';
            var avatarInner;
            if (h.winner_show_photo === 1 && h.winner_photo) {
                avatarInner = '<img src="' + escapeHtml(h.winner_photo) + '" style="width:100%;height:100%;border-radius:50%;object-fit:cover" alt="" onerror="this.style.display=\'none\';this.parentNode.style.background=\'' + histAvatarBg + '\';this.parentNode.textContent=\'' + escapeHtml(avatar).replace(/'/g, "\\'") + '\'">';
            } else {
                avatarInner = escapeHtml(avatar);
            }
            item.innerHTML =
                '<div class="arena-player-avatar" style="background:' + histAvatarBg + '">' + avatarInner + '</div>' +
                '<div class="arena-player-body">' +
                    '<div class="arena-player-name">' + t('arena_hist_round', 'دور') + ' ' + fmt(h.round_num) + ' — ' + escapeHtml(winnerName) + winTag + '</div>' +
                    '<div class="arena-player-chance">' + t('arena_hist_pot', 'جایزه') + ': ' + fmt(h.total_pot) + ' | ' + fmt(h.players_count) + ' ' + t('arena_hist_players', 'بازیکن') + '</div>' +
                '</div>' +
                '<div class="arena-player-bet" style="color:' + myResultColor + '">' + myResultText + '</div>';
            listEl.appendChild(item);
        });
    } catch (e) {
        console.warn('Arena history error:', e);
        listEl.innerHTML = '<div class="empty-state" style="padding:16px 10px"><i class="fas fa-wifi"></i><p style="font-size:12px">' + t('no_connection', 'اتصال برقرار نیست') + '</p></div>';
    }
}

// ===== polling وضعیت مسابقه از سرور =====
async function arenaPollState() {
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        var res = await fetch(API_URL + '?action=arena_state', { method: 'POST', body: fd });
        var data = await res.json();
        if (!data.ok) return;

        var prevStatus = arenaCurrentStatus;
        var prevMatchId = arenaCurrentMatchId;
        arenaCurrentStatus = data.status;
        arenaCurrentMatchId = data.match_id || 0;
        arenaCurrentSeed = data.seed || 0;
        arenaWinnerId = data.winner_id || 0;
        arenaWinAngle = (typeof data.ball_final_x === 'number') ? data.ball_final_x : 0;
        arenaMyBet = data.my_bet || 0;
        arenaMyColorIndex = data.my_color_index || 0;

        // ★ تشخیص شروع دور جدید: اگر match_id تغییر کرده، تمام وضعیت‌های محلی را ریست کن
        //   این مهم‌ترین بخش است — بدون این، گردونه برای دور دوم دیگر متوقف نمی‌شود
        //   چون arenaResultProcessed از دور قبلی true مانده و decel اجرا نمی‌شود.
        if (prevMatchId !== 0 && arenaCurrentMatchId !== 0 && prevMatchId !== arenaCurrentMatchId) {
            arenaResultProcessed = false;
            arenaWinnerAnnounced = false;  // ★ ریست برای دور جدید
            arenaWinnerId = 0;
            arenaMyProfit = 0;
            arenaRotation = 0;
            arenaSpinMode = 'idle';
            if (arenaAnimRaf) { cancelAnimationFrame(arenaAnimRaf); arenaAnimRaf = 0; }
        }

        // ★ بازسازی بازیکنان
        var needRebuild = (arenaPlayers.length !== data.players.length) || (data.status !== 'playing' && data.status !== 'finished');
        if (data.players.length > 0 && needRebuild) {
            arenaPlayers = data.players.map(function(p, i) {
                return {
                    telegram_id: p.telegram_id,
                    name: p.name,
                    bet: p.bet,
                    color: ARENA_COLORS[p.color_index % ARENA_COLORS.length],
                    avatar: (p.name || '?').slice(0, 2),
                    is_me: p.is_me,
                    // ★ فیلدهای عکس پروفایل برای نمایش در آواتار
                    show_photo: p.show_photo !== undefined ? p.show_photo : 1,
                    photo_url: p.photo_url || ''
                };
            });
            arenaRenderPlayers();
        } else if (data.players.length > 0) {
            // فقط آپدیت شرط‌ها (در countdown ممکن است شرط افزایش یابد)
            var changed = false;
            for (var i = 0; i < arenaPlayers.length && i < data.players.length; i++) {
                if (arenaPlayers[i].bet !== data.players[i].bet) {
                    arenaPlayers[i].bet = data.players[i].bet;
                    changed = true;
                }
            }
            if (changed) {
                arenaRenderPlayers();
            }
        }

        // ★ مدیریت هر وضعیت
        if (data.status === 'idle') {
            // هیچ مسابقه‌ای نیست — ریست کامل وضعیت برای دور بعدی
            arenaUnlockBetUI();
            var startBtn = document.getElementById('arenaStartBtn');
            var raiseBtn = document.getElementById('arenaRaiseBtn');
            var againBtn = document.getElementById('arenaPlayAgainBtn');
            var payoutCard = document.getElementById('arenaPayoutCard');
            if (startBtn) startBtn.style.display = '';
            if (raiseBtn) raiseBtn.style.display = 'none';
            if (againBtn) againBtn.style.display = 'none';
            if (payoutCard) payoutCard.style.display = 'none';
            arenaPlayers = [];
            arenaRotation = 0;
            arenaSpinMode = 'idle';
            arenaResultProcessed = false;  // ★ ریست برای دور بعدی
            arenaWinnerAnnounced = false;  // ★ ریست برای دور بعدی
            arenaWinnerId = 0;
            arenaMyProfit = 0;
            if (arenaAnimRaf) { cancelAnimationFrame(arenaAnimRaf); arenaAnimRaf = 0; }
            arenaDraw();
            arenaSetStatus(t('arena_waiting', 'برای شروع، شرط را تنظیم و دکمه زیر را بزن'), '');
        }
        else if (data.status === 'countdown') {
            // شمارش معکوس — می‌توان شرط گذاشت یا افزایش داد
            arenaUnlockBetUI();
            // توقف انیمیشن اگر در حال اجرا بود
            if (arenaSpinMode === 'fast' || arenaSpinMode === 'decel') {
                if (arenaAnimRaf) { cancelAnimationFrame(arenaAnimRaf); arenaAnimRaf = 0; }
                arenaSpinMode = 'idle';
            }
            var startBtn2 = document.getElementById('arenaStartBtn');
            var raiseBtn2 = document.getElementById('arenaRaiseBtn');
            var againBtn2 = document.getElementById('arenaPlayAgainBtn');
            var payoutCard2 = document.getElementById('arenaPayoutCard');
            if (arenaMyBet > 0) {
                // قبلاً شرط گذاشته — فقط دکمه افزایش
                if (startBtn2) startBtn2.style.display = 'none';
                if (raiseBtn2) raiseBtn2.style.display = '';
                var raiseAmtEl = document.getElementById('arenaRaiseAmt');
                if (raiseAmtEl) raiseAmtEl.textContent = fmt(ARENA_MIN_BET);
            } else {
                // هنوز شرط نگذاشته — دکمه شروع
                if (startBtn2) startBtn2.style.display = '';
                if (raiseBtn2) raiseBtn2.style.display = 'none';
            }
            if (againBtn2) againBtn2.style.display = 'none';
            if (payoutCard2) payoutCard2.style.display = 'none';

            var total = 0;
            for (var j = 0; j < arenaPlayers.length; j++) total += arenaPlayers[j].bet;
            arenaSetStatus(t('arena_countdown', 'شمارش معکوس') + ': ' + (data.countdown_left || 0) + ' — ' + t('players_this_round', 'بازیکنان') + ': ' + fmt(arenaPlayers.length) + ' — ' + t('arena_pot', 'جایزه') + ': ' + fmt(total) + ' ' + t('unit_points', 'استارز'), 'countdown');
            arenaDraw();
        }
        else if (data.status === 'playing') {
            // ★ گردونه در حال چرخش سریع (فاز playing)
            arenaLockBetUI();
            var startBtn3 = document.getElementById('arenaStartBtn');
            var raiseBtn3 = document.getElementById('arenaRaiseBtn');
            if (startBtn3) startBtn3.style.display = 'none';
            if (raiseBtn3) raiseBtn3.style.display = 'none';

            // شروع چرخش سریع اگر تازه وارد playing شده
            if (prevStatus !== 'playing' || arenaSpinMode === 'idle') {
                arenaStartFastSpin(data.seed);
            }
            var secLeft = data.playing_left || 0;
            var total2 = 0;
            for (var k = 0; k < arenaPlayers.length; k++) total2 += arenaPlayers[k].bet;
            arenaSetStatus(t('arena_running', 'گردونه در حال چرخش...') + ' ' + secLeft + ' — ' + t('arena_pot', 'جایزه') + ': ' + fmt(total2), 'running');
        }
        else if (data.status === 'finished') {
            // ★ پایان مسابقه — سرور برنده را تعیین کرده (winner_id)
            //   حالا گردونه باید کند شود و روی سهم برنده توقف کند

            // ذخیره سود/زیان کاربر برای استفاده بعد از توقف گردونه
            if (data.my_profit !== undefined) {
                arenaMyProfit = data.my_profit || 0;
            }

            // ★ شروع انیمیشن کند شدن (فقط یک‌بار، وقتی از playing به finished می‌رسد)
            //   از winner_id سرور استفاده می‌کند → همیشه روی سهم درست توقف می‌کند
            if (prevStatus !== 'finished' && !arenaResultProcessed) {
                arenaResultProcessed = true;
                if (arenaAnimRaf) { cancelAnimationFrame(arenaAnimRaf); arenaAnimRaf = 0; }
                // شروع انیمیشن کند شدن و توقف روی سهم برنده
                arenaDecelToWinner();
                // ★ هنوز برنده را اعلام نکن — فقط پیام انتقالی نشان بده
                var totalPot = 0;
                for (var tp = 0; tp < arenaPlayers.length; tp++) totalPot += arenaPlayers[tp].bet;
                arenaSetStatus(t('arena_running', 'گردونه در حال توقف...') + ' — ' + t('arena_pot', 'جایزه') + ': ' + fmt(totalPot), 'running');
                // مخفی کردن کارت جایزه تا گردونه متوقف شود
                var payoutCardHide = document.getElementById('arenaPayoutCard');
                if (payoutCardHide) payoutCardHide.style.display = 'none';
            }

            // ★ اگر گردونه قبلاً متوقف شده اما برنده هنوز اعلام نشده → حالا اعلام کن
            if (arenaSpinMode === 'done' && !arenaWinnerAnnounced) {
                arenaAnnounceWinner();
            }
        }
    } catch (e) {
        console.warn('Arena poll error:', e);
    }
}

// ===== پیوستن به مسابقه =====
async function arenaJoinMatch() {
    var input = document.getElementById('arenaBetInput');
    if (input) arenaBet = Math.max(1, parseN(input.value));
    if (arenaBet < ARENA_MIN_BET) {
        arenaBet = ARENA_MIN_BET;
        if (input) input.value = fmt(arenaBet);
        toast('حداقل شرط ' + fmt(ARENA_MIN_BET) + ' استارز است', 'err');
        haptic('error');
        return;
    }
    if (balance < arenaBet) {
        toast('موجودی کافی نیست — موجودی: ' + fmt(balance), 'err');
        haptic('error');
        return;
    }
    haptic('medium');
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('wager', String(arenaBet));
        var res = await fetch(API_URL + '?action=arena_join', { method: 'POST', body: fd });
        var data = await res.json();
        if (data.ok) {
            toast('شرط شما ثبت شد — منتظر شروع گردونه', 'suc');
            haptic('success');
            // رفرش فوری
            arenaPollState();
        } else {
            var errMap = {
                'invalid_bet': 'حداقل شرط ' + fmt(data.min_bet || ARENA_MIN_BET) + ' استارز است',
                'insufficient_balance': 'موجودی کافی نیست',
                'match_in_progress': 'مسابقه در حال انجام است — صبر کنید',
                'match_full': 'ظرفیت مسابقه پر است',
                'blocked': 'حساب شما مسدود شده است'
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
        }
    } catch (e) {
        console.warn('Arena join error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ===== افزایش شرط =====
async function arenaRaiseBet() {
    var raiseAmount = ARENA_MIN_BET;
    if (balance < raiseAmount) {
        toast('موجودی کافی نیست برای افزایش شرط', 'err');
        haptic('error');
        return;
    }
    arenaBet = arenaBet + raiseAmount;
    haptic('medium');
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('wager', String(raiseAmount));
        var res = await fetch(API_URL + '?action=arena_join', { method: 'POST', body: fd });
        var data = await res.json();
        if (data.ok) {
            haptic('success');
            arenaPollState();
        } else {
            arenaBet = arenaBet - raiseAmount;
            var errMap = {
                'invalid_bet': 'مبلغ نامعتبر',
                'insufficient_balance': 'موجودی کافی نیست',
                'match_in_progress': 'مسابقه شروع شده — نمی‌توان افزایش داد',
                'match_full': 'ظرفیت مسابقه پر است'
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
        }
    } catch (e) {
        arenaBet = arenaBet - raiseAmount;
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ===== ریست (دکمه بازی مجدد) =====
function arenaReset() {
    arenaInit();
}

// ===== راه‌اندازی event listener ورودی شرط =====
(function initArenaBetInput() {
    function setup() {
        var input = document.getElementById('arenaBetInput');
        if (!input) { setTimeout(setup, 200); return; }
        input.addEventListener('input', function() {
            arenaBet = Math.max(1, parseN(this.value));
        });
        input.addEventListener('blur', function() {
            if (arenaBet < ARENA_MIN_BET) arenaBet = ARENA_MIN_BET;
            if (balance > 0 && arenaBet > balance) arenaBet = balance;
            if (arenaBet < ARENA_MIN_BET) arenaBet = ARENA_MIN_BET;
            this.value = fmt(arenaBet);
        });
        input.value = fmt(arenaBet);
        if (arenaCanvasEl) arenaDraw();
    }
    setup();
})();

// ================================================================
//  ★★★ سیستم قرعه‌کشی (Lottery) — Frontend ★★★
// ================================================================

let lotteryPollTimer = null;
let lotteryTicketPrice = 1;
let lotteryActiveData = [];
let lotteryMyTicketsData = [];

// ★ راه‌اندازی صفحه قرعه‌کشی
function lotteryInit() {
    if (lotteryPollTimer) { clearInterval(lotteryPollTimer); lotteryPollTimer = null; }
    lotteryLoadData();
    // polling هر ۵ ثانیه برای به‌روزرسانی زمان و وضعیت
    lotteryPollTimer = setInterval(lotteryLoadData, 5000);
}

// ★ بارگذاری فقط بخش خانه (صفحه اصلی) — قرعه‌کشی‌های فعال
async function lotteryLoadHomeList() {
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        var res = await fetch(API_URL + '?action=lottery_list', { method: 'POST', body: fd });
        var data = await res.json();
        if (!data.ok) return;
        lotteryTicketPrice = data.ticket_price || 1;
        lotteryActiveData = data.lotteries || [];
        lotteryRenderHomeList();
    } catch(e) {
        console.warn('Lottery home load error:', e);
    }
}

// ★ رندر لیست قرعه‌کشی‌های فعال در صفحه اصلی (زیر بازی‌ها)
function lotteryRenderHomeList() {
    var listEl = document.getElementById('lotteryHomeList');
    if (!listEl) return;
    if (!lotteryActiveData || lotteryActiveData.length === 0) {
        listEl.innerHTML = '<div class="empty-state" style="padding:20px 10px"><i class="fas fa-inbox"></i><p style="font-size:12px">' + t('lottery_no_active', 'هیچ قرعه‌کشی فعالی وجود ندارد') + '</p></div>';
        return;
    }
    // فقط ۲ قرعه‌کشی اول در صفحه اصلی
    var display = lotteryActiveData.slice(0, 2);
    listEl.innerHTML = '';
    display.forEach(function(lot, i) {
        var card = document.createElement('div');
        card.className = 'lottery-card';
        card.style.animationDelay = (i * 0.06) + 's';
        var soldPct = lot.ticket_count > 0 ? (lot.tickets_sold / lot.ticket_count * 100) : 0;
        var timeText = formatLotteryCountdown(lot.seconds_left);
        var soldOut = lot.tickets_left <= 0;
        card.innerHTML =
            '<div class="lottery-card-header">' +
                '<div class="lottery-card-name">' + escapeHtml(lot.name) + '</div>' +
                '<div class="lottery-card-prize-box">' +
                    '<div class="lottery-card-prize-label">' + t('lottery_prize_label', 'جایزه') + '</div>' +
                    '<div class="lottery-card-prize-value">' + fmt(lot.prize_stars) + '</div>' +
                '</div>' +
            '</div>' +
            '<div class="lottery-card-stats">' +
                '<div class="lottery-stat-box">' +
                    '<div class="lottery-stat-label">' + t('lottery_stat_tickets', 'بلیت') + '</div>' +
                    '<div class="lottery-stat-value">' + lot.tickets_sold + '/' + lot.ticket_count + '</div>' +
                '</div>' +
                '<div class="lottery-stat-box">' +
                    '<div class="lottery-stat-label">' + t('lottery_stat_left', 'باقیمانده') + '</div>' +
                    '<div class="lottery-stat-value warn">' + lot.tickets_left + '</div>' +
                '</div>' +
                '<div class="lottery-stat-box">' +
                    '<div class="lottery-stat-label">' + t('lottery_stat_draws_in', 'قرعه‌کشی تا') + '</div>' +
                    '<div class="lottery-stat-value">' + timeText + '</div>' +
                '</div>' +
            '</div>' +
            '<div class="lottery-progress-bar"><div class="lottery-progress-fill" style="width:' + soldPct + '%"></div></div>' +
            '<button class="lottery-buy-btn' + (soldOut ? ' disabled' : '') + '" onclick="lotteryBuyTicket(' + lot.id + ', \'' + escapeHtml(lot.name).replace(/'/g, "\\'") + '\')">' +
                '<i class="fas fa-ticket"></i> ' + (soldOut ? t('lottery_sold_out', 'بلیت‌ها تمام شده‌اند') : t('lottery_buy_btn_with_price', 'خرید بلیت (۱ استارز)')) +
            '</button>';
        listEl.appendChild(card);
    });
}

// ★ بارگذاری کامل داده‌های قرعه‌کشی (صفحه قرعه‌کشی)
async function lotteryLoadData() {
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        var res = await fetch(API_URL + '?action=lottery_list', { method: 'POST', body: fd });
        var data = await res.json();
        if (!data.ok) return;
        lotteryTicketPrice = data.ticket_price || 1;
        lotteryActiveData = data.lotteries || [];
        lotteryMyTicketsData = data.my_tickets || [];
        lotteryRenderActiveList();
        lotteryRenderMyTickets();
        // به‌روزرسانی نمایش قیمت بلیت
        var priceDisplay = document.getElementById('lotteryTicketPriceDisplay');
        if (priceDisplay) priceDisplay.textContent = fmt(lotteryTicketPrice) + ' ' + t('stars_unit', 'استارز');
        // به‌روزرسانی صفحه اصلی هم
        lotteryRenderHomeList();
    } catch(e) {
        console.warn('Lottery load error:', e);
    }
}

// ★ رندر لیست قرعه‌کشی‌های فعال در صفحه قرعه‌کشی
function lotteryRenderActiveList() {
    var listEl = document.getElementById('lotteryActiveList');
    if (!listEl) return;
    if (!lotteryActiveData || lotteryActiveData.length === 0) {
        listEl.innerHTML = '<div class="empty-state" style="padding:20px 10px"><i class="fas fa-inbox"></i><p style="font-size:12px">' + t('lottery_no_active', 'هیچ قرعه‌کشی فعالی وجود ندارد') + '</p></div>';
        return;
    }
    listEl.innerHTML = '';
    lotteryActiveData.forEach(function(lot, i) {
        var card = document.createElement('div');
        card.className = 'lottery-card';
        card.style.animationDelay = (i * 0.06) + 's';
        var soldPct = lot.ticket_count > 0 ? (lot.tickets_sold / lot.ticket_count * 100) : 0;
        var timeText = formatLotteryCountdown(lot.seconds_left);
        var soldOut = lot.tickets_left <= 0;
        card.innerHTML =
            '<div class="lottery-card-header">' +
                '<div class="lottery-card-name">' + escapeHtml(lot.name) + '</div>' +
                '<div class="lottery-card-prize-box">' +
                    '<div class="lottery-card-prize-label">' + t('lottery_prize_label', 'جایزه') + '</div>' +
                    '<div class="lottery-card-prize-value">' + fmt(lot.prize_stars) + '</div>' +
                '</div>' +
            '</div>' +
            '<div class="lottery-card-stats">' +
                '<div class="lottery-stat-box">' +
                    '<div class="lottery-stat-label">' + t('lottery_stat_tickets', 'بلیت') + '</div>' +
                    '<div class="lottery-stat-value">' + lot.tickets_sold + '/' + lot.ticket_count + '</div>' +
                '</div>' +
                '<div class="lottery-stat-box">' +
                    '<div class="lottery-stat-label">' + t('lottery_stat_left', 'باقیمانده') + '</div>' +
                    '<div class="lottery-stat-value warn">' + lot.tickets_left + '</div>' +
                '</div>' +
                '<div class="lottery-stat-box">' +
                    '<div class="lottery-stat-label">' + t('lottery_stat_draws_in', 'قرعه‌کشی تا') + '</div>' +
                    '<div class="lottery-stat-value">' + timeText + '</div>' +
                '</div>' +
            '</div>' +
            '<div class="lottery-progress-bar"><div class="lottery-progress-fill" style="width:' + soldPct + '%"></div></div>' +
            '<button class="lottery-buy-btn' + (soldOut ? ' disabled' : '') + '" onclick="lotteryBuyTicket(' + lot.id + ', \'' + escapeHtml(lot.name).replace(/'/g, "\\'") + '\')">' +
                '<i class="fas fa-ticket"></i> ' + (soldOut ? t('lottery_sold_out', 'بلیت‌ها تمام شده‌اند') : t('lottery_buy_btn_with_price', 'خرید بلیت (۱ استارز)')) +
            '</button>';
        listEl.appendChild(card);
    });
}

// ★ رندر لیست بلیت‌های من با سه وضعیت
function lotteryRenderMyTickets() {
    var listEl = document.getElementById('lotteryMyTicketsList');
    if (!listEl) return;
    if (!lotteryMyTicketsData || lotteryMyTicketsData.length === 0) {
        listEl.innerHTML = '<div class="empty-state" style="padding:20px 10px"><i class="fas fa-inbox"></i><p style="font-size:12px">' + t('lottery_no_tickets', 'شما هنوز بلیتی نخریده‌اید') + '</p></div>';
        return;
    }
    listEl.innerHTML = '';
    lotteryMyTicketsData.forEach(function(tk, i) {
        var item = document.createElement('div');
        var cls = 'lottery-ticket-item';
        if (tk.status === 'won') cls += ' won';
        else if (tk.status === 'lost') cls += ' lost';
        item.className = cls;
        item.style.animationDelay = (i * 0.05) + 's';

        var statusClass = tk.status === 'waiting' ? 'waiting' : tk.status;
        var statusText;
        if (tk.status === 'waiting') statusText = t('lottery_ticket_status_waiting', 'در انتظار قرعه‌کشی');
        else if (tk.status === 'won') statusText = '🎉 ' + t('lottery_ticket_status_won', 'برنده شده‌اید');
        else if (tk.status === 'lost') statusText = t('lottery_ticket_status_lost', 'برنده نشده‌اید');
        else statusText = t('lottery_ticket_status_cancelled', 'لغوشده');

        var iconClass = tk.status === 'won' ? 'fa-trophy' : (tk.status === 'lost' ? 'fa-circle-xmark' : 'fa-ticket');
        item.innerHTML =
            '<div class="lottery-ticket-icon"><i class="fas ' + iconClass + '"></i></div>' +
            '<div class="lottery-ticket-body">' +
                '<div class="lottery-ticket-name">' + escapeHtml(tk.lottery_name) + '</div>' +
                '<div class="lottery-ticket-number">' + tk.ticket_number + '</div>' +
                '<div class="lottery-ticket-prize">' + t('lottery_prize_label', 'جایزه') + ': ' + fmt(tk.prize_stars) + ' ' + t('stars_unit', 'استارز') + '</div>' +
                '<span class="lottery-ticket-status ' + statusClass + '">' + statusText + '</span>' +
            '</div>';
        listEl.appendChild(item);
    });
}

// ★ خرید بلیت قرعه‌کشی
async function lotteryBuyTicket(lotteryId, lotteryName) {
    if (balance < lotteryTicketPrice) {
        toast('موجودی کافی نیست — حداقل ' + fmt(lotteryTicketPrice) + ' استارز لازم است', 'err');
        haptic('error');
        return;
    }
    haptic('medium');
    try {
        var fd = new FormData();
        fd.append('init_data', initData);
        if (!userId) fd.append('test_id', '123456');
        fd.append('lottery_id', String(lotteryId));
        var res = await fetch(API_URL + '?action=lottery_buy_ticket', { method: 'POST', body: fd });
        var data = await res.json();
        if (data.ok) {
            // نمایش مودال موفقیت با شماره بلیت
            var ticketNum = data.ticket_number;
            var msg = t('lottery_buy_success', 'بلیت شما با موفقیت ثبت شد!') + '\n\n' +
                t('lottery_buy_success_sub', 'شماره بلیت شما') + ': ' + ticketNum + '\n' +
                '🎲 ' + (data.lottery_name || lotteryName);
            showModal({
                title: '🎟 ' + t('lottery_ticket_your_number', 'شماره بلیت شما'),
                text: msg,
                icon: 'suc',
                iconClass: 'fa-ticket',
                okText: 'باشه',
                single: true,
            });
            // به‌روزرسانی موجودی
            if (data.balance !== undefined) {
                balance = parseFloat(data.balance);
                updateBalance();
            } else {
                refreshBalance();
            }
            haptic('success');
            // بارگذاری مجدد داده‌ها
            lotteryLoadData();
        } else {
            var errMap = {
                'lottery_not_found': 'قرعه‌کشی یافت نشد یا پایان یافته',
                'sold_out': 'بلیت‌ها تمام شده‌اند',
                'insufficient_balance': 'موجودی کافی نیست',
                'ticket_generation_failed': 'خطا در تولید شماره بلیت — دوباره تلاش کنید',
                'blocked': 'حساب شما مسدود شده است',
                'account_suspended': 'حساب شما به‌دلیل فعالیت مشکوک مسدود شده است',
                'rate_limited': 'نرخ بازی شما بیش از حد مجاز است — کمی صبر کنید',
            };
            toast(errMap[data.error] || data.error || 'خطا', 'err');
            haptic('error');
        }
    } catch(e) {
        console.warn('Lottery buy error:', e);
        toast('خطا در ارتباط با سرور', 'err');
    }
}

// ★ فرمت زمان شمارش معکوس قرعه‌کشی
function formatLotteryCountdown(seconds) {
    if (seconds <= 0) return '0s';
    var h = Math.floor(seconds / 3600);
    var m = Math.floor((seconds % 3600) / 60);
    var s = seconds % 60;
    if (h > 0) return h + 'h ' + m + 'm';
    if (m > 0) return m + 'm ' + s + 's';
    return s + 's';
}

</script>
</body>
</html>
