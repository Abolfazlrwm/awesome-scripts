
/*
══════════════════════════════════════════════════════════════════════════════════

   ███████╗██╗██╗  ██╗ ██████╗      ████████╗███╗   ███╗████████╗
   ██╔════╝██║██║ ██╔╝██╔═══██╗     ╚══██╔══╝████╗ ████║╚══██╔══╝
   ███████╗██║█████╔╝ ██║   ██║        ██║   ██╔████╔██║   ██║
   ╚════██║██║██╔═██╗ ██║   ██║        ██║   ██║╚██╔╝██║   ██║
   ███████║██║██║  ██╗╚██████╔╝        ██║   ██║ ╚═╝ ██║   ██║
   ╚══════╝╚═╝╚═╝  ╚═╝ ╚═════╝         ╚═╝   ╚═╝     ╚═╝   ╚═╝

══════════════════════════════════════════════════════════════════════════════════

    🔴 Telegram   : https://t.me/Siko_TMT
    🔵 X Page     : https://x.com/Siko_Tmt
    👨‍💻 Contact   : https://t.me/SikoTMT

══════════════════════════════════════════════════════════════════════════════════
*/

const VERSION = '4.2.0';
const CREATOR_TEXT='🔴 𝖩𝗈𝗂𝗇 𝖴𝗌┊➥ https://t.me/Siko_TMT\n\n🔵 𝕏 𝖯𝖺𝗀𝖾┊➥ https://x.com/Siko_Tmt\n\n🧑‍💻 𝖢𝗈𝗇𝗍𝖺𝖼𝗍┊➥ https://t.me/SikoTMT\n\n━━━━━━━━━✦ SIKO TMT ✦━━━━━━━━━';
const TG_API = 'https://api.telegram.org';
const EMOJI_PRESETS = {
  positive: ['👍','❤','🔥','💯','🥰','👏','🎉','🤩'],
  negative: ['👎','🤔','😐','🥴','🍌','🤯','👀','😴'],
  fast: ['❤','🔥','⚡','🤩','💯','🎉']
};
const PRESET_STRATEGIES = [
  {n:'خنده',e:'Laugh',emojis:['🤣','😁','🤡']},
  {n:'لایک',e:'Like',emojis:['❤','👌','👍']},
  {n:'دیسلایک',e:'Dislike',emojis:['👎','🖕','😐']},
  {n:'مثبت',e:'Positive',emojis:['🔥','💯','❤‍🔥','❤','👍']},
  {n:'منفی',e:'Negative',emojis:['👎','🖕','🤮','💩','🤬','😡','😐']},
  {n:'تشکر',e:'Thanks',emojis:['🙏','👌','🫡','😘']},
  {n:'تعجب',e:'Surprise',emojis:['🤯','😱','😨','🤔','🤨']},
  {n:'حنثی',e:'Neutral',emojis:['🗿','🕊','🤷‍♂','🥱','🥴']},
  {n:'ناراحت',e:'Sad',emojis:['💔','😭','😢']},
  {n:'انرژی',e:'Energy',emojis:['🤩','❤‍🔥','🔥','💯','⚡','🍾']},
  {n:'متفرقه',e:'Mixed',emojis:['❤','👍','👎','🔥','🥰','👏','😁','🤔','🤯','😱','🤬','😢','🎉','🤩','🤮','💩','🙏','👌','🕊','🤡','🥱','🥴','😍','🐳','❤‍🔥','🌚','🌭','💯','🤣','⚡','🍌','🏆','💔','🤨','😐','🍓','🍾','💋','🖕','😈','😴','😭','🤓','👻','👨‍💻','👀','🎃','🙈','😇','😨','🤝','✍','🤗','🫡','🎅','🎄','☃','💅','🤪','🗿','🆒','💘','🙉','🦄','😘','💊','🙊','😎','👾','🤷‍♂','🤷','🤷‍♀','😡']}
];
const UNIFIED_CHANCE=0.25;
const ALLOWED_REACTIONS = new Set(['❤','👍','👎','🔥','🥰','👏','😁','🤔','🤯','😱','🤬','😢','🎉','🤩','🤮','💩','🙏','👌','🕊','🤡','🥱','🥴','😍','🐳','❤‍🔥','🌚','🌭','💯','🤣','⚡','🍌','🏆','💔','🤨','😐','🍓','🍾','💋','🖕','😈','😴','😭','🤓','👻','👨‍💻','👀','🎃','🙈','😇','😨','🤝','✍','🤗','🫡','🎅','🎄','☃','💅','🤪','🗿','🆒','💘','🙉','🦄','😘','💊','🙊','😎','👾','🤷‍♂','🤷','🤷‍♀','😡']);
const ERROR_TYPES = { AUTH:'AUTH', RATE_LIMIT:'RATE_LIMIT', PERMISSION:'PERMISSION', INVALID_REQUEST:'INVALID_REQUEST', NOT_FOUND:'NOT_FOUND', NETWORK:'NETWORK', TEMPORARY:'TEMPORARY', UNKNOWN:'UNKNOWN' };
const RETRYABLE_TYPES = new Set(['RATE_LIMIT','NETWORK','TEMPORARY']);
const DEFAULT_LANG = 'fa';
const I18N = {
en: {
'btn.add_soldier':'Add Soldier','btn.add_channel':'Add Channel','btn.deploy_army':'Deploy Army','btn.dashboard':'Dashboard','btn.strategies':'Strategies','btn.health':'Health Monitor','btn.jobs':'Job Monitor','btn.users':'All Users','btn.settings':'System Settings','btn.photo':'Set Menu Photo','btn.join_gate':'Required Channels','btn.refresh':'Refresh','btn.back':'Back','btn.home':'Home','btn.cancel':'Cancel','btn.new_strategy':'New Strategy','btn.my_stats':'My Stats','btn.joined':"I've Joined",'btn.add_required':'Add Channel','btn.sys_pause':'Pause System','btn.sys_resume':'Resume System','btn.maint_start':'Start Maintenance','btn.maint_end':'End Maintenance','btn.mode_public':'Switch to Public','btn.mode_private':'Switch to Private',
'admin.title':'Reaction Army — Command Center','admin.role':'Role','admin.box':'Commander, awaiting orders',
'user.title':'Reaction Army','user.soldiers':'Your Soldiers','user.channels':'Your Channels','user.box':'Ready for action',
'prompt.soldier':'Send the soldier bot token(s) — up to 10, one per line.','prompt.channel':'Forward a message from the target channel, or send its @username.','prompt.name':'Send the strategy name:','prompt.pool':'Send the emojis separated by commas. Add a count after each emoji for exact numbers: 👍2,❤️1,🔥5 (no count = 1).','prompt.photo':'Send a photo to use as the background for your menus, or send /remove to delete the current photo.','prompt.required':'Send the channel @username or chat_id:',
'err.denied':'Access denied.','err.token_format':'Invalid token format. Send /start to cancel.','err.channel':'Channel not detected. Forward a message from the channel or send its @username.','err.name':'Invalid name (1-50 characters required).','err.pool':'Invalid emoji pool. Send emojis separated by commas.','err.private':'This bot is currently in private mode.','err.slow':'Slow down.','err.db':'Database error: ','err.photo':'Please send a photo, or /remove to delete the current one.','err.strat':'Strategy not found.','err.setup_incomplete':'Setup incomplete. Please run /setup first.','err.soldier_failed':'Failed to add soldier.','err.soldier_owned':'This bot is already registered by another user.','err.token_max':'Max 10 tokens per message.','err.token_dup':'Duplicate token in this message.','ok.soldiers_added':'soldier(s) added!','notice.soldier_exists':'already registered — reactivated & re-synced.','err.channel_owned':'This channel is already registered by another user.','err.not_channel':'This chat is not a channel. Only channels are supported.','err.emoji_invalid':'Not a valid Telegram reaction emoji: {list}','err.no_channels':'No channels registered yet. Add a channel first.', 'err.channel_denied':'You are not an admin of this channel. Only channel admins can register it.','err.bot_not_admin':'The master bot is not an admin of this channel yet. Add it as admin first, then try again.',
'ok.soldier':'Soldier added!','ok.channel':'Channel added!','ok.strategy':'Strategy created!','ok.photo_set':'Menu photo set! All menus now render as photo + caption.','ok.photo_removed':'Menu photo removed. Menus are now text-only.','ok.required':'Required channel added.','ok.synced':'System synchronized.','ok.linked':'Strategy linked to channel.','ok.unlinked':'Strategy unlinked from channel.',
'notice.soldier_dead':'Soldier @{username} marked as dead (token revoked).','notice.admin_required':'Make sure the master bot and all soldier bots are admins in the target channel.',
'dash.title':'System Dashboard','dash.soldiers':'Soldiers','dash.active':'Active','dash.dead':'Dead','dash.total':'Total','dash.channels':'Channels','dash.jobs':'Jobs','dash.pending':'Pending','dash.processing':'Processing','dash.completed':'Completed','dash.failed':'Failed','dash.reactions':'Reactions (24h)','dash.rate':'Success rate','dash.latency':'Latency avg/max',
'panel.channels':'Channel Control','panel.strategies':'Strategy Manager','panel.strategies.select':'Select a strategy or create a new one:','panel.strategies.mine':'📋 Your strategies:','panel.strategies.presets':'🎭 Ready patterns — random mix on every post:','strat.random_mode':'🎲 Random mode: every post gets a new random mix based on active soldiers','strat.verify':'Check soldiers (admin status)','strat.none':'None yet — pick a pattern below','panel.health':'Health Monitor','panel.jobs':'Job Monitor','panel.users':'All Users','panel.settings':'System Settings','panel.join':'Required Channels','panel.join.empty':'No required channels configured.','panel.join.note':'The Master bot must be an admin in these channels for membership checks to work.','panel.stats':'My Stats (24h)',
'lbl.name':'Name','lbl.pool':'Pool','lbl.timing':'Timing','lbl.retries':'Retries','lbl.consec':'Consecutive failures','lbl.total2':'Total','lbl.last_error':'Last error','lbl.last_active':'Last active','lbl.mode':'Mode','lbl.paused':'System paused','lbl.maintenance':'Maintenance','lbl.active_soldiers':'Active soldiers','lbl.active_channels':'Active channels','lbl.total_reactions':'Reactions','lbl.successful':'Successful','lbl.channels':'Channels',
'join.required':'To use this bot, first join the following channel(s):','join.after':'After joining, tap the button below.','join.still':'Still need to join:',
'strat.link_hint':'Tap a channel to link/unlink this strategy (one strategy per channel):','strat.linked_other':'🔗 = another strategy is linked and will be replaced',
'status.on':'On','status.off':'Off','status.pending':'Pending','status.processing':'Processing','status.completed':'Completed','status.failed':'Failed',
'mode.private':'Private','mode.public':'Public','word.yes':'Yes','word.no':'No','word.none':'None','word.unknown':'unknown'
},
fa: {
'btn.add_soldier':'افزودن سرباز','btn.add_channel':'افزودن کانال','btn.deploy_army':'استقرار ارتش','btn.dashboard':'داشبورد','btn.strategies':'استراتژی‌ها','btn.health':'وضعیت سلامت','btn.jobs':'مانیتور کارها','btn.users':'همه کاربران','btn.settings':'تنظیمات سیستم','btn.photo':'تنظیم عکس منو','btn.join_gate':'کانال‌های اجباری','btn.refresh':'بروزرسانی','btn.back':'بازگشت','btn.home':'منوی اصلی','btn.cancel':'لغو','btn.new_strategy':'استراتژی جدید','btn.my_stats':'آمار من','btn.joined':'عضو شدم','btn.add_required':'افزودن کانال','btn.sys_pause':'توقف سیستم','btn.sys_resume':'ادامه سیستم','btn.maint_start':'شروع حالت تعمیر','btn.maint_end':'پایان حالت تعمیر','btn.mode_public':'تغییر به حالت عمومی','btn.mode_private':'تغییر به حالت خصوصی',
'admin.title':'Reaction Army — پنل فرماندهی','admin.role':'نقش','admin.box':'فرمانده، آماده دریافت دستور هستم',
'user.title':'Reaction Army','user.soldiers':'سربازان شما','user.channels':'کانال‌های شما','user.box':'آماده عملیات',
'prompt.soldier':'توکن ربات‌های سرباز را بفرستید — تا ۱۰ عدد، هر خط یک توکن.','prompt.channel':'یک پیام از کانال هدف را فوروارد کنید یا یوزرنیم کانال را با @ بفرستید.','prompt.name':'نام استراتژی را بفرستید:','prompt.pool':'ایموجی‌ها را با کاما جدا کنید. می‌توانید تعداد دقیق هر ایموجی را جلویش بنویسید: 👍2,❤️1,🔥5 (بدون عدد = ۱).','prompt.photo':'یک عکس بفرستید تا به عنوان پس‌زمینه همه منوهای شما استفاده شود، یا /remove را بفرستید تا عکس فعلی حذف شود.','prompt.required':'یوزرنیم کانال یا chat_id را بفرستید:',
'err.denied':'شما مجاز نیستید.','err.token_format':'فرمت توکن نامعتبر است. برای لغو /start را بفرستید.','err.channel':'کانال تشخیص داده نشد. یک پیام از کانال را فوروارد کنید یا یوزرنیم آن را با @ بفرستید.','err.name':'نام نامعتبر است (۱ تا ۵۰ کاراکتر لازم است).','err.pool':'ایموجی‌ها نامعتبر هستند. ایموجی‌ها را با کاما جدا کنید.','err.private':'این ربات در حال حاضر در حالت خصوصی است.','err.slow':'لطفا کمی آرام‌تر.','err.db':'خطای دیتابیس: ','err.photo':'لطفا یک عکس بفرستید یا برای حذف /remove را بفرستید.','err.strat':'استراتژی یافت نشد.','err.setup_incomplete':'راه‌اندازی ناقص است. لطفا ابتدا /setup را اجرا کنید.','err.soldier_failed':'افزودن سرباز ناموفق بود.','err.soldier_owned':'این ربات قبلا توسط کاربر دیگری ثبت شده است.','err.token_max':'حداکثر ۱۰ توکن در هر پیام.','err.token_dup':'توکن تکراری در همین پیام.','ok.soldiers_added':'سرباز افزوده شد!','notice.soldier_exists':'قبلاً ثبت شده — دوباره فعال و همگام شد.','err.channel_owned':'این کانال قبلا توسط کاربر دیگری ثبت شده است.','err.not_channel':'این چت کانال نیست. فقط کانال‌ها پشتیبانی می‌شوند.','err.emoji_invalid':'ایموجی نامعتبر برای واکنش تلگرام: {list}','err.no_channels':'هنوز کانالی ثبت نشده است. ابتدا یک کانال اضافه کنید.', 'err.channel_denied':'شما ادمین این کانال نیستید. فقط ادمین‌های کانال می‌توانند آن را ثبت کنند.','err.bot_not_admin':'ربات اصلی هنوز ادمین این کانال نیست. ابتدا آن را ادمین کنید و دوباره امتحان کنید.',
'ok.soldier':'سرباز افزوده شد!','ok.channel':'کانال افزوده شد!','ok.strategy':'استراتژی ایجاد شد!','ok.photo_set':'عکس منو تنظیم شد! همه منوها اکنون به صورت عکس + متن نمایش داده می‌شوند.','ok.photo_removed':'عکس منو حذف شد. منوها اکنون فقط متنی هستند.','ok.required':'کانال اجباری افزوده شد.','ok.synced':'سیستم همگام‌سازی شد.','ok.linked':'استراتژی به کانال متصل شد.','ok.unlinked':'اتصال استراتژی حذف شد.',
'notice.soldier_dead':'سرباز @{username} به دلیل ابطال توکن، از کار افتاده اعلام شد.','notice.admin_required':'مطمئن شوید ربات اصلی و همه ربات‌های سرباز در کانال هدف ادمین هستند.',
'dash.title':'داشبورد سیستم','dash.soldiers':'سربازان','dash.active':'فعال','dash.dead':'از کار افتاده','dash.total':'مجموع','dash.channels':'کانال‌ها','dash.jobs':'کارها','dash.pending':'در انتظار','dash.processing':'در حال پردازش','dash.completed':'تکمیل شده','dash.failed':'ناموفق','dash.reactions':'واکنش‌ها (۲۴ ساعت)','dash.rate':'نرخ موفقیت','dash.latency':'تأخیر (میانگین/حداکثر)',
'panel.channels':'مدیریت کانال‌ها','panel.strategies':'مدیریت استراتژی‌ها','panel.strategies.select':'یک استراتژی انتخاب کنید یا استراتژی جدیدی بسازید:','panel.strategies.mine':'📋 استراتژی‌های شما:','panel.strategies.presets':'🎭 پترن‌های آماده — هر پست ترکیب تصادفی:','strat.random_mode':'🎲 حالت تصادفی: هر پست بر اساس تعداد سربازهای فعال، ترکیب تصادفی جدید می‌گیرد','strat.verify':'بررسی سربازها (ادمین‌بودن)','strat.none':'هنوز وجود ندارد — یک پترن انتخاب کنید','panel.health':'مانیتور سلامت','panel.jobs':'مانیتور کارها','panel.users':'همه کاربران','panel.settings':'تنظیمات سیستم','panel.join':'کانال‌های اجباری','panel.join.empty':'هیچ کانال اجباری تنظیم نشده است.','panel.join.note':'ربات اصلی باید ادمین این کانال‌ها باشد تا بررسی عضویت کار کند.','panel.stats':'آمار من (۲۴ ساعت)',
'lbl.name':'نام','lbl.pool':'مجموعه','lbl.timing':'زمان‌بندی','lbl.retries':'تلاش مجدد','lbl.consec':'شکست‌های متوالی','lbl.total2':'مجموع','lbl.last_error':'آخرین خطا','lbl.last_active':'آخرین فعالیت','lbl.mode':'حالت','lbl.paused':'سیستم متوقف','lbl.maintenance':'حالت تعمیر','lbl.active_soldiers':'سربازان فعال','lbl.active_channels':'کانال‌های فعال','lbl.total_reactions':'واکنش‌ها','lbl.successful':'موفق','lbl.channels':'کانال‌ها',
'join.required':'برای استفاده از این ربات ابتدا باید عضو کانال‌های زیر شوید:','join.after':'پس از عضویت، روی دکمه زیر بزنید.','join.still':'هنوز باید عضو این کانال‌ها شوید:',
'strat.link_hint':'برای اتصال یا قطع اتصال این استراتژی به یک کانال، روی آن بزنید (هر کانال فقط یک استراتژی):','strat.linked_other':'🔗 = استراتژی دیگری متصل است و جایگزین خواهد شد',
'status.on':'فعال','status.off':'غیرفعال','status.pending':'در انتظار','status.processing':'در حال پردازش','status.completed':'تکمیل شده','status.failed':'ناموفق',
'mode.private':'خصوصی','mode.public':'عمومی','word.yes':'بله','word.no':'خیر','word.none':'هیچ','word.unknown':'نامشخص'
}};
Object.assign(I18N.fa,{
'prompt.soldier':'توکن ربات‌های سرباز را بفرستید — تا ۶ عدد، هر خط یک توکن.','err.token_max':'حداکثر ۶ توکن در هر پیام.',
'ul.open':'👥 لیست کاربران ربات','ul.title':'لیست کاربران ربات',
'ul.panel':'یکی از گزینه‌های زیر را انتخاب کنید:\n\n🆕 لیست جدید: فقط کاربرانی که قبلاً برایتان ارسال نشده‌اند\n📋 لیست کامل: همه‌ی کاربران از ابتدا تا الان',
'ul.btn_total':'تعداد کل کاربران ربات ({n})','ul.btn_new':'دریافت لیست کاربران جدید ({n})','ul.btn_full':'دریافت لیست کامل کاربران','ul.btn_go':'▶️ ادامه‌ی ارسال',
'ul.none_new':'🙌 کاربر جدیدی وجود نداره','ul.none':'⚠️ هنوز کاربری ثبت نشده است',
'ul.busy':'⏳ ارسال در جریانه\nبرای ادامه، دکمه‌ی «ادامه‌ی ارسال» را بزنید.',
'ul.starting':'⏳ ارسال لیست شروع شد، لطفاً چند لحظه صبر کنید…',
'ul.progress':'⏳ تا اینجا {n} کاربر ارسال شد.\nبرای ادامه، دکمه‌ی زیر را بزنید.',
'ul.done_full':'✅ لیست کامل کاربران کامل شد، مجموع: {n} کاربر','ul.done_new':'✅ لیست کاربران جدید کامل شد، تعداد: {n} کاربر',
'ul.error':'⚠️ ارسال با خطا متوقف شد (خطای {f} از ۴).\nبرای ادامه، دکمه‌ی زیر را بزنید.',
'ul.error_final':'❌ ارسال به‌دلیل خطای مکرر متوقف شد.\nتعداد ارسال‌شده: {n} کاربر',
'ul.nojob':'ℹ️ ارسال فعالی وجود ندارد','ul.notowner':'⛔ این ارسال متعلق به ادمین دیگری است','ul.working':'⏳ ارسال دیگری هم‌اکنون در حال اجراست، چند لحظه بعد دوباره امتحان کنید'
});
Object.assign(I18N.en,{
'prompt.soldier':'Send the soldier bot token(s) — up to 6, one per line.','err.token_max':'Max 6 tokens per message.',
'ul.open':'👥 Bot Users List','ul.title':'Bot Users List',
'ul.panel':'Choose an option:\n\n🆕 New list: only users not sent to you before\n📋 Full list: every user from the beginning until now',
'ul.btn_total':'Total bot users ({n})','ul.btn_new':'Get new users list ({n})','ul.btn_full':'Get full users list','ul.btn_go':'▶️ Continue sending',
'ul.none_new':'🙌 No new users','ul.none':'⚠️ No users yet',
'ul.busy':'⏳ A send is in progress\nTap "Continue sending" to resume.',
'ul.starting':'⏳ Sending started, please wait…',
'ul.progress':'⏳ {n} users sent so far.\nTap the button below to continue.',
'ul.done_full':'✅ Full users list finished, total: {n} users','ul.done_new':'✅ New users list finished, count: {n} users',
'ul.error':'⚠️ Sending stopped on an error ({f} of 4).\nTap the button below to continue.',
'ul.error_final':'❌ Sending stopped after repeated errors.\nUsers sent: {n}',
'ul.nojob':'ℹ️ No active send','ul.notowner':'⛔ This send belongs to another admin','ul.working':'⏳ Another send is running right now, try again in a moment'
});
function t(lang,key,params){
  const s=(I18N[lang]&&I18N[lang][key])||I18N.en[key];
  if(s===undefined)return(typeof params==='string'||typeof params==='number')?String(params):key;
  if(params&&typeof params==='object'){let r=s;for(const k in params)r=r.split('{'+k+'}').join(params[k]);return r;}
  return s;
}
const sleep = ms => new Promise(r=>setTimeout(r,ms));
const now = () => Math.floor(Date.now()/1000);
const escapeHtml = s => String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#039;');
const fmt=s=>'<blockquote><b>'+String(s==null?'':s).replace(/<\/?b>/g,'')+'</b></blockquote>';
const toInt=v=>{const n=parseInt(v,10);return Number.isFinite(n)?n:0;};
const visibleLen=s=>String(s).replace(/<[^>]*>/g,'').length;
function adminIds(env){return String(env.ADMIN_IDS||env.ADMIN_ID||'').split(',').map(x=>x.trim()).filter(Boolean);}
const __seenUpd=new Set();
const __hits=new Map();
function dupUpdate(u,scope){
  const id=u&&u.update_id;
  if(typeof id!=='number')return false;
  const k=scope+':'+id;
  if(__seenUpd.has(k))return true;
  __seenUpd.add(k);
  if(__seenUpd.size>2000){const it=__seenUpd.values();for(let i=0;i<1000;i++)__seenUpd.delete(it.next().value);}
  return false;
}
function rateOk(uid){
  const n=Date.now();
  const a=(__hits.get(uid)||[]).filter(x=>n-x<10000);
  a.push(n);
  __hits.set(uid,a);
  if(__hits.size>5000){for(const [k,v] of __hits){if(!v.length||n-v[v.length-1]>10000)__hits.delete(k);}}
  return a.length<=15;
}
function randomHex(len){const a=new Uint8Array(len);crypto.getRandomValues(a);return Array.from(a).map(b=>b.toString(16).padStart(2,'0')).join('');}
function bufToHex(buf){return Array.from(buf).map(b=>b.toString(16).padStart(2,'0')).join('');}
function hexToBuf(hex){const m=String(hex||'').match(/.{2}/g);return new Uint8Array(m?m.map(h=>parseInt(h,16)):[]);}
function timingSafeEqual(a,b){
  if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;
  let r=0;for(let i=0;i<a.length;i++)r|=a.charCodeAt(i)^b.charCodeAt(i);
  return r===0;
}
function classifyError(code,desc){
  if(code===401)return{type:ERROR_TYPES.AUTH};
  if(code===403)return{type:ERROR_TYPES.PERMISSION};
  if(code===429){const m=String(desc).match(/retry after (\d+)/i);return{type:ERROR_TYPES.RATE_LIMIT,retryAfter:m?parseInt(m[1]):5};}
  if(code===400){if(/too old|invalid|not found|not allowed/i.test(desc))return{type:ERROR_TYPES.NOT_FOUND};return{type:ERROR_TYPES.INVALID_REQUEST};}
  if(code===404)return{type:ERROR_TYPES.NOT_FOUND};
  if(code===0)return{type:ERROR_TYPES.NETWORK,retryAfter:3};
  if(code>=500)return{type:ERROR_TYPES.TEMPORARY,retryAfter:5};
  return{type:ERROR_TYPES.UNKNOWN};
}
class TelegramError extends Error{
  constructor(type,code,description,retryAfter){
    super(description);
    this.type=type;this.code=code;this.description=description;this.retryAfter=retryAfter||0;this.retryable=RETRYABLE_TYPES.has(type);
  }
}
function masterToken(env){return env.BOT_TOKEN||env.MASTER_TOKEN;}
async function tgCall(token,method,body={},timeoutMs=10000){
  const ctrl=new AbortController();const timer=setTimeout(()=>ctrl.abort(),timeoutMs);
  try{
    const r=await fetch(TG_API+'/bot'+token+'/'+method,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:ctrl.signal});
    clearTimeout(timer);
    const d=await r.json();
    if(!d.ok){const c=classifyError(d.error_code,d.description);throw new TelegramError(c.type,d.error_code,d.description,c.retryAfter);}
    return d.result;
  }catch(e){
    clearTimeout(timer);
    if(e instanceof TelegramError)throw e;
    if(e.name==='AbortError')throw new TelegramError(ERROR_TYPES.NETWORK,0,'Request timeout',5);
    throw new TelegramError(ERROR_TYPES.NETWORK,0,e.message||'Network error',3);
  }
}
async function tgCallWithRetry(token,method,body,maxRetries,baseDelay,timeoutMs){
  let lastErr;
  for(let i=0;i<maxRetries;i++){
    try{return await tgCall(token,method,body,timeoutMs);}
    catch(e){
      lastErr=e;
      if(!e.retryable)throw e;
      if(e.type===ERROR_TYPES.RATE_LIMIT&&e.retryAfter)await sleep(Math.min(e.retryAfter,10)*1000);
      else await sleep(baseDelay*Math.pow(2,i)+Math.random()*1000);
    }
  }
  throw lastErr;
}
async function sendText(env,chatId,text,markup){return tgCall(masterToken(env),'sendMessage',{chat_id:chatId,text:fmt(text),parse_mode:'HTML',reply_markup:markup});}
async function answerCbq(env,id,text){if(!id||id==='0')return;try{await tgCall(masterToken(env),'answerCallbackQuery',{callback_query_id:id,text:text||''});}catch(e){}}
let __masterMe=null;
async function getMasterMe(env){if(__masterMe)return __masterMe;try{__masterMe=await tgCall(masterToken(env),'getMe',{},8000);}catch(e){}return __masterMe;}
function keySecret(env){return env.ENCRYPTION_KEY||('reaction-army-enc:'+masterToken(env));}
async function deriveKey(secret){const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(secret));return crypto.subtle.importKey('raw',digest,{name:'AES-GCM'},false,['encrypt','decrypt']);}
async function encryptToken(token,env){const k=await deriveKey(keySecret(env));const iv=crypto.getRandomValues(new Uint8Array(12));const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},k,new TextEncoder().encode(token));return bufToHex(iv)+':'+bufToHex(new Uint8Array(ct));}
async function decryptToken(encStr,env){const parts=String(encStr).split(':');const k=await deriveKey(keySecret(env));const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:hexToBuf(parts[0])},k,hexToBuf(parts[1]));return new TextDecoder().decode(pt);}
const MIGRATIONS = [
{id:'001_initial',statements:[
`CREATE TABLE IF NOT EXISTS migrations(id TEXT PRIMARY KEY,applied_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE TABLE IF NOT EXISTS admins(user_id TEXT PRIMARY KEY,role TEXT NOT NULL DEFAULT 'OWNER',created_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE TABLE IF NOT EXISTS soldiers(id INTEGER PRIMARY KEY AUTOINCREMENT,owner_user_id TEXT NOT NULL,encrypted_token TEXT NOT NULL,webhook_secret TEXT NOT NULL UNIQUE,bot_user_id INTEGER UNIQUE,bot_username TEXT,status TEXT DEFAULT 'active',priority INTEGER DEFAULT 5,weight INTEGER DEFAULT 1,tags TEXT,created_at INTEGER DEFAULT (strftime('%s','now')),last_seen INTEGER,last_success INTEGER,last_failure INTEGER)`,
`CREATE INDEX IF NOT EXISTS idx_soldiers_owner ON soldiers(owner_user_id)`,
`CREATE INDEX IF NOT EXISTS idx_soldiers_status ON soldiers(status)`,
`CREATE TABLE IF NOT EXISTS soldier_health(soldier_id INTEGER PRIMARY KEY,last_success INTEGER,last_failure INTEGER,consecutive_failures INTEGER DEFAULT 0,total_success INTEGER DEFAULT 0,total_failures INTEGER DEFAULT 0,last_error_code INTEGER,last_error TEXT,last_checked INTEGER)`,
`CREATE TABLE IF NOT EXISTS channels(id INTEGER PRIMARY KEY AUTOINCREMENT,owner_user_id TEXT NOT NULL,chat_id TEXT NOT NULL UNIQUE,title TEXT,tags TEXT,status TEXT DEFAULT 'on',created_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE INDEX IF NOT EXISTS idx_channels_owner ON channels(owner_user_id)`,
`CREATE TABLE IF NOT EXISTS channel_health(channel_id INTEGER PRIMARY KEY,last_post_received INTEGER,last_successful_reaction INTEGER,last_error TEXT,health_status TEXT DEFAULT 'healthy')`,
`CREATE TABLE IF NOT EXISTS soldier_channels(soldier_id INTEGER,channel_id INTEGER,enabled INTEGER DEFAULT 1,priority INTEGER DEFAULT 5,PRIMARY KEY(soldier_id,channel_id))`,
`CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT,owner_user_id TEXT NOT NULL,channel_id INTEGER NOT NULL,message_id INTEGER NOT NULL,content_type TEXT DEFAULT 'text',status TEXT DEFAULT 'pending',attempts INTEGER DEFAULT 0,locked_until INTEGER DEFAULT 0,created_at INTEGER DEFAULT (strftime('%s','now')),completed_at INTEGER,UNIQUE(channel_id,message_id))`,
`CREATE INDEX IF NOT EXISTS idx_posts_status ON posts(status)`,
`CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY AUTOINCREMENT,post_id INTEGER NOT NULL,soldier_id INTEGER NOT NULL,emoji TEXT NOT NULL,delay INTEGER DEFAULT 0,status TEXT DEFAULT 'pending',attempts INTEGER DEFAULT 0,locked_until INTEGER DEFAULT 0,created_at INTEGER DEFAULT (strftime('%s','now')),completed_at INTEGER,error_code INTEGER,error_msg TEXT,latency_ms INTEGER)`,
`CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status)`,
`CREATE TABLE IF NOT EXISTS reaction_events(id INTEGER PRIMARY KEY AUTOINCREMENT,post_id INTEGER NOT NULL,soldier_id INTEGER NOT NULL,emoji TEXT,status TEXT,error_code INTEGER,latency_ms INTEGER,created_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE INDEX IF NOT EXISTS idx_events_created ON reaction_events(created_at)`,
`CREATE TABLE IF NOT EXISTS strategies(id INTEGER PRIMARY KEY AUTOINCREMENT,owner_user_id TEXT NOT NULL,name TEXT NOT NULL,reaction_pool TEXT NOT NULL,distribution TEXT NOT NULL,timing_min INTEGER DEFAULT 500,timing_max INTEGER DEFAULT 5000,soldier_selection TEXT DEFAULT 'weighted',retry_attempts INTEGER DEFAULT 3,retry_base_delay INTEGER DEFAULT 2000,rate_limit_max INTEGER DEFAULT 10,content_type_policy TEXT,created_at INTEGER DEFAULT (strftime('%s','now')),updated_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE TABLE IF NOT EXISTS channel_strategies(channel_id INTEGER PRIMARY KEY,strategy_id INTEGER NOT NULL)`,
`CREATE TABLE IF NOT EXISTS settings(key TEXT NOT NULL,value TEXT NOT NULL,owner_user_id TEXT DEFAULT '_global',PRIMARY KEY(key,owner_user_id))`,
`CREATE TABLE IF NOT EXISTS user_states(user_id TEXT PRIMARY KEY,step TEXT,data TEXT,expires_at INTEGER NOT NULL,attempts INTEGER DEFAULT 0,metadata TEXT,created_at INTEGER DEFAULT (strftime('%s','now')),updated_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE TABLE IF NOT EXISTS user_sessions(user_id TEXT PRIMARY KEY,active_menu_message_id INTEGER,joined_at INTEGER DEFAULT (strftime('%s','now')),last_activity INTEGER DEFAULT (strftime('%s','now')),is_blocked INTEGER DEFAULT 0)`,
`CREATE TABLE IF NOT EXISTS audit_logs(id INTEGER PRIMARY KEY AUTOINCREMENT,actor_id TEXT NOT NULL,action TEXT NOT NULL,target_type TEXT,target_id TEXT,metadata TEXT,created_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE TABLE IF NOT EXISTS required_channels(id INTEGER PRIMARY KEY AUTOINCREMENT,chat_id TEXT NOT NULL UNIQUE,title TEXT,created_at INTEGER DEFAULT (strftime('%s','now')))`,
`CREATE TABLE IF NOT EXISTS menu_photos(owner_user_id TEXT PRIMARY KEY,file_id TEXT NOT NULL,created_at INTEGER DEFAULT (strftime('%s','now')))`
]},
{id:'002_defaults',statements:[
`INSERT OR IGNORE INTO settings(key,value,owner_user_id)VALUES('mode','private','_global')`,
`INSERT OR IGNORE INTO settings(key,value,owner_user_id)VALUES('system_paused','false','_global')`,
`INSERT OR IGNORE INTO settings(key,value,owner_user_id)VALUES('maintenance','false','_global')`
]},
{id:'003_language',statements:[
`ALTER TABLE user_sessions ADD COLUMN lang TEXT DEFAULT 'fa'`
]},
{id:'004_usernames_links',statements:[
`ALTER TABLE user_sessions ADD COLUMN username TEXT`,
`ALTER TABLE required_channels ADD COLUMN link TEXT`
]},
{id:'005_userlist',statements:[
`CREATE TABLE IF NOT EXISTS ulist_marks(user_id TEXT PRIMARY KEY,listed_at INTEGER)`,
`CREATE TABLE IF NOT EXISTS ulist_names(user_id TEXT PRIMARY KEY,first_name TEXT,last_name TEXT)`,
`CREATE TABLE IF NOT EXISTS ulist_jobs(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT,owner TEXT,mode TEXT,cur INTEGER DEFAULT 0,sent INTEGER DEFAULT 0,failed INTEGER DEFAULT 0,done INTEGER DEFAULT 0,lock INTEGER DEFAULT 0,last_id TEXT DEFAULT '',created_at INTEGER)`
]}];
async function handleLegacy(env){
  const r=await env.DB.prepare(`SELECT name FROM sqlite_master WHERE type='table'`).all();
  const names=new Set((r.results||[]).map(x=>x.name));
  if(names.has('soldiers')){
    const c=await env.DB.prepare(`PRAGMA table_info(soldiers)`).all();
    const cols=new Set((c.results||[]).map(x=>x.name));
    if(!cols.has('encrypted_token'))await env.DB.prepare(`ALTER TABLE soldiers RENAME TO soldiers_legacy`).run();
  }
  if(names.has('channels')){
    const c=await env.DB.prepare(`PRAGMA table_info(channels)`).all();
    const cols=new Set((c.results||[]).map(x=>x.name));
    if(!cols.has('owner_user_id'))await env.DB.prepare(`ALTER TABLE channels RENAME TO channels_legacy`).run();
  }
}
async function runMigrations(env){
  await env.DB.prepare(`CREATE TABLE IF NOT EXISTS migrations(id TEXT PRIMARY KEY,applied_at INTEGER DEFAULT (strftime('%s','now')))`).run();
  let appliedIds=new Set();
  try{const applied=await env.DB.prepare('SELECT id FROM migrations').all();appliedIds=new Set((applied.results||[]).map(m=>m.id));}catch(e){}
  for(const m of MIGRATIONS){
    if(appliedIds.has(m.id))continue;
    for(const s of m.statements){
      try{await env.DB.prepare(s).run();}
      catch(e){if(!/duplicate column name/i.test(e.message||''))throw e;}
    }
    await env.DB.prepare('INSERT INTO migrations(id)VALUES(?)').bind(m.id).run();
  }
}
let __ready=null;
async function initOnce(env){
  if(!__ready){
    __ready=(async()=>{
      try{await handleLegacy(env);}catch(e){}
      await runMigrations(env);
    })().catch(()=>{});
  }
  return __ready;
}
async function getSetting(env,key,owner){try{const r=await env.DB.prepare('SELECT value FROM settings WHERE key=? AND owner_user_id=?').bind(key,owner||'_global').first();return r?r.value:null;}catch(e){return null;}}
async function setSetting(env,key,value,owner){await env.DB.prepare(`INSERT INTO settings(key,value,owner_user_id)VALUES(?,?,?)ON CONFLICT(key,owner_user_id)DO UPDATE SET value=excluded.value`).bind(key,value,owner||'_global').run();}
let __masterSecretCache=null;
async function getMasterSecret(env){
  if(env.MASTER_WEBHOOK_SECRET)return env.MASTER_WEBHOOK_SECRET;
  if(__masterSecretCache)return __masterSecretCache;
  const v=await getSetting(env,'master_webhook_secret');
  if(v)__masterSecretCache=v;
  return v;
}
async function ensureMasterSecret(env){
  let s=await getMasterSecret(env);
  if(!s){s=randomHex(16);await setSetting(env,'master_webhook_secret',s);__masterSecretCache=s;}
  return s;
}
async function getAdmin(env,userId){try{return await env.DB.prepare('SELECT user_id,role FROM admins WHERE user_id=?').bind(String(userId)).first();}catch(e){return null;}}
async function logAudit(env,actorId,action,targetType,targetId,metadata){try{await env.DB.prepare('INSERT INTO audit_logs(actor_id,action,target_type,target_id,metadata)VALUES(?,?,?,?,?)').bind(String(actorId),action,targetType||null,targetId?String(targetId):null,metadata?JSON.stringify(metadata):null).run();}catch(e){}}
async function getState(env,userId){try{return await env.DB.prepare('SELECT step,data,attempts,metadata,expires_at FROM user_states WHERE user_id=? AND expires_at>?').bind(String(userId),now()).first()||null;}catch(e){return null;}}
async function setState(env,userId,step,data,metadata){await env.DB.prepare(`INSERT INTO user_states(user_id,step,data,expires_at,attempts,metadata,updated_at)VALUES(?,?,?,?,0,?,?)ON CONFLICT(user_id)DO UPDATE SET step=excluded.step,data=excluded.data,expires_at=excluded.expires_at,metadata=excluded.metadata,updated_at=excluded.updated_at`).bind(String(userId),step,data||'',now()+600,metadata?JSON.stringify(metadata):null,now()).run();}
async function clearState(env,userId){await env.DB.prepare('DELETE FROM user_states WHERE user_id=?').bind(String(userId)).run();}
async function getSession(env,userId){try{return await env.DB.prepare('SELECT * FROM user_sessions WHERE user_id=?').bind(String(userId)).first();}catch(e){return null;}}
async function getLang(env,userId){const s=await getSession(env,userId);return (s&&s.lang)||DEFAULT_LANG;}
async function updateSession(env,userId,updates){
  const clean={};
  if(updates&&typeof updates==='object')for(const k in updates){if(updates[k]!==undefined)clean[k]=updates[k];}
  const keys=Object.keys(clean);
  if(keys.length===0){
    await env.DB.prepare(`INSERT INTO user_sessions(user_id,last_activity)VALUES(?,?)ON CONFLICT(user_id)DO UPDATE SET last_activity=excluded.last_activity`).bind(String(userId),now()).run();
    return;
  }
  const cols=['user_id','last_activity',...keys];
  const placeholders=cols.map(()=>'?').join(',');
  const setClause=keys.map(k=>k+'=excluded.'+k).join(',')+',last_activity=excluded.last_activity';
  const vals=[String(userId),now(),...keys.map(k=>clean[k])];
  await env.DB.prepare(`INSERT INTO user_sessions(${cols.join(',')})VALUES(${placeholders})ON CONFLICT(user_id)DO UPDATE SET ${setClause}`).bind(...vals).run();
}
async function getWorkerUrl(env,fallbackOrigin){
  if(env.WEBHOOK_URL)return String(env.WEBHOOK_URL).replace(/\/+$/,'');
  try{const u=await getSetting(env,'worker_url');if(u)return String(u).replace(/\/+$/,'');}catch(e){}
  return fallbackOrigin?String(fallbackOrigin).replace(/\/+$/,''):null;
}
async function setWorkerUrl(env,origin){
  if(env.WEBHOOK_URL)return;
  await setSetting(env,'worker_url',String(origin).replace(/\/+$/,''));
}
async function setupMasterWebhook(env,origin){
  const base=await getWorkerUrl(env,origin);
  if(!base)return null;
  const secret=await ensureMasterSecret(env);
  const body={url:base+'/'+secret,allowed_updates:['message','callback_query','channel_post']};
  if(/^[A-Za-z0-9_-]{1,256}$/.test(secret))body.secret_token=secret;
  await tgCall(masterToken(env),'setWebhook',body);
  return base+'/'+secret;
}
async function syncSoldierWebhooks(env,origin,ownerId,offset,limit){
  const base=await getWorkerUrl(env,origin);
  if(!base)return 0;
  const lim=Math.max(1,Math.min(toInt(limit)||40,40));
  const off=Math.max(0,toInt(offset));
  const res=ownerId
    ?await env.DB.prepare('SELECT id,encrypted_token,webhook_secret FROM soldiers WHERE owner_user_id=? ORDER BY id LIMIT ? OFFSET ?').bind(String(ownerId),lim,off).all()
    :await env.DB.prepare('SELECT id,encrypted_token,webhook_secret FROM soldiers ORDER BY id LIMIT ? OFFSET ?').bind(lim,off).all();
  let n=0;
  for(const s of(res.results||[])){
    try{
      const tok=await decryptToken(s.encrypted_token,env);
      await tgCall(tok,'setWebhook',{url:base+'/sw/'+s.webhook_secret,allowed_updates:['channel_post']});
      n++;
    }catch(e){}
  }
  return n;
}
class RateLimiter{
  constructor(max){this.max=max;this.active=0;this.queue=[];}
  async acquire(){if(this.active<this.max){this.active++;return;}return new Promise(resolve=>this.queue.push(resolve));}
  release(){this.active--;if(this.queue.length>0){this.active++;this.queue.shift()();}}
}
const globalLimiter=new RateLimiter(20);
const perBotLimiters=new Map();
function getBotLimiter(soldierId){
  if(!perBotLimiters.has(soldierId)){
    if(perBotLimiters.size>1000){
      for(const [id,l] of perBotLimiters){if(l.active===0&&l.queue.length===0)perBotLimiters.delete(id);}
    }
    perBotLimiters.set(soldierId,new RateLimiter(1));
  }
  return perBotLimiters.get(soldierId);
}
const BTN_ICONS = {add_soldier:'➕',add_channel:'➕',deploy_army:'🚀',dashboard:'📊',strategies:'🎯',health:'🏥',jobs:'📋',users:'👥',settings:'⚙️',photo:'🖼',join_gate:'🔐',refresh:'🔄',back:'🔙',home:'🏠',cancel:'❌',new_strategy:'➕',my_stats:'📈',joined:'✅',add_required:'➕'};
const BTN_STYLES = new Set(['primary','success','danger']);
const BTN_FORCED = {back:'danger',home:'danger',cancel:'danger'};
function rawBtn(label,data,style){return{text:String(label),callback_data:String(data||'noop').slice(0,64),style:BTN_STYLES.has(style)?style:'primary'};}
function urlBtn(label,url,style){
  const u=String(url||'').trim();
  if(!/^https?:\/\/\S+$/i.test(u))return rawBtn(label,'noop',style);
  return{text:String(label),url:u,style:BTN_STYLES.has(style)?style:'primary'};
}
function btn(lang,key,data,style){const icon=BTN_ICONS[key]?BTN_ICONS[key]+' ':'';return rawBtn(icon+t(lang,'btn.'+key),data,BTN_FORCED[key]||style);}
function kb(rows){return{inline_keyboard:rows.map(r=>r.map(b=>BTN_STYLES.has(b.style)?b:Object.assign({},b,{style:'primary'})))};}
function joinRows(lang,missing){
  const rows=(missing||[]).filter(c=>c&&c.link).slice(0,10).map(c=>[urlBtn('📢 '+String(c.title||c.chat_id).slice(0,40),c.link,'primary')]);
  rows.push([btn(lang,'joined','check_joins','success')]);
  return rows;
}
async function getMenuPhoto(env,userId){
  try{
    if(userId){const r=await env.DB.prepare('SELECT file_id FROM menu_photos WHERE owner_user_id=?').bind(String(userId)).first();if(r)return r.file_id;}
    const g=await env.DB.prepare('SELECT file_id FROM menu_photos WHERE owner_user_id=\'_global\'').first();
    return g?g.file_id:null;
  }catch(e){return null;}
}
const CAPTION_LIMIT=1000;
async function tryEditMenu(env,chatId,messageId,text,keyboard,userId){
  const body=fmt(text);
  const photo=await getMenuPhoto(env,userId);
  const useCaption=!!photo&&visibleLen(body)<=CAPTION_LIMIT;
  try{
    if(useCaption){
      await tgCall(masterToken(env),'editMessageMedia',{chat_id:chatId,message_id:messageId,media:{type:'photo',media:photo,caption:body,parse_mode:'HTML'},reply_markup:keyboard});
    }else{
      await tgCall(masterToken(env),'editMessageText',{chat_id:chatId,message_id:messageId,text:body,parse_mode:'HTML',reply_markup:keyboard});
    }
    return true;
  }catch(e){
    if(e.description&&/not modified/i.test(e.description))return true;
    if(!photo&&visibleLen(body)<=CAPTION_LIMIT&&e.description&&/no text in the message/i.test(e.description)){
      try{
        await tgCall(masterToken(env),'editMessageCaption',{chat_id:chatId,message_id:messageId,caption:body,parse_mode:'HTML',reply_markup:keyboard});
        return true;
      }catch(e2){
        if(e2.description&&/not modified/i.test(e2.description))return true;
        return false;
      }
    }
    return false;
  }
}
async function sendNewMenu(env,chatId,text,keyboard,userId){
  const body=fmt(text);
  const photo=await getMenuPhoto(env,userId);
  let msg;
  if(photo&&visibleLen(body)<=CAPTION_LIMIT){msg=await tgCall(masterToken(env),'sendPhoto',{chat_id:chatId,photo:photo,caption:body,parse_mode:'HTML',reply_markup:keyboard});}
  else{msg=await tgCall(masterToken(env),'sendMessage',{chat_id:chatId,text:body,parse_mode:'HTML',reply_markup:keyboard});}
  await updateSession(env,userId,{active_menu_message_id:msg.message_id});
  return msg;
}
async function showMenu(env,chatId,text,keyboard,userId){
  const s=await getSession(env,userId);
  if(s&&s.active_menu_message_id){if(await tryEditMenu(env,chatId,s.active_menu_message_id,text,keyboard,userId))return;}
  await sendNewMenu(env,chatId,text,keyboard,userId);
}
async function editMenu(env,chatId,messageId,text,keyboard,userId){
  if(messageId&&await tryEditMenu(env,chatId,messageId,text,keyboard,userId))return;
  await showMenu(env,chatId,text,keyboard,userId);
}
function shuffle(arr){const a=arr.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));const t=a[i];a[i]=a[j];a[j]=t;}return a;}
function formatPoolDisplay(pool){
  if(!Array.isArray(pool)||!pool.length)return '';
  const counts={};
  for(const e of pool)counts[e]=(counts[e]||0)+1;
  return Object.entries(counts).map(([e,n])=>n>1?(e+'×'+n):e).join('  ');
}
function normalizeEmoji(e){
  if(typeof e!=='string')return null;
  const s=e.trim();
  if(!s)return null;
  if(ALLOWED_REACTIONS.has(s))return s;
  if(ALLOWED_REACTIONS.has(s+'\uFE0F'))return s+'\uFE0F';
  const stripped=s.replace(/\uFE0F/g,'');
  if(ALLOWED_REACTIONS.has(stripped))return stripped;
  return null;
}
function parseStrategyPool(s){
  try{
    const p=JSON.parse(s);
    if(Array.isArray(p)){
      const f=p.map(x=>normalizeEmoji(x)).filter(Boolean);
      if(f.length)return f;
    }
  }catch(e){}
  return EMOJI_PRESETS.positive;
}
function pickEmoji(pool,distribution){
  try{
    const d=JSON.parse(distribution);
    const vals=Object.values(d);
    if(vals.length){
      const total=vals.reduce((a,b)=>a+b,0);
      let r=Math.random()*total;
      for(const [emoji,pct] of Object.entries(d)){r-=pct;if(r<=0)return emoji;}
    }
  }catch(e){}
  return pool[Math.floor(Math.random()*pool.length)];
}
function contentTypeEmoji(policy,contentType){
  if(!policy)return null;
  try{const p=JSON.parse(policy);const arr=p[contentType];if(Array.isArray(arr)&&arr.length)return arr[Math.floor(Math.random()*arr.length)];}catch(e){}
  return null;
}
async function checkRequiredJoins(env,userId){
  const ch=await env.DB.prepare('SELECT chat_id,title,link FROM required_channels').all();
  const list=ch.results||[];
  if(list.length===0)return{ok:true,missing:[]};
  const missing=[];
  for(const c of list){
        try{
      const m=await tgCallWithRetry(masterToken(env),'getChatMember',{chat_id:c.chat_id,user_id:parseInt(userId)},3,800,8000);
      const isMember=['member','administrator','creator'].includes(m.status)||(m.status==='restricted'&&m.is_member===true);
      if(!isMember)missing.push(c);
    }catch(e){
      const definitelyNotMember=e&&e.description&&/user not found|participant_id_invalid/i.test(e.description);
      if(definitelyNotMember)missing.push(c);
      else console.error('[JOIN_CHECK] خطای غیرقطعی، کاربر رد نمی‌شود: chat='+c.chat_id+' err='+(e&&e.description||e&&e.message));
    }
  }
  return{ok:missing.length===0,missing:missing};
}
async function linkChannelSoldiers(env,channelId,ownerUserId){
  await env.DB.prepare(`INSERT OR IGNORE INTO soldier_channels(soldier_id,channel_id) SELECT id,? FROM soldiers WHERE owner_user_id=? AND status='active'`).bind(channelId,String(ownerUserId)).run();
}
async function ensureChannelStrategy(env,channelId,ownerUserId){
  const linked=await env.DB.prepare('SELECT strategy_id FROM channel_strategies WHERE channel_id=?').bind(channelId).first();
  if(linked)return;
  const latest=await env.DB.prepare('SELECT id FROM strategies WHERE owner_user_id=? ORDER BY created_at DESC,id DESC LIMIT 1').bind(String(ownerUserId)).first();
  if(latest)await env.DB.prepare('INSERT OR REPLACE INTO channel_strategies(channel_id,strategy_id)VALUES(?,?)').bind(channelId,latest.id).run();
}
async function enqueueReactions(env,postId,channelId,ownerUserId,contentType){
  const chRow=await env.DB.prepare('SELECT status FROM channels WHERE id=?').bind(channelId).first();
  if(!chRow||chRow.status!=='on')return 0;
  let strat=await env.DB.prepare(`SELECT s.* FROM strategies s JOIN channel_strategies cs ON cs.strategy_id=s.id WHERE cs.channel_id=? AND s.owner_user_id=? LIMIT 1`).bind(channelId,String(ownerUserId)).first();
  if(!strat){
    const latest=await env.DB.prepare('SELECT * FROM strategies WHERE owner_user_id=? ORDER BY created_at DESC,id DESC LIMIT 1').bind(String(ownerUserId)).first();
    if(latest){
      try{
        await env.DB.prepare('DELETE FROM channel_strategies WHERE channel_id=?').bind(channelId).run();
        await env.DB.prepare('INSERT INTO channel_strategies(channel_id,strategy_id)VALUES(?,?)').bind(channelId,latest.id).run();
        strat=latest;
        console.log('SELF-HEAL: strategy',latest.id,'auto-linked to channel',channelId);
      }catch(e){console.error('SELF-HEAL strategy failed:',e.message);}
    }
    if(!strat)return 0;
  }
  const pool=parseStrategyPool(strat.reaction_pool);
  const soldierQuery=`SELECT sc.soldier_id FROM soldier_channels sc JOIN soldiers s ON s.id=sc.soldier_id WHERE sc.channel_id=? AND sc.enabled=1 AND s.status='active' AND s.owner_user_id=? ORDER BY sc.priority ASC,s.id ASC`;
  let assignment=await env.DB.prepare(soldierQuery).bind(channelId,String(ownerUserId)).all();
  let soldiers=assignment.results||[];
  if(soldiers.length===0){
    try{
      await env.DB.prepare(`INSERT OR IGNORE INTO soldier_channels(soldier_id,channel_id) SELECT id,? FROM soldiers WHERE owner_user_id=? AND status='active'`).bind(channelId,String(ownerUserId)).run();
      assignment=await env.DB.prepare(soldierQuery).bind(channelId,String(ownerUserId)).all();
      soldiers=assignment.results||[];
      console.log('SELF-HEAL:',soldiers.length,'soldiers auto-linked to channel',channelId);
    }catch(e){console.error('SELF-HEAL soldiers failed:',e.message);}
    if(soldiers.length===0)return 0;
  }
  const tMin=strat.timing_min||500;
  const tMax=strat.timing_max||5000;
  const isRandom=String(strat.distribution||'').toLowerCase().indexOf('random')>=0;
  let postPool=pool,unified=null;
  if(isRandom){
    if(pool.length>=10){
      const k=2+Math.floor(Math.random()*4);
      postPool=shuffle(pool).slice(0,k);
    }
    if(Math.random()<UNIFIED_CHANCE){
      unified=postPool[Math.floor(Math.random()*postPool.length)];
    }
  }
  let assign=null;
  if(!isRandom){
    if(pool.length>=soldiers.length){
      assign=shuffle(pool).slice(0,soldiers.length);
    }else{
      assign=pool.slice();
      while(assign.length<soldiers.length)assign.push(pool[Math.floor(Math.random()*pool.length)]);
    }
  }
  const stmts=[];
  for(let i=0;i<soldiers.length;i++){
    let emoji=contentTypeEmoji(strat.content_type_policy,contentType);
    if(!emoji){
      if(unified)emoji=unified;
      else if(isRandom)emoji=postPool[Math.floor(Math.random()*postPool.length)];
      else emoji=assign[i]||pickEmoji(pool,strat.distribution);
    }
    stmts.push(env.DB.prepare(`INSERT INTO jobs(post_id,soldier_id,emoji,delay,status)VALUES(?,?,?,?, 'pending')`).bind(postId,soldiers[i].soldier_id,emoji,Math.floor(tMin+Math.random()*Math.max(0,tMax-tMin))));
  }
  for(let i=0;i<stmts.length;i+=50)await env.DB.batch(stmts.slice(i,i+50));
  return stmts.length;
}
function detectContentType(p){
  if(p.photo)return 'photo';if(p.video)return 'video';if(p.video_note)return 'video_note';
  if(p.animation)return 'animation';if(p.audio)return 'audio';if(p.voice)return 'voice';
  if(p.document)return 'document';if(p.sticker)return 'sticker';if(p.poll)return 'poll';
  return 'text';
}
async function handleChannelPost(env,ctx,post){
  try{
    if(!post||!post.chat||!post.message_id)return;
    const chatId=String(post.chat.id);
    console.log('[CHANNEL_POST] arrived: chat_id='+chatId+' msg_id='+post.message_id);
    const ch=await env.DB.prepare('SELECT * FROM channels WHERE chat_id=?').bind(chatId).first();
    if(!ch){
      console.error('[CHANNEL_POST] ❌ channel NOT registered! arrived chat_id='+chatId+' — با /debug مقایسه کن');
      return;
    }
    if(ch.status!=='on'){console.error('[CHANNEL_POST] channel #'+ch.id+' is '+ch.status+' — ignored');return;}
    const owner=ch.owner_user_id;
    const ctype=detectContentType(post);
    let inserted=false,postId=0;
    try{
      const r=await env.DB.prepare(`INSERT OR IGNORE INTO posts(owner_user_id,channel_id,message_id,content_type,status)VALUES(?,?,?,?, 'pending')`).bind(owner,ch.id,post.message_id,ctype).run();
      inserted=!!(r.meta&&r.meta.changes===1);
      postId=r.meta?r.meta.last_row_id:0;
    }catch(e){console.error('[CHANNEL_POST] posts insert failed:',e.message);return;}
    try{await env.DB.prepare(`INSERT INTO channel_health(channel_id,last_post_received)VALUES(?,?)ON CONFLICT(channel_id)DO UPDATE SET last_post_received=excluded.last_post_received`).bind(ch.id,now()).run();}catch(e){}
    if(!inserted||!postId){console.log('[CHANNEL_POST] duplicate — skipped');return;}
    const count=await enqueueReactions(env,postId,ch.id,owner,ctype);
    console.log('[PIPELINE] ✅ enqueued '+count+' jobs (post #'+postId+')');
    if(count>0){
      try{await env.DB.prepare(`UPDATE posts SET status='processing' WHERE id=?`).bind(postId).run();}catch(e){}
      if(ctx&&ctx.waitUntil)ctx.waitUntil(processJobs(env,owner,10).catch(e=>console.error('[PIPELINE] processJobs:',e.message)));
    }else{
      try{await env.DB.prepare(`UPDATE posts SET status='completed',completed_at=? WHERE id=?`).bind(now(),postId).run();}catch(e){}
      console.error('[PIPELINE] ⚠️ 0 jobs! استراتژی/سرباز لینک نیست — /debug بزن');
    }
  }catch(e){console.error('[CHANNEL_POST] outer error:',e.message);}
}
async function completePosts(env,ownerUserId){
  try{
    await env.DB.prepare(`UPDATE posts SET status='completed',completed_at=? WHERE owner_user_id=? AND status IN ('pending','processing') AND NOT EXISTS(SELECT 1 FROM jobs WHERE jobs.post_id=posts.id AND jobs.status IN ('pending','processing'))`).bind(now(),String(ownerUserId)).run();
  }catch(e){}
}
async function processJobs(env,ownerUserId,batchSize){
  try{
    if(await getSetting(env,'system_paused')==='true')return;
    if(await getSetting(env,'maintenance')==='true')return;
    try{await env.DB.prepare(`UPDATE jobs SET status='pending',locked_until=0 WHERE status='processing' AND locked_until>0 AND locked_until<?`).bind(now()).run();}catch(e){}
    const res=await env.DB.prepare(`SELECT j.id,j.post_id,j.soldier_id,j.emoji,j.delay,j.attempts,s.encrypted_token,s.bot_username,p.message_id,c.chat_id FROM jobs j JOIN soldiers s ON s.id=j.soldier_id JOIN posts p ON p.id=j.post_id JOIN channels c ON c.id=p.channel_id WHERE j.status='pending' AND j.locked_until<=? AND s.owner_user_id=? AND s.status='active' LIMIT ?`).bind(now(),String(ownerUserId),batchSize||10).all();
    const jobs=res.results||[];
    if(jobs.length===0){await completePosts(env,ownerUserId);return;}
    const ids=jobs.map(j=>j.id);
    const lockValue=now()+120;
    const claimed=await env.DB.prepare(`UPDATE jobs SET status='processing',locked_until=? WHERE id IN (${ids.map(()=>'?').join(',')}) AND status='pending'`).bind(lockValue,...ids).run();
    if(!claimed.meta||claimed.meta.changes===0){await completePosts(env,ownerUserId);return;}
    let jobsToProcess=jobs;
    if(claimed.meta.changes!==jobs.length){
      const claimedRes=await env.DB.prepare(`SELECT id FROM jobs WHERE id IN (${ids.map(()=>'?').join(',')}) AND locked_until=? AND status='processing'`).bind(...ids,lockValue).all();
      const claimedIds=new Set((claimedRes.results||[]).map(r=>r.id));
      jobsToProcess=jobs.filter(j=>claimedIds.has(j.id));
    }
    if(jobsToProcess.length===0){await completePosts(env,ownerUserId);return;}
    const deadline=Date.now()+25000;
    await Promise.allSettled(jobsToProcess.map(async job=>{
      const botLimiter=getBotLimiter(job.soldier_id);
      await globalLimiter.acquire();
      await botLimiter.acquire();
      const start=Date.now();
      try{
        if(Date.now()>deadline){await env.DB.prepare(`UPDATE jobs SET status='pending',locked_until=0 WHERE id=?`).bind(job.id).run();return;}
        const token=await decryptToken(job.encrypted_token,env);
        const delay=Math.max(0,Math.min(job.delay||0,10000));
        if(delay>0)await sleep(delay);
        await tgCallWithRetry(token,'setMessageReaction',{chat_id:job.chat_id,message_id:job.message_id,reaction:[{type:'emoji',emoji:job.emoji}]},3,2000,10000);
        const latency=Date.now()-start;
        await env.DB.batch([
          env.DB.prepare(`UPDATE jobs SET status='completed',completed_at=?,latency_ms=? WHERE id=?`).bind(now(),latency,job.id),
          env.DB.prepare(`INSERT INTO reaction_events(post_id,soldier_id,emoji,status,latency_ms)VALUES(?,?,?, 'success',?)`).bind(job.post_id,job.soldier_id,job.emoji,latency),
          env.DB.prepare(`UPDATE soldier_health SET last_success=?,consecutive_failures=0,total_success=total_success+1,last_checked=? WHERE soldier_id=?`).bind(now(),now(),job.soldier_id),
          env.DB.prepare(`UPDATE channel_health SET last_successful_reaction=? WHERE channel_id=(SELECT channel_id FROM posts WHERE id=?)`).bind(now(),job.post_id)
        ]);
      }catch(e){
        const latency=Date.now()-start;
        const attempts=(job.attempts||0)+1;
        const retry=e.retryable&&attempts<3;
        const status=retry?'pending':'failed';
        const lockedUntil=retry?now()+(e.retryAfter||5):0;
        try{
          await env.DB.batch([
            env.DB.prepare(`UPDATE jobs SET status=?,attempts=?,locked_until=?,completed_at=?,error_code=?,error_msg=?,latency_ms=? WHERE id=?`).bind(status,attempts,lockedUntil,retry?null:now(),e.code||0,e.description||'Unknown',latency,job.id),
            env.DB.prepare(`INSERT INTO reaction_events(post_id,soldier_id,emoji,status,error_code,latency_ms)VALUES(?,?,?,'failed',?,?)`).bind(job.post_id,job.soldier_id,job.emoji,e.code||0,latency),
            env.DB.prepare(`UPDATE soldier_health SET last_failure=?,consecutive_failures=consecutive_failures+1,total_failures=total_failures+1,last_error_code=?,last_error=?,last_checked=? WHERE soldier_id=?`).bind(now(),e.code||0,e.description||'Unknown',now(),job.soldier_id)
          ]);
        }catch(e2){}
        if(e.type===ERROR_TYPES.AUTH){
          try{
            await env.DB.prepare(`UPDATE soldiers SET status='dead' WHERE id=?`).bind(job.soldier_id).run();
            const owners=await env.DB.prepare(`SELECT user_id FROM admins WHERE role='OWNER'`).all();
            for(const o of(owners.results||[])){
              try{
                const oLang=await getLang(env,o.user_id);
                await sendText(env,o.user_id,'⚠️ '+t(oLang,'notice.soldier_dead',{username:escapeHtml(job.bot_username||String(job.soldier_id))}));
              }catch(e3){}
            }
          }catch(e4){}
        }
      }finally{
        botLimiter.release();
        globalLimiter.release();
      }
    }));
    await completePosts(env,ownerUserId);
  }catch(e){}
}
async function recheckDeadSoldiers(env){
  const res=await env.DB.prepare(`SELECT id,encrypted_token,bot_username FROM soldiers WHERE status='dead' LIMIT 10`).all();
  for(const s of(res.results||[])){
    try{
      const token=await decryptToken(s.encrypted_token,env);
      await tgCall(token,'getMe',{},8000);
      await env.DB.prepare(`UPDATE soldiers SET status='active' WHERE id=?`).bind(s.id).run();
      await env.DB.prepare(`UPDATE soldier_health SET consecutive_failures=0 WHERE soldier_id=?`).bind(s.id).run();
    }catch(e){}
  }
}
async function cleanupOld(env){
  const c7=now()-604800;
  await env.DB.batch([
    env.DB.prepare('DELETE FROM reaction_events WHERE created_at<?').bind(c7),
    env.DB.prepare('DELETE FROM user_states WHERE expires_at<?').bind(now()),
    env.DB.prepare('DELETE FROM audit_logs WHERE created_at<?').bind(now()-2592000)
  ]);
}
async function pendingOwners(env,limit){
  try{
    const r=await env.DB.prepare(`SELECT DISTINCT s.owner_user_id AS o FROM jobs j JOIN soldiers s ON s.id=j.soldier_id WHERE j.status IN ('pending','processing') AND j.locked_until<=? LIMIT ?`).bind(now(),limit).all();
    return(r.results||[]).map(x=>x.o);
  }catch(e){return[];}
}
async function sweepPendingJobs(env){
  try{for(const o of await pendingOwners(env,2))await processJobs(env,o,10);}catch(e){}
}
async function adminMenu(env,chatId,userId,notice,fresh){
  const role=await getAdmin(env,userId);
  if(!role){await sendText(env,chatId,'❌ '+t(DEFAULT_LANG,'err.denied'));return;}
  const lang=await getLang(env,userId);
  let text=(notice?notice+'\n\n':'')+'🪖 <b>'+t(lang,'admin.title')+'</b>\n\n🎖 <b>'+t(lang,'admin.role')+':</b> '+escapeHtml(role.role)+'\n\n💬 <i>'+t(lang,'admin.box')+'</i>';
  const keyboard=kb([
    [btn(lang,'add_soldier','add_soldier','success'),btn(lang,'add_channel','add_channel','success')],
    [btn(lang,'deploy_army','deploy_army','primary'),btn(lang,'dashboard','dashboard','primary')],
    [btn(lang,'strategies','strategy_mgr','primary'),btn(lang,'health','health_monitor','primary')],
    [btn(lang,'jobs','job_monitor','primary'),rawBtn(t(lang,'ul.open'),'userslist:0','primary')],
    [btn(lang,'settings','sys_settings','primary'),btn(lang,'photo','set_photo','primary')],
    [btn(lang,'join_gate','required_channels','primary'),btn(lang,'refresh','refresh','primary')],
    [rawBtn(lang==='fa'?'㊙️ سازنده':'㊙️ Creator','creator','primary')],
    [rawBtn(lang==='fa'?'🌐 English':'🌐 فارسی','toggle_lang','primary')]
  ]);
  if(fresh)await sendNewMenu(env,chatId,text,keyboard,userId);
  else await showMenu(env,chatId,text,keyboard,userId);
}
async function userMenu(env,chatId,userId,notice,fresh){
  const lang=await getLang(env,userId);
  const mode=await getSetting(env,'mode');
  if(mode!=='public'){await sendText(env,chatId,'❌ '+t(lang,'err.private'));return;}
  const join=await checkRequiredJoins(env,userId);
  if(!join.ok){
    const missing=join.missing.map(c=>'• '+(c.link?'<a href="'+escapeHtml(c.link)+'">'+escapeHtml(c.title||c.chat_id)+'</a>':escapeHtml(c.title||c.chat_id))).join('\n');
    const text='🔒 <b>'+t(lang,'join.required')+'</b>\n\n'+missing+'\n\n'+t(lang,'join.after');
    if(fresh)await sendNewMenu(env,chatId,text,kb(joinRows(lang,join.missing)),userId);
    else await showMenu(env,chatId,text,kb(joinRows(lang,join.missing)),userId);
    return;
  }
  const sc=await env.DB.prepare(`SELECT COUNT(*) AS c FROM soldiers WHERE owner_user_id=? AND status='active'`).bind(String(userId)).first();
  const cc=await env.DB.prepare(`SELECT COUNT(*) AS c FROM channels WHERE owner_user_id=? AND status='on'`).bind(String(userId)).first();
  let text=(notice?notice+'\n\n':'')+'🪖 <b>'+t(lang,'user.title')+'</b>\n\n🤖 <b>'+t(lang,'user.soldiers')+':</b> '+(sc?sc.c:0)+'\n📢 <b>'+t(lang,'user.channels')+':</b> '+(cc?cc.c:0)+'\n\n💬 <i>'+t(lang,'user.box')+'</i>';
  const keyboard=kb([
    [btn(lang,'add_soldier','add_soldier','success'),btn(lang,'add_channel','add_channel','success')],
    [btn(lang,'strategies','strategy_mgr','primary'),btn(lang,'deploy_army','deploy_army','primary')],
    [btn(lang,'my_stats','my_stats','primary'),btn(lang,'refresh','refresh','primary')],
    [rawBtn(lang==='fa'?'㊙️ سازنده':'㊙️ Creator','creator','primary')],
    [rawBtn(lang==='fa'?'🌐 English':'🌐 فارسی','toggle_lang','primary')]
  ]);
  if(fresh)await sendNewMenu(env,chatId,text,keyboard,userId);
  else await showMenu(env,chatId,text,keyboard,userId);
}
async function refreshHome(env,chatId,userId,notice){const admin=await getAdmin(env,userId);if(admin)await adminMenu(env,chatId,userId,notice);else await userMenu(env,chatId,userId,notice);}
async function showDashboard(env,chatId,userId,messageId){
  const lang=await getLang(env,userId);
  const q={
    activeSoldiers:`SELECT COUNT(*) AS c FROM soldiers WHERE status='active'`,
    deadSoldiers:`SELECT COUNT(*) AS c FROM soldiers WHERE status='dead'`,
    totalSoldiers:'SELECT COUNT(*) AS c FROM soldiers',
    activeChannels:`SELECT COUNT(*) AS c FROM channels WHERE status='on'`,
    totalChannels:'SELECT COUNT(*) AS c FROM channels',
    pendingJobs:`SELECT COUNT(*) AS c FROM jobs WHERE status='pending'`,
    processingJobs:`SELECT COUNT(*) AS c FROM jobs WHERE status='processing'`,
    completedJobs:`SELECT COUNT(*) AS c FROM jobs WHERE status='completed'`,
    failedJobs:`SELECT COUNT(*) AS c FROM jobs WHERE status='failed'`,
    last24h:`SELECT COUNT(*) AS c FROM reaction_events WHERE created_at>?`,
    success24h:`SELECT COUNT(*) AS c FROM reaction_events WHERE created_at>? AND status='success'`
  };
  const s={};
  const entries=Object.entries(q);
  const batchRes=await env.DB.batch(entries.map(([k,sql])=>{const st=env.DB.prepare(sql);return sql.includes('created_at>?')?st.bind(now()-86400):st;}));
  entries.forEach(([k],i)=>{const r=batchRes[i]&&batchRes[i].results&&batchRes[i].results[0];s[k]=r?r.c:0;});
  const lat=await env.DB.prepare(`SELECT AVG(latency_ms) AS a,MAX(latency_ms) AS m FROM reaction_events WHERE created_at>? AND latency_ms IS NOT NULL`).bind(now()-86400).first();
  const rate=s.last24h>0?((s.success24h/s.last24h)*100).toFixed(1):'0.0';
  const text='📊 <b>'+t(lang,'dash.title')+'</b>\n\n🪖 <b>'+t(lang,'dash.soldiers')+':</b>\n├ ✅ '+t(lang,'dash.active')+': <b>'+s.activeSoldiers+'</b>\n├ 💀 '+t(lang,'dash.dead')+': <b>'+s.deadSoldiers+'</b>\n└ 📋 '+t(lang,'dash.total')+': <b>'+s.totalSoldiers+'</b>\n\n📢 <b>'+t(lang,'dash.channels')+':</b>\n├ 🟢 '+t(lang,'dash.active')+': <b>'+s.activeChannels+'</b>\n└ 📋 '+t(lang,'dash.total')+': <b>'+s.totalChannels+'</b>\n\n📋 <b>'+t(lang,'dash.jobs')+':</b>\n├ ⏳ '+t(lang,'dash.pending')+': <b>'+s.pendingJobs+'</b>\n├ 🔄 '+t(lang,'dash.processing')+': <b>'+s.processingJobs+'</b>\n├ ✅ '+t(lang,'dash.completed')+': <b>'+s.completedJobs+'</b>\n└ ❌ '+t(lang,'dash.failed')+': <b>'+s.failedJobs+'</b>\n\n💥 <b>'+t(lang,'dash.reactions')+':</b>\n├ 📋 '+t(lang,'dash.total')+': <b>'+s.last24h+'</b>\n├ ✅ '+t(lang,'lbl.successful')+': <b>'+s.success24h+'</b>\n├ 📈 '+t(lang,'dash.rate')+': <b>'+rate+'%</b>\n└ ⚡ '+t(lang,'dash.latency')+': <b>'+(lat&&lat.a?Math.round(lat.a):0)+'ms / '+(lat&&lat.m?lat.m:0)+'ms</b>';
  await editMenu(env,chatId,messageId,text,kb([[btn(lang,'refresh','dashboard','primary')],[btn(lang,'home','main_menu','primary')]]),userId);
}
async function strategyDetailMenu(env,chatId,userId,sid,notice){
  const lang=await getLang(env,userId);
  const s=await env.DB.prepare('SELECT * FROM strategies WHERE id=? AND owner_user_id=?').bind(sid,String(userId)).first();
  if(!s){await showMenu(env,chatId,'❌ '+t(lang,'err.strat'),kb([[btn(lang,'back','strategy_mgr','primary')]]),userId);return;}
  let pool='';
  try{pool=formatPoolDisplay(parseStrategyPool(s.reaction_pool));}catch(e){pool=String(s.reaction_pool);}
  const isRandom=String(s.distribution||'').toLowerCase().indexOf('random')>=0;
  const res=await env.DB.prepare(`SELECT c.id,c.title,c.chat_id,EXISTS(SELECT 1 FROM channel_strategies a WHERE a.channel_id=c.id AND a.strategy_id=?) AS mine,EXISTS(SELECT 1 FROM channel_strategies b WHERE b.channel_id=c.id) AS anylinked,(SELECT COUNT(*) FROM soldier_channels sc JOIN soldiers s2 ON s2.id=sc.soldier_id WHERE sc.channel_id=c.id AND sc.enabled=1 AND s2.status='active' AND s2.owner_user_id=?) AS soldiers FROM channels c WHERE c.owner_user_id=? ORDER BY c.id LIMIT 25`).bind(sid,String(userId),String(userId)).all();
  const chans=res.results||[];
  let text=(notice?notice+'\n\n':'')+'🎯 <b>'+escapeHtml(s.name)+'</b>\n\n🎭 '+t(lang,'lbl.pool')+': '+escapeHtml(pool)+'\n⏱ '+t(lang,'lbl.timing')+': '+(s.timing_min||500)+'-'+(s.timing_max||5000)+' ms\n🔁 '+t(lang,'lbl.retries')+': '+(s.retry_attempts||3)+(isRandom?'\n'+t(lang,'strat.random_mode'):'');
  const rows=[];
  if(chans.length){
    text+='\n\n'+t(lang,'strat.link_hint')+'\n<i>'+t(lang,'strat.linked_other')+'</i>';
    for(const c of chans){
      const mark=c.mine?'✅ ':(c.anylinked?'🔗 ':'⚪ ');
      rows.push([rawBtn(mark+String(c.title||c.chat_id).substring(0,30)+' · 🪖'+(c.soldiers||0),'link_strat:'+sid+':'+c.id,c.mine?'success':'primary')]);
    }
    rows.push([rawBtn('🛡 '+t(lang,'strat.verify'),'verify_strat:'+sid,'primary')]);
  }else{
    text+='\n\n⚠️ '+t(lang,'err.no_channels');
  }
  rows.push([btn(lang,'back','strategy_mgr','primary')],[btn(lang,'home','main_menu','primary')]);
  await showMenu(env,chatId,text,kb(rows),userId);
}
async function verifyStrategySoldiers(env,chatId,userId,sid,lang){
  const s=await env.DB.prepare('SELECT id,name FROM strategies WHERE id=? AND owner_user_id=?').bind(sid,String(userId)).first();
  if(!s){await showMenu(env,chatId,'❌ '+t(lang,'err.strat'),kb([[btn(lang,'back','strategy_mgr','danger')]]),userId);return;}
  const chRes=await env.DB.prepare(`SELECT c.id,c.chat_id,c.title FROM channels c JOIN channel_strategies cs ON cs.channel_id=c.id WHERE cs.strategy_id=? AND c.owner_user_id=?`).bind(sid,String(userId)).all();
  const chans=chRes.results||[];
  if(chans.length===0){await strategyDetailMenu(env,chatId,userId,sid,'⚠️ '+t(lang,'err.no_channels'));return;}
  const me=await getMasterMe(env);
  const lim=new RateLimiter(8);
  const report=[];let totalOk=0,total=0,skipped=0,budget=30;
  for(const ch of chans){
    if(budget<3){skipped++;continue;}
    const sRes=await env.DB.prepare(`SELECT sc.soldier_id,s.bot_user_id,s.bot_username FROM soldier_channels sc JOIN soldiers s ON s.id=sc.soldier_id WHERE sc.channel_id=? AND s.owner_user_id=? AND s.status='active'`).bind(ch.id,String(userId)).all();
    budget-=1;
    const all=sRes.results||[];
    if(all.length===0){report.push('📢 '+escapeHtml(String(ch.title||ch.chat_id))+': ⚠️ 0 🪖');continue;}
    const soldiers=all.slice(0,Math.max(0,budget-1));
    budget-=soldiers.length+1;
    const bad=[];let okCount=0;
    const checks=await Promise.allSettled(soldiers.map(sol=>(async()=>{
      await lim.acquire();
      try{
        let admin=false;
        try{
          if(me&&me.id&&sol.bot_user_id){
            const gm=await tgCall(masterToken(env),'getChatMember',{chat_id:ch.chat_id,user_id:sol.bot_user_id},8000);
            admin=(gm.status==='administrator'||gm.status==='creator');
          }
        }catch(e){}
        return admin;
      }finally{lim.release();}
    })()));
    const stmts=[];
    checks.forEach((c,i)=>{
      const okv=c.status==='fulfilled'&&c.value===true;
      if(okv)okCount++;
      else bad.push(soldiers[i].bot_username?('@'+soldiers[i].bot_username):('#'+soldiers[i].soldier_id));
      stmts.push(env.DB.prepare('UPDATE soldier_channels SET enabled=? WHERE soldier_id=? AND channel_id=?').bind(okv?1:0,soldiers[i].soldier_id,ch.id));
    });
    if(stmts.length){try{await env.DB.batch(stmts);}catch(e){}}
    total+=soldiers.length;totalOk+=okCount;
    report.push('📢 '+escapeHtml(String(ch.title||ch.chat_id))+': 🟢 '+okCount+'/'+soldiers.length+(bad.length?' | 🔴 '+bad.map(x=>escapeHtml(x)).join(', '):''));
  }
  let repText=report.join('\n');
  if(repText.length>600)repText=repText.substring(0,600)+'…';
  await strategyDetailMenu(env,chatId,userId,sid,'🛡 <b>'+t(lang,'strat.verify')+'</b>\n'+repText+'\n\n✅ '+totalOk+'/'+total+(skipped?'\n⏭ '+skipped:''));
}
async function requiredChannelsMenu(env,chatId,userId,notice){
  const lang=await getLang(env,userId);
  const res=await env.DB.prepare('SELECT id,chat_id,title,link FROM required_channels ORDER BY id LIMIT 25').all();
  const list=res.results||[];
  const lines=list.map(c=>'• '+(c.link?'<a href="'+escapeHtml(c.link)+'">'+escapeHtml(c.title||c.chat_id)+'</a> 🔗':escapeHtml(c.title||c.chat_id))).join('\n');
  const rows=list.map(c=>[rawBtn('❌ '+(c.title?String(c.title).substring(0,35):String(c.chat_id).substring(0,35)),'del_req:'+c.id,'danger')]);
  rows.push([btn(lang,'add_required','add_required','success')],[btn(lang,'home','main_menu','primary')]);
  const text=(notice?notice+'\n\n':'')+'🔐 <b>'+t(lang,'panel.join')+'</b>\n\n'+(list.length?lines+'\n\n<i>'+t(lang,'panel.join.note')+'</i>':t(lang,'panel.join.empty'));
  await showMenu(env,chatId,text,kb(rows),userId);
}
const ULIST_PAGE=160;
const ULIST_PER_MSG=20;
const uClean=v=>String(v||"").replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069|]/g,"").trim().slice(0,30);
const uLine=x=>{
  const SEP=" \u200F|\u200F ";
  return `<blockquote><b>کاربر: \u2068${escapeHtml(uClean(x.fn)||"—")}\u2069${SEP}${x.un?`\u2066@${escapeHtml(uClean(x.un))}\u2069`:"بدون‌یوزرنیم"}${SEP}\u2066${escapeHtml(x.id)}\u2069</b></blockquote>`;
};
const ULIST_COLS=[['kind','TEXT'],['owner','TEXT'],['mode','TEXT'],['cur','INTEGER DEFAULT 0'],['sent','INTEGER DEFAULT 0'],['failed','INTEGER DEFAULT 0'],['done','INTEGER DEFAULT 0'],['lock','INTEGER DEFAULT 0'],['last_id',"TEXT DEFAULT ''"],['created_at','INTEGER']];
let __ulReady=null;
function ensureUlist(env){
  if(!__ulReady){
    __ulReady=(async()=>{
      await env.DB.batch([
        env.DB.prepare(`CREATE TABLE IF NOT EXISTS ulist_marks(user_id TEXT PRIMARY KEY,listed_at INTEGER)`),
        env.DB.prepare(`CREATE TABLE IF NOT EXISTS ulist_names(user_id TEXT PRIMARY KEY,first_name TEXT,last_name TEXT)`),
        env.DB.prepare(`CREATE TABLE IF NOT EXISTS ulist_jobs(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT,owner TEXT,mode TEXT,cur INTEGER DEFAULT 0,sent INTEGER DEFAULT 0,failed INTEGER DEFAULT 0,done INTEGER DEFAULT 0,lock INTEGER DEFAULT 0,last_id TEXT DEFAULT '',created_at INTEGER)`)
      ]);
      const info=await env.DB.prepare(`PRAGMA table_info(ulist_jobs)`).all();
      const have=new Set((info.results||[]).map(c=>c.name));
      for(const [n,d] of ULIST_COLS){
        if(!have.has(n)){try{await env.DB.prepare(`ALTER TABLE ulist_jobs ADD COLUMN ${n} ${d}`).run();}catch(e){}}
      }
      try{await env.DB.prepare(`UPDATE ulist_jobs SET done=1 WHERE done=0 AND (mode IS NULL OR mode NOT IN ('new','full'))`).run();}catch(e){}
    })().catch(e=>{__ulReady=null;throw e;});
  }
  return __ulReady;
}
async function rememberUser(env,from){
  if(!from||from.id==null)return;
  try{
    await ensureUlist(env);
    await env.DB.prepare(`INSERT INTO ulist_names(user_id,first_name,last_name)VALUES(?,?,?)ON CONFLICT(user_id)DO UPDATE SET first_name=excluded.first_name,last_name=excluded.last_name WHERE ulist_names.first_name IS NOT excluded.first_name OR ulist_names.last_name IS NOT excluded.last_name`).bind(String(from.id),from.first_name||null,from.last_name||null).run();
  }catch(e){}
}
async function ulistCounts(env){
  const r=await env.DB.batch([
    env.DB.prepare(`SELECT COUNT(*) AS c FROM user_sessions`),
    env.DB.prepare(`SELECT COUNT(*) AS c FROM user_sessions u WHERE NOT EXISTS(SELECT 1 FROM ulist_marks m WHERE m.user_id=u.user_id)`),
    env.DB.prepare(`SELECT id,owner,mode,cur,failed FROM ulist_jobs WHERE done=0 ORDER BY id LIMIT 1`)
  ]);
  const one=i=>(r[i]&&r[i].results&&r[i].results[0])||null;
  return{total:(one(0)&&one(0).c)||0,fresh:(one(1)&&one(1).c)||0,job:one(2)};
}
async function ulistPanel(env,chatId,messageId,userId,lang,notice){
  await ensureUlist(env);
  const c=await ulistCounts(env);
  const rows=[
    [rawBtn(t(lang,'ul.btn_total',{n:c.total}),'noop','primary')],
    [rawBtn(t(lang,'ul.btn_new',{n:c.fresh}),'userslist:new','success')],
    [rawBtn(t(lang,'ul.btn_full'),'userslist:full','primary')]
  ];
  if(c.job)rows.push([rawBtn(t(lang,'ul.btn_go'),'userslist:go','success')]);
  rows.push([btn(lang,'back','main_menu','danger')]);
  const text=(notice?notice+'\n\n':'')+'👥 <b>'+t(lang,'ul.title')+'</b>\n\n'+t(lang,'ul.panel')+(c.job?'\n\n'+t(lang,'ul.busy'):'');
  await editMenu(env,chatId,messageId,text,kb(rows),userId);
}
async function ulistFetch(env,job){
  const base=`SELECT u.user_id AS id,u.username AS un,n.first_name AS f,n.last_name AS l FROM user_sessions u LEFT JOIN ulist_names n ON n.user_id=u.user_id WHERE u.user_id>?`;
  const sql=job.mode==='new'
    ?base+` AND NOT EXISTS(SELECT 1 FROM ulist_marks m WHERE m.user_id=u.user_id) ORDER BY u.user_id LIMIT ?`
    :base+` ORDER BY u.user_id LIMIT ?`;
  const r=await env.DB.prepare(sql).bind(String(job.last_id||''),ULIST_PAGE).all();
  return r.results||[];
}
async function ulistNotify(env,owner,text,rows){
  try{await sendText(env,owner,text,kb(rows));}catch(e){}
}
async function ulistRun(env,jobId){
  await ensureUlist(env);
  const t0=now();
  const lk=await env.DB.prepare(`UPDATE ulist_jobs SET lock=? WHERE id=? AND done=0 AND lock<?`).bind(t0+90,jobId,t0).run();
  if(!lk.meta||lk.meta.changes!==1)return{state:'busy'};
  try{
    const job=await env.DB.prepare(`SELECT * FROM ulist_jobs WHERE id=? AND done=0`).bind(jobId).first();
    if(!job)return{state:'none'};
    const lang=await getLang(env,job.owner);
    const rows=await ulistFetch(env,job);
    let sentUsers=0,failed=toInt(job.failed),broke=false;
    for(let i=0;i<rows.length;i+=ULIST_PER_MSG){
      const chunk=rows.slice(i,i+ULIST_PER_MSG);
      const text=chunk.map(x=>uLine({fn:[x.f,x.l].filter(Boolean).join(' '),un:x.un,id:String(x.id)})).join('\n');
      let ok=false;
      for(let a=0;a<2&&!ok;a++){
        try{
          await tgCall(masterToken(env),'sendMessage',{chat_id:job.owner,text:text,parse_mode:'HTML'});
          ok=true;
        }catch(e){
          if(a===0&&e&&e.code===429){await sleep(Math.min(toInt(e.retryAfter)||5,10)*1000);continue;}
          break;
        }
      }
      if(!ok){failed++;broke=true;break;}
      const lastId=String(chunk[chunk.length-1].id);
      const stmts=chunk.map(x=>env.DB.prepare(`INSERT OR IGNORE INTO ulist_marks(user_id,listed_at)VALUES(?,?)`).bind(String(x.id),now()));
      stmts.push(env.DB.prepare(`UPDATE ulist_jobs SET cur=cur+?,last_id=?,sent=sent+1 WHERE id=?`).bind(chunk.length,lastId,jobId));
      await env.DB.batch(stmts);
      sentUsers+=chunk.length;
      if(i+ULIST_PER_MSG<rows.length)await sleep(1100);
    }
    const total=toInt(job.cur)+sentUsers;
    const goRow=[rawBtn(t(lang,'ul.btn_go'),'userslist:go','success')];
    const backRow=[btn(lang,'back','userslist:0','danger')];
    if(broke){
      const fin=failed>=4;
      await env.DB.prepare(`UPDATE ulist_jobs SET failed=?,done=? WHERE id=?`).bind(failed,fin?1:0,jobId).run();
      await ulistNotify(env,job.owner,fin?t(lang,'ul.error_final',{n:total}):t(lang,'ul.error',{f:failed}),fin?[backRow]:[goRow,backRow]);
      return{state:fin?'failed':'error'};
    }
    if(rows.length<ULIST_PAGE){
      await env.DB.prepare(`UPDATE ulist_jobs SET done=1 WHERE id=?`).bind(jobId).run();
      await ulistNotify(env,job.owner,t(lang,job.mode==='new'?'ul.done_new':'ul.done_full',{n:total}),[backRow]);
      return{state:'done'};
    }
    await ulistNotify(env,job.owner,t(lang,'ul.progress',{n:total}),[goRow,backRow]);
    return{state:'progress'};
  }finally{
    try{await env.DB.prepare(`UPDATE ulist_jobs SET lock=0 WHERE id=?`).bind(jobId).run();}catch(e){}
  }
}
async function ulistStart(env,chatId,messageId,userId,lang,mode){
  await ensureUlist(env);
  const c=await ulistCounts(env);
  if(c.job){await ulistPanel(env,chatId,messageId,userId,lang,'');return;}
  if(c.total===0){await ulistPanel(env,chatId,messageId,userId,lang,t(lang,'ul.none'));return;}
  if(mode==='new'&&c.fresh===0){await ulistPanel(env,chatId,messageId,userId,lang,t(lang,'ul.none_new'));return;}
  const ins=await env.DB.prepare(`INSERT INTO ulist_jobs(kind,owner,mode,cur,sent,failed,done,lock,last_id,created_at) SELECT 'users',?,?,0,0,0,0,0,'',? WHERE NOT EXISTS(SELECT 1 FROM ulist_jobs WHERE done=0)`).bind(String(userId),mode,now()).run();
  if(!ins.meta||ins.meta.changes!==1){await ulistPanel(env,chatId,messageId,userId,lang,'');return;}
  await editMenu(env,chatId,messageId,'👥 <b>'+t(lang,'ul.title')+'</b>\n\n'+t(lang,'ul.starting'),kb([[btn(lang,'back','userslist:0','danger')]]),userId);
  await ulistRun(env,ins.meta.last_row_id);
}
async function ulistGo(env,chatId,messageId,userId,lang){
  await ensureUlist(env);
  const c=await ulistCounts(env);
  if(!c.job){await ulistPanel(env,chatId,messageId,userId,lang,t(lang,'ul.nojob'));return;}
  if(String(c.job.owner)!==String(userId)){await ulistPanel(env,chatId,messageId,userId,lang,t(lang,'ul.notowner'));return;}
  await editMenu(env,chatId,messageId,'👥 <b>'+t(lang,'ul.title')+'</b>\n\n'+t(lang,'ul.starting'),kb([[btn(lang,'back','userslist:0','danger')]]),userId);
  const r=await ulistRun(env,c.job.id);
  if(r.state==='busy')await ulistPanel(env,chatId,messageId,userId,lang,t(lang,'ul.working'));
}
async function ulistCron(env){
  try{
    await ensureUlist(env);
    const j=await env.DB.prepare(`SELECT id FROM ulist_jobs WHERE done=0 AND lock<? ORDER BY id LIMIT 1`).bind(now()).first();
    if(j)await ulistRun(env,j.id);
  }catch(e){}
}
async function routeCallback(env,userId,chatId,messageId,data){await handleCallback(env,{data:data,message:{chat:{id:chatId},message_id:messageId},id:'0'},userId);}
async function handleCallback(env,cb,userId){
  try{
    if(!cb||!cb.message||!cb.message.chat||(cb.message.chat.type&&cb.message.chat.type!=='private'))return;
    const data=cb.data||'noop';
    const chatId=cb.message.chat.id;
    const messageId=cb.message.message_id;
    const admin=await getAdmin(env,userId);
    const lang=await getLang(env,userId);
    const sesUpd={};
    if(messageId)sesUpd.active_menu_message_id=messageId;
    if(cb.from)sesUpd.username=cb.from.username||null;
    await updateSession(env,userId,sesUpd);
    await answerCbq(env,cb.id);
    await rememberUser(env,cb.from);
    if(data==='noop')return;
    if(!admin&&(await getSetting(env,'mode'))!=='public'){await sendText(env,chatId,'❌ '+t(lang,'err.private'));return;}
    if(data==='main_menu'){await clearState(env,userId);if(admin)await adminMenu(env,chatId,userId);else await userMenu(env,chatId,userId);return;}
    if(data==='toggle_lang'){
      const next=lang==='fa'?'en':'fa';
      await updateSession(env,userId,{lang:next});
      await clearState(env,userId);
      if(admin)await adminMenu(env,chatId,userId);else await userMenu(env,chatId,userId);
      return;
    }
    if(data==='check_joins'){
      const r=await checkRequiredJoins(env,userId);
      if(r.ok){await userMenu(env,chatId,userId);}
      else{
      const missing=r.missing.map(c=>'• '+(c.link?'<a href="'+escapeHtml(c.link)+'">'+escapeHtml(c.title||c.chat_id)+'</a>':escapeHtml(c.title||c.chat_id))).join('\n');
        await editMenu(env,chatId,messageId,'🔒 <b>'+t(lang,'join.still')+'</b>\n\n'+missing,kb(joinRows(lang,r.missing)),userId);
      }
      return;
    }
    if(data==='refresh'){await refreshHome(env,chatId,userId);return;}
    if(data==='creator'){
      await editMenu(env,chatId,messageId,CREATOR_TEXT,kb([[btn(lang,'home','main_menu','primary')]]),userId);
      return;
    }
    if(data==='add_soldier'){
      await setState(env,userId,'awaiting_soldier_token','');
      await editMenu(env,chatId,messageId,'➕ <b>'+t(lang,'btn.add_soldier')+'</b>\n\n'+t(lang,'prompt.soldier')+'\n\n<code>123456789:ABCdefGHIjklMNOpqrSTUvwxYZ</code>',kb([[btn(lang,'cancel','main_menu','danger')]]),userId);
      return;
    }
    if(data==='add_channel'){
      await setState(env,userId,'awaiting_channel_forward','');
      await editMenu(env,chatId,messageId,'➕ <b>'+t(lang,'btn.add_channel')+'</b>\n\n'+t(lang,'prompt.channel'),kb([[btn(lang,'cancel','main_menu','danger')]]),userId);
      return;
    }
    if(data==='deploy_army'){
      let res;
      if(admin){res=await env.DB.prepare('SELECT * FROM channels ORDER BY created_at DESC LIMIT 30').all();}
      else{res=await env.DB.prepare('SELECT * FROM channels WHERE owner_user_id=? ORDER BY created_at DESC LIMIT 30').bind(String(userId)).all();}
      const rows=(res.results||[]).map(ch=>{
        const on=ch.status==='on';
        const title=String(ch.title||ch.chat_id).substring(0,40);
        return [rawBtn(title+' · '+t(lang,on?'status.on':'status.off'),'toggle_ch:'+ch.id,on?'success':'danger')];
      });
      rows.push([btn(lang,'refresh','deploy_army','primary')],[btn(lang,'home','main_menu','primary')]);
      await editMenu(env,chatId,messageId,'🛡 <b>'+t(lang,'panel.channels')+'</b>\n\n<i>'+t(lang,'notice.admin_required')+'</i>',kb(rows),userId);
      return;
    }
    if(data.startsWith('toggle_ch:')){
      const chId=toInt(data.split(':')[1]);
      const ch=await env.DB.prepare('SELECT * FROM channels WHERE id=?').bind(chId).first();
      if(ch&&(admin||ch.owner_user_id===String(userId))){
        const newStatus=ch.status==='on'?'off':'on';
        await env.DB.prepare('UPDATE channels SET status=? WHERE id=?').bind(newStatus,chId).run();
        if(newStatus==='on'){
          try{await linkChannelSoldiers(env,chId,ch.owner_user_id);}catch(e){}
          try{await ensureChannelStrategy(env,chId,ch.owner_user_id);}catch(e){}
          try{await syncSoldierWebhooks(env,null,ch.owner_user_id,0,20);}catch(e){}
        }
        await logAudit(env,userId,'toggle_channel','channel',chId,{status:newStatus});
      }
      await routeCallback(env,userId,chatId,messageId,'deploy_army');
      return;
    }
    if(data==='strategy_mgr'){
      const res=await env.DB.prepare('SELECT id,name FROM strategies WHERE owner_user_id=? ORDER BY created_at DESC LIMIT 10').bind(String(userId)).all();
      const mine=res.results||[];
      const rows=[];
      for(const s of mine)rows.push([rawBtn('🎯 '+String(s.name).substring(0,40),'edit_strat:'+s.id,'primary')]);
      rows.push([btn(lang,'new_strategy','new_strategy','success')]);
      for(let i=0;i<PRESET_STRATEGIES.length;i+=2){
        const r=[];
        for(let j=i;j<i+2&&j<PRESET_STRATEGIES.length;j++){
          const p=PRESET_STRATEGIES[j];
          r.push(rawBtn(p.emojis[0]+' '+(lang==='fa'?p.n:p.e),'preset:'+j,'primary'));
        }
        rows.push(r);
      }
      rows.push([btn(lang,'home','main_menu','primary')]);
      const text='🎯 <b>'+t(lang,'panel.strategies')+'</b>\n\n'+t(lang,'panel.strategies.mine')+' <b>'+mine.length+'</b>\n\n'+t(lang,'panel.strategies.presets');
      await editMenu(env,chatId,messageId,text,kb(rows),userId);
      return;
    }
    if(data==='new_strategy'){
      await setState(env,userId,'awaiting_strategy_name','');
      await editMenu(env,chatId,messageId,'🎯 <b>'+t(lang,'btn.new_strategy')+'</b>\n\n'+t(lang,'prompt.name'),kb([[btn(lang,'cancel','strategy_mgr','danger')]]),userId);
      return;
    }
    if(data.startsWith('preset:')){
      const idx=toInt(data.split(':')[1]);
      const preset=PRESET_STRATEGIES[idx];
      if(!preset){await routeCallback(env,userId,chatId,messageId,'strategy_mgr');return;}
      const name=lang==='fa'?preset.n:preset.e;
      const ex=await env.DB.prepare('SELECT id FROM strategies WHERE owner_user_id=? AND name=? ORDER BY id DESC LIMIT 1').bind(String(userId),name).first();
      let sid=0;
      if(ex){sid=ex.id;}
      else{
        const poolArr=[];
        for(const em of preset.emojis){const ne=normalizeEmoji(em);if(ne&&!poolArr.includes(ne))poolArr.push(ne);}
        if(!poolArr.length){await routeCallback(env,userId,chatId,messageId,'strategy_mgr');return;}
        try{
          const r=await env.DB.prepare(
            `INSERT INTO strategies(owner_user_id,name,reaction_pool,distribution,timing_min,timing_max,soldier_selection,retry_attempts,retry_base_delay,rate_limit_max,content_type_policy) `+
            `VALUES(?,?,?,?,500,5000,'weighted',3,2000,10,NULL)`
          ).bind(String(userId),name,JSON.stringify(poolArr),'random').run();
          sid=(r.meta&&r.meta.last_row_id)||0;
        }catch(e){
          console.error('PRESET_INSERT_ERROR:',e&&e.message);
          await sendText(env,chatId,'❌ '+t(lang,'err.db')+escapeHtml(e.message||'insert failed'));
          return;
        }
        await logAudit(env,userId,'add_preset','strategy',sid,{name:name});
      }
      await strategyDetailMenu(env,chatId,userId,sid,'✅ '+t(lang,'ok.strategy')+'\n'+t(lang,'strat.random_mode'));
      return;
    }
    if(data.startsWith('verify_strat:')){
      const sid=toInt(data.split(':')[1]);
      await verifyStrategySoldiers(env,chatId,userId,sid,lang);
      return;
    }
    if(data.startsWith('edit_strat:')){
      const sid=toInt(data.split(':')[1]);
      await strategyDetailMenu(env,chatId,userId,sid,'');
      return;
    }
    if(data.startsWith('link_strat:')){
      const parts=data.split(':');
      const sid=toInt(parts[1]);
      const chId=toInt(parts[2]);
      const s=await env.DB.prepare('SELECT id,name FROM strategies WHERE id=? AND owner_user_id=?').bind(sid,String(userId)).first();
      if(!s){await showMenu(env,chatId,'❌ '+t(lang,'err.strat'),kb([[btn(lang,'back','strategy_mgr','primary')]]),userId);return;}
      const ch=await env.DB.prepare('SELECT id FROM channels WHERE id=? AND owner_user_id=?').bind(chId,String(userId)).first();
      if(!ch){await routeCallback(env,userId,chatId,messageId,'strategy_mgr');return;}
      const linked=await env.DB.prepare('SELECT strategy_id FROM channel_strategies WHERE channel_id=? AND strategy_id=?').bind(chId,sid).first();
      if(linked){
        await env.DB.prepare('DELETE FROM channel_strategies WHERE channel_id=? AND strategy_id=?').bind(chId,sid).run();
        await logAudit(env,userId,'unlink_strategy','strategy',sid,{channel:chId});
        await strategyDetailMenu(env,chatId,userId,sid,'✅ '+t(lang,'ok.unlinked'));
      }else{
        await env.DB.prepare('DELETE FROM channel_strategies WHERE channel_id=?').bind(chId).run();
        await env.DB.prepare('INSERT INTO channel_strategies(channel_id,strategy_id)VALUES(?,?)').bind(chId,sid).run();
        await logAudit(env,userId,'link_strategy','strategy',sid,{channel:chId});
        await strategyDetailMenu(env,chatId,userId,sid,'✅ '+t(lang,'ok.linked'));
      }
      return;
    }
    if(data==='my_stats'){
      const sc=await env.DB.prepare(`SELECT COUNT(*) AS c FROM soldiers WHERE owner_user_id=? AND status='active'`).bind(String(userId)).first();
      const cc=await env.DB.prepare(`SELECT COUNT(*) AS c FROM channels WHERE owner_user_id=? AND status='on'`).bind(String(userId)).first();
      const ev=await env.DB.prepare(`SELECT COUNT(*) AS c FROM reaction_events e JOIN posts p ON p.id=e.post_id WHERE p.owner_user_id=? AND e.created_at>?`).bind(String(userId),now()-86400).first();
      const ok=await env.DB.prepare(`SELECT COUNT(*) AS c FROM reaction_events e JOIN posts p ON p.id=e.post_id WHERE p.owner_user_id=? AND e.created_at>? AND e.status='success'`).bind(String(userId),now()-86400).first();
      await editMenu(env,chatId,messageId,'📊 <b>'+t(lang,'panel.stats')+'</b>\n\n🤖 '+t(lang,'lbl.active_soldiers')+': <b>'+(sc?sc.c:0)+'</b>\n📢 '+t(lang,'lbl.active_channels')+': <b>'+(cc?cc.c:0)+'</b>\n💥 '+t(lang,'lbl.total_reactions')+': <b>'+(ev?ev.c:0)+'</b>\n✅ '+t(lang,'lbl.successful')+': <b>'+(ok?ok.c:0)+'</b>',kb([[btn(lang,'refresh','my_stats','primary')],[btn(lang,'home','main_menu','primary')]]),userId);
      return;
    }
    if(!admin)return;
    if(data==='dashboard'){await showDashboard(env,chatId,userId,messageId);return;}
    if(data==='health_monitor'){
      const baseSql=`SELECT s.id,s.bot_username,s.status,s.last_seen,sh.consecutive_failures,sh.total_success,sh.total_failures,sh.last_error FROM soldiers s LEFT JOIN soldier_health sh ON sh.soldier_id=s.id`;
      let res;
      if(admin){res=await env.DB.prepare(baseSql+` ORDER BY CASE WHEN s.status='active' THEN 0 ELSE 1 END,s.id LIMIT 30`).all();}
      else{res=await env.DB.prepare(baseSql+` WHERE s.owner_user_id=? ORDER BY CASE WHEN s.status='active' THEN 0 ELSE 1 END,s.id LIMIT 30`).bind(String(userId)).all();}
      let body='';
      for(const s of(res.results||[])){
        const icon=s.status==='active'?'🟢':'💀';
        const name=s.bot_username?('@'+s.bot_username):('#'+s.id);
        body+=icon+' '+escapeHtml(name)+' · '+t(lang,'lbl.consec')+': <b>'+(s.consecutive_failures||0)+'</b> · ✅ '+(s.total_success||0)+' / ❌ '+(s.total_failures||0);
        if(s.last_error)body+='\n    └ '+escapeHtml(String(s.last_error).substring(0,60));
        body+='\n';
      }
      if(!body)body=t(lang,'word.none');
      await editMenu(env,chatId,messageId,'🏥 <b>'+t(lang,'panel.health')+'</b>\n\n'+body,kb([[btn(lang,'refresh','health_monitor','primary')],[btn(lang,'home','main_menu','primary')]]),userId);
      return;
    }
    if(data==='job_monitor'){
      const g=await env.DB.prepare('SELECT status,COUNT(*) AS c FROM jobs GROUP BY status').all();
      const m={};for(const r of(g.results||[]))m[r.status]=r.c;
      const fails=await env.DB.prepare(`SELECT j.emoji,j.error_msg,s.bot_username,j.completed_at FROM jobs j LEFT JOIN soldiers s ON s.id=j.soldier_id WHERE j.status='failed' ORDER BY COALESCE(j.completed_at,0) DESC LIMIT 10`).all();
      let body='';
      for(const f of(fails.results||[])){body+='❌ '+(f.emoji||'')+' '+(f.bot_username?'@'+escapeHtml(f.bot_username):'—')+' — '+escapeHtml(String(f.error_msg||'').substring(0,50))+'\n';}
      const text='📋 <b>'+t(lang,'panel.jobs')+'</b>\n\n⏳ '+t(lang,'dash.pending')+': <b>'+(m.pending||0)+'</b>\n🔄 '+t(lang,'dash.processing')+': <b>'+(m.processing||0)+'</b>\n✅ '+t(lang,'dash.completed')+': <b>'+(m.completed||0)+'</b>\n❌ '+t(lang,'dash.failed')+': <b>'+(m.failed||0)+'</b>'+(body?'\n\n<b>Last errors:</b>\n'+body:'');
      await editMenu(env,chatId,messageId,text,kb([[btn(lang,'refresh','job_monitor','primary')],[btn(lang,'home','main_menu','primary')]]),userId);
      return;
    }
    if(data==='all_users'||data.startsWith('userslist')){
      const act=data.startsWith('userslist:')?data.slice(10):'0';
      if(act==='new'||act==='full')await ulistStart(env,chatId,messageId,userId,lang,act);
      else if(act==='go')await ulistGo(env,chatId,messageId,userId,lang);
      else await ulistPanel(env,chatId,messageId,userId,lang,'');
      return;
    }
    if(data==='sys_settings'){
      const mode=await getSetting(env,'mode')||'private';
      const paused=(await getSetting(env,'system_paused'))==='true';
      const maint=(await getSetting(env,'maintenance'))==='true';
      const wurl=await getWorkerUrl(env,null);
      const text='⚙️ <b>'+t(lang,'panel.settings')+'</b>\n\n🌐 <b>'+t(lang,'lbl.mode')+':</b> '+t(lang,mode==='public'?'mode.public':'mode.private')+'\n⏸ <b>'+t(lang,'lbl.paused')+':</b> '+t(lang,paused?'word.yes':'word.no')+'\n🛠 <b>'+t(lang,'lbl.maintenance')+':</b> '+t(lang,maint?'word.yes':'word.no')+(wurl?'\n🔗 <b>Webhook:</b> <code>'+escapeHtml(wurl)+'</code>':'');
      await editMenu(env,chatId,messageId,text,kb([
        [btn(lang,mode==='public'?'mode_private':'mode_public','set_mode','primary')],
        [btn(lang,paused?'sys_resume':'sys_pause','set_pause',paused?'success':'danger')],
        [btn(lang,maint?'maint_end':'maint_start','set_maint',maint?'success':'danger')],
        [btn(lang,'home','main_menu','primary')]
      ]),userId);
      return;
    }
    if(data==='set_mode'){
      const cur=await getSetting(env,'mode')||'private';
      const next=cur==='public'?'private':'public';
      await setSetting(env,'mode',next);
      await logAudit(env,userId,'set_mode','setting',null,{mode:next});
      await routeCallback(env,userId,chatId,messageId,'sys_settings');
      return;
    }
    if(data==='set_pause'){
      const cur=(await getSetting(env,'system_paused'))==='true';
      await setSetting(env,'system_paused',cur?'false':'true');
      await logAudit(env,userId,'set_pause','setting',null,{paused:!cur});
      await routeCallback(env,userId,chatId,messageId,'sys_settings');
      return;
    }
    if(data==='set_maint'){
      const cur=(await getSetting(env,'maintenance'))==='true';
      await setSetting(env,'maintenance',cur?'false':'true');
      await logAudit(env,userId,'set_maint','setting',null,{maintenance:!cur});
      await routeCallback(env,userId,chatId,messageId,'sys_settings');
      return;
    }
    if(data==='set_photo'){
      await setState(env,userId,'awaiting_photo','');
      await editMenu(env,chatId,messageId,'🖼 <b>'+t(lang,'btn.photo')+'</b>\n\n'+t(lang,'prompt.photo'),kb([[btn(lang,'cancel','main_menu','danger')]]),userId);
      return;
    }
    if(data==='required_channels'){await requiredChannelsMenu(env,chatId,userId,'');return;}
    if(data==='add_required'){
      await setState(env,userId,'awaiting_required_channel','');
      await editMenu(env,chatId,messageId,'🔐 <b>'+t(lang,'panel.join')+'</b>\n\n'+t(lang,'prompt.required'),kb([[btn(lang,'cancel','required_channels','danger')]]),userId);
      return;
    }
    if(data.startsWith('del_req:')){
      const id=toInt(data.split(':')[1]);
      await env.DB.prepare('DELETE FROM required_channels WHERE id=?').bind(id).run();
      await routeCallback(env,userId,chatId,messageId,'required_channels');
      return;
    }
  }catch(e){console.error('[CALLBACK]',e&&(e.message||e),e&&e.stack);}
}
async function resolveChannelChat(env,msg,text){
  let chat=null;
  const fo=msg.forward_origin;
  if(fo&&fo.chat&&(fo.type==='chat'||fo.type==='channel'))chat=fo.chat;
  else if(msg.forward_from_chat)chat=msg.forward_from_chat;
  if(!chat&&text){
    const tt=String(text).trim();
    if(/^@[\w]{3,64}$/.test(tt)||/^-?\d{5,}$/.test(tt)){
      try{chat=await tgCall(masterToken(env),'getChat',{chat_id:tt});}catch(e){}
    }
  }
  return chat;
}
async function inputSoldierToken(env,msg,userId,origin,lang){
  const chatId=msg.chat.id;
  const lines=String(msg.text||'').split(/[\n]+/).map(s=>s.trim()).filter(Boolean);
  if(lines.length===0)return;
  if(lines.length>6){
    await sendText(env,chatId,'❌ '+t(lang,'err.token_max'));
    return;
  }
  const me=await getMasterMe(env);
  const base=await getWorkerUrl(env,origin);
  const seen=new Set();
  const results=[];
  for(const line of lines){
    results.push(await registerSoldierLine(env,userId,line,lang,me,base,seen));
  }
  try{await tgCall(masterToken(env),'deleteMessage',{chat_id:chatId,message_id:msg.message_id});}catch(e){}
  const okList=results.filter(r=>r.ok);
  const errList=results.filter(r=>!r.ok);
  if(okList.length===0){
    await sendText(env,chatId,errList.map(r=>r.msg).slice(0,10).join('\n'));
    return;
  }
  let notice='✅ <b>'+okList.length+'/'+results.length+'</b> '+t(lang,'ok.soldiers_added');
  if(errList.length)notice+='\n'+errList.map(r=>r.msg).slice(0,5).join('\n');
  await clearState(env,userId);
  await refreshHome(env,chatId,userId,notice+'\n⚠️ '+t(lang,'notice.admin_required'));
}
async function registerSoldierLine(env,userId,text,lang,me,base,seenInMsg){
  text=String(text||'').trim();
  if(seenInMsg.has(text))return{ok:false,msg:'♻️ <code>'+escapeHtml(text.substring(0,16))+'…</code> '+t(lang,'err.token_dup')};
  seenInMsg.add(text);
  if(!/^\d{6,12}:[A-Za-z0-9_-]{30,60}$/.test(text))return{ok:false,msg:'❌ '+t(lang,'err.token_format')};
  let info=null;
  try{info=await tgCall(text,'getMe',{},8000);}catch(e){}
  if(!info||!info.is_bot||!info.id)return{ok:false,msg:'❌ '+t(lang,'err.token_format')};
  if(me&&me.id===info.id)return{ok:false,msg:'❌ '+t(lang,'err.token_format')};
  const ex=await env.DB.prepare('SELECT id,owner_user_id,webhook_secret FROM soldiers WHERE bot_user_id=?').bind(info.id).first();
  if(ex&&ex.owner_user_id!==String(userId))return{ok:false,msg:'⛔ @'+escapeHtml(info.username||'?')+' '+t(lang,'err.soldier_owned')};
  const enc=await encryptToken(text,env);
  let soldierId,secret,existed=false;
  if(ex){
    soldierId=ex.id;secret=ex.webhook_secret;existed=true;
    await env.DB.prepare(`UPDATE soldiers SET encrypted_token=?,bot_username=?,status='active' WHERE id=?`).bind(enc,info.username||null,soldierId).run();
  }else{
    secret=randomHex(16);
    const r=await env.DB.prepare(`INSERT INTO soldiers(owner_user_id,encrypted_token,webhook_secret,bot_user_id,bot_username,status)VALUES(?,?,?,?,?, 'active')`).bind(String(userId),enc,secret,info.id,info.username||null).run();
    soldierId=r.meta?r.meta.last_row_id:null;
  }
  if(soldierId){
    try{
      await env.DB.batch([
        env.DB.prepare('INSERT OR IGNORE INTO soldier_health(soldier_id)VALUES(?)').bind(soldierId),
        env.DB.prepare(`INSERT OR IGNORE INTO soldier_channels(soldier_id,channel_id) SELECT ?,id FROM channels WHERE owner_user_id=? AND status='on'`).bind(soldierId,String(userId)),
        env.DB.prepare('INSERT INTO audit_logs(actor_id,action,target_type,target_id,metadata)VALUES(?,?,?,?,?)').bind(String(userId),ex?'readd_soldier':'add_soldier','soldier',String(soldierId),JSON.stringify({username:info.username||null}))
      ]);
    }catch(e){}
  }
  return{ok:true,msg:'✅ @'+escapeHtml(info.username||String(info.id))+(existed?' — '+t(lang,'notice.soldier_exists'):'')};
}
async function inputChannel(env,msg,userId,lang){
  const chatId=msg.chat.id;
  const chat=await resolveChannelChat(env,msg,String(msg.text||'').trim());
  if(!chat||!chat.id){await sendText(env,chatId,'❌ '+t(lang,'err.channel'));return;}
  if(chat.type!=='channel'){await sendText(env,chatId,'❌ '+t(lang,'err.not_channel'));return;}
  const chatIdStr=String(chat.id);
  const me=await getMasterMe(env);
  let botAdmin=false,userAdmin=false;
  try{const bm=await tgCall(masterToken(env),'getChatMember',{chat_id:chatIdStr,user_id:me&&me.id});botAdmin=(bm.status==='administrator'||bm.status==='creator');}catch(e){}
  try{const um=await tgCall(masterToken(env),'getChatMember',{chat_id:chatIdStr,user_id:parseInt(userId)});userAdmin=(um.status==='administrator'||um.status==='creator');}catch(e){}
  if(!userAdmin&&!botAdmin){
    await sendText(env,chatId,'❌ '+t(lang,'err.bot_not_admin'));
    return;
  }
  if(!userAdmin&&botAdmin){
    await sendText(env,chatId,'⛔ '+t(lang,'err.channel_denied'));
    return;
  }
  const ex=await env.DB.prepare('SELECT id,owner_user_id FROM channels WHERE chat_id=?').bind(chatIdStr).first();
  if(ex&&ex.owner_user_id!==String(userId)){
    await sendText(env,chatId,'❌ '+t(lang,'err.channel_owned'));
    await clearState(env,userId);
    await refreshHome(env,chatId,userId);
    return;
  }
  let chId;
  if(ex){
    chId=ex.id;
    await env.DB.prepare(`UPDATE channels SET title=?,status='on' WHERE id=?`).bind(chat.title||null,chId).run();
  }else{
    const r=await env.DB.prepare(`INSERT INTO channels(owner_user_id,chat_id,title,status)VALUES(?,?,?,'on')`).bind(String(userId),chatIdStr,chat.title||null).run();
    chId=r.meta?r.meta.last_row_id:null;
  }
  if(chId){
    try{await env.DB.prepare('INSERT OR IGNORE INTO channel_health(channel_id)VALUES(?)').bind(chId).run();}catch(e){}
    try{await linkChannelSoldiers(env,chId,String(userId));}catch(e){}
    try{await ensureChannelStrategy(env,chId,String(userId));}catch(e){}
  }
  await logAudit(env,userId,ex?'readd_channel':'add_channel','channel',chId,{chat_id:chatIdStr});
  await clearState(env,userId);
  let notice='✅ '+t(lang,'ok.channel')+'\n⚠️ '+t(lang,'notice.admin_required');
  if(userAdmin&&!botAdmin)notice+='\n🚫 '+t(lang,'err.bot_not_admin');
  await refreshHome(env,chatId,userId,notice);
}
async function inputStrategyName(env,msg,userId,lang){
  const name=String(msg.text||'').trim();
  if(!name||name.length>50){await sendText(env,msg.chat.id,'❌ '+t(lang,'err.name'));return;}
  await setState(env,userId,'awaiting_strategy_pool',name);
  await showMenu(env,msg.chat.id,'🎯 <b>'+t(lang,'btn.new_strategy')+': '+escapeHtml(name)+'</b>\n\n'+t(lang,'prompt.pool'),kb([[btn(lang,'cancel','strategy_mgr','danger')]]),userId);
}
async function inputStrategyPool(env,msg,userId,lang,st){
  const raw=String(msg.text||'');
  const tokens=raw.split(/[\n,،]+/).map(s=>s.trim()).filter(Boolean);
  const valid=[],invalid=[];
  for(const tk of tokens){
    let emojiPart=tk,count=1;
    const m=tk.match(/^(.*?)(\d{1,3})$/);
    if(m&&m[1]){emojiPart=m[1];count=parseInt(m[2],10)||1;}
    const e=normalizeEmoji(emojiPart);
    if(e){for(let i=0;i<Math.max(1,Math.min(count,99));i++)valid.push(e);}
    else invalid.push(tk);
  }
  if(valid.length===0){
    let errText='❌ '+t(lang,'err.pool');
    if(invalid.length)errText+='\n🚫 '+t(lang,'err.emoji_invalid',{list:invalid.slice(0,10).map(escapeHtml).join(' ')});
    await sendText(env,msg.chat.id,errText);
    return;
  }
  if(valid.length>300){
    await sendText(env,msg.chat.id,'❌ '+t(lang,'err.pool')+' (max 300)');
    return;
  }
  const name=String((st&&st.data)||'strategy');
  let sid=0;
  try{
    const r=await env.DB.prepare(
      `INSERT INTO strategies(owner_user_id,name,reaction_pool,distribution,timing_min,timing_max,soldier_selection,retry_attempts,retry_base_delay,rate_limit_max,content_type_policy) `+
      `VALUES(?,?,?,?,500,5000,'weighted',3,2000,10,NULL)`
    ).bind(String(userId),name,JSON.stringify(valid),'{}').run();
    sid=(r.meta&&r.meta.last_row_id)||0;
  }catch(e){
    console.error('STRATEGY_INSERT_ERROR:',e&&e.message);
    await sendText(env,msg.chat.id,'❌ '+t(lang,'err.db')+escapeHtml(e.message||'insert failed'));
    return;
  }
  await clearState(env,userId);
  await logAudit(env,userId,'add_strategy','strategy',sid,{name:name});
  let notice='✅ '+t(lang,'ok.strategy');
  if(invalid.length)notice+='\n⚠️ '+t(lang,'err.emoji_invalid',{list:invalid.slice(0,10).map(escapeHtml).join(' ')});
  await strategyDetailMenu(env,msg.chat.id,userId,sid,notice);
}
async function inputPhoto(env,msg,userId,lang){
  if(Array.isArray(msg.photo)&&msg.photo.length){
    const fid=msg.photo[msg.photo.length-1].file_id;
    await env.DB.prepare(`INSERT INTO menu_photos(owner_user_id,file_id)VALUES('_global',?)ON CONFLICT(owner_user_id)DO UPDATE SET file_id=excluded.file_id`).bind(fid).run();
    await clearState(env,userId);
    await refreshHome(env,msg.chat.id,userId,'✅ '+t(lang,'ok.photo_set'));
    return;
  }
  const text=String(msg.text||'').trim();
  if(text==='/remove'){
    await env.DB.prepare('DELETE FROM menu_photos').run();
    await clearState(env,userId);
    await refreshHome(env,msg.chat.id,userId,'✅ '+t(lang,'ok.photo_removed'));
    return;
  }
  await sendText(env,msg.chat.id,'❌ '+t(lang,'err.photo'));
}
async function inputRequiredChannel(env,msg,userId,lang){
  const chat=await resolveChannelChat(env,msg,String(msg.text||'').trim());
  if(!chat||!chat.id){await sendText(env,msg.chat.id,'❌ '+t(lang,'err.channel'));return;}
  const chatIdStr=String(chat.id);
  const me=await getMasterMe(env);
  let botAdmin=false;
  try{const bm=await tgCall(masterToken(env),'getChatMember',{chat_id:chatIdStr,user_id:me&&me.id});botAdmin=(bm.status==='administrator'||bm.status==='creator');}catch(e){}
  if(!botAdmin){
    await sendText(env,msg.chat.id,'❌ '+t(lang,'err.bot_not_admin'));
    return;
  }
  let link=null;
  if(chat.username){link='https://t.me/'+chat.username;}
  else{try{link=await tgCall(masterToken(env),'exportChatInviteLink',{chat_id:chatIdStr},8000);}catch(e){}}
  await env.DB.prepare(`INSERT INTO required_channels(chat_id,title,link)VALUES(?,?,?)ON CONFLICT(chat_id)DO UPDATE SET title=excluded.title,link=excluded.link`).bind(chatIdStr,chat.title||chat.username||null,link).run();
  await clearState(env,userId);
  await requiredChannelsMenu(env,msg.chat.id,userId,'✅ '+t(lang,'ok.required')+(link?'\n🔗 <a href="'+escapeHtml(link)+'">'+escapeHtml(link)+'</a>':'\n⚠️ No link'));
}
async function handleMasterMessage(env,msg,origin){
  try{
    if(!msg||!msg.chat||msg.chat.type!=='private'||!msg.from)return;
    const chatId=msg.chat.id;
    const userId=String(msg.from.id);
    const text=String(msg.text||'').trim();
    const hasPhoto=Array.isArray(msg.photo)&&msg.photo.length>0;
    if(!text&&!hasPhoto)return;
    await updateSession(env,userId,{username:msg.from.username||null});
    await rememberUser(env,msg.from);
    const lang=await getLang(env,userId);
    let admin=await getAdmin(env,userId);
    const envAdmins=adminIds(env);
    if(!admin&&envAdmins.includes(userId)){
      await env.DB.prepare(`INSERT OR IGNORE INTO admins(user_id,role)VALUES(?,'OWNER')`).bind(userId).run();
      admin=await getAdmin(env,userId);
    }
    if(text==='/start'){
      await clearState(env,userId);
      if(admin){await adminMenu(env,chatId,userId,null,true);return;}
      await userMenu(env,chatId,userId,null,true);
      return;
    }
    if(text==='/setup'||text==='/sync'){
      if(!admin){
        const c=await env.DB.prepare('SELECT COUNT(*) AS c FROM admins').first();
        if((c&&c.c===0&&envAdmins.length===0)||envAdmins.includes(userId)){
          await env.DB.prepare(`INSERT OR IGNORE INTO admins(user_id,role)VALUES(?,'OWNER')`).bind(userId).run();
          admin=await getAdmin(env,userId);
        }
      }
      if(!admin){await sendText(env,chatId,'❌ '+t(lang,'err.denied'));return;}
      const base=await getWorkerUrl(env,origin);
      const report=[];
      if(base){
        try{
          await setupMasterWebhook(env,base);
          report.push('✅ Master webhook: <code>'+escapeHtml(base)+'</code>');
        }catch(e){report.push('❌ Master webhook: '+escapeHtml(e.description||'error'));}
        let n=0;
        try{n=await syncSoldierWebhooks(env,base,null);}catch(e){}
        report.push('🪖 '+t(lang,'dash.soldiers')+': '+n+(n>=40?' ⚠️ limit 40':''));
      }else{report.push('⚠️ Worker URL unknown');}
      await sendText(env,chatId,'✅ '+t(lang,'ok.synced')+'\n'+report.join('\n'));
      return;
    }
      if(text==='/debug'){
      if(!admin){await sendText(env,chatId,'❌ '+t(lang,'err.denied'));return;}
      const report=[];
      try{
        const wi=await tgCall(masterToken(env),'getWebhookInfo',{},8000);
        report.push('🔗 WEBHOOK','URL: '+(wi.url||'❌ NOT SET'),'allowed_updates: '+(wi.allowed_updates&&wi.allowed_updates.length?wi.allowed_updates.join(', '):'(all → شامل channel_post)'),'pending: '+(wi.pending_update_count||0));
        if(wi.last_error_message)report.push('⚠️ LAST DELIVERY ERROR: '+wi.last_error_message);
      }catch(e){report.push('❌ getWebhookInfo: '+(e.description||e.message));}
      try{
        const chs=await env.DB.prepare('SELECT id,chat_id,title,status FROM channels ORDER BY id').all();
        report.push('','📢 CHANNELS');
        if(!(chs.results||[]).length)report.push('❌ NONE');
        for(const c of(chs.results||[]))report.push('#'+c.id+' | '+String(c.chat_id)+' | '+(String(c.title||'-'))+' | '+(c.status==='on'?'🟢':'🔴'));
      }catch(e){report.push('❌ '+e.message);}
      try{
        const sol=await env.DB.prepare('SELECT id,bot_username,status FROM soldiers ORDER BY id LIMIT 15').all();
        report.push('','🪖 SOLDIERS');
        if(!(sol.results||[]).length)report.push('❌ NONE');
        for(const s of(sol.results||[]))report.push('#'+s.id+' | @'+(String(s.bot_username||'?'))+' | '+(s.status==='active'?'🟢':'💀'));
      }catch(e){report.push('❌ '+e.message);}
      try{
        const lc=await env.DB.prepare('SELECT COUNT(*) AS c FROM soldier_channels').first();
        const ls=await env.DB.prepare('SELECT channel_id,strategy_id FROM channel_strategies').all();
        report.push('','🔗 LINKS','soldier↔channel: '+((lc&&lc.c)||0));
        if(!(ls.results||[]).length)report.push('strategy↔channel: ❌ NONE (خودترمیم در پست بعدی)');
        for(const l of(ls.results||[]))report.push('strategy↔channel: ch#'+l.channel_id+' → strat#'+l.strategy_id);
      }catch(e){}
      try{
        const st=await env.DB.prepare('SELECT id,name,reaction_pool FROM strategies ORDER BY id DESC LIMIT 5').all();
        report.push('','🎯 STRATEGIES');
        if(!(st.results||[]).length)report.push('❌ NONE');
        for(const s of(st.results||[]))report.push('#'+s.id+' | '+(String(s.name))+' | '+(String(s.reaction_pool)));
      }catch(e){}
      try{
        const p=await env.DB.prepare('SELECT id,channel_id,message_id,status FROM posts ORDER BY id DESC LIMIT 3').all();
        report.push('','📮 LAST POSTS');
        if(!(p.results||[]).length)report.push('❌ NONE — پست کانال به ورکر نمی‌رسد!');
        for(const x of(p.results||[]))report.push('#'+x.id+' | ch#'+x.channel_id+' | msg '+x.message_id+' | '+x.status);
      }catch(e){}
      try{
        const j=await env.DB.prepare('SELECT id,emoji,status,attempts,error_code,error_msg FROM jobs ORDER BY id DESC LIMIT 5').all();
        report.push('','📋 LAST JOBS');
        if(!(j.results||[]).length)report.push('❌ NONE — enqueue اجرا نشد!');
        for(const x of(j.results||[]))report.push('#'+x.id+' | '+(x.emoji||'')+' | '+x.status+' | tries:'+(x.attempts||0)+(x.error_msg?' | ⚠️ '+(String(x.error_msg).substring(0,80)):''));
      }catch(e){}
      const full='🔍 DEBUG REPORT\n\n'+report.join('\n');
      for(let i=0;i<full.length;i+=2500){
        await sendText(env,chatId,escapeHtml(full.substring(i,i+2500)));
      }
      return;
    }
    if(text==='/cancel'){await clearState(env,userId);await refreshHome(env,chatId,userId);return;}
    const st=await getState(env,userId);
    if(st){
      switch(st.step){
        case 'awaiting_soldier_token': if(text)return await inputSoldierToken(env,msg,userId,origin,lang); break;
        case 'awaiting_channel_forward': if(text||msg.forward_origin||msg.forward_from_chat)return await inputChannel(env,msg,userId,lang); break;
        case 'awaiting_strategy_name': if(text)return await inputStrategyName(env,msg,userId,lang); break;
        case 'awaiting_strategy_pool': if(text)return await inputStrategyPool(env,msg,userId,lang,st); break;
        case 'awaiting_photo': return await inputPhoto(env,msg,userId,lang);
        case 'awaiting_required_channel': if(text||msg.forward_origin||msg.forward_from_chat)return await inputRequiredChannel(env,msg,userId,lang); break;
      }
    }
    if(admin){await refreshHome(env,chatId,userId);return;}
  }catch(e){console.error('[MASTER_MSG]',e&&(e.message||e),e&&e.stack);}
}
async function handleMasterUpdate(env,ctx,update,origin){
  try{
    if(dupUpdate(update,'m'))return;
    if(update.channel_post){await handleChannelPost(env,ctx,update.channel_post);return;}
    if(update.edited_channel_post)return;
    const cq=update.callback_query;
    if(cq&&cq.message&&cq.from){
      if(!rateOk(String(cq.from.id))){await answerCbq(env,cq.id,t(DEFAULT_LANG,'err.slow'));return;}
      try{await handleCallback(env,cq,String(cq.from.id));}catch(e){}
      return;
    }
    const m=update.message;
    if(m){
      if(m.from&&!rateOk(String(m.from.id)))return;
      try{await handleMasterMessage(env,m,origin);}catch(e){}
    }
  }catch(e){}
}
async function handleSoldierUpdate(env,ctx,update,secret){
  try{
    if(dupUpdate(update,'s'+secret))return;
    if(update.channel_post){await handleChannelPost(env,ctx,update.channel_post);}
  }catch(e){console.error('[SOLDIER_UPDATE]',e&&(e.message||e),e&&e.stack);}
}
let __workerUrlStored=false,__lastSweep=0;
function sweepAndOk(env,ctx){
  try{
    if(ctx&&ctx.waitUntil&&Date.now()-__lastSweep>15000){
      __lastSweep=Date.now();
      ctx.waitUntil(sweepPendingJobs(env).catch(()=>{}));
    }
  }catch(e){}
  return new Response('OK',{status:200});
}
export default{
  async fetch(request,env,ctx){
    try{
      const url=new URL(request.url);
      await initOnce(env);
      if(request.method==='GET'){
        const p=url.pathname;
        if(p==='/'||p==='/health')return new Response(JSON.stringify({ok:true,version:VERSION,service:'reaction-army'}),{headers:{'Content-Type':'application/json'}});
        if(p==='/setup'||p==='/install'){
          const key=url.searchParams.get('key')||'';
          const ms=env.MASTER_WEBHOOK_SECRET||'';
          const okKey=(ms&&timingSafeEqual(key,ms))||(env.BOT_TOKEN&&timingSafeEqual(key,env.BOT_TOKEN));
          if(!okKey)return new Response('Forbidden',{status:403});
          const base=(env.WEBHOOK_URL||url.origin).replace(/\/+$/,'');
          try{await setupMasterWebhook(env,base);}
          catch(e){return new Response('setWebhook failed: '+(e.description||e.message),{status:500});}
          let n=0;try{n=await syncSoldierWebhooks(env,base,null,toInt(url.searchParams.get('offset')),40);}catch(e){}
          return new Response('OK. Master webhook set, soldiers synced: '+n+(n>=40?' — more may remain, open the same URL again with &offset=N':''));
        }
        return new Response('Not Found',{status:404});
      }
      if(request.method!=='POST')return new Response('Method Not Allowed',{status:405});
      if(!env.WEBHOOK_URL&&!__workerUrlStored){
        try{await setWorkerUrl(env,url.origin);}catch(e){}
        __workerUrlStored=true;
      }
      let update=null;
      try{update=await request.json();}catch(e){}
      if(!update||typeof update!=='object')return new Response('Bad Request',{status:400});
      const segs=decodeURIComponent(url.pathname).split('/').map(s=>s.trim()).filter(Boolean);
      const mtoken=masterToken(env);
      const msecret=await getMasterSecret(env);
      for(const seg of segs){
        if(!seg||seg.length<8)continue;
        const isMaster=(msecret&&timingSafeEqual(seg,msecret))||(mtoken&&(timingSafeEqual(seg,mtoken)||timingSafeEqual(seg,'bot'+mtoken)));
        if(isMaster){
          const sh=request.headers.get('X-Telegram-Bot-Api-Secret-Token');
          if(sh&&msecret&&!timingSafeEqual(sh,msecret))return new Response('Forbidden',{status:403});
          await handleMasterUpdate(env,ctx,update,url.origin);
          return sweepAndOk(env,ctx);
        }
        const owner=await getOwnerFromSecret(env,seg);
        if(owner){await handleSoldierUpdate(env,ctx,update,seg);return sweepAndOk(env,ctx);}
      }
      if(['/webhook','/hook','/telegram','/tg'].includes(url.pathname)){
        const hdr=request.headers.get('X-Telegram-Bot-Api-Secret-Token')||'';
        if(env.MASTER_WEBHOOK_SECRET&&hdr&&timingSafeEqual(hdr,env.MASTER_WEBHOOK_SECRET)){
          await handleMasterUpdate(env,ctx,update,url.origin);
          return sweepAndOk(env,ctx);
        }
      }
      return new Response('Not Found',{status:404});
    }catch(e){return new Response('Internal Error',{status:200});}
  },
  async scheduled(event,env,ctx){
    await initOnce(env);
    await ulistCron(env);
    try{
      await recheckDeadSoldiers(env);
      try{await env.DB.prepare(`UPDATE jobs SET status='failed',completed_at=?,error_msg='soldier inactive' WHERE status IN ('pending','processing') AND soldier_id IN (SELECT id FROM soldiers WHERE status<>'active')`).bind(now()).run();}catch(e){}
      for(const o of await pendingOwners(env,3))await processJobs(env,o,10);
      await cleanupOld(env);
    }catch(e){}
  }
};
async function getOwnerFromSecret(env,secret){try{const r=await env.DB.prepare('SELECT owner_user_id FROM soldiers WHERE webhook_secret=?').bind(secret).first();return r?r.owner_user_id:null;}catch(e){return null;}}
