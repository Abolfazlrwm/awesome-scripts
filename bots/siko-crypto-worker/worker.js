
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

🛠 آموزش استقرار ۰ تا ۱۰۰

📋 پیش‌نیاز:
- اکانت رایگان Cloudflare
- توکن ربات از @BotFather
- آیدی عددی خودتان (از ربات‌هایی مثل @userinfobot)

══════════════════════════════════════════════════════════════════════════════════

1️⃣ ساخت ربات
در @BotFather دستور /newbot را بزنید، نام و یوزرنیم (پایان‌یافته با bot) را بدهید و توکن را کپی کنید.

2️⃣ ساخت Worker
Cloudflare Dashboard → Workers & Pages → Create → Create Worker → یک نام بدهید → Deploy
سپس Edit code را بزنید، کد پیش‌فرض را کامل پاک کنید، محتوای worker.js را جایگذاری کنید و Deploy را بزنید.

3️⃣ ساخت دیتابیس D1
Storage & Databases → D1 SQL Database → Create Database → یک نام بدهید (مثلاً crypto-bot-db) → Create
❗️ ساخت جدول دستی لازم نیست؛ خود ربات همه را می‌سازد.

4️⃣ اتصال دیتابیس به Worker
Worker شما → Settings → Bindings → Add → D1 Database
- Variable name: DB (دقیقاً همین، با حروف بزرگ)
- دیتابیس ساخته‌شده را انتخاب کنید و ذخیره کنید.

5️⃣ تنظیم متغیرها
Settings → Variables and Secrets → Add:

🔹 BOT_TOKEN (نوع Secret): توکن ربات
🔹 ADMIN_ID (نوع Text): آیدی عددی شما. برای چند ادمین با کاما جدا کنید، مثلاً 123456,789012
🔹 setup_key (نوع Secret): یک رمز طولانی دلخواه که فقط خودتان می‌دانید

⚠️ نام setup_key باید دقیقاً با حروف کوچک باشد.
پس از ذخیره، Deploy کنید.


6️⃣ فعال‌سازی Cron (بسیار مهم)
Worker → Settings → Trigger Events → Cron Triggers → Add
عبارت زیر را وارد کنید (اجرا در هر دقیقه):
* * * * *

⚠️ بدون Cron این‌ها کار نمی‌کنند: هشدارها، خرید دوره‌ای DCA، نتیجه‌ی پیش‌بینی و دوئل، بستن فصل ماهانه، پیام همگانی (بدون صف) و پاک‌سازی دیتابیس.

7️⃣ صف پیام همگانی (اختیاری)
Queues → Create Queue (مثلاً broadcast-queue)
سپس در Worker → Settings → Bindings → Add → Queue:
- Variable name: BROADCAST_QUEUE
در تنظیمات همان صف، Consumer را اضافه کنید و Worker خودتان را انتخاب کنید.
اگر این مرحله را انجام ندهید، پیام همگانی با Cron هر دقیقه پخش می‌شود؛ کارکرد درست دارد، فقط کندتر است.

8️⃣ راه‌اندازی نهایی
این آدرس را در مرورگر باز کنید:
https://نام-ورکر.زیردامنه-شما.workers.dev/setup?key=مقدار_setup_key

اگر صفحه‌ی سبز «✅ سامانه با موفقیت راه‌اندازی گردید» را دیدید، این کارها انجام شده:
- ساخت جداول و ایندکس‌ها و افزودن مأموریت‌ها و اچیومنت‌های پیش‌فرض
- ثبت وب‌هوک امن با Secret Token
- ثبت منوی دستورات در تلگرام

9️⃣ تست
در ربات /start و بعد /admin را بزنید و یک BTC بفرستید.

🔧 عیب‌یابی سریع:
- صفحه‌ی ۴۰۳ → setup_key اشتباه است
- خطای DB → بایندینگ DB یا نام آن را بررسی کنید
- ربات جواب نمی‌دهد → دوباره /setup را باز کنید
- قیمت نمی‌آید → در ربات /debug BTC بزنید تا وضعیت منابع دیده شود
- هشدار نمی‌آید → Cron را بررسی کنید

♻️ بعد از هر تغییر در BOT_TOKEN یا setup_key، و بعد از هر آپدیت کد، یک بار دوباره /setup را باز کنید. داده‌ها پاک نمی‌شوند و جدول‌ها و ستون‌های جدید خودکار اضافه می‌شوند.

🔐 setup_key و توکن را هرگز در کانال یا کد منتشر نکنید.
*/

const BROWSER_HEADERS = {
  "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
  "Accept": "application/json"
};
const POPULAR_SYMBOLS = ["BTC", "ETH", "SOL", "BNB", "XRP", "DOGE", "TON", "ADA"];
const COIN_ALIASES = {
  "BTC": ["BTC", "BITCOIN", "بیت کوین", "بیتکوین", "بیت‌کوین", "بیت"],
  "ETH": ["ETH", "ETHEREUM", "اتریوم", "اتر", "ایث"],
  "SOL": ["SOL", "SOLANA", "سولانا", "سول"],
  "BNB": ["BNB", "BINANCE", "بایننس کوین", "بایننسکوین", "بی ان بی"],
  "XRP": ["XRP", "RIPPLE", "ریپل"],
  "DOGE": ["DOGE", "DOGECOIN", "دوج کوین", "دوجکوین", "دوج"],
  "TON": ["TON", "TONCOIN", "تون کوین", "تونکوین", "تون"],
  "ADA": ["ADA", "CARDANO", "کاردانو", "آدا"],
  "TRX": ["TRX", "TRON", "ترون"],
  "AVAX": ["AVAX", "AVALANCHE", "اولنچ", "آوالانچ"],
  "LINK": ["LINK", "CHAINLINK", "چین لینک", "چینلینک"],
  "DOT": ["DOT", "POLKADOT", "پولکادات"],
  "SHIB": ["SHIB", "SHIBA", "شیبا", "شیبا اینو"],
  "PEPE": ["PEPE", "پپه"],
  "NOT": ["NOT", "NOTCOIN", "نات کوین", "ناتکوین", "نات"]
};
const USD_PROVIDERS = [
  {
    name: "Coinbase",
    tier: "A",
    fetch: async (s) => {
      const d = await httpJson(`https://api.exchange.coinbase.com/products/${s}-USD/stats`, 2800);
      return parsePriceResult(+d.last, calcPct(+d.last, +d.open));
    }
  },
  {
    name: "Bybit",
    tier: "A",
    fetch: async (s) => {
      const d = await httpJson(`https://api.bybit.com/v5/market/tickers?category=spot&symbol=${s}USDT`, 2800);
      const row = d?.result?.list?.[0];
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.lastPrice, (+row.price24hPcnt) * 100);
    }
  },
  {
    name: "KuCoin",
    tier: "A",
    fetch: async (s) => {
      const d = await httpJson(`https://api.kucoin.com/api/v1/market/stats?symbol=${s}-USDT`, 2800);
      const row = d?.data;
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.last, (+row.changeRate) * 100);
    }
  },
  {
    name: "MEXC",
    tier: "A",
    fetch: async (s) => {
      const d = await httpJson(`https://api.mexc.com/api/v3/ticker/24hr?symbol=${s}USDT`, 2800);
      return parsePriceResult(+d.lastPrice, calcPct(+d.lastPrice, +d.openPrice));
    }
  },
  {
    name: "CoinEx",
    tier: "A",
    fetch: async (s) => {
      const d = await httpJson(`https://api.coinex.com/v2/spot/ticker?market=${s}USDT`, 2800);
      const row = d?.data?.[0];
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.last, calcPct(+row.last, +row.open));
    }
  },
  {
    name: "BingX",
    tier: "A",
    fetch: async (s) => {
      const d = await httpJson(`https://open-api.bingx.com/openApi/spot/v1/ticker/24hr?symbol=${s}-USDT`, 2800);
      const row = Array.isArray(d?.data) ? d.data[0] : d?.data;
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.lastPrice, +row.priceChangePercent);
    }
  },
  {
    name: "Kraken",
    tier: "B",
    fetch: async (s) => {
      const k = { BTC: "XBT", DOGE: "XDG" }[s] || s;
      const d = await httpJson(`https://api.kraken.com/0/public/Ticker?pair=${k}USD`, 3200);
      if (d.error && d.error.length) throw new Error(d.error[0]);
      const row = Object.values(d?.result || {})[0];
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.c[0], calcPct(+row.c[0], +row.o));
    }
  },
  {
    name: "Bitstamp",
    tier: "B",
    fetch: async (s) => {
      const d = await httpJson(`https://www.bitstamp.net/api/v2/ticker/${s.toLowerCase()}usd/`, 3200);
      return parsePriceResult(+d.last, d.percent_change_24 !== undefined ? +d.percent_change_24 : calcPct(+d.last, +d.open));
    }
  },
  {
    name: "Gate.io",
    tier: "B",
    fetch: async (s) => {
      const d = await httpJson(`https://api.gateio.ws/api/v4/spot/tickers?currency_pair=${s}_USDT`, 3200);
      const row = Array.isArray(d) ? d[0] : null;
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.last, +row.change_percentage);
    }
  },
  {
    name: "XT.com",
    tier: "B",
    fetch: async (s) => {
      const d = await httpJson(`https://sapi.xt.com/v4/public/ticker/24h?symbol=${s.toLowerCase()}_usdt`, 3200);
      const row = d?.result?.[0];
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.c, (+row.cr) * 100);
    }
  },
  {
    name: "Crypto.com",
    tier: "C",
    fetch: async (s) => {
      const d = await httpJson(`https://api.crypto.com/exchange/v1/public/get-tickers?instrument_name=${s}_USDT`, 3200);
      const row = d?.result?.data?.[0];
      if (!row) throw new Error("empty");
      return parsePriceResult(+row.a, (+row.c) * 100);
    }
  },
  {
    name: "DefiLlama",
    tier: "C",
    fetch: async (s, env) => {
      const id = await resolveCoinGeckoId(env, s);
      const d = await httpJson(`https://coins.llama.fi/prices/current/coingecko:${id}`, 3200);
      const coin = d?.coins?.[`coingecko:${id}`];
      if (!coin) throw new Error("empty");
      return parsePriceResult(+coin.price, 0);
    }
  }
];
const TOMAN_PROVIDERS = [
  {
    name: "بیت‌پین (Bitpin)",
    tier: "A",
    fetch: async () => {
      const d = await httpJson("https://api.bitpin.ir/v1/mkt/markets/", 2800);
      const row = d?.results?.find(m => m.code === "USDT_IRT" || m.code === "USDT_TMN" || (m.currency1?.code === "USDT" && m.currency2?.code === "IRT"));
      return validateTomanRange(+row?.price);
    }
  },
  {
    name: "تترلند (TetherLand)",
    tier: "A",
    fetch: async () => {
      const d = await httpJson("https://api.tetherland.com/currencies", 2800);
      return validateTomanRange(+d?.data?.currencies?.USDT?.price);
    }
  },
  {
    name: "نوبیتکس (Nobitex apiv2)",
    tier: "A",
    fetch: async () => {
      const d = await httpJson("https://apiv2.nobitex.ir/market/stats?srcCurrency=usdt&dstCurrency=rls", 2800);
      return validateTomanRange((+d?.stats?.["usdt-rls"]?.latest) / 10);
    }
  },
  {
    name: "نوبیتکس کندل (Nobitex UDF)",
    tier: "A",
    fetch: async () => {
      const now = Math.floor(Date.now() / 1000);
      const d = await httpJson(`https://apiv2.nobitex.ir/market/udf/history?symbol=USDTIRT&resolution=60&from=${now - 86400}&to=${now}`, 2800);
      const c = d?.c;
      if (!Array.isArray(c) || !c.length) throw new Error("empty");
      return validateTomanRange(+c[c.length - 1]);
    }
  },
  {
    name: "اکسیر (Exir Ticker)",
    tier: "A",
    fetch: async () => {
      const d = await httpJson("https://api.exir.io/v2/ticker?symbol=usdt-irt", 2800);
      return validateTomanRange(+d?.last);
    }
  },
  {
    name: "اکسیر بوک (Exir Book)",
    tier: "B",
    fetch: async () => {
      const d = await httpJson("https://api.exir.io/v2/orderbook?symbol=usdt-irt", 3000);
      const asks = d?.["usdt-irt"]?.asks;
      return validateTomanRange(+asks?.[0]?.[0]);
    }
  },
  {
    name: "شبکه طلا و ارز (TGJU)",
    tier: "B",
    fetch: async () => {
      const d = await httpJson("https://call.tgju.org/ajax.json", 3000);
      const item = d?.current?.crypto_usdt || d?.current?.price_dollar_rl;
      const raw = parseFloat(String(item?.p || item?.dp || "").replace(/,/g, ""));
      return validateTomanRange(item?.p ? raw / 10 : raw);
    }
  },
  {
    name: "TGJU سرور ۵ (TGJU Call5)",
    tier: "B",
    fetch: async () => {
      const d = await httpJson("https://call5.tgju.org/ajax.json", 3000);
      const item = d?.current?.crypto_usdt || d?.current?.price_dollar_rl;
      const raw = parseFloat(String(item?.p || item?.dp || "").replace(/,/g, ""));
      return validateTomanRange(item?.p ? raw / 10 : raw);
    }
  },
  {
    name: "نوسان (Navasan CDN)",
    tier: "C",
    fetch: async () => {
      const d = await httpJson("https://raw.githubusercontent.com/HosseinOdd/Navasan-API/main/data/fiat.json", 3200);
      const val = d?.usd?.value || d?.usdt?.value;
      return validateTomanRange(parseFloat(String(val || "").replace(/,/g, "")));
    }
  }
];
const SYMBOL_RE = /^[A-Z0-9]{2,12}$/;
const MAX_WATCHLIST = 25;
const CANCEL_KB = { inline_keyboard: [[{ text: "✖️ انصراف", callback_data: "nav_home" }]] };
const ADMIN_CANCEL_KB = { inline_keyboard: [[{ text: "✖️ انصراف", callback_data: "nav_admin" }]] };
const HTML_HEADERS = {
  "Content-Type": "text/html; charset=UTF-8",
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "DENY",
  "Referrer-Policy": "no-referrer",
  "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
};
const AMBIGUOUS_ALIASES = new Set(["not", "link", "dot", "ton", "sol", "ada", "نات", "تون", "بیت", "اتر", "سول", "آدا", "دوج", "ایث", "شیبا", "اولنچ"]);
let WEBHOOK_SECRET_MEMO = null;
function isValidSymbol(s) {
  return typeof s === "string" && SYMBOL_RE.test(s);
}
function safeEqual(a, b) {
  const x = String(a ?? "");
  const y = String(b ?? "");
  let diff = x.length ^ y.length;
  const len = Math.max(x.length, y.length);
  for (let i = 0; i < len; i++) diff |= (x.charCodeAt(i) || 0) ^ (y.charCodeAt(i) || 0);
  return diff === 0;
}
function homeInlineKeyboard() {
  const coins = POPULAR_SYMBOLS.map(sym => ({ text: sym, callback_data: `p_ref_${sym}` }));
  return {
    inline_keyboard: [
      coins.slice(0, 4),
      coins.slice(4, 8),
      [{ text: "🔔 هشدارها", callback_data: "nav_alerts" }, { text: "⭐ واچ‌لیست", callback_data: "nav_watchlist" }],
      [{ text: "💼 پرتفوی", callback_data: "nav_portfolio" }, { text: "🎮 بازی و چالش", callback_data: "nav_games" }],
      [{ text: "🎯 مأموریت‌ها", callback_data: "nav_missions" }, { text: "⚙️ تنظیمات", callback_data: "nav_settings" }]
    ]
  };
}
function isAmbiguousGroupTrigger(raw) {
  const t = normalizeQueryText(raw);
  const coin = findCoinInText(t);
  if (!coin || !AMBIGUOUS_ALIASES.has(coin.alias)) return false;
  const words = t.split(" ").length;
  return !(words === 1 || /\d/.test(t) || /(قیمت|price)/.test(t));
}
async function addToWatchlist(env, userId, sym) {
  const dup = await env.DB.prepare("SELECT id FROM watchlist WHERE user_id=? AND symbol=?").bind(String(userId), sym).first();
  if (dup) return "exists";
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM watchlist WHERE user_id=?").bind(String(userId)).first();
  if ((cnt?.c || 0) >= MAX_WATCHLIST) return "full";
  await env.DB.prepare("INSERT INTO watchlist(user_id, symbol, created_at) VALUES(?,?,?)").bind(String(userId), sym, Date.now()).run();
  return "added";
}
function esc(s) {
  if (s === null || s === undefined) return "";
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function calcPct(last, open) {
  return open > 0 ? ((last - open) / open) * 100 : 0;
}
function parsePriceResult(last, change) {
  if (!(last > 0)) throw new Error("empty");
  return { price: last, changePercent: Number.isFinite(change) ? change : 0 };
}
function validateTomanRange(v) {
  const val = parseFloat(v);
  if (!val || val < 150000 || val > 600000) throw new Error("out_of_market_bounds");
  return val;
}
function formatMagnitude(num, decimals) {
  if (!Number.isFinite(num)) return "0";
  return num.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
}
function autoDecimals(price) {
  if (price >= 1000) return 2;
  if (price >= 1) return 3;
  if (price >= 0.001) return 6;
  return 8;
}
function normalizeDigits(str) {
  if (!str) return "";
  return String(str)
    .replace(/[۰-۹]/g, d => "۰۱۲۳۴۵۶۷۸۹".indexOf(d))
    .replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d))
    .replace(/,/g, "")
    .trim();
}
function sha256Hex(str) {
  const buffer = new TextEncoder().encode(str);
  return crypto.subtle.digest("SHA-256", buffer).then(hash => {
    return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, "0")).join("");
  });
}
async function computeWebhookSecret(token, key) {
  const raw = `${token}:${key}:SIKO_CRYPTO_WEBHOOK_V3`;
  if (WEBHOOK_SECRET_MEMO && WEBHOOK_SECRET_MEMO.raw === raw) return WEBHOOK_SECRET_MEMO.val;
  const hex = await sha256Hex(raw);
  const val = hex.slice(0, 48);
  WEBHOOK_SECRET_MEMO = { raw, val };
  return val;
}
async function httpJson(url, ms = 3200) {
  return await withOutbound(async () => {
    const res = await fetch(url, {
      headers: BROWSER_HEADERS,
      signal: AbortSignal.timeout(ms)
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  });
}
async function safeEditMessage(env, chatId, messageId, text, keyboard) {
  const payload = {
    chat_id: chatId,
    message_id: messageId,
    text: withFooter(text),
    parse_mode: "HTML",
    disable_web_page_preview: true
  };
  if (keyboard) payload.reply_markup = keyboard;
  const res = await tg(env, "editMessageText", payload);
  if (!res?.ok && !res?.description?.includes("message is not modified")) {
    await safeSendMessage(env, chatId, text, keyboard);
  }
}
async function safeSendMessage(env, chatId, text, keyboard, replyParams) {
  const payload = {
    chat_id: chatId,
    text: withFooter(text),
    parse_mode: "HTML",
    disable_web_page_preview: true
  };
  if (keyboard) payload.reply_markup = keyboard;
  if (replyParams) payload.reply_parameters = replyParams;
  return await tg(env, "sendMessage", payload);
}
async function safeAnswerCallback(env, callbackQueryId, text, showAlert = false) {
  const payload = { callback_query_id: callbackQueryId, show_alert: showAlert };
  if (text) payload.text = text;
  return await tg(env, "answerCallbackQuery", payload);
}
function parseAdminIds(adminStr) {
  return String(adminStr || "")
    .split(",")
    .map(x => x.trim())
    .filter(Boolean);
}
function isUserAdmin(env, userId) {
  const admins = parseAdminIds(env.ADMIN_ID);
  return admins.includes(String(userId));
}
const MEMORY_CACHE = new Map();
function getMemoryCache(key, ttlSec) {
  const item = MEMORY_CACHE.get(key);
  if (item && Date.now() - item.ts < ttlSec * 1000) return item.val;
  return null;
}
function setMemoryCache(key, val) {
  if (MEMORY_CACHE.size > 2000) {
    const oldestKey = MEMORY_CACHE.keys().next().value;
    MEMORY_CACHE.delete(oldestKey);
  }
  MEMORY_CACHE.set(key, { val, ts: Date.now() });
}
const SINGLE_FLIGHT_PROMISES = new Map();
function runSingleFlight(key, factory) {
  if (SINGLE_FLIGHT_PROMISES.has(key)) {
    return SINGLE_FLIGHT_PROMISES.get(key);
  }
  const promise = (async () => {
    try {
      return await factory();
    } finally {
      SINGLE_FLIGHT_PROMISES.delete(key);
    }
  })();
  SINGLE_FLIGHT_PROMISES.set(key, promise);
  return promise;
}
async function executeMigrations(env) {
  const schemas = [
    `CREATE TABLE IF NOT EXISTS users (
      chat_id TEXT PRIMARY KEY,
      username TEXT,
      first_name TEXT,
      last_name TEXT,
      lang TEXT DEFAULT 'fa',
      is_admin INTEGER DEFAULT 0,
      is_blocked INTEGER DEFAULT 0,
      xp INTEGER DEFAULT 0,
      level INTEGER DEFAULT 1,
      streak INTEGER DEFAULT 1,
      last_streak_ts INTEGER DEFAULT 0,
      streak_freezes INTEGER DEFAULT 1,
      paper_balance REAL DEFAULT 10000.0,
      created_at INTEGER,
      last_seen INTEGER,
      interaction_count INTEGER DEFAULT 1,
      settings TEXT,
      quiet_hours INTEGER DEFAULT 0,
      last_daily_reward INTEGER DEFAULT 0,
      realized_pnl REAL DEFAULT 0,
      quiz_correct INTEGER DEFAULT 0,
      pred_wins INTEGER DEFAULT 0,
      duel_wins INTEGER DEFAULT 0
    )`,
    `CREATE TABLE IF NOT EXISTS chats (
      chat_id TEXT PRIMARY KEY,
      type TEXT,
      title TEXT,
      username TEXT,
      is_active INTEGER DEFAULT 1,
      created_at INTEGER,
      updated_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS states (
      user_id TEXT,
      chat_id TEXT,
      step TEXT,
      data TEXT,
      updated_at INTEGER,
      PRIMARY KEY (user_id, chat_id)
    )`,
    `CREATE TABLE IF NOT EXISTS watchlist (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      symbol TEXT,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS alerts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      chat_id TEXT,
      symbol TEXT,
      target_price REAL,
      direction TEXT,
      alert_type TEXT DEFAULT 'target',
      active INTEGER DEFAULT 1,
      triggered_at INTEGER,
      created_at INTEGER,
      metadata TEXT,
      expires_at INTEGER DEFAULT 0,
      snooze_until INTEGER DEFAULT 0,
      cooldown_sec INTEGER DEFAULT 0,
      is_recurring INTEGER DEFAULT 0,
      last_fired INTEGER DEFAULT 0,
      ref_price REAL,
      peak_price REAL,
      group_id TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS alert_events (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      alert_id INTEGER,
      user_id TEXT,
      symbol TEXT,
      triggered_price REAL,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS portfolios (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      symbol TEXT,
      amount REAL,
      buy_price REAL,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS missions (
      code TEXT PRIMARY KEY,
      title_fa TEXT,
      title_en TEXT,
      xp_reward INTEGER,
      type TEXT,
      target_count INTEGER,
      period TEXT DEFAULT 'daily'
    )`,
    `CREATE TABLE IF NOT EXISTS user_missions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      mission_code TEXT,
      progress INTEGER DEFAULT 0,
      completed INTEGER DEFAULT 0,
      claimed INTEGER DEFAULT 0,
      day_key TEXT,
      updated_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS xp_ledger (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      amount INTEGER,
      reason TEXT,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS achievements (
      code TEXT PRIMARY KEY,
      title_fa TEXT,
      title_en TEXT,
      xp INTEGER,
      icon TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS user_achievements (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      achievement_code TEXT,
      unlocked_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS predictions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      symbol TEXT,
      predicted_dir TEXT,
      start_price REAL,
      end_price REAL,
      resolved INTEGER DEFAULT 0,
      won INTEGER DEFAULT 0,
      created_at INTEGER,
      resolve_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS required_chats (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      chat_id TEXT,
      title TEXT,
      username TEXT,
      type TEXT,
      invite_link TEXT,
      enabled INTEGER DEFAULT 1,
      sort_order INTEGER DEFAULT 0,
      created_at INTEGER,
      created_by TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS price_history (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      symbol TEXT,
      price_usd REAL,
      price_toman REAL,
      source TEXT,
      ts INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS provider_health (
      name TEXT PRIMARY KEY,
      type TEXT,
      success_count INTEGER DEFAULT 0,
      fail_count INTEGER DEFAULT 0,
      avg_latency INTEGER DEFAULT 0,
      last_status TEXT,
      cooldown_until INTEGER DEFAULT 0,
      updated_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS broadcasts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      created_by TEXT,
      audience TEXT,
      message TEXT,
      total_targets INTEGER DEFAULT 0,
      sent_count INTEGER DEFAULT 0,
      failed_count INTEGER DEFAULT 0,
      status TEXT DEFAULT 'pending',
      created_at INTEGER,
      updated_at INTEGER,
      last_rowid INTEGER DEFAULT 0,
      lock_until INTEGER DEFAULT 0,
      priority INTEGER DEFAULT 1
    )`,
    `CREATE TABLE IF NOT EXISTS settings (
      key TEXT PRIMARY KEY,
      value TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      ts INTEGER,
      level TEXT,
      message TEXT,
      metadata TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS symbol_map (
      symbol TEXT PRIMARY KEY,
      coingecko_id TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS price_cache (
      symbol TEXT PRIMARY KEY,
      price REAL,
      change_pct REAL,
      source TEXT,
      ts INTEGER,
      confidence INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS promo_buttons (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      text TEXT,
      url TEXT,
      style TEXT DEFAULT 'primary',
      enabled INTEGER DEFAULT 1,
      sort_order INTEGER DEFAULT 0,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS processed_updates (
      update_id INTEGER PRIMARY KEY,
      ts INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS portfolio_tx (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      symbol TEXT,
      side TEXT,
      amount REAL,
      price REAL,
      total_usd REAL,
      fee_usd REAL,
      pnl_usd REAL,
      source TEXT,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS dca_plans (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id TEXT,
      symbol TEXT,
      amount_usd REAL,
      interval_hours INTEGER,
      next_run INTEGER,
      active INTEGER DEFAULT 1,
      runs INTEGER DEFAULT 0,
      created_at INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS daily_actions (
      user_id TEXT,
      day_key TEXT,
      action TEXT,
      ref TEXT,
      cnt INTEGER DEFAULT 1,
      PRIMARY KEY (user_id, day_key, action, ref)
    )`,
    `CREATE TABLE IF NOT EXISTS duels (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      code TEXT,
      creator_id TEXT,
      opponent_id TEXT,
      symbol TEXT,
      creator_dir TEXT,
      start_price REAL,
      end_price REAL,
      status TEXT,
      winner_id TEXT,
      created_at INTEGER,
      resolve_at INTEGER
    )`,
    `CREATE INDEX IF NOT EXISTS idx_alerts_sym_active ON alerts(symbol, active)`,
    `CREATE INDEX IF NOT EXISTS idx_watchlist_uid ON watchlist(user_id)`,
    `CREATE INDEX IF NOT EXISTS idx_portfolios_uid ON portfolios(user_id)`,
    `CREATE INDEX IF NOT EXISTS idx_users_xp ON users(xp DESC)`,
    `CREATE INDEX IF NOT EXISTS idx_user_missions ON user_missions(user_id, day_key)`,
    `CREATE INDEX IF NOT EXISTS idx_alerts_scan ON alerts(active, symbol, id)`,
    `CREATE INDEX IF NOT EXISTS idx_alerts_user ON alerts(user_id, active)`,
    `CREATE INDEX IF NOT EXISTS idx_xp_created ON xp_ledger(created_at, user_id)`,
    `CREATE INDEX IF NOT EXISTS idx_xp_user ON xp_ledger(user_id, created_at)`,
    `CREATE INDEX IF NOT EXISTS idx_predictions_due ON predictions(resolved, resolve_at)`,
    `CREATE INDEX IF NOT EXISTS idx_duels_code ON duels(code)`,
    `CREATE INDEX IF NOT EXISTS idx_dca_due ON dca_plans(active, next_run)`,
    `CREATE INDEX IF NOT EXISTS idx_tx_user ON portfolio_tx(user_id, id)`,
    `CREATE INDEX IF NOT EXISTS idx_broadcasts_status ON broadcasts(status, id)`,
    `CREATE INDEX IF NOT EXISTS idx_users_lastseen ON users(last_seen)`,
    `CREATE UNIQUE INDEX IF NOT EXISTS uq_user_ach ON user_achievements(user_id, achievement_code)`,
    `CREATE UNIQUE INDEX IF NOT EXISTS uq_user_missions ON user_missions(user_id, mission_code, day_key)`
  ];
  const tableSqls = schemas.filter(q => q.startsWith("CREATE TABLE"));
  const otherSqls = schemas.filter(q => !q.startsWith("CREATE TABLE"));
  for (const sql of tableSqls) {
    await env.DB.prepare(sql).run();
  }
  for (const sql of tableSqls) {
    const tm = sql.match(/CREATE TABLE IF NOT EXISTS (\w+)/);
    if (!tm) continue;
    const table = tm[1];
    const info = await env.DB.prepare(`PRAGMA table_info(${table})`).all();
    const existing = new Set((info?.results || []).map(r => r.name));
    const body = sql.slice(sql.indexOf("(") + 1, sql.lastIndexOf(")"));
    for (const line of body.split("\n")) {
      const l = line.trim().replace(/,$/, "");
      if (!l || /^PRIMARY KEY/i.test(l) || /PRIMARY KEY/i.test(l)) continue;
      const cm = l.match(/^(\w+)\s+(TEXT|INTEGER|REAL)(.*)$/i);
      if (!cm || existing.has(cm[1])) continue;
      try {
        await env.DB.prepare(`ALTER TABLE ${table} ADD COLUMN ${cm[1]} ${cm[2]}${cm[3]}`).run();
      } catch (_) {}
    }
  }
  for (const sql of otherSqls) {
    try {
      await env.DB.prepare(sql).run();
    } catch (_) {}
  }
  const defaultMissions = [
    ["check_prices", "بررسی زنده بازار", "Check Live Market", 25, "price_check", 3, "daily"],
    ["set_alert", "تنظیم یک هشدار قیمت", "Set a Price Alert", 40, "alert_create", 1, "daily"],
    ["play_quiz", "پاسخ به کوئیز روزانه", "Answer Daily Quiz", 30, "quiz", 1, "daily"],
    ["predict_market", "ثبت پیش‌بینی ۲۴ ساعته", "Place a Prediction", 50, "prediction", 1, "daily"],
    ["paper_trade", "انجام یک معامله آزمایشی", "Make a Paper Trade", 35, "paper_trade", 1, "daily"],
    ["w_explorer", "کاوشگر هفته (۲۵ استعلام)", "Weekly Explorer", 150, "price_check", 25, "weekly"],
    ["w_quiz", "مسابقه‌ی هفته (۱۰ کوئیز)", "Weekly Quizzer", 150, "quiz", 10, "weekly"],
    ["w_predict", "پیش‌بین هفته (۵ پیش‌بینی)", "Weekly Oracle", 200, "prediction", 5, "weekly"],
    ["w_trader", "معامله‌گر هفته (۵ معامله)", "Weekly Trader", 180, "paper_trade", 5, "weekly"]
  ];
  for (const [code, fa, en, xp, type, target, period] of defaultMissions) {
    await env.DB.prepare("INSERT OR IGNORE INTO missions(code, title_fa, title_en, xp_reward, type, target_count, period) VALUES(?,?,?,?,?,?,?)")
      .bind(code, fa, en, xp, type, target, period).run();
  }
  const defaultAchievements = [
    ["first_check", "نخستین کاوشگر", "First Explorer", 50, "🔍"],
    ["streak_7", "استقامت هفتگی", "Weekly Master", 150, "🔥"],
    ["alert_pro", "دیده‌بان تیزبین", "Sharp Watcher", 100, "🔔"],
    ["quiz_ace", "استاد کریپتو", "Crypto Scholar", 200, "🧠"],
    ["paper_millionaire", "سرمایه‌گذار ماهر", "Paper Mogul", 250, "💼"],
    ["pred_master", "پیش‌بین حرفه‌ای", "Oracle", 150, "🔮"],
    ["duelist", "قهرمان دوئل", "Duelist", 120, "⚔️"],
    ["trader", "معامله‌گر فعال", "Active Trader", 100, "📈"]
  ];
  for (const [code, fa, en, xp, icon] of defaultAchievements) {
    await env.DB.prepare("INSERT OR IGNORE INTO achievements(code, title_fa, title_en, xp, icon) VALUES(?,?,?,?,?)")
      .bind(code, fa, en, xp, icon).run();
  }
}
async function resolveCoinGeckoId(env, symbol) {
  const cached = getMemoryCache(`cg_id_${symbol}`, 86400);
  if (cached) return cached;
  const row = await env.DB.prepare("SELECT coingecko_id FROM symbol_map WHERE symbol=?").bind(symbol).first();
  if (row?.coingecko_id) {
    setMemoryCache(`cg_id_${symbol}`, row.coingecko_id);
    return row.coingecko_id;
  }
  const data = await httpJson(`https://api.coingecko.com/api/v3/search?query=${encodeURIComponent(symbol)}`, 3200);
  const coins = Array.isArray(data?.coins) ? data.coins : [];
  const match = coins.find(c => (c.symbol || "").toUpperCase() === symbol);
  if (!match?.id) throw new Error("no_cg_id");
  await env.DB.prepare("INSERT INTO symbol_map(symbol, coingecko_id) VALUES(?,?) ON CONFLICT(symbol) DO UPDATE SET coingecko_id=excluded.coingecko_id")
    .bind(symbol, match.id).run();
  setMemoryCache(`cg_id_${symbol}`, match.id);
  return match.id;
}
async function getSetting(env, key) {
  const row = await env.DB.prepare("SELECT value FROM settings WHERE key=?").bind(key).first();
  return row ? row.value : null;
}
async function setSetting(env, key, value) {
  await env.DB.prepare("INSERT INTO settings(key, value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value").bind(key, String(value)).run();
}
async function getUser(env, userId) {
  return await env.DB.prepare("SELECT * FROM users WHERE chat_id=?").bind(String(userId)).first();
}
async function ensureUserRecord(env, from, chat) {
  const uid = String(from.id);
  const now = Date.now();
  const uname = from.username || "";
  const fname = from.first_name || "";
  const lname = from.last_name || "";
  await env.DB.prepare(`
    INSERT INTO users (chat_id, username, first_name, last_name, created_at, last_seen, interaction_count)
    VALUES (?, ?, ?, ?, ?, ?, 1)
    ON CONFLICT(chat_id) DO UPDATE SET
      username = excluded.username,
      first_name = excluded.first_name,
      last_name = excluded.last_name,
      last_seen = excluded.last_seen,
      interaction_count = users.interaction_count + 1
  `).bind(uid, uname, fname, lname, now, now).run();
  if (chat && chat.id && chat.type === "private") {
    await env.DB.prepare(`
      INSERT INTO chats (chat_id, type, title, username, is_active, created_at, updated_at)
      VALUES (?, ?, ?, ?, 1, ?, ?)
      ON CONFLICT(chat_id) DO UPDATE SET
        title = excluded.title,
        username = excluded.username,
        updated_at = excluded.updated_at
    `).bind(String(chat.id), chat.type || "private", chat.title || fname, chat.username || uname, now, now).run();
  }
}
async function getState(env, userId, chatId) {
  const row = await env.DB.prepare("SELECT step, data FROM states WHERE user_id=? AND chat_id=?")
    .bind(String(userId), String(chatId)).first();
  if (!row) return null;
  return { step: row.step, data: safeJson(row.data) };
}
async function setState(env, userId, chatId, step, data) {
  await env.DB.prepare(`
    INSERT INTO states (user_id, chat_id, step, data, updated_at)
    VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(user_id, chat_id) DO UPDATE SET
      step = excluded.step,
      data = excluded.data,
      updated_at = excluded.updated_at
  `).bind(String(userId), String(chatId), step, JSON.stringify(data || {}), Date.now()).run();
}
async function clearState(env, userId, chatId) {
  await env.DB.prepare("DELETE FROM states WHERE user_id=? AND chat_id=?").bind(String(userId), String(chatId)).run();
}
function creatorKeyboard() {
  return {
    inline_keyboard: [
      [{ text: "🔴 عضویت در کانال ما | Join Us", url: "https://t.me/Siko_TMT" }],
      [{ text: "🔵 صفحه توییتر (X)", url: "https://x.com/Siko_Tmt" }],
      [{ text: "🧑‍💻 ارتباط مستقیم با پشتیبانی | Contact", url: "https://t.me/SikoTMT" }],
      [{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]
    ]
  };
}
function forceJoinKeyboard(pendingChats) {
  const rows = [];
  for (const c of pendingChats) {
    const link = c.invite_link || (c.username ? `https://t.me/${c.username}` : null);
    if (!link) continue;
    rows.push([{ text: `📢 عضویت در ${c.title || "کانال الزامی"}`, url: link }]);
  }
  rows.push([{ text: "✅ عضویت را بررسی کن", callback_data: "verify_force_join" }]);
  return { inline_keyboard: rows };
}
function buildDashboardKeyboard(user) {
  return {
    keyboard: [
      [{ text: "💰 قیمت لحظه‌ای" }, { text: "⭐ واچ‌لیست من" }],
      [{ text: "🔔 هشدار هوشمند" }, { text: "🎯 مأموریت‌ها" }, { text: "🎮 بازی و چالش" }],
      [{ text: "💼 پرتفوی مجازی" }, { text: "👤 پروفایل من" }, { text: "⚙️ تنظیمات" }],
      [{ text: "🧑‍💻 سازنده" }]
    ],
    resize_keyboard: true,
    is_persistent: true,
    input_field_placeholder: "نماد یا مبلغ، مثلاً: BTC یا ۵۰ میلیون تومان"
  };
}
function buildPriceCardKeyboard(symbol, inWatchlist) {
  return {
    inline_keyboard: [
      [
        { text: inWatchlist ? "➖ حذف از واچ‌لیست" : "➕ افزودن به واچ‌لیست", callback_data: `wl_${inWatchlist ? "rem" : "add"}_${symbol}` },
        { text: "🔔 تنظیم هشدار", callback_data: `al_set_${symbol}` }
      ],
      [
        { text: "🧮 ماشین‌حساب تبدیل", callback_data: `calc_${symbol}` },
        { text: "🔄 به‌روزرسانی زنده", callback_data: `p_ref_${symbol}` }
      ],
      [
        { text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }
      ]
    ]
  };
}
async function renderWatchlistView(env, userId, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT symbol FROM watchlist WHERE user_id=? ORDER BY id DESC").bind(String(userId)).all();
  const list = rows?.results || [];
  if (!list.length) {
    const emptyText = bq("⭐ واچ‌لیست شخصی شما در حال حاضر خالی است.\nبرای افزودن ارز به لیست علاقه‌مندی‌ها، نام آن را جستجو کنید و دکمه افزودن به واچ‌لیست را لمس نمایید.");
    const kb = {
      inline_keyboard: [
        [{ text: "➕ افزودن ارز جدید", callback_data: "wl_add_prompt" }],
        [{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]
      ]
    };
    if (messageId) await safeEditMessage(env, chatId, messageId, emptyText, kb);
    else await safeSendMessage(env, chatId, emptyText, kb);
    return;
  }
  let textLines = ["⭐ <b>دیده‌بان شخصی و واچ‌لیست رمزارزها:</b>\n"];
  const inlineButtons = [];
  const shown = list.slice(0, 8);
  const quotes = await mapLimit(shown, 4, item => fetchConsensusPrice(env, item.symbol));
  for (let i = 0; i < shown.length; i++) {
    const item = shown[i];
    const priceData = quotes[i];
    if (priceData) {
      const chgEmoji = priceData.changePercent >= 0 ? "🟢" : "🔴";
      const sign = priceData.changePercent >= 0 ? "+" : "";
      textLines.push(`• <b>${item.symbol}</b>: $${formatMagnitude(priceData.price, autoDecimals(priceData.price))} (${chgEmoji} ${sign}${priceData.changePercent.toFixed(1)}%)`);
    } else {
      textLines.push(`• <b>${item.symbol}</b>: در حال استعلام...`);
    }
    inlineButtons.push({ text: `📊 ${item.symbol}`, callback_data: `p_ref_${item.symbol}` });
  }
  if (list.length > shown.length) textLines.push(`\n… و ${list.length - shown.length} ارز دیگر`);
  const chunkedButtons = [];
  for (let i = 0; i < inlineButtons.length; i += 2) {
    chunkedButtons.push(inlineButtons.slice(i, i + 2));
  }
  chunkedButtons.push([
    { text: "🔄 به‌روزرسانی فهرست", callback_data: "nav_watchlist" },
    { text: "➕ افزودن ارز", callback_data: "wl_add_prompt" }
  ]);
  chunkedButtons.push([{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]);
  const content = bq(textLines.join("\n"));
  const kb = { inline_keyboard: chunkedButtons };
  if (messageId) await safeEditMessage(env, chatId, messageId, content, kb);
  else await safeSendMessage(env, chatId, content, kb);
}
async function renderAdminDashboard(env, chatId, messageId = null) {
  const ttlMs = await getDisplayTtlMs(env);
  const [totalUsersRow, totalAlertsRow, watchlistCountRow, activeChatsRow] = await Promise.all([
    env.DB.prepare("SELECT COUNT(*) as c FROM users").first(),
    env.DB.prepare("SELECT COUNT(*) as c FROM alerts WHERE active=1").first(),
    env.DB.prepare("SELECT COUNT(*) as c FROM watchlist").first(),
    env.DB.prepare("SELECT COUNT(*) as c FROM chats WHERE is_active=1").first()
  ]);
  const content = bq(
    `🛠 <b>پنل فرماندهی و مدیریت سامانه:</b>\n\n` +
    `• کل اعضا و تعامل‌کنندگان: ${totalUsersRow?.c || 0} کاربر\n` +
    `• هشدارهای فعال در شبکه: ${totalAlertsRow?.c || 0}\n` +
    `• آیتم‌های نشان‌شده در واچ‌لیست: ${watchlistCountRow?.c || 0}\n` +
    `• گروه‌ها و کانال‌های ثبت‌شده: ${activeChatsRow?.c || 0}\n\n` +
    `از منوی زیر جهت مدیریت نرخ تتر، ارسال پیام همگانی، قفل عضویت اجباری و مانیتورینگ منابع استفاده کنید.`
  );
  const kb = {
    inline_keyboard: [
      [{ text: "👥 فهرست کاربران", callback_data: "adm_users_1" }, { text: "📢 پیام همگانی", callback_data: "adm_bcast_prompt" }],
      [{ text: "🔒 مدیریت جوین اجباری", callback_data: "adm_fjoin_list" }, { text: "💱 تنظیم نرخ تتر", callback_data: "adm_rate_menu" }],
      [{ text: "📡 وضعیت پخش‌ها", callback_data: "adm_bc_list" }, { text: "🔬 سلامت منابع", callback_data: "dbg_quick_BTC" }],
      [{ text: "📣 اسپانسر و تبلیغات", callback_data: "adm_promo" }],
      [{ text: `⏱ کش نمایشی: ${ttlLabel(ttlMs)}`, callback_data: "adm_ttl_cycle" }, { text: "🧹 پاک‌سازی دستی", callback_data: "adm_maint_run" }],
      [{ text: "⬅️ خروج از پنل", callback_data: "nav_home" }]
    ]
  };
  if (messageId) await safeEditMessage(env, chatId, messageId, content, kb);
  else await safeSendMessage(env, chatId, content, kb);
}
async function renderForceJoinManager(env, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT * FROM required_chats ORDER BY sort_order ASC").all();
  const list = rows?.results || [];
  const lines = ["🔒 <b>کانال‌ها و گروه‌های عضویت اجباری:</b>\n"];
  const kbRows = [];
  for (const c of list) {
    const status = c.enabled ? "فعال ✅" : "غیرفعال ❌";
    lines.push(`• ${esc(c.title || c.chat_id)} (${status})`);
    kbRows.push([
      { text: `حذف ${c.title || c.chat_id}`, callback_data: `adm_fj_del_${c.id}` },
      { text: c.enabled ? "غیرفعال‌سازی" : "فعال‌سازی", callback_data: `adm_fj_toggle_${c.id}` }
    ]);
  }
  kbRows.push([{ text: "➕ افزودن کانال یا گروه", callback_data: "adm_fj_add_prompt" }]);
  kbRows.push([{ text: "⬅️ بازگشت به مدیریت", callback_data: "nav_admin" }]);
  const content = bq(lines.join("\n"));
  const kb = { inline_keyboard: kbRows };
  if (messageId) await safeEditMessage(env, chatId, messageId, content, kb);
  else await safeSendMessage(env, chatId, content, kb);
}
async function handleCallback(env, cq) {
  const data = cq.data || "";
  const chatId = cq.message?.chat?.id;
  const messageId = cq.message?.message_id;
  const userId = cq.from?.id;
  if (!chatId || !userId) return;
  if (data === "noop") {
    await safeAnswerCallback(env, cq.id);
    return;
  }
  if (isRateLimited(userId, 15)) {
    await safeAnswerCallback(env, cq.id, "⏳ کمی آهسته‌تر");
    return;
  }
  const chatType = cq.message?.chat?.type;
  const isAdminAction = data === "nav_admin" || data.startsWith("adm_") || data.startsWith("dbg_");
  if (isAdminAction && (!isUserAdmin(env, userId) || chatType !== "private")) {
    await safeAnswerCallback(env, cq.id, "⛔️ این بخش فقط برای مدیران و در چت خصوصی در دسترس است.", true);
    return;
  }
  if (chatType === "private" && data !== "verify_force_join") {
    const gate = await checkForceJoinGate(env, userId);
    if (!gate.ok) {
      await safeAnswerCallback(env, cq.id, "🔒 ابتدا در کانال‌های الزامی عضو شوید.", true);
      await safeSendMessage(env, chatId, bq("🔒 برای استفاده از خدمات ربات، عضویت در کانال‌های رسمی الزامی است:"), forceJoinKeyboard(gate.pendingChats));
      return;
    }
  }
  await safeAnswerCallback(env, cq.id, toastFor(data));
  if (await handleExtraCallbacks(env, data, chatId, messageId, userId)) return;
  if (data === "verify_force_join") {
    const gate = await checkForceJoinGate(env, userId);
    if (gate.ok) {
      await safeSendMessage(env, chatId, bq("✅ تایید عضویت با موفقیت انجام شد! به کلیه امکانات ربات دسترسی دارید."));
      const user = await getUser(env, userId);
      await safeSendMessage(env, chatId, formatDashboardView(user || {}, null, null), buildDashboardKeyboard(user || {}));
    } else {
      await safeSendMessage(env, chatId, bq("❌ شما هنوز در تمام مقاصد الزامی عضو نشده‌اید. لطفاً در همه کانال‌ها عضو شده و مجدداً تلاش کنید."), forceJoinKeyboard(gate.pendingChats));
    }
    return;
  }
  if (data === "nav_home") {
    await clearState(env, userId, chatId);
    const user = await getUser(env, userId);
    const [btcData, tomanData] = await Promise.all([fetchConsensusPrice(env, "BTC"), fetchConsensusToman(env)]);
    await safeEditMessage(env, chatId, messageId, formatDashboardView(user || {}, btcData, tomanData), homeInlineKeyboard());
    return;
  }
  if (data === "nav_watchlist") {
    await renderWatchlistView(env, userId, chatId, messageId);
    return;
  }
  if (data === "nav_alerts") {
    await renderAlertsView(env, userId, chatId, messageId);
    return;
  }
  if (data === "nav_portfolio") {
    await renderPortfolioView(env, userId, chatId, messageId);
    return;
  }
  if (data === "nav_missions") {
    await renderMissionsView(env, userId, chatId, messageId);
    return;
  }
  if (data === "nav_admin") {
    if (!isUserAdmin(env, userId)) return;
    await clearState(env, userId, chatId);
    await renderAdminDashboard(env, chatId, messageId);
    return;
  }
  if (data.startsWith("p_ref_")) {
    const sym = data.replace("p_ref_", "");
    if (!isValidSymbol(sym)) return;
    await renderSymbolPrice(env, chatId, sym, messageId, { userId, fresh: true });
    return;
  }
  if (data.startsWith("wl_add_") && data !== "wl_add_prompt") {
    const sym = data.replace("wl_add_", "");
    if (!isValidSymbol(sym)) return;
    const outcome = await addToWatchlist(env, userId, sym);
    if (outcome === "full") await safeSendMessage(env, chatId, bq(`⚠️ واچ‌لیست شما به سقف ${MAX_WATCHLIST} ارز رسیده است. ابتدا چند ارز را حذف کنید.`));
    await renderSymbolPrice(env, chatId, sym, messageId, { userId });
    return;
  }
  if (data.startsWith("wl_rem_")) {
    const sym = data.replace("wl_rem_", "");
    if (!isValidSymbol(sym)) return;
    await env.DB.prepare("DELETE FROM watchlist WHERE user_id=? AND symbol=?").bind(String(userId), sym).run();
    await renderSymbolPrice(env, chatId, sym, messageId, { userId });
    return;
  }
  if (data === "wl_add_prompt") {
    await setState(env, userId, chatId, "await_wl_symbol", {});
    await safeSendMessage(env, chatId, bq("نماد یا نام ارز مورد نظر را برای افزودن به واچ‌لیست ارسال کنید (مثلاً SOL یا اتریوم):"), CANCEL_KB);
    return;
  }
  if (data.startsWith("calc_")) {
    const sym = data.replace("calc_", "");
    if (!isValidSymbol(sym)) return;
    await setState(env, userId, chatId, "await_calc_amount", { symbol: sym });
    await safeSendMessage(env, chatId, bq(`تعداد واحد مورد نظر برای محاسبه ارزش ${sym} را وارد کنید (مثلاً 0.5 یا 25):`), CANCEL_KB);
    return;
  }
  if (data.startsWith("dbg_")) {
    if (!isUserAdmin(env, userId)) return;
    const parts = data.split("_");
    const mode = parts[1];
    const sym = parts[2] || "BTC";
    if (!isValidSymbol(sym)) return;
    if (mode === "quick") {
      const topUsd = USD_PROVIDERS.slice(0, 6);
      const topTmn = TOMAN_PROVIDERS.slice(0, 6);
      const [usdRes, tmnRes] = await Promise.all([
        Promise.all(topUsd.map(async p => {
          const t0 = Date.now();
          try {
            const r = await p.fetch(sym, env);
            return `🟢 ${p.name}: $${formatMagnitude(r.price, autoDecimals(r.price))} (${Date.now() - t0}ms)`;
          } catch (e) {
            return `🔴 ${p.name}: ${esc(e.message)}`;
          }
        })),
        Promise.all(topTmn.map(async p => {
          const t0 = Date.now();
          try {
            const r = await p.fetch();
            return `🟢 ${p.name}: ${formatMagnitude(r, 0)} ت (${Date.now() - t0}ms)`;
          } catch (e) {
            return `🔴 ${p.name}: ${esc(e.message)}`;
          }
        }))
      ]);
      const reportText = bq(
        `🔬 <b>ارزیابی سریع سلامت و پایداری شبکه (${sym}):</b>\n\n` +
        `🌐 <b>صرافی‌های جهانی:</b>\n${usdRes.join("\n")}\n\n` +
        `🇮🇷 <b>مراجع نرخ تتر:</b>\n${tmnRes.join("\n")}`
      );
      await safeEditMessage(env, chatId, messageId, reportText, {
        inline_keyboard: [[{ text: "⬅️ بازگشت به مدیریت", callback_data: "nav_admin" }]]
      });
      return;
    }
  }
  if (data === "adm_fjoin_list") {
    if (!isUserAdmin(env, userId)) return;
    await renderForceJoinManager(env, chatId, messageId);
    return;
  }
  if (data.startsWith("adm_fj_del_")) {
    if (!isUserAdmin(env, userId)) return;
    const fid = parseInt(data.replace("adm_fj_del_", ""), 10);
    await env.DB.prepare("DELETE FROM required_chats WHERE id=?").bind(fid).run();
    await renderForceJoinManager(env, chatId, messageId);
    return;
  }
  if (data.startsWith("adm_fj_toggle_")) {
    if (!isUserAdmin(env, userId)) return;
    const fid = parseInt(data.replace("adm_fj_toggle_", ""), 10);
    await env.DB.prepare("UPDATE required_chats SET enabled = CASE WHEN enabled=1 THEN 0 ELSE 1 END WHERE id=?").bind(fid).run();
    await renderForceJoinManager(env, chatId, messageId);
    return;
  }
  if (data === "adm_fj_add_prompt") {
    if (!isUserAdmin(env, userId)) return;
    await setState(env, userId, chatId, "await_fj_id", {});
    await safeSendMessage(env, chatId, bq("یوزرنیم، لینک t.me یا شناسه‌ی عددی کانال/گروه را وارد کنید (مثلاً @MyChannel یا -10012345678).\nپیش‌نیاز: ربات باید در آن چت ادمین باشد و شما هم ادمین همان چت باشید."), ADMIN_CANCEL_KB);
    return;
  }
  if (data === "adm_rate_menu") {
    if (!isUserAdmin(env, userId)) return;
    const curManual = await getSetting(env, "toman_manual_rate");
    const curSource = await getSetting(env, "toman_source");
    const text = bq(
      `💱 <b>مدیریت نرخ تتر به تومان:</b>\n\n` +
      `وضعیت فعلی: ${curSource === "manual" ? "تنظیم دستی ادمین ✍️" : "محاسبه خودکار از صرافی‌ها 🔄"}\n` +
      `نرخ دستی ثبت‌شده: ${curManual ? `${formatMagnitude(parseFloat(curManual), 0)} ت` : "تعریف‌نشده"}`
    );
    const kb = {
      inline_keyboard: [
        [{ text: "🔄 تغییر به خودکار هوشمند", callback_data: "adm_rate_set_auto" }],
        [{ text: "✍️ ثبت دستی نرخ", callback_data: "adm_rate_set_manual" }],
        [{ text: "⬅️ بازگشت به مدیریت", callback_data: "nav_admin" }]
      ]
    };
    await safeEditMessage(env, chatId, messageId, text, kb);
    return;
  }
  if (data === "adm_rate_set_auto") {
    if (!isUserAdmin(env, userId)) return;
    await setSetting(env, "toman_source", "auto");
    await safeSendMessage(env, chatId, bq("✅ منبع تبدیل نرخ تتر به تومان بر روی حالت خودکار چندصرافی تنظیم شد."));
    await renderAdminDashboard(env, chatId);
    return;
  }
  if (data === "adm_rate_set_manual") {
    if (!isUserAdmin(env, userId)) return;
    await setState(env, userId, chatId, "await_manual_rate_val", {});
    await safeSendMessage(env, chatId, bq("نرخ مدنظر برای هر واحد تتر را به تومان وارد فرمایید (فقط عدد، مثلاً 165000):"), ADMIN_CANCEL_KB);
    return;
  }
}
async function handleMessage(env, msg) {
  const chatId = msg.chat?.id;
  const userId = msg.from?.id;
  const text = String(msg.text || "").trim().slice(0, 4000).replace(/^(\/[A-Za-z_]+)@[A-Za-z0-9_]+/, "$1");
  const isGroup = msg.chat?.type === "group" || msg.chat?.type === "supergroup";
  if (!chatId || !userId || msg.from?.is_bot) return;
  if (isRateLimited(userId)) return;
  if (isGroup && !(await isGroupAuthorized(env, msg.chat))) return;
  await ensureUserRecord(env, msg.from, msg.chat);
  if (msg.chat?.type === "private") {
    const gate = await checkForceJoinGate(env, userId);
    if (!gate.ok) {
      await safeSendMessage(env, chatId, bq("🔒 برای استفاده از خدمات ربات، عضویت در کانال‌های رسمی الزامی است:"), forceJoinKeyboard(gate.pendingChats));
      return;
    }
  }
  if (text === "/start" || text.startsWith("/start ") || text === "⬅️ منوی اصلی") {
    await clearState(env, userId, chatId);
    await checkAndAwardStreak(env, userId);
    const user = await getUser(env, userId);
    const [btcData, tomanData] = await Promise.all([fetchConsensusPrice(env, "BTC"), fetchConsensusToman(env)]);
    await safeSendMessage(env, chatId, formatDashboardView(user || {}, btcData, tomanData), buildDashboardKeyboard(user || {}));
    if ((user?.interaction_count || 0) <= 1 && !isGroup) await safeSendMessage(env, chatId, bq(WELCOME_TOUR));
    const startPayload = text.startsWith("/start ") ? text.slice(7).trim() : "";
    if (/^duel_[A-Za-z0-9]{6}$/.test(startPayload)) await acceptDuelByCode(env, userId, chatId, startPayload.slice(5).toUpperCase());
    return;
  }
  if (text === "🧑‍💻 سازنده") {
    await clearState(env, userId, chatId);
    const content = bq("㊙️ سایکو | سورس :\n\n🔴 𝖩𝗈𝗂𝗇 𝖴𝗌┊➥ https://t.me/Siko_TMT\n🔵 𝕏 𝖯𝖺𝗀𝖾┊➥ https://x.com/Siko_Tmt\n🧑‍💻 𝖢𝗈𝗇𝗍𝖺𝖼𝗍┊➥ https://t.me/SikoTMT\n\n━━━━━━━━━✦ SIKO TMT ✦━━━━━━━━━");
    await safeSendMessage(env, chatId, content, creatorKeyboard());
    return;
  }
  if (text === "💰 قیمت لحظه‌ای" || text === "/price") {
    await clearState(env, userId, chatId);
    await renderSymbolPrice(env, chatId, "BTC", null, { userId, replyTo: msg.message_id });
    return;
  }
  if (text === "⭐ واچ‌لیست من" || text === "/watchlist") {
    await clearState(env, userId, chatId);
    await renderWatchlistView(env, userId, chatId);
    return;
  }
  if (text === "🔔 هشدار هوشمند" || text === "/alerts") {
    await clearState(env, userId, chatId);
    await renderAlertsView(env, userId, chatId);
    return;
  }
  if (text === "👤 پروفایل من" || text === "/profile") {
    await clearState(env, userId, chatId);
    await renderProfileView(env, userId, chatId);
    return;
  }
  if (text === "🎯 مأموریت‌ها" || text === "/mission") {
    await clearState(env, userId, chatId);
    await renderMissionsView(env, userId, chatId);
    return;
  }
  if (text === "💼 پرتفوی مجازی" || text === "/portfolio") {
    await clearState(env, userId, chatId);
    await renderPortfolioView(env, userId, chatId);
    return;
  }
  if (text === "🎮 بازی و چالش" || text === "/games") {
    await clearState(env, userId, chatId);
    await renderGamesHub(env, chatId);
    return;
  }
  if (text === "⚙️ تنظیمات" || text === "/settings") {
    await clearState(env, userId, chatId);
    await renderSettingsView(env, userId, chatId);
    return;
  }
  if (text === "/quiz") {
    await clearState(env, userId, chatId);
    await renderQuizView(env, userId, chatId);
    return;
  }
  if (text === "/predict") {
    await clearState(env, userId, chatId);
    await renderPredictMenu(env, userId, chatId);
    return;
  }
  if (text === "/leaderboard") {
    await clearState(env, userId, chatId);
    await renderLeaderboard(env, userId, chatId, null, "all");
    return;
  }
  if (text === "/help") {
    await clearState(env, userId, chatId);
    await safeSendMessage(env, chatId, bq("📖 <b>راهنمای سریع</b>\n" + hr() + "\n✍️ <b>نمونه پیام‌ها</b>\n• <code>BTC</code> یا <code>اتریوم</code> ← قیمت لحظه‌ای\n• <code>2 سولانا</code> ← ارزش دو واحد\n• <code>۵۰ میلیون تومان چند بیت کوین</code> ← تبدیل مبلغ به ارز\n• <code>100 دلار چند تومان</code> ← تبدیل ارز\n" + hr() + "\n⌨️ <b>دستورها</b>\n/price قیمت لحظه‌ای\n/watchlist واچ‌لیست\n/alerts هشدارها (هدفی، تعقیبی، نوسانی، چندپله‌ای)\n/portfolio پرتفوی مجازی و DCA\n/mission مأموریت‌ها\n/games مرکز بازی (کوئیز، پیش‌بینی، دوئل)\n/leaderboard لیدربرد\n/settings تنظیمات\n/profile پروفایل\n/start منوی اصلی"), NAV_HOME_KB);
    return;
  }
  if (text === "/admin") {
    if (msg.chat?.type !== "private") return;
    if (!isUserAdmin(env, userId)) {
      await safeSendMessage(env, chatId, bq("⛔️ دسترسی به پنل مدیریت فقط برای کاربران مجاز تعریف شده است."));
      return;
    }
    await clearState(env, userId, chatId);
    await renderAdminDashboard(env, chatId);
    return;
  }
  if (text.startsWith("/debug")) {
    if (!isUserAdmin(env, userId) || msg.chat?.type !== "private") return;
    const parts = text.split(/\s+/);
    const sym = (parts[1] || "BTC").toUpperCase();
    if (!isValidSymbol(sym)) {
      await safeSendMessage(env, chatId, bq("❌ نماد واردشده نامعتبر است. مثال: /debug BTC"));
      return;
    }
    await safeSendMessage(env, chatId, bq(`🔬 شروع آزمون سلامت شبکه برای جفت‌ارز ${sym}...`), {
      inline_keyboard: [[{ text: "⚡ اجرای تست زنده", callback_data: `dbg_quick_${sym}` }]]
    });
    return;
  }
  const state = await getState(env, userId, chatId);
  if (state && state.step) {
    if (await handleExtraStates(env, userId, chatId, text, state)) return;
    if (state.step === "await_wl_symbol") {
      const sym = resolveSymbolInput(text.slice(0, 50));
      if (!isValidSymbol(sym)) {
        await safeSendMessage(env, chatId, bq("❌ نماد واردشده نامعتبر است. نماد (مثل SOL) یا نام ارز (مثل اتریوم) را بفرستید."), CANCEL_KB);
        return;
      }
      const quote = await fetchConsensusPrice(env, sym);
      if (!quote) {
        await safeSendMessage(env, chatId, bq(`❌ نماد ${esc(sym)} در صرافی‌های متصل پیدا نشد. نماد دیگری را امتحان کنید.`), CANCEL_KB);
        return;
      }
      const outcome = await addToWatchlist(env, userId, sym);
      await clearState(env, userId, chatId);
      if (outcome === "full") {
        await safeSendMessage(env, chatId, bq(`⚠️ واچ‌لیست شما به سقف ${MAX_WATCHLIST} ارز رسیده است. ابتدا چند ارز را حذف کنید.`));
      } else {
        await safeSendMessage(env, chatId, bq(outcome === "exists" ? `ℹ️ نماد ${esc(sym)} از قبل در واچ‌لیست شما بود.` : `✅ نماد ${esc(sym)} با موفقیت به واچ‌لیست شما افزوده شد.`));
      }
      await renderWatchlistView(env, userId, chatId);
      return;
    }
    if (state.step === "await_calc_amount") {
      const amount = parseFloat(normalizeDigits(text));
      const sym = state.data?.symbol;
      await clearState(env, userId, chatId);
      if (amount > 0 && sym) {
        await handleConversionQuery(env, chatId, { symbol: sym, amount, convertTo: "TMN" });
      }
      return;
    }
    if (state.step === "await_manual_rate_val") {
      if (!isUserAdmin(env, userId)) return;
      const rate = parseFloat(normalizeDigits(text));
      if (Number.isFinite(rate) && rate > 1000 && rate < 1e7) {
        await setSetting(env, "toman_manual_rate", String(rate));
        await setSetting(env, "toman_source", "manual");
        MEMORY_CACHE.delete("toman_val");
        await clearState(env, userId, chatId);
        await safeSendMessage(env, chatId, bq(`✅ نرخ تتر با موفقیت روی مقدار دستی ${formatMagnitude(rate, 0)} تومان ذخیره شد.`));
        await renderAdminDashboard(env, chatId);
      } else {
        await safeSendMessage(env, chatId, bq("❌ عدد واردشده معتبر نیست. فقط یک عدد بین ۱٬۰۰۰ تا ۱۰٬۰۰۰٬۰۰۰ بفرستید."), ADMIN_CANCEL_KB);
      }
      return;
    }
  }
  const naturalQuery = isGroup && (text.length > 80 || isAmbiguousGroupTrigger(text)) ? null : parseNaturalCryptoQuery(text.slice(0, 200), !isGroup);
  if (naturalQuery) {
    if (isGroup && naturalQuery.mode === "fiat_convert") return;
    if (naturalQuery.mode !== "coin" || naturalQuery.amount !== 1 || naturalQuery.convertTo) {
      await handleConversionQuery(env, chatId, naturalQuery, { userId, replyTo: msg.message_id });
    } else {
      await renderSymbolPrice(env, chatId, naturalQuery.symbol, null, { userId, replyTo: msg.message_id });
    }
    return;
  }
  if (!isGroup) {
    await safeSendMessage(env, chatId, bq("🤔 متوجه پیام نشدم.\nنماد یا نام ارز (مثل BTC یا اتریوم) یا یک مبلغ (مثل ۵۰ میلیون تومان) بفرستید؛ یا از میان‌بُرهای زیر استفاده کنید:"), homeInlineKeyboard());
  }
}
const XP_DAILY_CAP = 1200;
const PAPER_FEE = 0.001;
const PAPER_START_BALANCE = 10000;
const MAX_ALERTS_PER_USER = 20;
const MAX_DCA_PLANS = 5;
const PREDICT_SYMBOLS = ["BTC", "ETH", "SOL", "TON", "BNB", "XRP"];
const DUEL_SYMBOLS = ["BTC", "ETH", "SOL", "TON"];
const TEHRAN_OFFSET_MS = 12600000;
const OUTBOUND = { active: 0, queue: [], max: 10 };
const RATE_MAP = new Map();
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function withOutbound(fn) {
  if (OUTBOUND.active >= OUTBOUND.max) await new Promise(r => OUTBOUND.queue.push(r));
  OUTBOUND.active++;
  try {
    return await fn();
  } finally {
    OUTBOUND.active--;
    const next = OUTBOUND.queue.shift();
    if (next) next();
  }
}
async function mapLimit(items, limit, fn) {
  const results = new Array(items.length);
  let i = 0;
  const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (i < items.length) {
      const idx = i++;
      try {
        results[idx] = await fn(items[idx], idx);
      } catch (_) {
        results[idx] = undefined;
      }
    }
  });
  await Promise.all(workers);
  return results;
}
function safeJson(str) {
  try {
    return str ? JSON.parse(str) : {};
  } catch (_) {
    return {};
  }
}
function escapeRegex(s) {
  return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}
function randomInt(n) {
  const arr = new Uint32Array(1);
  crypto.getRandomValues(arr);
  return arr[0] % n;
}
function genCode(len = 6) {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const arr = new Uint8Array(len);
  crypto.getRandomValues(arr);
  return Array.from(arr, b => chars[b % chars.length]).join("");
}
function hashStr(s) {
  let h = 0;
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0;
  return h;
}
function tehranDayIndex(ts = Date.now()) {
  return Math.floor((ts + TEHRAN_OFFSET_MS) / 86400000);
}
function tehranDayStart(ts = Date.now()) {
  return tehranDayIndex(ts) * 86400000 - TEHRAN_OFFSET_MS;
}
function dayKey(ts = Date.now()) {
  return new Date(ts + TEHRAN_OFFSET_MS).toISOString().slice(0, 10);
}
function weekKey(ts = Date.now()) {
  const idx = tehranDayIndex(ts);
  const dow = (new Date(idx * 86400000).getUTCDay() + 1) % 7;
  return "W" + new Date((idx - dow) * 86400000).toISOString().slice(0, 10);
}
function monthKey(ts = Date.now()) {
  return new Date(ts + TEHRAN_OFFSET_MS).toISOString().slice(0, 7);
}
function monthRange(key) {
  const [y, m] = key.split("-").map(Number);
  return { start: Date.UTC(y, m - 1, 1) - TEHRAN_OFFSET_MS, end: Date.UTC(y, m, 1) - TEHRAN_OFFSET_MS };
}
function isQuietNow(ts = Date.now()) {
  const h = new Date(ts + TEHRAN_OFFSET_MS).getUTCHours();
  return h >= 23 || h < 8;
}
function timeAgoFa(ts) {
  if (!ts) return "—";
  const s = Math.max(0, Math.floor((Date.now() - ts) / 1000));
  if (s < 60) return "لحظاتی پیش";
  if (s < 3600) return `${Math.floor(s / 60)} دقیقه پیش`;
  if (s < 86400) return `${Math.floor(s / 3600)} ساعت پیش`;
  return `${Math.floor(s / 86400)} روز پیش`;
}
function durationFa(ms) {
  const m = Math.max(0, Math.round(ms / 60000));
  if (m < 60) return `${m} دقیقه`;
  if (m < 1440) return `${Math.floor(m / 60)} ساعت`;
  return `${Math.floor(m / 1440)} روز`;
}
function shortText(s, n) {
  const str = String(s || "");
  return str.length > n ? str.slice(0, n - 1) + "…" : str;
}
function progressBar(cur, total, size = 8) {
  const ratio = total > 0 ? Math.min(1, cur / total) : 0;
  const filled = Math.round(ratio * size);
  return "▰".repeat(filled) + "▱".repeat(size - filled);
}
function isRateLimited(userId, max = 12, windowMs = 10000) {
  const now = Date.now();
  const key = String(userId);
  const arr = (RATE_MAP.get(key) || []).filter(t => now - t < windowMs);
  arr.push(now);
  RATE_MAP.set(key, arr);
  if (RATE_MAP.size > 20000) RATE_MAP.clear();
  else if (RATE_MAP.size > 5000) {
    for (const [k, v] of RATE_MAP) {
      if (!v.length || now - v[v.length - 1] > windowMs) RATE_MAP.delete(k);
    }
  }
  return arr.length > max;
}
async function getBotInfo(env) {
  const cached = getMemoryCache("bot_info", 86400);
  if (cached) return cached;
  const r = await tg(env, "getMe", {});
  if (!r?.ok) return null;
  const info = { id: r.result.id, username: r.result.username };
  setMemoryCache("bot_info", info);
  return info;
}
async function notifyAdmins(env, text, dedupeKey) {
  if (dedupeKey) {
    if (getMemoryCache(`nadm_${dedupeKey}`, 3600)) return;
    setMemoryCache(`nadm_${dedupeKey}`, true);
  }
  for (const id of parseAdminIds(env.ADMIN_ID)) {
    try {
      await safeSendMessage(env, id, bq(text));
    } catch (_) {}
  }
}
async function logEvent(env, message, level = "error", metadata = null) {
  try {
    await env.DB.prepare("INSERT INTO logs(ts, level, message, metadata) VALUES(?,?,?,?)")
      .bind(Date.now(), level, String(message).slice(0, 500), metadata ? JSON.stringify(metadata) : null).run();
  } catch (_) {}
}
async function trackAction(env, userId, action, ref) {
  const r = await env.DB.prepare("INSERT OR IGNORE INTO daily_actions(user_id, day_key, action, ref, cnt) VALUES(?,?,?,?,1)")
    .bind(String(userId), dayKey(), action, String(ref)).run();
  return (r?.meta?.changes || 0) === 1;
}
async function pushUser(env, userId, text, keyboard) {
  try {
    await safeSendMessage(env, userId, bq(text), keyboard);
  } catch (_) {}
}
async function showView(env, chatId, messageId, text, kb) {
  if (messageId) await safeEditMessage(env, chatId, messageId, text, kb);
  else await safeSendMessage(env, chatId, text, kb);
}
const NAV_HOME_KB = { inline_keyboard: [[{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]] };
function isNeutralProviderError(msg) {
  const m = String(msg || "");
  return /^HTTP 4(?!29)\d\d$/.test(m) || m === "empty" || m === "no_cg_id";
}
async function loadProviderHealth(env, type) {
  const key = `ph_${type}`;
  const mem = getMemoryCache(key, 20);
  if (mem) return mem;
  const map = {};
  try {
    const rows = await env.DB.prepare("SELECT name, success_count, fail_count, avg_latency, cooldown_until, last_status FROM provider_health WHERE type=?").bind(type).all();
    for (const r of rows?.results || []) map[r.name] = r;
  } catch (_) {}
  setMemoryCache(key, map);
  return map;
}
function providerScore(p, h) {
  const base = p.tier === "A" ? 100 : p.tier === "B" ? 60 : 30;
  if (!h) return base;
  const s = h.success_count || 0;
  const f = h.fail_count || 0;
  const rate = (s + 2) / (s + f + 4);
  const latPenalty = Math.min((h.avg_latency || 0) / 60, 40);
  return base * rate - latPenalty;
}
function rankProviders(list, healthMap, now) {
  const scored = list.map(p => ({ p, h: healthMap[p.name], score: providerScore(p, healthMap[p.name]) }));
  const ready = scored.filter(x => !(x.h && x.h.cooldown_until > now));
  const pool = ready.length >= 3 ? ready : scored;
  pool.sort((a, b) => b.score - a.score);
  return pool;
}
async function recordProviderResults(env, type, results, healthMap) {
  const now = Date.now();
  const stmts = [];
  for (const r of results) {
    if (!r.ok && isNeutralProviderError(r.error)) continue;
    const prev = healthMap[r.name];
    const prevStreak = prev?.last_status?.startsWith("fail:") ? parseInt(prev.last_status.slice(5), 10) || 0 : 0;
    const streak = r.ok ? 0 : prevStreak + 1;
    const cooldown = r.ok ? 0 : now + Math.min(20000 * Math.pow(2, streak - 1), 300000);
    stmts.push(env.DB.prepare(`INSERT INTO provider_health(name, type, success_count, fail_count, avg_latency, last_status, cooldown_until, updated_at)
      VALUES(?,?,?,?,?,?,?,?)
      ON CONFLICT(name) DO UPDATE SET
        success_count = CASE WHEN success_count + fail_count > 400 THEN success_count / 2 + excluded.success_count ELSE success_count + excluded.success_count END,
        fail_count = CASE WHEN success_count + fail_count > 400 THEN fail_count / 2 + excluded.fail_count ELSE fail_count + excluded.fail_count END,
        avg_latency = CASE WHEN avg_latency = 0 THEN excluded.avg_latency WHEN excluded.avg_latency = 0 THEN avg_latency ELSE (avg_latency * 7 + excluded.avg_latency * 3) / 10 END,
        last_status = excluded.last_status,
        cooldown_until = excluded.cooldown_until,
        updated_at = excluded.updated_at`)
      .bind(r.name, type, r.ok ? 1 : 0, r.ok ? 0 : 1, Math.round(r.latency || 0), r.ok ? "ok" : `fail:${streak}`, cooldown, now));
  }
  if (!stmts.length) return;
  try {
    await env.DB.batch(stmts);
    MEMORY_CACHE.delete(`ph_${type}`);
  } catch (_) {}
}
function aggregatePrices(valid) {
  const sorted = [...valid].sort((a, b) => a.price - b.price);
  const mid = sorted[Math.floor(sorted.length / 2)].price;
  let inliers = sorted.filter(v => Math.abs(v.price - mid) / mid <= 0.03);
  if (!inliers.length) inliers = sorted;
  const totalW = inliers.reduce((s, v) => s + Math.max(1, v.score), 0);
  let acc = 0;
  let pick = inliers[0];
  for (const v of inliers) {
    acc += Math.max(1, v.score);
    if (acc >= totalW / 2) {
      pick = v;
      break;
    }
  }
  const best = inliers.reduce((a, b) => (b.score > a.score ? b : a), inliers[0]);
  const withChange = inliers.filter(v => Number.isFinite(v.change) && v.change !== 0);
  const changeSrc = withChange.length ? withChange.reduce((a, b) => (b.score > a.score ? b : a), withChange[0]) : pick;
  const minP = inliers[0].price;
  const maxP = inliers[inliers.length - 1].price;
  const spreadPct = minP > 0 ? ((maxP - minP) / minP) * 100 : 0;
  let confidence = 100 - spreadPct * 5 - (sorted.length - inliers.length) * 10;
  if (inliers.length === 1) confidence = Math.min(confidence, 75);
  else if (inliers.length === 2) confidence = Math.min(confidence, 90);
  confidence = Math.max(30, Math.min(99, Math.round(confidence)));
  return { price: pick.price, change: changeSrc.change, best: best.name, count: inliers.length, confidence };
}
async function fetchConsensusToman(env) {
  return await runSingleFlight("toman_rate", async () => {
    const manualRate = await getSetting(env, "toman_manual_rate");
    const manualSource = await getSetting(env, "toman_source");
    if (manualSource === "manual" && manualRate) {
      return { rate: parseFloat(manualRate), source: "تنظیم دستی ادمین", confidence: 100 };
    }
    const ttlMs = await getDisplayTtlMs(env);
    const mem = getMemoryCache("toman_val", ttlMs / 1000);
    if (mem) return mem;
    const cachedRow = await env.DB.prepare("SELECT price, source, ts FROM price_cache WHERE symbol='USDT_TOMAN'").first();
    if (cachedRow && Date.now() - cachedRow.ts < ttlMs) {
      const payload = { rate: cachedRow.price, source: cachedRow.source, confidence: 95 };
      setMemoryCache("toman_val", payload);
      return payload;
    }
    const health = await loadProviderHealth(env, "toman");
    const ranked = rankProviders(TOMAN_PROVIDERS, health, Date.now());
    const probe = async x => {
      const t0 = Date.now();
      try {
        const val = await x.p.fetch();
        return { ok: true, name: x.p.name, price: val, change: 0, latency: Date.now() - t0, score: x.score };
      } catch (e) {
        return { ok: false, name: x.p.name, error: e.message, latency: Date.now() - t0, score: x.score };
      }
    };
    let results = await Promise.all(ranked.slice(0, 5).map(probe));
    let valid = results.filter(r => r.ok && r.price >= 150000 && r.price <= 600000);
    if (valid.length < 2) {
      const more = await Promise.all(ranked.slice(5, 8).map(probe));
      results = results.concat(more);
      valid = results.filter(r => r.ok && r.price >= 150000 && r.price <= 600000);
    }
    await recordProviderResults(env, "toman", results, health);
    if (!valid.length) {
      if (cachedRow) {
        return { rate: cachedRow.price, source: `${cachedRow.source} (Stale)`, confidence: 45 };
      }
      if (manualRate) {
        return { rate: parseFloat(manualRate), source: "دستی اضطراری", confidence: 70 };
      }
      return null;
    }
    const agg = aggregatePrices(valid);
    const sourceSummary = agg.count > 1 ? `${agg.best} +${agg.count - 1}` : agg.best;
    const payload = { rate: agg.price, source: sourceSummary, confidence: Math.max(agg.confidence, 60) };
    setMemoryCache("toman_val", payload);
    await env.DB.prepare("INSERT INTO price_cache(symbol, price, change_pct, source, ts) VALUES('USDT_TOMAN', ?, 0, ?, ?) ON CONFLICT(symbol) DO UPDATE SET price=excluded.price, source=excluded.source, ts=excluded.ts")
      .bind(agg.price, sourceSummary, Date.now()).run().catch(() => {});
    return payload;
  });
}
const FIAT_WORDS = "تومان|تومن|ریال|دلار|تتر|usdt|usd|\\$";
const MULT_WORDS = "هزار|میلیون|میلیارد|تریلیون|k|m|b";
const MULT_VALUES = { "هزار": 1e3, "میلیون": 1e6, "میلیارد": 1e9, "تریلیون": 1e12, "k": 1e3, "m": 1e6, "b": 1e9 };
function normalizeQueryText(raw) {
  return normalizeDigits(raw)
    .replace(/٫/g, ".")
    .replace(/٬/g, "")
    .replace(/[\u200c\u200f\u200e]/g, " ")
    .replace(/[؟?!،:;]/g, " ")
    .replace(/ي/g, "ی")
    .replace(/ك/g, "ک")
    .replace(/\s+/g, " ")
    .toLowerCase()
    .trim();
}
function safeEvalArithmetic(expr) {
  const s = expr.replace(/×/g, "*").replace(/÷/g, "/").replace(/\s+/g, "");
  let pos = 0;
  function parseExpr() {
    let v = parseTerm();
    while (pos < s.length && (s[pos] === "+" || s[pos] === "-")) {
      const op = s[pos++];
      const r = parseTerm();
      v = op === "+" ? v + r : v - r;
    }
    return v;
  }
  function parseTerm() {
    let v = parseFactor();
    while (pos < s.length && (s[pos] === "*" || s[pos] === "/")) {
      const op = s[pos++];
      const r = parseFactor();
      v = op === "*" ? v * r : v / r;
    }
    return v;
  }
  function parseFactor() {
    if (s[pos] === "-") {
      pos++;
      return -parseFactor();
    }
    if (s[pos] === "(") {
      pos++;
      const v = parseExpr();
      if (s[pos] !== ")") throw new Error("paren");
      pos++;
      return v;
    }
    const m = s.slice(pos).match(/^\d+(?:\.\d+)?/);
    if (!m) throw new Error("num");
    pos += m[0].length;
    return parseFloat(m[0]);
  }
  try {
    const v = parseExpr();
    if (pos !== s.length || !Number.isFinite(v)) return NaN;
    return v;
  } catch (_) {
    return NaN;
  }
}
function foldArithmetic(t) {
  const m = t.match(/^[\s\d.+\-*/×÷()]+/);
  if (!m) return t;
  const expr = m[0].trim();
  if (!/\d\s*[+\-*/×÷]\s*[\d(]/.test(expr)) return t;
  const v = safeEvalArithmetic(expr);
  if (!(v > 0)) return t;
  return `${v} ${t.slice(m[0].length)}`.trim();
}
function findCoinInText(t) {
  let best = null;
  for (const [sym, aliases] of Object.entries(COIN_ALIASES)) {
    for (const rawAlias of aliases) {
      const alias = normalizeQueryText(rawAlias);
      if (!alias) continue;
      const reg = new RegExp(`(^|[^\\p{L}\\p{N}])(${escapeRegex(alias)})(?=$|[^\\p{L}\\p{N}])`, "iu");
      const m = reg.exec(t);
      if (!m) continue;
      const pos = m.index + m[1].length;
      if (!best || pos < best.pos || (pos === best.pos && alias.length > best.alias.length)) best = { sym, alias, pos };
    }
  }
  return best;
}
function resolveSymbolInput(text) {
  const t = normalizeQueryText(text);
  if (!t) return null;
  const coin = findCoinInText(t);
  if (coin && normalizeQueryText(t) === coin.alias) return coin.sym;
  const clean = t.toUpperCase().replace(/[^A-Z0-9]/g, "");
  if (clean.length >= 2 && clean.length <= 10) return clean;
  return coin ? coin.sym : null;
}
function parseNaturalCryptoQuery(raw, allowFree = true) {
  let t = normalizeQueryText(raw);
  if (!t) return null;
  t = foldArithmetic(t);
  const coin = findCoinInText(t);
  const numRe = "(\\d+(?:\\.\\d+)?)";
  const multRe = `(?:\\s*(${MULT_WORDS})(?![\\p{L}]))?`;
  let fiatAmount = null;
  let fiatUnit = null;
  const fiatReg = new RegExp(`${numRe}${multRe}\\s*(${FIAT_WORDS})(?![\\p{L}])`, "iu");
  const fm = fiatReg.exec(t);
  if (fm) {
    const mult = fm[2] ? MULT_VALUES[fm[2]] : 1;
    const unitWord = fm[3];
    fiatAmount = parseFloat(fm[1]) * mult;
    if (/ریال/.test(unitWord)) {
      fiatAmount = fiatAmount / 10;
      fiatUnit = "TMN";
    } else if (/تومان|تومن/.test(unitWord)) {
      fiatUnit = "TMN";
    } else {
      fiatUnit = "USD";
    }
  } else {
    const dm = new RegExp(`\\$\\s*${numRe}${multRe}`, "iu").exec(t);
    if (dm) {
      fiatAmount = parseFloat(dm[1]) * (dm[2] ? MULT_VALUES[dm[2]] : 1);
      fiatUnit = "USD";
    }
  }
  const asksHowMany = /(چند|چقدر|می ?شود|معادل|بخرم|چنده|چی)/.test(t);
  if (!coin) {
    if (fiatAmount !== null && asksHowMany) {
      return { symbol: null, amount: 1, convertTo: null, mode: "fiat_convert", fiatAmount, fiatUnit };
    }
    if (!allowFree) return null;
    const words = t.toUpperCase().replace(/[^A-Z0-9]/g, " ").split(/\s+/).filter(Boolean);
    const banned = ["USD", "USDT", "IRR", "TMN", "PRICE", "TOMAN", "IRT", "BUY", "SELL"];
    for (const w of words) {
      if (w.length >= 2 && w.length <= 10 && !banned.includes(w) && !/^\d+$/.test(w)) {
        const nm = t.match(new RegExp(`${numRe}${multRe}\\s*(?:units?|coins?)?\\s*${w.toLowerCase()}`, "iu"));
        const amt = nm ? parseFloat(nm[1]) * (nm[2] ? MULT_VALUES[nm[2]] : 1) : 1;
        return { symbol: w, amount: amt > 0 ? amt : 1, convertTo: null, mode: "coin", fiatAmount: null, fiatUnit: null };
      }
    }
    return null;
  }
  const alias = escapeRegex(coin.alias);
  let coinAmount = null;
  const before = new RegExp(`${numRe}${multRe}\\s*(?:عدد|واحد|تا)?\\s*${alias}(?=$|[^\\p{L}\\p{N}])`, "iu").exec(t);
  if (before) {
    coinAmount = parseFloat(before[1]) * (before[2] ? MULT_VALUES[before[2]] : 1);
  } else {
    const after = new RegExp(`${alias}\\s*${numRe}${multRe}(?![\\p{L}])`, "iu").exec(t);
    if (after && !(fm && fm.index !== undefined && t.indexOf(after[1]) >= fm.index)) {
      coinAmount = parseFloat(after[1]) * (after[2] ? MULT_VALUES[after[2]] : 1);
    }
  }
  if (coinAmount === null && fiatAmount !== null) {
    return { symbol: coin.sym, amount: 1, convertTo: null, mode: "fiat_to_coin", fiatAmount, fiatUnit };
  }
  if (coinAmount === null) {
    const anyNum = t.match(new RegExp(numRe));
    coinAmount = anyNum ? parseFloat(anyNum[1]) : 1;
  }
  let convertTo = null;
  if (/(تومان|تومن|ریال)/.test(t)) {
    convertTo = "TMN";
  } else if (/(دلار|تتر|usdt|usd|\$)/i.test(t)) {
    convertTo = "USD";
  } else {
    for (const [sym, aliases] of Object.entries(COIN_ALIASES)) {
      if (sym === coin.sym) continue;
      for (const a of aliases) {
        const reg = new RegExp(`(^|[^\\p{L}\\p{N}])${escapeRegex(normalizeQueryText(a))}(?=$|[^\\p{L}\\p{N}])`, "iu");
        if (reg.test(t)) {
          convertTo = sym;
          break;
        }
      }
      if (convertTo) break;
    }
  }
  return { symbol: coin.sym, amount: coinAmount > 0 ? coinAmount : 1, convertTo, mode: "coin", fiatAmount: null, fiatUnit: null };
}
const QUIZ_BANK = [
  { q: "بیت‌کوین با چه نام مستعاری معرفی شد؟", o: ["ساتوشی ناکاموتو", "ویتالیک بوترین", "چارلی لی", "نیک سابو"], e: "وایت‌پیپر بیت‌کوین در سال ۲۰۰۸ با نام مستعار ساتوشی ناکاموتو منتشر شد." },
  { q: "سقف عرضه‌ی بیت‌کوین چقدر است؟", o: ["۲۱ میلیون واحد", "۱۰۰ میلیون واحد", "۸۴ میلیون واحد", "نامحدود"], e: "عرضه‌ی بیت‌کوین برای همیشه به ۲۱ میلیون واحد محدود است." },
  { q: "مکانیزم اجماع اولیه‌ی بیت‌کوین چیست؟", o: ["اثبات کار (PoW)", "اثبات سهام (PoS)", "اثبات اعتبار", "اثبات ظرفیت"], e: "بیت‌کوین از ماینینگ و اثبات کار (Proof of Work) استفاده می‌کند." },
  { q: "اتریوم پس از Merge از کدام مکانیزم استفاده می‌کند؟", o: ["اثبات سهام (PoS)", "اثبات کار (PoW)", "اثبات تاریخ", "اثبات وزن"], e: "اتریوم در سال ۲۰۲۲ با رویداد Merge به اثبات سهام مهاجرت کرد." },
  { q: "هاوینگ بیت‌کوین تقریباً هر چند سال یک‌بار رخ می‌دهد؟", o: ["هر ۴ سال", "هر ۱ سال", "هر ۱۰ سال", "هر ۶ ماه"], e: "پاداش استخراج تقریباً هر ۲۱۰ هزار بلوک، یعنی حدود هر ۴ سال، نصف می‌شود." },
  { q: "کوچک‌ترین واحد بیت‌کوین چه نام دارد؟", o: ["ساتوشی", "وی", "گوی", "لوویس"], e: "هر بیت‌کوین برابر با ۱۰۰ میلیون ساتوشی است." },
  { q: "تتر (USDT) در کدام دسته قرار می‌گیرد؟", o: ["استیبل‌کوین", "توکن حاکمیتی", "ارز خصوصی‌ساز", "NFT"], e: "تتر یک استیبل‌کوین است که ارزش آن به دلار آمریکا متصل شده است." },
  { q: "کلید خصوصی (Private Key) را چه باید کرد؟", o: ["هرگز با کسی به اشتراک نگذاشت", "برای پشتیبانی صرافی فرستاد", "در شبکه‌های اجتماعی منتشر کرد", "با ایمیل ارسال کرد"], e: "هر کس به کلید خصوصی یا عبارت بازیابی دسترسی داشته باشد، می‌تواند دارایی شما را برداشت کند." },
  { q: "اصطلاح HODL در بازار رمزارز به چه معناست؟", o: ["نگهداری بلندمدت دارایی", "فروش سریع در سود", "معامله با اهرم", "ماینینگ گروهی"], e: "HODL از یک غلط تایپی معروف آمده و به معنی نگه‌داشتن دارایی به‌جای فروش است." },
  { q: "FOMO یعنی چه؟", o: ["ترس از دست دادن فرصت", "ترس از سقوط بازار", "امید به سود", "خرید تدریجی"], e: "FOMO یا Fear Of Missing Out، خرید هیجانی به‌خاطر ترس از جا ماندن از رشد قیمت است." },
  { q: "کارمزد تراکنش در شبکه‌ی اتریوم چه نام دارد؟", o: ["Gas", "Halving", "Staking", "Airdrop"], e: "کارمزد اجرای تراکنش و قراردادهای هوشمند در اتریوم «Gas» نامیده می‌شود." },
  { q: "ارزش بازار (Market Cap) چگونه محاسبه می‌شود؟", o: ["قیمت × عرضه در گردش", "حجم معاملات × قیمت", "قیمت بالاترین × قیمت پایین‌ترین", "تعداد کاربران × قیمت"], e: "Market Cap برابر است با قیمت هر واحد ضرب در تعداد واحدهای در گردش." },
  { q: "DEX مخفف چیست؟", o: ["صرافی غیرمتمرکز", "صرافی دولتی", "دیتابیس تبادل", "درگاه پرداخت"], e: "DEX یا Decentralized Exchange، صرافی‌ای است که بدون واسطه‌ی مرکزی و با قراردادهای هوشمند کار می‌کند." },
  { q: "NFT مخفف کدام عبارت است؟", o: ["Non-Fungible Token", "New Finance Technology", "Network Fee Token", "Native File Transfer"], e: "NFT توکنی یکتا و غیرقابل جایگزینی است که مالکیت یک دارایی دیجیتال را نشان می‌دهد." },
  { q: "سولانا برای هماهنگی زمانی بین گره‌ها از چه نوآوری‌ای استفاده می‌کند؟", o: ["اثبات تاریخ (PoH)", "اثبات ظرفیت", "اثبات سوزاندن", "اثبات مشارکت"], e: "Proof of History یک ساعت رمزنگاری‌شده فراهم می‌کند که سرعت شبکه را بالا می‌برد." },
  { q: "استراتژی DCA چیست؟", o: ["خرید تدریجی در بازه‌های زمانی ثابت", "فروش همه‌ی دارایی در سقف", "معامله با اهرم بالا", "خرید فقط در کف قیمت"], e: "Dollar Cost Averaging اثر نوسان را با خرید مساوی در فواصل منظم کاهش می‌دهد." },
  { q: "دستور Stop-Loss برای چیست؟", o: ["فروش خودکار برای محدود کردن ضرر", "خرید خودکار در کف", "قفل کردن دارایی", "برداشت سود ماهانه"], e: "Stop-Loss با رسیدن قیمت به سطح مشخص، پوزیشن را برای جلوگیری از ضرر بیشتر می‌بندد." },
  { q: "کدام گزینه یک نمونه‌ی «ارز پایه‌ی صرافی» است؟", o: ["BNB", "USDC", "DAI", "XMR"], e: "BNB توکن بومی اکوسیستم بایننس و BNB Chain است." },
  { q: "به لیست کلمات ۱۲ یا ۲۴ تایی بازیابی کیف پول چه می‌گویند؟", o: ["Seed Phrase", "Hash", "Nonce", "Gas Limit"], e: "Seed Phrase برای بازیابی کامل کیف پول به کار می‌رود و باید کاملاً محرمانه بماند." },
  { q: "Liquidation در معاملات اهرمی یعنی چه؟", o: ["بسته شدن اجباری پوزیشن به‌خاطر کمبود وثیقه", "افزایش اهرم", "تبدیل توکن به نقد", "انتقال دارایی به کیف سرد"], e: "وقتی ضرر پوزیشن از وثیقه عبور کند، صرافی آن را به‌صورت اجباری می‌بندد." }
];
function dailyQuizIndexes(day) {
  const n = QUIZ_BANK.length;
  const start = hashStr(day) % n;
  return [0, 1, 2].map(k => (start + k * 7) % n);
}
function quizLayout(qIdx, day) {
  const q = QUIZ_BANK[qIdx];
  const r = hashStr(`${day}:${qIdx}`) % 4;
  const opts = q.o.map((_, i) => q.o[(i + r) % 4]);
  return { opts, correct: (4 - r) % 4 };
}
async function bumpMission(env, userId, type, inc = 1) {
  try {
    const rows = await env.DB.prepare("SELECT code, title_fa, target_count, period FROM missions WHERE type=?").bind(type).all();
    for (const m of rows?.results || []) {
      const key = m.period === "weekly" ? weekKey() : dayKey();
      const target = m.target_count || 1;
      const prevRow = await env.DB.prepare("SELECT progress FROM user_missions WHERE user_id=? AND mission_code=? AND day_key=?").bind(String(userId), m.code, key).first();
      const prev = prevRow?.progress || 0;
      if (prev >= target) continue;
      const next = Math.min(target, prev + inc);
      if (prevRow) {
        await env.DB.prepare("UPDATE user_missions SET progress=?, completed=?, updated_at=? WHERE user_id=? AND mission_code=? AND day_key=?")
          .bind(next, next >= target ? 1 : 0, Date.now(), String(userId), m.code, key).run();
      } else {
        await env.DB.prepare("INSERT INTO user_missions(user_id, mission_code, progress, completed, claimed, day_key, updated_at) VALUES(?,?,?,?,0,?,?) ON CONFLICT(user_id, mission_code, day_key) DO UPDATE SET progress=excluded.progress, completed=excluded.completed, updated_at=excluded.updated_at")
          .bind(String(userId), m.code, next, next >= target ? 1 : 0, key, Date.now()).run();
      }
      if (next >= target) {
        await pushUser(env, userId, `🎯 مأموریت «${esc(m.title_fa)}» تکمیل شد!\nجایزه را از بخش مأموریت‌ها دریافت کنید.`, {
          inline_keyboard: [[{ text: "🎁 دریافت جایزه", callback_data: `ms_claim_${m.code}` }]]
        });
      }
    }
  } catch (e) {
    await logEvent(env, `bumpMission: ${e.message}`);
  }
}
async function claimMission(env, userId, code) {
  const m = await env.DB.prepare("SELECT code, title_fa, xp_reward, period FROM missions WHERE code=?").bind(code).first();
  if (!m) return null;
  const key = m.period === "weekly" ? weekKey() : dayKey();
  const r = await env.DB.prepare("UPDATE user_missions SET claimed=1 WHERE user_id=? AND mission_code=? AND day_key=? AND completed=1 AND claimed=0")
    .bind(String(userId), code, key).run();
  if ((r?.meta?.changes || 0) !== 1) return { already: true, mission: m };
  await awardXP(env, userId, m.xp_reward || 0, `Mission ${code}`, { noCap: true });
  return { already: false, mission: m };
}
async function renderMissionsView(env, userId, chatId, messageId = null) {
  const missionRows = await env.DB.prepare("SELECT * FROM missions ORDER BY period ASC, xp_reward ASC").all();
  const allMissions = missionRows?.results || [];
  const dk = dayKey();
  const wk = weekKey();
  const progRows = await env.DB.prepare("SELECT mission_code, progress, completed, claimed, day_key FROM user_missions WHERE user_id=? AND day_key IN (?,?)").bind(String(userId), dk, wk).all();
  const prog = {};
  for (const p of progRows?.results || []) prog[`${p.mission_code}|${p.day_key}`] = p;
  const kbRows = [];
  const section = period => {
    const lines = [];
    for (const m of allMissions.filter(x => (x.period || "daily") === period)) {
      const key = period === "weekly" ? wk : dk;
      const p = prog[`${m.code}|${key}`];
      const cur = p?.progress || 0;
      const target = m.target_count || 1;
      const state = p?.claimed ? "✅ دریافت شد" : p?.completed ? "🎁 آماده‌ی دریافت" : `${cur}/${target}`;
      lines.push(`• <b>${esc(m.title_fa)}</b> (+${m.xp_reward} XP)\n   ${progressBar(cur, target)} ${state}`);
      if (p?.completed && !p?.claimed) kbRows.push([{ text: `🎁 دریافت: ${shortText(m.title_fa, 24)}`, callback_data: `ms_claim_${m.code}` }]);
    }
    return lines;
  };
  const text = bq(
    `🎯 <b>مأموریت‌های روزانه:</b>\n\n${section("daily").join("\n") || "—"}\n\n` +
    `📅 <b>مأموریت‌های هفتگی:</b>\n\n${section("weekly").join("\n") || "—"}\n\n` +
    `پیشرفت مأموریت‌ها با فعالیت شما به‌صورت خودکار ثبت می‌شود.`
  );
  kbRows.push([{ text: "🧠 کوئیز", callback_data: "nav_quiz" }, { text: "🔮 پیش‌بینی", callback_data: "nav_predict" }]);
  kbRows.push([{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]);
  await showView(env, chatId, messageId, text, { inline_keyboard: kbRows });
}
async function awardXP(env, userId, amount, reason, opts = {}) {
  let amt = Math.floor(amount);
  if (!(amt > 0)) return { levelUp: false, granted: 0 };
  if (!opts.noCap) {
    const row = await env.DB.prepare("SELECT COALESCE(SUM(amount),0) AS s FROM xp_ledger WHERE user_id=? AND created_at>=? AND amount>0 AND reason NOT LIKE '~%'")
      .bind(String(userId), tehranDayStart()).first();
    const remaining = XP_DAILY_CAP - (row?.s || 0);
    amt = Math.min(amt, Math.max(0, remaining));
    if (amt <= 0) return { levelUp: false, granted: 0, capped: true };
  }
  await env.DB.prepare("UPDATE users SET xp = xp + ? WHERE chat_id=?").bind(amt, String(userId)).run();
  await env.DB.prepare("INSERT INTO xp_ledger(user_id, amount, reason, created_at) VALUES(?,?,?,?)")
    .bind(String(userId), amt, opts.noCap ? `~${reason}` : reason, Date.now()).run();
  const user = await getUser(env, userId);
  if (user) {
    const curLevel = user.level || 1;
    const calculatedLevel = Math.max(1, Math.floor(Math.sqrt((user.xp || 0) / 100)) + 1);
    if (calculatedLevel > curLevel) {
      await env.DB.prepare("UPDATE users SET level=? WHERE chat_id=?").bind(calculatedLevel, String(userId)).run();
      await pushUser(env, userId, `🎉 تبریک! به <b>لول ${calculatedLevel}</b> رسیدید.`);
      return { levelUp: true, newLevel: calculatedLevel, xp: user.xp, granted: amt };
    }
  }
  return { levelUp: false, granted: amt };
}
async function checkAndAwardStreak(env, userId) {
  const user = await getUser(env, userId);
  if (!user) return;
  const now = Date.now();
  const lastTs = user.last_streak_ts || 0;
  const today = tehranDayIndex(now);
  if (!lastTs) {
    await env.DB.prepare("UPDATE users SET streak=1, last_streak_ts=? WHERE chat_id=?").bind(now, String(userId)).run();
    return;
  }
  const lastDay = tehranDayIndex(lastTs);
  if (today === lastDay) return;
  if (today === lastDay + 1) {
    const nextStreak = (user.streak || 1) + 1;
    await env.DB.prepare("UPDATE users SET streak=?, last_streak_ts=? WHERE chat_id=?").bind(nextStreak, now, String(userId)).run();
    await awardXP(env, userId, 30, `Streak Day ${nextStreak}`);
    if (nextStreak >= 7) await unlockAchievement(env, userId, "streak_7");
  } else if (today === lastDay + 2 && (user.streak_freezes || 0) > 0) {
    const nextStreak = (user.streak || 1) + 1;
    await env.DB.prepare("UPDATE users SET streak=?, last_streak_ts=?, streak_freezes=streak_freezes-1 WHERE chat_id=?").bind(nextStreak, now, String(userId)).run();
    await pushUser(env, userId, "🧊 یک «یخ‌زن استریک» مصرف شد و استریک شما حفظ گردید.");
  } else {
    await env.DB.prepare("UPDATE users SET streak=1, last_streak_ts=? WHERE chat_id=?").bind(now, String(userId)).run();
  }
}
async function renderGamesHub(env, chatId, messageId = null) {
  const text = bq(
    `🎮 <b>مرکز بازی و چالش</b>\n\n` +
    `🧠 کوئیز روزانه — ۳ سؤال، XP و پیشرفت مأموریت\n` +
    `🔮 پیش‌بینی ۲۴ ساعته — صعود یا نزول؟\n` +
    `⚔️ دوئل دوستانه — دوستتان را به چالش بکشید\n` +
    `🎁 جایزه‌ی روزانه — جعبه‌ی شانسی\n` +
    `🏆 لیدربرد و فصل ماهانه\n` +
    `🏅 اچیومنت‌ها و 🎯 مأموریت‌ها`
  );
  await showView(env, chatId, messageId, text, {
    inline_keyboard: [
      [{ text: "🧠 کوئیز روزانه", callback_data: "nav_quiz" }, { text: "🔮 پیش‌بینی", callback_data: "nav_predict" }],
      [{ text: "⚔️ دوئل دوستانه", callback_data: "nav_duels" }, { text: "🎁 جایزه‌ی روزانه", callback_data: "nav_daily" }],
      [{ text: "🏆 لیدربرد", callback_data: "lb_all" }, { text: "🏅 اچیومنت‌ها", callback_data: "nav_achievements" }],
      [{ text: "🎯 مأموریت‌ها", callback_data: "nav_missions" }, { text: "⬅️ خانه", callback_data: "nav_home" }]
    ]
  });
}
async function renderQuizView(env, userId, chatId, messageId = null) {
  const day = dayKey();
  const idxs = dailyQuizIndexes(day);
  const answeredRows = await env.DB.prepare("SELECT ref FROM daily_actions WHERE user_id=? AND day_key=? AND action='quiz_q'").bind(String(userId), day).all();
  const answered = new Set((answeredRows?.results || []).map(r => String(r.ref)));
  const next = idxs.find(i => !answered.has(String(i)));
  if (next === undefined) {
    const okRow = await env.DB.prepare("SELECT COUNT(*) AS c FROM daily_actions WHERE user_id=? AND day_key=? AND action='quiz_ok'").bind(String(userId), day).first();
    await showView(env, chatId, messageId, bq(`🧠 کوئیز امروز کامل شد!\n\nپاسخ درست: ${okRow?.c || 0} از ${idxs.length}\nفردا سؤال‌های جدید منتظر شماست.`), {
      inline_keyboard: [[{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]]
    });
    return;
  }
  const layout = quizLayout(next, day);
  const n = idxs.indexOf(next) + 1;
  const text = bq(`🧠 <b>کوئیز روزانه (${n}/${idxs.length})</b>\n\n${esc(QUIZ_BANK[next].q)}`);
  const kb = {
    inline_keyboard: [
      ...layout.opts.map((o, i) => [{ text: shortText(o, 60), callback_data: `qz_${next}_${i}` }]),
      [{ text: "⬅️ بازگشت", callback_data: "nav_games" }]
    ]
  };
  await showView(env, chatId, messageId, text, kb);
}
async function handleQuizAnswer(env, userId, chatId, messageId, qIdx, optIdx) {
  const day = dayKey();
  const idxs = dailyQuizIndexes(day);
  if (!idxs.includes(qIdx) || !QUIZ_BANK[qIdx]) {
    await renderQuizView(env, userId, chatId, messageId);
    return;
  }
  const first = await trackAction(env, userId, "quiz_q", String(qIdx));
  if (!first) {
    await renderQuizView(env, userId, chatId, messageId);
    return;
  }
  const layout = quizLayout(qIdx, day);
  const correct = optIdx === layout.correct;
  let xpLine = "";
  if (correct) {
    await trackAction(env, userId, "quiz_ok", String(qIdx));
    await env.DB.prepare("UPDATE users SET quiz_correct = COALESCE(quiz_correct,0) + 1 WHERE chat_id=?").bind(String(userId)).run();
    const g = await awardXP(env, userId, 15, "Quiz Correct");
    xpLine = g.granted ? `\n+${g.granted} XP` : "";
    const u = await getUser(env, userId);
    if ((u?.quiz_correct || 0) >= 10) await unlockAchievement(env, userId, "quiz_ace");
  }
  await bumpMission(env, userId, "quiz", 1);
  const doneRows = await env.DB.prepare("SELECT COUNT(*) AS c FROM daily_actions WHERE user_id=? AND day_key=? AND action='quiz_q'").bind(String(userId), day).first();
  let bonus = "";
  if ((doneRows?.c || 0) >= idxs.length) {
    const g = await awardXP(env, userId, 20, "Quiz Complete Bonus");
    if (g.granted) bonus = `\n\n🎊 کوئیز امروز کامل شد! پاداش تکمیل: +${g.granted} XP`;
  }
  const head = correct ? "✅ <b>درست بود!</b>" : `❌ <b>نادرست.</b> پاسخ صحیح: ${esc(layout.opts[layout.correct])}`;
  await showView(env, chatId, messageId, bq(`${head}${xpLine}\n\n💡 ${esc(QUIZ_BANK[qIdx].e)}${bonus}`), {
    inline_keyboard: [
      [{ text: (doneRows?.c || 0) >= idxs.length ? "📊 نتیجه" : "➡️ سؤال بعدی", callback_data: "nav_quiz" }],
      [{ text: "🎮 مرکز بازی", callback_data: "nav_games" }]
    ]
  });
}
async function renderPredictMenu(env, userId, chatId, messageId = null) {
  const open = await env.DB.prepare("SELECT * FROM predictions WHERE user_id=? AND resolved=0 ORDER BY id DESC LIMIT 5").bind(String(userId)).all();
  const user = await getUser(env, userId);
  const lines = [`🔮 <b>پیش‌بینی ۲۴ ساعته</b>\n`, `نماد را انتخاب کنید و صعود یا نزول را پیش‌بینی کنید. پیش‌بینی درست ۶۰ XP و مشارکت ۱۰ XP دارد.\n`, `🏆 پیش‌بینی‌های درست شما: ${user?.pred_wins || 0}`];
  const openList = open?.results || [];
  if (openList.length) {
    lines.push("\n<b>پیش‌بینی‌های باز:</b>");
    for (const p of openList) {
      lines.push(`• ${p.symbol} ${p.predicted_dir === "up" ? "📈 صعود" : "📉 نزول"} از $${formatMagnitude(p.start_price, autoDecimals(p.start_price))} — ${durationFa(Math.max(0, p.resolve_at - Date.now()))} تا نتیجه`);
    }
  }
  const btns = PREDICT_SYMBOLS.map(s => ({ text: s, callback_data: `pr_sym_${s}` }));
  const kbRows = [];
  for (let i = 0; i < btns.length; i += 3) kbRows.push(btns.slice(i, i + 3));
  kbRows.push([{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]);
  await showView(env, chatId, messageId, bq(lines.join("\n")), { inline_keyboard: kbRows });
}
async function createPrediction(env, userId, chatId, messageId, symbol, dir) {
  if (!PREDICT_SYMBOLS.includes(symbol) || !["up", "down"].includes(dir)) return;
  const openCnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM predictions WHERE user_id=? AND resolved=0").bind(String(userId)).first();
  const dup = await env.DB.prepare("SELECT id FROM predictions WHERE user_id=? AND symbol=? AND resolved=0").bind(String(userId), symbol).first();
  let msg = null;
  if ((openCnt?.c || 0) >= 3) msg = "⛔️ حداکثر ۳ پیش‌بینی باز می‌توانید داشته باشید.";
  else if (dup) msg = `⛔️ برای ${symbol} یک پیش‌بینی باز دارید.`;
  const priceData = msg ? null : await fetchConsensusPrice(env, symbol, { fresh: true });
  if (!msg && !priceData) msg = "❌ قیمت لحظه‌ای در دسترس نیست. کمی بعد دوباره تلاش کنید.";
  if (msg) {
    await showView(env, chatId, messageId, bq(msg), { inline_keyboard: [[{ text: "⬅️ بازگشت", callback_data: "nav_predict" }]] });
    return;
  }
  const now = Date.now();
  await env.DB.prepare("INSERT INTO predictions(user_id, symbol, predicted_dir, start_price, created_at, resolve_at) VALUES(?,?,?,?,?,?)")
    .bind(String(userId), symbol, dir, priceData.price, now, now + 86400000).run();
  await bumpMission(env, userId, "prediction", 1);
  await showView(env, chatId, messageId, bq(`✅ پیش‌بینی ثبت شد.\n\n${symbol} ${dir === "up" ? "📈 صعود" : "📉 نزول"} از $${formatMagnitude(priceData.price, autoDecimals(priceData.price))}\nنتیجه ۲۴ ساعت دیگر اعلام می‌شود.`), {
    inline_keyboard: [[{ text: "🔮 پیش‌بینی‌ها", callback_data: "nav_predict" }, { text: "⬅️ خانه", callback_data: "nav_home" }]]
  });
}
async function resolvePredictions(env) {
  const now = Date.now();
  const due = await env.DB.prepare("SELECT * FROM predictions WHERE resolved=0 AND resolve_at<=? ORDER BY id LIMIT 100").bind(now).all();
  const list = due?.results || [];
  if (!list.length) return;
  const symbols = [...new Set(list.map(p => p.symbol))];
  const prices = {};
  await mapLimit(symbols, 4, async s => {
    const d = await fetchConsensusPrice(env, s, { fresh: true });
    if (d?.price > 0) prices[s] = d.price;
  });
  for (const p of list) {
    const end = prices[p.symbol];
    if (!end) continue;
    const won = (p.predicted_dir === "up" && end > p.start_price) || (p.predicted_dir === "down" && end < p.start_price) ? 1 : 0;
    const r = await env.DB.prepare("UPDATE predictions SET resolved=1, won=?, end_price=? WHERE id=? AND resolved=0").bind(won, end, p.id).run();
    if ((r?.meta?.changes || 0) !== 1) continue;
    await awardXP(env, p.user_id, won ? 60 : 10, won ? "Prediction Win" : "Prediction Participation");
    if (won) {
      await env.DB.prepare("UPDATE users SET pred_wins = COALESCE(pred_wins,0) + 1 WHERE chat_id=?").bind(String(p.user_id)).run();
      const u = await getUser(env, p.user_id);
      if ((u?.pred_wins || 0) >= 3) await unlockAchievement(env, p.user_id, "pred_master");
    }
    await pushUser(env, p.user_id, `${won ? "🎉 پیش‌بینی درست بود!" : "😕 پیش‌بینی درست نبود."}\n\n${p.symbol}: $${formatMagnitude(p.start_price, autoDecimals(p.start_price))} ← $${formatMagnitude(end, autoDecimals(end))}\nپیش‌بینی شما: ${p.predicted_dir === "up" ? "صعود 📈" : "نزول 📉"}`);
  }
}
async function renderDuelsMenu(env, userId, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT * FROM duels WHERE (creator_id=? OR opponent_id=?) ORDER BY id DESC LIMIT 6").bind(String(userId), String(userId)).all();
  const lines = [`⚔️ <b>دوئل دوستانه</b>\n`, `یک نماد و جهت انتخاب کنید و لینک دعوت را برای دوستتان بفرستید؛ او به‌صورت خودکار جهت مخالف را می‌گیرد. برنده پس از ۲۴ ساعت ۱۰۰ XP می‌گیرد.\n`];
  const statusFa = { open: "⏳ منتظر حریف", active: "🔥 در جریان", done: "🏁 پایان‌یافته", expired: "⌛ منقضی" };
  for (const d of rows?.results || []) {
    const mine = String(d.creator_id) === String(userId);
    const res = d.status === "done" ? (d.winner_id ? (String(d.winner_id) === String(userId) ? " — 🏆 بردید" : " — شکست") : " — مساوی") : "";
    lines.push(`• ${d.symbol} ${mine ? (d.creator_dir === "up" ? "📈" : "📉") : (d.creator_dir === "up" ? "📉" : "📈")} ${statusFa[d.status] || d.status}${res}`);
  }
  await showView(env, chatId, messageId, bq(lines.join("\n")), {
    inline_keyboard: [
      [{ text: "⚔️ دوئل جدید", callback_data: "du_new" }],
      [{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]
    ]
  });
}
async function createDuel(env, userId, chatId, messageId, symbol, dir) {
  if (!DUEL_SYMBOLS.includes(symbol) || !["up", "down"].includes(dir)) return;
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM duels WHERE creator_id=? AND status IN ('open','active')").bind(String(userId)).first();
  if ((cnt?.c || 0) >= 3) {
    await showView(env, chatId, messageId, bq("⛔️ حداکثر ۳ دوئل باز یا در جریان می‌توانید داشته باشید."), { inline_keyboard: [[{ text: "⬅️ بازگشت", callback_data: "nav_duels" }]] });
    return;
  }
  const bot = await getBotInfo(env);
  if (!bot?.username) {
    await showView(env, chatId, messageId, bq("❌ ساخت لینک دعوت ممکن نشد."), { inline_keyboard: [[{ text: "⬅️ بازگشت", callback_data: "nav_duels" }]] });
    return;
  }
  const code = genCode(6);
  await env.DB.prepare("INSERT INTO duels(code, creator_id, symbol, creator_dir, status, created_at) VALUES(?,?,?,?, 'open', ?)").bind(code, String(userId), symbol, dir, Date.now()).run();
  const link = `https://t.me/${bot.username}?start=duel_${code}`;
  const shareText = encodeURIComponent(`دوئل ${symbol}! من ${dir === "up" ? "صعود" : "نزول"} را انتخاب کردم. جرئت داری؟`);
  await showView(env, chatId, messageId, bq(`⚔️ دوئل ساخته شد!\n\n${symbol} — انتخاب شما: ${dir === "up" ? "📈 صعود" : "📉 نزول"}\n\nلینک دعوت (تا ۲۴ ساعت معتبر):\n${link}`), {
    inline_keyboard: [
      [{ text: "📤 ارسال برای دوست", url: `https://t.me/share/url?url=${encodeURIComponent(link)}&text=${shareText}` }],
      [{ text: "⚔️ دوئل‌ها", callback_data: "nav_duels" }]
    ]
  });
}
async function acceptDuelByCode(env, userId, chatId, code) {
  const d = await env.DB.prepare("SELECT * FROM duels WHERE code=?").bind(code).first();
  if (!d) {
    await safeSendMessage(env, chatId, bq("❌ این دوئل پیدا نشد."));
    return;
  }
  if (String(d.creator_id) === String(userId)) {
    await safeSendMessage(env, chatId, bq("⛔️ نمی‌توانید با خودتان دوئل کنید؛ لینک را برای دوستتان بفرستید."));
    return;
  }
  if (d.status !== "open" || Date.now() - d.created_at > 86400000) {
    await safeSendMessage(env, chatId, bq("⌛ این دوئل دیگر قابل قبول نیست."));
    return;
  }
  const mine = await env.DB.prepare("SELECT COUNT(*) AS c FROM duels WHERE (creator_id=? OR opponent_id=?) AND status='active'").bind(String(userId), String(userId)).first();
  if ((mine?.c || 0) >= 5) {
    await safeSendMessage(env, chatId, bq("⛔️ شما هم‌اکنون ۵ دوئل در جریان دارید."));
    return;
  }
  const priceData = await fetchConsensusPrice(env, d.symbol, { fresh: true });
  if (!priceData) {
    await safeSendMessage(env, chatId, bq("❌ قیمت لحظه‌ای در دسترس نیست؛ کمی بعد دوباره لینک را باز کنید."));
    return;
  }
  const now = Date.now();
  const r = await env.DB.prepare("UPDATE duels SET opponent_id=?, status='active', start_price=?, resolve_at=? WHERE id=? AND status='open'")
    .bind(String(userId), priceData.price, now + 86400000, d.id).run();
  if ((r?.meta?.changes || 0) !== 1) {
    await safeSendMessage(env, chatId, bq("⌛ این دوئل هم‌اکنون توسط فرد دیگری قبول شد."));
    return;
  }
  const oppDir = d.creator_dir === "up" ? "down" : "up";
  const priceStr = `$${formatMagnitude(priceData.price, autoDecimals(priceData.price))}`;
  await safeSendMessage(env, chatId, bq(`⚔️ دوئل شروع شد!\n\n${d.symbol} از ${priceStr}\nانتخاب شما: ${oppDir === "up" ? "📈 صعود" : "📉 نزول"}\nنتیجه ۲۴ ساعت دیگر.`));
  await pushUser(env, d.creator_id, `⚔️ حریف شما دوئل ${d.symbol} را قبول کرد!\nقیمت شروع ${priceStr} — انتخاب شما: ${d.creator_dir === "up" ? "📈 صعود" : "📉 نزول"}`);
}
async function resolveDuels(env) {
  const now = Date.now();
  await env.DB.prepare("UPDATE duels SET status='expired' WHERE status='open' AND created_at<?").bind(now - 86400000).run();
  const due = await env.DB.prepare("SELECT * FROM duels WHERE status='active' AND resolve_at<=? ORDER BY id LIMIT 50").bind(now).all();
  for (const d of due?.results || []) {
    const pd = await fetchConsensusPrice(env, d.symbol, { fresh: true });
    if (!pd) continue;
    const end = pd.price;
    const creatorWon = (d.creator_dir === "up" && end > d.start_price) || (d.creator_dir === "down" && end < d.start_price);
    const oppWon = (d.creator_dir === "up" && end < d.start_price) || (d.creator_dir === "down" && end > d.start_price);
    const winner = creatorWon ? d.creator_id : oppWon ? d.opponent_id : null;
    const r = await env.DB.prepare("UPDATE duels SET status='done', end_price=?, winner_id=? WHERE id=? AND status='active'").bind(end, winner, d.id).run();
    if ((r?.meta?.changes || 0) !== 1) continue;
    const summary = `${d.symbol}: $${formatMagnitude(d.start_price, autoDecimals(d.start_price))} ← $${formatMagnitude(end, autoDecimals(end))}`;
    for (const uid of [d.creator_id, d.opponent_id]) {
      if (winner === null) {
        await awardXP(env, uid, 20, "Duel Draw");
        await pushUser(env, uid, `🤝 دوئل مساوی شد.\n${summary}`);
      } else if (String(winner) === String(uid)) {
        await awardXP(env, uid, 100, "Duel Win");
        await env.DB.prepare("UPDATE users SET duel_wins = COALESCE(duel_wins,0) + 1 WHERE chat_id=?").bind(String(uid)).run();
        await unlockAchievement(env, uid, "duelist");
        await pushUser(env, uid, `🏆 شما دوئل را بردید! +100 XP\n${summary}`);
      } else {
        await awardXP(env, uid, 10, "Duel Participation");
        await pushUser(env, uid, `😕 این بار باختید. +10 XP مشارکت\n${summary}`);
      }
    }
  }
}
async function claimDailyReward(env, userId, chatId, messageId) {
  const today = tehranDayIndex();
  const r = await env.DB.prepare("UPDATE users SET last_daily_reward=? WHERE chat_id=? AND COALESCE(last_daily_reward,0) < ?").bind(today, String(userId), today).run();
  if ((r?.meta?.changes || 0) !== 1) {
    const nextMidnight = tehranDayStart() + 86400000;
    await showView(env, chatId, messageId, bq(`🎁 جایزه‌ی امروز را قبلاً دریافت کرده‌اید.\nجعبه‌ی بعدی: ${durationFa(nextMidnight - Date.now())} دیگر`), {
      inline_keyboard: [[{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]]
    });
    return;
  }
  const roll = randomInt(100);
  let xp;
  let tier;
  if (roll < 70) { xp = 10 + randomInt(21); tier = "🟢 معمولی"; }
  else if (roll < 95) { xp = 40 + randomInt(41); tier = "🔵 نادر"; }
  else { xp = 150; tier = "🟣 افسانه‌ای"; }
  let extra = "";
  if (randomInt(100) < 3) {
    await env.DB.prepare("UPDATE users SET streak_freezes = COALESCE(streak_freezes,0) + 1 WHERE chat_id=?").bind(String(userId)).run();
    extra = "\n🧊 هدیه‌ی ویژه: یک یخ‌زن استریک!";
  }
  await awardXP(env, userId, xp, "Daily Reward", { noCap: true });
  await showView(env, chatId, messageId, bq(`🎁 <b>جعبه‌ی شانسی باز شد!</b>\n\nسطح جایزه: ${tier}\n+${xp} XP${extra}`), {
    inline_keyboard: [[{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]]
  });
}
async function displayNames(env, ids) {
  const map = {};
  if (!ids.length) return map;
  const rows = await env.DB.prepare(`SELECT chat_id, first_name, username FROM users WHERE chat_id IN (${ids.map(() => "?").join(",")})`).bind(...ids.map(String)).all();
  for (const r of rows?.results || []) map[r.chat_id] = r.username ? `@${r.username}` : (r.first_name || "کاربر");
  return map;
}
async function renderLeaderboard(env, userId, chatId, messageId, mode) {
  const medals = ["🥇", "🥈", "🥉"];
  let rows;
  let title;
  let myLine = "";
  if (mode === "season") {
    const mk = monthKey();
    const range = monthRange(mk);
    const res = await env.DB.prepare("SELECT user_id AS uid, SUM(amount) AS score FROM xp_ledger WHERE created_at>=? AND created_at<? AND amount>0 GROUP BY user_id ORDER BY score DESC LIMIT 10").bind(range.start, range.end).all();
    rows = res?.results || [];
    title = `🗓 <b>لیدربرد فصل ${mk}</b> (پایان: ${durationFa(range.end - Date.now())} دیگر)`;
    const mine = await env.DB.prepare("SELECT COALESCE(SUM(amount),0) AS s FROM xp_ledger WHERE user_id=? AND created_at>=? AND created_at<? AND amount>0").bind(String(userId), range.start, range.end).first();
    const better = await env.DB.prepare("SELECT COUNT(*) AS c FROM (SELECT user_id FROM xp_ledger WHERE created_at>=? AND created_at<? AND amount>0 GROUP BY user_id HAVING SUM(amount) > ?)").bind(range.start, range.end, mine?.s || 0).first();
    myLine = `\n\n📍 جایگاه شما: ${(better?.c || 0) + 1} — ${mine?.s || 0} XP`;
  } else {
    const res = await env.DB.prepare("SELECT chat_id AS uid, xp AS score FROM users ORDER BY xp DESC LIMIT 10").all();
    rows = res?.results || [];
    title = "🏆 <b>لیدربرد کل</b>";
    const me = await getUser(env, userId);
    const better = await env.DB.prepare("SELECT COUNT(*) AS c FROM users WHERE xp > ?").bind(me?.xp || 0).first();
    myLine = `\n\n📍 جایگاه شما: ${(better?.c || 0) + 1} — ${me?.xp || 0} XP`;
  }
  const names = await displayNames(env, rows.map(r => r.uid));
  const lines = rows.map((r, i) => `${medals[i] || `${i + 1}.`} ${esc(shortText(names[r.uid] || "کاربر", 22))} — ${r.score} XP`);
  await showView(env, chatId, messageId, bq(`${title}\n\n${lines.join("\n") || "هنوز داده‌ای ثبت نشده است."}${myLine}`), {
    inline_keyboard: [
      [{ text: mode === "season" ? "🏆 کل" : "🗓 فصل جاری", callback_data: mode === "season" ? "lb_all" : "lb_season" }],
      [{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]
    ]
  });
}
async function maybeCloseSeason(env) {
  const cur = monthKey();
  const last = await getSetting(env, "season_key");
  if (!last) {
    await setSetting(env, "season_key", cur);
    return;
  }
  if (last === cur) return;
  const gate = await env.DB.prepare("UPDATE settings SET value=? WHERE key='season_key' AND value=?").bind(cur, last).run();
  if ((gate?.meta?.changes || 0) !== 1) return;
  const range = monthRange(last);
  const top = await env.DB.prepare("SELECT user_id AS uid, SUM(amount) AS score FROM xp_ledger WHERE created_at>=? AND created_at<? AND amount>0 GROUP BY user_id ORDER BY score DESC LIMIT 3").bind(range.start, range.end).all();
  const prizes = [500, 300, 150];
  const medals = ["🥇", "🥈", "🥉"];
  const list = top?.results || [];
  for (let i = 0; i < list.length; i++) {
    await awardXP(env, list[i].uid, prizes[i], `Season ${last} Prize`, { noCap: true });
    await pushUser(env, list[i].uid, `${medals[i]} فصل ${last} به پایان رسید!\nرتبه‌ی شما: ${i + 1}\nجایزه: +${prizes[i]} XP`);
  }
}
async function renderAchievementsView(env, userId, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT a.code, a.title_fa, a.xp, a.icon, ua.unlocked_at FROM achievements a LEFT JOIN user_achievements ua ON ua.achievement_code = a.code AND ua.user_id = ? ORDER BY a.xp ASC").bind(String(userId)).all();
  const list = rows?.results || [];
  const unlocked = list.filter(r => r.unlocked_at).length;
  const lines = list.map(r => r.unlocked_at ? `${r.icon || "🏅"} <b>${esc(r.title_fa)}</b> ✅ (+${r.xp} XP)` : `🔒 ${esc(r.title_fa)} (+${r.xp} XP)`);
  await showView(env, chatId, messageId, bq(`🏅 <b>اچیومنت‌ها (${unlocked}/${list.length})</b>\n\n${lines.join("\n")}`), {
    inline_keyboard: [[{ text: "🎮 مرکز بازی", callback_data: "nav_games" }, { text: "⬅️ خانه", callback_data: "nav_home" }]]
  });
}
async function renderSettingsView(env, userId, chatId, messageId = null) {
  const user = await getUser(env, userId);
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM alerts WHERE user_id=? AND active=1").bind(String(userId)).first();
  const quiet = user?.quiet_hours === 1;
  await showView(env, chatId, messageId, bq(
    `⚙️ <b>تنظیمات</b>\n\n` +
    `🌙 ساعت سکوت هشدارها (۲۳:۰۰ تا ۰۸:۰۰ به وقت تهران): ${quiet ? "روشن ✅" : "خاموش ❌"}\n` +
    `🧊 یخ‌زن استریک: ${user?.streak_freezes || 0}\n` +
    `🔔 هشدارهای فعال: ${cnt?.c || 0} از ${MAX_ALERTS_PER_USER}`
  ), {
    inline_keyboard: [
      [{ text: quiet ? "🔔 خاموش کردن ساعت سکوت" : "🌙 روشن کردن ساعت سکوت", callback_data: "set_quiet" }],
      [{ text: "🔔 هشدارها", callback_data: "nav_alerts" }, { text: "⬅️ خانه", callback_data: "nav_home" }]
    ]
  });
}
function describeAlert(a) {
  const price = v => `$${formatMagnitude(v, autoDecimals(v))}`;
  let base;
  if (a.alert_type === "trailing") {
    const drop = a.direction === "below";
    base = `تعقیبی ${drop ? "−" : "+"}${a.target_price}% از ${drop ? "قله" : "کف"} (${price(a.peak_price || a.ref_price || 0)})`;
  } else if (a.alert_type === "volatility") {
    base = `نوسان ±${a.target_price}% از مبنای ${price(a.ref_price || 0)}`;
  } else {
    base = `${a.direction === "above" ? "بالاتر از 📈" : "پایین‌تر از 📉"} ${price(a.target_price)}${a.group_id ? " 🪜" : ""}`;
  }
  const flags = [];
  if (a.is_recurring === 1) flags.push("🔁");
  if (a.expires_at > 0) flags.push(`⌛ ${durationFa(a.expires_at - Date.now())}`);
  if (a.snooze_until > Date.now()) flags.push(`😴 ${durationFa(a.snooze_until - Date.now())}`);
  return `${base}${flags.length ? " " + flags.join(" ") : ""}`;
}
async function renderAlertsView(env, userId, chatId, messageId = null, page = 1) {
  const pageSize = 6;
  const cntRow = await env.DB.prepare("SELECT COUNT(*) AS c FROM alerts WHERE user_id=? AND active=1").bind(String(userId)).first();
  const total = cntRow?.c || 0;
  if (!total) {
    const emptyText = bq("🔔 شما در حال حاضر هیچ هشدار قیمت فعالی ندارید.\nمی‌توانید هشدار هدفی، تعقیبی، نوسانی یا چندپله‌ای بسازید.");
    await showView(env, chatId, messageId, emptyText, {
      inline_keyboard: [
        [{ text: "➕ ثبت هشدار جدید", callback_data: "al_new_prompt" }],
        [{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]
      ]
    });
    return;
  }
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const p = Math.min(Math.max(1, page), pages);
  const rows = await env.DB.prepare("SELECT * FROM alerts WHERE user_id=? AND active=1 ORDER BY id DESC LIMIT ? OFFSET ?").bind(String(userId), pageSize, (p - 1) * pageSize).all();
  const textLines = [`🔔 <b>هشدارهای فعال شما (${total} از ${MAX_ALERTS_PER_USER}) — صفحه ${p}/${pages}:</b>\n`];
  const kbRows = [];
  for (const a of rows?.results || []) {
    textLines.push(`• <b>${a.symbol}</b> ${describeAlert(a)}`);
    const snoozed = a.snooze_until > Date.now();
    kbRows.push([
      { text: snoozed ? `⏰ لغو اسنوز ${a.symbol}` : `😴 اسنوز ۱ساعته ${a.symbol}`, callback_data: `al_snz_${a.id}` },
      { text: `❌ حذف ${a.symbol}`, callback_data: `al_del_${a.id}` }
    ]);
  }
  const nav = [];
  if (p > 1) nav.push({ text: "⬅️ قبلی", callback_data: `al_pg_${p - 1}` });
  if (p < pages) nav.push({ text: "بعدی ➡️", callback_data: `al_pg_${p + 1}` });
  if (nav.length) kbRows.push(nav);
  kbRows.push([{ text: "➕ هشدار جدید", callback_data: "al_new_prompt" }, { text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]);
  await showView(env, chatId, messageId, bq(textLines.join("\n")), { inline_keyboard: kbRows });
}
async function sendAlertTypeMenu(env, chatId, sym) {
  await safeSendMessage(env, chatId, bq(`🔔 نوع هشدار برای ${esc(sym)} را انتخاب کنید:`), {
    inline_keyboard: [
      [{ text: "🎯 هدف قیمتی", callback_data: `alt_t_${sym}` }, { text: "🪜 چندپله‌ای", callback_data: `alt_m_${sym}` }],
      [{ text: "📉 تعقیبی (Trailing)", callback_data: `alt_tr_${sym}` }, { text: "⚡ نوسان (Volatility)", callback_data: `alt_v_${sym}` }],
      [{ text: "⬅️ بازگشت", callback_data: "nav_alerts" }]
    ]
  });
}
function alertPromptText(atype, sym) {
  if (atype === "t") return `قیمت هدف ${sym} را به دلار وارد کنید (مثلاً 68500):`;
  if (atype === "m") return `تا ۵ قیمت هدف برای ${sym} را با کاما یا فاصله جدا کنید (مثلاً 60000, 62000, 65000):`;
  if (atype === "tr") return `درصد تعقیبی را وارد کنید.\n5 = هشدار وقتی قیمت ۵٪ از بالاترین نقطه پایین بیاید\n+5 = هشدار وقتی قیمت ۵٪ از پایین‌ترین نقطه بالا برود`;
  return `درصد نوسان را وارد کنید (مثلاً 3). وقتی قیمت نسبت به قیمت فعلی ۳٪ در هر جهت حرکت کند، هشدار می‌گیرید.`;
}
async function handleAlertValueInput(env, userId, chatId, text, data) {
  const sym = data?.symbol;
  const atype = data?.atype || "t";
  if (!sym) {
    await clearState(env, userId, chatId);
    return;
  }
  const clean = normalizeDigits(text);
  let values = [];
  let dir = null;
  if (atype === "t" || atype === "m") {
    values = clean.split(/[\s,،\n]+/).map(x => parseFloat(x)).filter(x => Number.isFinite(x) && x > 0 && x < 1e12);
    if (atype === "t") values = values.slice(0, 1);
    values = [...new Set(values)].slice(0, 5);
  } else if (atype === "tr") {
    dir = clean.trim().startsWith("+") ? "above" : "below";
    const v = parseFloat(clean.replace("+", ""));
    if (v > 0 && v <= 90) values = [v];
  } else {
    const v = parseFloat(clean);
    if (v > 0 && v <= 100) values = [v];
  }
  if (!values.length) {
    await safeSendMessage(env, chatId, bq("❌ مقدار واردشده نامعتبر است. دوباره وارد کنید."));
    return;
  }
  const cntRow = await env.DB.prepare("SELECT COUNT(*) AS c FROM alerts WHERE user_id=? AND active=1").bind(String(userId)).first();
  if ((cntRow?.c || 0) + values.length > MAX_ALERTS_PER_USER) {
    await clearState(env, userId, chatId);
    await safeSendMessage(env, chatId, bq(`⛔️ حداکثر ${MAX_ALERTS_PER_USER} هشدار فعال مجاز است. ابتدا چند هشدار را حذف کنید.`), { inline_keyboard: [[{ text: "🔔 هشدارها", callback_data: "nav_alerts" }]] });
    return;
  }
  const priceData = await fetchConsensusPrice(env, sym, { fresh: true });
  if (!priceData) {
    await safeSendMessage(env, chatId, bq("❌ قیمت لحظه‌ای این نماد در دسترس نیست. کمی بعد دوباره تلاش کنید."));
    return;
  }
  if (atype === "t" || atype === "m") {
    const tooClose = values.find(v => Math.abs(v - priceData.price) / priceData.price < 0.0005);
    if (tooClose) {
      await safeSendMessage(env, chatId, bq("❌ قیمت هدف بسیار نزدیک قیمت فعلی است. عدد دیگری وارد کنید."));
      return;
    }
  }
  await setState(env, userId, chatId, "await_alert_finish", { symbol: sym, atype, values, dir, ref: priceData.price });
  const kb = {
    inline_keyboard: [
      [{ text: "♾ بدون انقضا", callback_data: "alf_0_0" }, { text: "24 ساعت", callback_data: "alf_1_0" }, { text: "7 روز", callback_data: "alf_7_0" }, { text: "30 روز", callback_data: "alf_30_0" }],
      [{ text: "🔁 تکرار ♾", callback_data: "alf_0_1" }, { text: "🔁 24 ساعت", callback_data: "alf_1_1" }, { text: "🔁 7 روز", callback_data: "alf_7_1" }, { text: "🔁 30 روز", callback_data: "alf_30_1" }],
      [{ text: "⬅️ انصراف", callback_data: "nav_alerts" }]
    ]
  };
  await safeSendMessage(env, chatId, bq(`⏱ اعتبار هشدار را انتخاب کنید.\nردیف اول: یک‌بار اجرا | ردیف دوم: تکرارشونده (با کول‌داون ۱ ساعته)`), kb);
}
async function finalizeAlert(env, userId, chatId, days, recurring) {
  const state = await getState(env, userId, chatId);
  if (!state || state.step !== "await_alert_finish") {
    await safeSendMessage(env, chatId, bq("⌛ این مرحله منقضی شده است. از ابتدا شروع کنید."));
    return;
  }
  const { symbol, atype, values, dir, ref } = state.data;
  if (!isValidSymbol(symbol) || !Array.isArray(values) || !values.length || ![0, 1, 7, 30].includes(days)) {
    await clearState(env, userId, chatId);
    await safeSendMessage(env, chatId, bq("⌛ این مرحله منقضی شده است. از ابتدا شروع کنید."));
    return;
  }
  const capRow = await env.DB.prepare("SELECT COUNT(*) AS c FROM alerts WHERE user_id=? AND active=1").bind(String(userId)).first();
  if ((capRow?.c || 0) + values.length > MAX_ALERTS_PER_USER) {
    await clearState(env, userId, chatId);
    await safeSendMessage(env, chatId, bq(`⛔️ حداکثر ${MAX_ALERTS_PER_USER} هشدار فعال مجاز است. ابتدا چند هشدار را حذف کنید.`), { inline_keyboard: [[{ text: "🔔 هشدارها", callback_data: "nav_alerts" }]] });
    return;
  }
  const now = Date.now();
  const expires = days > 0 ? now + days * 86400000 : 0;
  const cooldown = recurring ? 3600 : 0;
  const groupId = atype === "m" ? genCode(6) : null;
  const stmts = [];
  for (const v of values) {
    const alertType = atype === "tr" ? "trailing" : atype === "v" ? "volatility" : "target";
    const direction = alertType === "trailing" ? dir : alertType === "volatility" ? "both" : (ref < v ? "above" : "below");
    stmts.push(env.DB.prepare(`INSERT INTO alerts(user_id, chat_id, symbol, target_price, direction, alert_type, active, created_at, ref_price, peak_price, expires_at, is_recurring, cooldown_sec, group_id, metadata)
      VALUES(?,?,?,?,?,?,1,?,?,?,?,?,?,?,?)`)
      .bind(String(userId), String(chatId), symbol, v, direction, alertType, now, ref, ref, expires, recurring ? 1 : 0, cooldown, groupId, JSON.stringify({ armed: true })));
  }
  await env.DB.batch(stmts);
  await clearState(env, userId, chatId);
  for (const slot of ["a1", "a2", "a3"]) {
    if (await trackAction(env, userId, "alert_xp", slot)) {
      await awardXP(env, userId, 40, "Alert Setup");
      break;
    }
  }
  await bumpMission(env, userId, "alert_create", 1);
  const total = await env.DB.prepare("SELECT COUNT(*) AS c FROM alerts WHERE user_id=?").bind(String(userId)).first();
  if ((total?.c || 0) >= 3) await unlockAchievement(env, userId, "alert_pro");
  await safeSendMessage(env, chatId, bq(`✅ ${values.length > 1 ? `${values.length} هشدار پله‌ای` : "هشدار"} برای ${esc(symbol)} فعال شد.`));
  await renderAlertsView(env, userId, chatId);
}
function evaluateAlert(a, cur) {
  const meta = safeJson(a.metadata);
  const recurring = a.is_recurring === 1;
  const out = { fire: false, newPeak: undefined, newRef: undefined, armed: undefined, info: null };
  if (a.alert_type === "trailing") {
    const dropMode = a.direction === "below";
    const extreme = a.peak_price > 0 ? a.peak_price : (a.ref_price > 0 ? a.ref_price : cur);
    const newExtreme = dropMode ? Math.max(extreme, cur) : Math.min(extreme, cur);
    const pct = a.target_price;
    const hit = dropMode ? cur <= newExtreme * (1 - pct / 100) : cur >= newExtreme * (1 + pct / 100);
    if (hit) {
      out.fire = true;
      out.info = { extreme: newExtreme, pct, dropMode };
      out.newPeak = cur;
    } else if (newExtreme !== a.peak_price) {
      out.newPeak = newExtreme;
    }
    return out;
  }
  if (a.alert_type === "volatility") {
    const ref = a.ref_price > 0 ? a.ref_price : cur;
    const move = ((cur - ref) / ref) * 100;
    if (Math.abs(move) >= a.target_price) {
      out.fire = true;
      out.info = { move, ref };
      out.newRef = cur;
    } else if (!(a.ref_price > 0)) {
      out.newRef = ref;
    }
    return out;
  }
  const armed = meta.armed !== false;
  const hit = a.direction === "above" ? cur >= a.target_price : cur <= a.target_price;
  if (recurring && !armed) {
    if (!hit) out.armed = true;
    return out;
  }
  if (hit) {
    out.fire = true;
    if (recurring) out.armed = false;
  }
  return out;
}
function buildAlertMessage(a, cur, info) {
  const price = v => `$${formatMagnitude(v, autoDecimals(v))}`;
  let body;
  if (a.alert_type === "trailing") {
    body = `📉 <b>هشدار تعقیبی ${a.symbol}</b>\n\nقیمت ${info.pct}% ${info.dropMode ? "از قله" : "از کف"} (${price(info.extreme)}) ${info.dropMode ? "پایین آمد" : "بالا رفت"}.\n💵 قیمت فعلی: ${price(cur)}`;
  } else if (a.alert_type === "volatility") {
    body = `⚡ <b>هشدار نوسان ${a.symbol}</b>\n\nحرکت ${info.move >= 0 ? "صعودی 📈" : "نزولی 📉"} ${Math.abs(info.move).toFixed(2)}% نسبت به مبنای ${price(info.ref)}.\n💵 قیمت فعلی: ${price(cur)}`;
  } else {
    const sign = a.direction === "above" ? "بالاتر از 📈" : "پایین‌تر از 📉";
    body = `🔔 <b>هشدار قیمت رمزارز فعال شد!</b>\n\n🪙 جفت‌ارز: ${a.symbol}/USDT\n🎯 هدف تنظیمی: ${sign} ${price(a.target_price)}\n💵 قیمت لحظه‌ای لمس‌شده: ${price(cur)}`;
  }
  body += a.is_recurring === 1 ? `\n\n🔁 این هشدار تکرارشونده است و پس از کول‌داون دوباره فعال می‌شود.` : `\n\nاین هشدار غیرفعال شد.`;
  return bq(body);
}
async function runAlertEngine(env) {
  const now = Date.now();
  const expired = await env.DB.prepare("SELECT id, chat_id, symbol FROM alerts WHERE active=1 AND expires_at>0 AND expires_at<=? LIMIT 200").bind(now).all();
  const expList = expired?.results || [];
  if (expList.length) {
    for (let i = 0; i < expList.length; i += 50) {
      await env.DB.batch(expList.slice(i, i + 50).map(e => env.DB.prepare("UPDATE alerts SET active=0 WHERE id=?").bind(e.id)));
    }
    await mapLimit(expList, 8, e => safeSendMessage(env, e.chat_id, bq(`⌛ هشدار ${e.symbol} به پایان مهلت خود رسید و غیرفعال شد.`)));
  }
  const symRows = await env.DB.prepare("SELECT symbol, COUNT(*) AS c FROM alerts WHERE active=1 AND snooze_until<=? AND last_fired + cooldown_sec * 1000 <= ? GROUP BY symbol ORDER BY c DESC LIMIT 60").bind(now, now).all();
  const symbols = (symRows?.results || []).map(r => r.symbol);
  let firedTotal = 0;
  const tomanRateForAlerts = symbols.length ? (await fetchConsensusToman(env))?.rate : null;
  await mapLimit(symbols, 4, async sym => {
    const priceData = await fetchConsensusPrice(env, sym, { fresh: true });
    if (!priceData || !(priceData.price > 0)) return;
    const cur = priceData.price;
    const infoRows = await buildInfoRows(env, cur, tomanRateForAlerts ? cur * tomanRateForAlerts : null, priceData.changePercent);
    let cursor = 0;
    for (;;) {
      const page = await env.DB.prepare(`SELECT a.*, COALESCE(u.quiet_hours,0) AS quiet FROM alerts a LEFT JOIN users u ON u.chat_id = a.user_id
        WHERE a.active=1 AND a.symbol=? AND a.snooze_until<=? AND a.last_fired + a.cooldown_sec * 1000 <= ? AND a.id>? ORDER BY a.id LIMIT 200`).bind(sym, now, now, cursor).all();
      const list = page?.results || [];
      if (!list.length) break;
      cursor = list[list.length - 1].id;
      const stmts = [];
      const fires = [];
      const quietNow = isQuietNow(now);
      for (const a of list) {
        const ev = evaluateAlert(a, cur);
        const suppressed = ev.fire && a.quiet === 1 && quietNow;
        if (ev.fire && !suppressed) {
          const recurring = a.is_recurring === 1;
          const meta = safeJson(a.metadata);
          if (ev.armed !== undefined) meta.armed = ev.armed;
          if (recurring) {
            stmts.push(env.DB.prepare("UPDATE alerts SET last_fired=?, triggered_at=?, peak_price=?, ref_price=?, metadata=? WHERE id=?")
              .bind(now, now, ev.newPeak !== undefined ? ev.newPeak : a.peak_price, ev.newRef !== undefined ? ev.newRef : a.ref_price, JSON.stringify(meta), a.id));
          } else {
            stmts.push(env.DB.prepare("UPDATE alerts SET active=0, triggered_at=?, last_fired=? WHERE id=?").bind(now, now, a.id));
          }
          stmts.push(env.DB.prepare("INSERT INTO alert_events(alert_id, user_id, symbol, triggered_price, created_at) VALUES(?,?,?,?,?)").bind(a.id, a.user_id, sym, cur, now));
          fires.push({ a, info: ev.info });
        } else if (!ev.fire) {
          if (ev.newPeak !== undefined) stmts.push(env.DB.prepare("UPDATE alerts SET peak_price=? WHERE id=?").bind(ev.newPeak, a.id));
          if (ev.newRef !== undefined) stmts.push(env.DB.prepare("UPDATE alerts SET ref_price=? WHERE id=?").bind(ev.newRef, a.id));
          if (ev.armed !== undefined) {
            const meta = safeJson(a.metadata);
            meta.armed = ev.armed;
            stmts.push(env.DB.prepare("UPDATE alerts SET metadata=? WHERE id=?").bind(JSON.stringify(meta), a.id));
          }
        }
      }
      for (let i = 0; i < stmts.length; i += 50) await env.DB.batch(stmts.slice(i, i + 50));
      firedTotal += fires.length;
      await mapLimit(fires, 8, async ({ a, info }) => {
        const kbRows = [...infoRows, [{ text: `📊 مشاهده زنده ${sym}`, callback_data: `p_ref_${sym}` }]];
        if (a.is_recurring !== 1) kbRows.push([{ text: "🔔 ثبت مجدد هشدار", callback_data: `al_set_${sym}` }]);
        await safeSendMessage(env, a.chat_id, buildAlertMessage(a, cur, info), { inline_keyboard: kbRows });
      });
      if (list.length < 200) break;
    }
  });
  if (firedTotal > 20) await setSetting(env, "alerts_busy_until", String(Date.now() + 20000));
}
function parseTradeInput(text, defaultSymbol) {
  const t = normalizeQueryText(text);
  if (!t) return null;
  const isAll = /(^|\s)(all|همه|کل|تمام)(\s|$)/.test(t);
  const pctMatch = t.match(/(\d+(?:\.\d+)?)\s*%/);
  const usdFlag = /\$|usd|usdt|دلار|تتر/.test(t);
  const numMatch = t.match(/\d+(?:\.\d+)?/);
  let stripped = t.replace(/\d+(?:\.\d+)?\s*%?/g, " ").replace(/\$|usdt|usd|دلار|تتر|all|همه|کل|تمام/g, " ").trim();
  let symbol = stripped ? resolveSymbolInput(stripped) : null;
  if (!symbol && defaultSymbol) symbol = defaultSymbol;
  if (!symbol) return null;
  const out = { symbol, qty: null, usd: null, all: isAll, pct: null };
  if (pctMatch) out.pct = Math.min(100, parseFloat(pctMatch[1]));
  else if (numMatch && !isAll) {
    const v = parseFloat(numMatch[0]);
    if (usdFlag) out.usd = v;
    else out.qty = v;
  }
  if (!isAll && out.pct === null && out.qty === null && out.usd === null) return null;
  if ((out.qty !== null && !(out.qty < 1e15)) || (out.usd !== null && !(out.usd < 1e12))) return null;
  return out;
}
async function executePaperTrade(env, userId, side, input, source = "manual") {
  const symbol = input.symbol;
  if (!isValidSymbol(symbol)) return { ok: false, msg: "❌ نماد نامعتبر است." };
  const priceData = await fetchConsensusPrice(env, symbol, { fresh: true });
  if (!priceData || !(priceData.price > 0)) return { ok: false, msg: `❌ قیمت ${esc(symbol)} در دسترس نیست.` };
  const price = priceData.price;
  const now = Date.now();
  const holding = await env.DB.prepare("SELECT * FROM portfolios WHERE user_id=? AND symbol=?").bind(String(userId), symbol).first();
  if (side === "buy") {
    let qty = input.qty;
    if (input.usd) qty = input.usd / (price * (1 + PAPER_FEE));
    if (!(qty > 0) || !(qty < 1e15)) return { ok: false, msg: "❌ مقدار خرید نامعتبر است." };
    const cost = qty * price;
    const fee = cost * PAPER_FEE;
    const total = cost + fee;
    if (total < 1) return { ok: false, msg: "❌ حداقل ارزش هر معامله ۱ دلار است." };
    const dec = await env.DB.prepare("UPDATE users SET paper_balance = paper_balance - ? WHERE chat_id=? AND paper_balance >= ?").bind(total, String(userId), total).run();
    if ((dec?.meta?.changes || 0) !== 1) return { ok: false, msg: "❌ موجودی نقد آزمایشی کافی نیست." };
    if (holding) {
      const newAmt = holding.amount + qty;
      const newAvg = (holding.amount * holding.buy_price + qty * price) / newAmt;
      await env.DB.prepare("UPDATE portfolios SET amount=?, buy_price=? WHERE id=?").bind(newAmt, newAvg, holding.id).run();
    } else {
      const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM portfolios WHERE user_id=?").bind(String(userId)).first();
      if ((cnt?.c || 0) >= 25) {
        await env.DB.prepare("UPDATE users SET paper_balance = paper_balance + ? WHERE chat_id=?").bind(total, String(userId)).run();
        return { ok: false, msg: "❌ حداکثر ۲۵ دارایی مختلف در سبد مجاز است." };
      }
      await env.DB.prepare("INSERT INTO portfolios(user_id, symbol, amount, buy_price, created_at) VALUES(?,?,?,?,?)").bind(String(userId), symbol, qty, price, now).run();
    }
    await env.DB.prepare("INSERT INTO portfolio_tx(user_id, symbol, side, amount, price, total_usd, fee_usd, pnl_usd, source, created_at) VALUES(?,?,?,?,?,?,?,0,?,?)")
      .bind(String(userId), symbol, "buy", qty, price, cost, fee, source, now).run();
    await afterTrade(env, userId);
    return { ok: true, msg: `✅ خرید ${formatMagnitude(qty, qty < 1 ? 8 : 4)} ${symbol} با قیمت $${formatMagnitude(price, autoDecimals(price))} انجام شد.\nارزش: $${formatMagnitude(cost, 2)} | کارمزد: $${formatMagnitude(fee, 2)}` };
  }
  if (!holding) return { ok: false, msg: `❌ دارایی ${esc(symbol)} در سبد شما وجود ندارد.` };
  let qty = input.qty;
  if (input.all) qty = holding.amount;
  else if (input.pct) qty = holding.amount * input.pct / 100;
  else if (input.usd) qty = input.usd / price;
  if (!(qty > 0) || !(qty < 1e15)) return { ok: false, msg: "❌ مقدار فروش نامعتبر است." };
  if (qty > holding.amount * (1 + 1e-9)) return { ok: false, msg: `❌ موجودی ${esc(symbol)} کافی نیست (${formatMagnitude(holding.amount, 6)}).` };
  qty = Math.min(qty, holding.amount);
  const proceeds = qty * price;
  if (proceeds < 1 && qty < holding.amount) return { ok: false, msg: "❌ حداقل ارزش هر معامله ۱ دلار است." };
  const fee = proceeds * PAPER_FEE;
  const pnl = (price - holding.buy_price) * qty - fee;
  const dec = await env.DB.prepare("UPDATE portfolios SET amount = amount - ? WHERE id=? AND amount >= ? - 1e-12").bind(qty, holding.id, qty).run();
  if ((dec?.meta?.changes || 0) !== 1) return { ok: false, msg: "❌ موجودی دارایی تغییر کرده است؛ دوباره تلاش کنید." };
  await env.DB.prepare("DELETE FROM portfolios WHERE id=? AND amount < 1e-9").bind(holding.id).run();
  await env.DB.prepare("UPDATE users SET paper_balance = paper_balance + ?, realized_pnl = COALESCE(realized_pnl,0) + ? WHERE chat_id=?").bind(proceeds - fee, pnl, String(userId)).run();
  await env.DB.prepare("INSERT INTO portfolio_tx(user_id, symbol, side, amount, price, total_usd, fee_usd, pnl_usd, source, created_at) VALUES(?,?,?,?,?,?,?,?,?,?)")
    .bind(String(userId), symbol, "sell", qty, price, proceeds, fee, pnl, source, now).run();
  await afterTrade(env, userId);
  return { ok: true, msg: `✅ فروش ${formatMagnitude(qty, qty < 1 ? 8 : 4)} ${symbol} با قیمت $${formatMagnitude(price, autoDecimals(price))} انجام شد.\nدریافتی: $${formatMagnitude(proceeds - fee, 2)} | سود/زیان: ${pnl >= 0 ? "🟢 +" : "🔴 "}$${formatMagnitude(pnl, 2)}` };
}
async function afterTrade(env, userId) {
  await bumpMission(env, userId, "paper_trade", 1);
  const c = await env.DB.prepare("SELECT COUNT(*) AS c FROM portfolio_tx WHERE user_id=? AND side IN ('buy','sell')").bind(String(userId)).first();
  if ((c?.c || 0) >= 5) await unlockAchievement(env, userId, "trader");
}
async function computePortfolioSnapshot(env, userId) {
  const user = await getUser(env, userId);
  const rows = await env.DB.prepare("SELECT * FROM portfolios WHERE user_id=? ORDER BY id ASC").bind(String(userId)).all();
  const holdings = rows?.results || [];
  const prices = await mapLimit(holdings, 3, h => fetchConsensusPrice(env, h.symbol));
  let holdingsValue = 0;
  const items = holdings.map((h, i) => {
    const cur = prices[i]?.price || h.buy_price;
    const value = cur * h.amount;
    const cost = h.buy_price * h.amount;
    holdingsValue += value;
    return { ...h, cur, value, cost, pnl: value - cost, pnlPct: cost > 0 ? ((value - cost) / cost) * 100 : 0 };
  });
  const cash = user?.paper_balance ?? PAPER_START_BALANCE;
  return { items, cash, holdingsValue, equity: cash + holdingsValue, realized: user?.realized_pnl || 0 };
}
async function renderPortfolioView(env, userId, chatId, messageId = null, page = 1) {
  const snap = await computePortfolioSnapshot(env, userId);
  const pageSize = 6;
  const pages = Math.max(1, Math.ceil(snap.items.length / pageSize));
  const p = Math.min(Math.max(1, page), pages);
  const totalPnl = snap.equity - PAPER_START_BALANCE;
  const lines = [`💼 <b>پرتفوی مجازی شما</b>\n`];
  if (!snap.items.length) {
    lines.push("سبد شما هنوز خالی است. با دکمه‌ی خرید اولین دارایی آزمایشی را ثبت کنید.\n");
  } else {
    for (const h of snap.items.slice((p - 1) * pageSize, p * pageSize)) {
      lines.push(`• <b>${h.symbol}</b>: ${formatMagnitude(h.amount, h.amount < 1 ? 6 : 4)} | میانگین $${formatMagnitude(h.buy_price, autoDecimals(h.buy_price))}\n   ارزش $${formatMagnitude(h.value, 2)} (${h.pnl >= 0 ? "🟢 +" : "🔴 "}$${formatMagnitude(h.pnl, 2)} | ${h.pnlPct.toFixed(1)}%)`);
    }
    lines.push("");
  }
  lines.push(`💵 نقد: $${formatMagnitude(snap.cash, 2)}`);
  lines.push(`📦 ارزش دارایی‌ها: $${formatMagnitude(snap.holdingsValue, 2)}`);
  lines.push(`💰 ارزش کل: $${formatMagnitude(snap.equity, 2)}`);
  lines.push(`📈 سود/زیان کل: ${totalPnl >= 0 ? "🟢 +" : "🔴 "}$${formatMagnitude(totalPnl, 2)} (${((totalPnl / PAPER_START_BALANCE) * 100).toFixed(1)}%)`);
  lines.push(`✅ سود/زیان تحقق‌یافته: $${formatMagnitude(snap.realized, 2)}`);
  if (snap.equity >= PAPER_START_BALANCE * 1.5) {
    const adjusted = await env.DB.prepare("SELECT id FROM portfolio_tx WHERE user_id=? AND side='adjust' LIMIT 1").bind(String(userId)).first();
    if (!adjusted) await unlockAchievement(env, userId, "paper_millionaire");
  }
  const tomanInfo = await fetchConsensusToman(env);
  const infoRows = await buildInfoRows(env, snap.equity, tomanInfo?.rate ? snap.equity * tomanInfo.rate : null, totalPnl);
  const kbRows = [...infoRows, [{ text: "🟢 خرید", callback_data: "port_buy" }, { text: "🔴 فروش", callback_data: "port_sell" }]];
  const holdBtns = snap.items.slice((p - 1) * pageSize, p * pageSize).map(h => ({ text: `⚙️ ${h.symbol}`, callback_data: `port_h_${h.id}` }));
  for (let i = 0; i < holdBtns.length; i += 3) kbRows.push(holdBtns.slice(i, i + 3));
  if (pages > 1) {
    const nav = [];
    if (p > 1) nav.push({ text: "⬅️ قبلی", callback_data: `port_pg_${p - 1}` });
    if (p < pages) nav.push({ text: "بعدی ➡️", callback_data: `port_pg_${p + 1}` });
    kbRows.push(nav);
  }
  kbRows.push([{ text: "🔁 خرید دوره‌ای (DCA)", callback_data: "nav_dca" }, { text: "📜 تراکنش‌ها", callback_data: "port_hist_1" }]);
  kbRows.push([{ text: "🔄 بازنگری", callback_data: "nav_portfolio" }, { text: "♻️ ریست", callback_data: "port_reset" }]);
  kbRows.push([{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]);
  await showView(env, chatId, messageId, bq(lines.join("\n")), { inline_keyboard: kbRows });
}
async function renderHoldingDetail(env, userId, chatId, messageId, holdingId) {
  const h = await env.DB.prepare("SELECT * FROM portfolios WHERE id=? AND user_id=?").bind(holdingId, String(userId)).first();
  if (!h) {
    await renderPortfolioView(env, userId, chatId, messageId);
    return;
  }
  const pd = await fetchConsensusPrice(env, h.symbol);
  const cur = pd?.price || h.buy_price;
  const value = cur * h.amount;
  const pnl = value - h.buy_price * h.amount;
  const tomanH = await fetchConsensusToman(env);
  const holdInfo = await buildInfoRows(env, cur, tomanH?.rate ? cur * tomanH.rate : null, pd?.changePercent);
  await showView(env, chatId, messageId, bq(
    `⚙️ <b>${h.symbol}</b>\n\n` +
    `مقدار: ${formatMagnitude(h.amount, 8)}\n` +
    `میانگین خرید: $${formatMagnitude(h.buy_price, autoDecimals(h.buy_price))}\n` +
    `قیمت فعلی: $${formatMagnitude(cur, autoDecimals(cur))}\n` +
    `ارزش: $${formatMagnitude(value, 2)}\n` +
    `سود/زیان: ${pnl >= 0 ? "🟢 +" : "🔴 "}$${formatMagnitude(pnl, 2)}`
  ), {
    inline_keyboard: [
      ...holdInfo,
      [{ text: "🟢 خرید بیشتر", callback_data: `port_bm_${h.id}` }, { text: "🔴 فروش کامل", callback_data: `port_sa_${h.id}` }],
      [{ text: "✏️ ویرایش مقدار/میانگین", callback_data: `port_ed_${h.id}` }, { text: "🗑 حذف بدون تسویه", callback_data: `port_rm_${h.id}` }],
      [{ text: "⬅️ بازگشت", callback_data: "nav_portfolio" }]
    ]
  });
}
async function renderTxHistory(env, userId, chatId, messageId, page) {
  const pageSize = 8;
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM portfolio_tx WHERE user_id=?").bind(String(userId)).first();
  const total = cnt?.c || 0;
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const p = Math.min(Math.max(1, page), pages);
  const rows = await env.DB.prepare("SELECT * FROM portfolio_tx WHERE user_id=? ORDER BY id DESC LIMIT ? OFFSET ?").bind(String(userId), pageSize, (p - 1) * pageSize).all();
  const sideFa = { buy: "🟢 خرید", sell: "🔴 فروش", adjust: "✏️ ویرایش", remove: "🗑 حذف" };
  const lines = [`📜 <b>تاریخچه تراکنش‌ها (صفحه ${p}/${pages})</b>\n`];
  for (const t of rows?.results || []) {
    const pnlStr = t.side === "sell" ? ` | ${t.pnl_usd >= 0 ? "+" : ""}$${formatMagnitude(t.pnl_usd, 2)}` : "";
    lines.push(`• ${dayKey(t.created_at)} ${sideFa[t.side] || t.side} ${t.symbol} ${formatMagnitude(t.amount, 6)} @ $${formatMagnitude(t.price, autoDecimals(t.price))}${pnlStr}${t.source === "dca" ? " 🔁" : ""}`);
  }
  if (!total) lines.push("هنوز تراکنشی ثبت نشده است.");
  const nav = [];
  if (p > 1) nav.push({ text: "⬅️ قبلی", callback_data: `port_hist_${p - 1}` });
  if (p < pages) nav.push({ text: "بعدی ➡️", callback_data: `port_hist_${p + 1}` });
  const kbRows = [];
  if (nav.length) kbRows.push(nav);
  kbRows.push([{ text: "💼 پرتفوی", callback_data: "nav_portfolio" }]);
  await showView(env, chatId, messageId, bq(lines.join("\n")), { inline_keyboard: kbRows });
}
async function renderDcaView(env, userId, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT * FROM dca_plans WHERE user_id=? ORDER BY id DESC").bind(String(userId)).all();
  const plans = rows?.results || [];
  const lines = [`🔁 <b>خرید دوره‌ای (DCA)</b>\n`, `در بازه‌های ثابت، مبلغ مشخصی از موجودی آزمایشی شما خودکار خرید می‌شود.\n`];
  const kbRows = [];
  for (const d of plans) {
    lines.push(`• #${d.id} ${d.symbol} — $${formatMagnitude(d.amount_usd, 2)} هر ${d.interval_hours} ساعت | ${d.active ? "فعال ✅" : "متوقف ⏸"} | اجرا: ${d.runs || 0}${d.active ? ` | بعدی: ${durationFa(Math.max(0, d.next_run - Date.now()))}` : ""}`);
    kbRows.push([
      { text: d.active ? `⏸ توقف #${d.id}` : `▶️ ادامه #${d.id}`, callback_data: `dca_tg_${d.id}` },
      { text: `❌ حذف #${d.id}`, callback_data: `dca_del_${d.id}` }
    ]);
  }
  if (!plans.length) lines.push("هنوز برنامه‌ای ندارید.");
  if (plans.length < MAX_DCA_PLANS) kbRows.push([{ text: "➕ برنامه‌ی جدید", callback_data: "dca_new" }]);
  kbRows.push([{ text: "💼 پرتفوی", callback_data: "nav_portfolio" }]);
  await showView(env, chatId, messageId, bq(lines.join("\n")), { inline_keyboard: kbRows });
}
async function runDcaPlans(env) {
  const now = Date.now();
  const due = await env.DB.prepare("SELECT * FROM dca_plans WHERE active=1 AND next_run<=? ORDER BY id LIMIT 100").bind(now).all();
  for (const d of due?.results || []) {
    const claim = await env.DB.prepare("UPDATE dca_plans SET next_run=? WHERE id=? AND next_run=?").bind(now + d.interval_hours * 3600000, d.id, d.next_run).run();
    if ((claim?.meta?.changes || 0) !== 1) continue;
    const res = await executePaperTrade(env, d.user_id, "buy", { symbol: d.symbol, usd: d.amount_usd }, "dca");
    if (res.ok) {
      await env.DB.prepare("UPDATE dca_plans SET runs = COALESCE(runs,0) + 1 WHERE id=?").bind(d.id).run();
      await pushUser(env, d.user_id, `🔁 DCA #${d.id}\n${res.msg}`);
    } else {
      await env.DB.prepare("UPDATE dca_plans SET active=0 WHERE id=?").bind(d.id).run();
      await pushUser(env, d.user_id, `⏸ برنامه‌ی DCA #${d.id} (${d.symbol}) متوقف شد.\n${res.msg}`);
    }
  }
}
async function renderUsersDirectory(env, chatId, page = 1, messageId = null) {
  const pageSize = 20;
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM users").first();
  const total = cnt?.c || 0;
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const p = Math.min(Math.max(1, page), pages);
  const rows = await env.DB.prepare("SELECT chat_id, username, first_name, last_name, is_blocked, is_admin, xp, level, last_seen, created_at, interaction_count FROM users ORDER BY last_seen DESC, rowid DESC LIMIT ? OFFSET ?")
    .bind(pageSize, (p - 1) * pageSize).all();
  const users = rows?.results || [];
  if (!users.length) {
    await showView(env, chatId, messageId, bq("هیچ کاربری در این صفحه یافت نشد."), { inline_keyboard: [[{ text: "⬅️ بازگشت", callback_data: "nav_admin" }]] });
    return;
  }
  const lines = [`👥 <b>فهرست کاربران — صفحه ${p} از ${pages} (کل: ${total})</b>\n`];
  let n = (p - 1) * pageSize;
  for (const u of users) {
    n++;
    const full = esc(shortText([u.first_name, u.last_name].filter(Boolean).join(" ") || "بی‌نام", 26));
    const handle = u.username ? ` @${esc(shortText(u.username, 20))}` : "";
    const adminMark = isUserAdmin(env, u.chat_id) ? "👑" : "";
    const status = u.is_blocked ? "⛔️ بلاک" : "🟢 فعال";
    lines.push(`${n}. <code>${u.chat_id}</code> ${adminMark}${full}${handle}\n   ${status} | L${u.level || 1} • ${u.xp || 0}XP | ${timeAgoFa(u.last_seen)} | عضویت ${dayKey(u.created_at || Date.now())} | ${u.interaction_count || 0} تعامل`);
  }
  let content = lines.join("\n");
  if (content.length > 3600) content = content.slice(0, content.lastIndexOf("\n", 3600)) + "\n…";
  const nav = [];
  if (p > 1) nav.push({ text: "⏮ اول", callback_data: "adm_users_1" }, { text: "⬅️ قبلی", callback_data: `adm_users_${p - 1}` });
  if (p < pages) nav.push({ text: "بعدی ➡️", callback_data: `adm_users_${p + 1}` }, { text: "آخر ⏭", callback_data: `adm_users_${pages}` });
  const kbRows = [];
  if (nav.length) kbRows.push(nav);
  kbRows.push([{ text: "⬅️ بازگشت به مدیریت", callback_data: "nav_admin" }]);
  await showView(env, chatId, messageId, bq(content), { inline_keyboard: kbRows });
}
function normalizeChatRef(input) {
  const raw = String(input || "").trim();
  const link = raw.match(/^(?:https?:\/\/)?t\.me\/([A-Za-z][A-Za-z0-9_]{4,31})\/?$/);
  if (link) return `@${link[1]}`;
  if (/^-?\d{5,20}$/.test(raw)) return raw;
  if (/^@[A-Za-z][A-Za-z0-9_]{4,31}$/.test(raw)) return raw;
  return null;
}
async function validateAndAddRequiredChat(env, actorId, input) {
  const ref = normalizeChatRef(input);
  if (!ref) return { ok: false, msg: "❌ قالب ورودی نامعتبر است. یوزرنیم (@name)، لینک t.me یا شناسه‌ی عددی (-100...) وارد کنید." };
  const chat = await tg(env, "getChat", { chat_id: ref });
  if (!chat?.ok) return { ok: false, msg: `❌ چت پیدا نشد یا ربات به آن دسترسی ندارد.\n${esc(chat?.description || "")}` };
  const c = chat.result;
  if (!["channel", "group", "supergroup"].includes(c.type)) return { ok: false, msg: "❌ فقط کانال، گروه یا سوپرگروه قابل افزودن است." };
  const bot = await getBotInfo(env);
  if (!bot) return { ok: false, msg: "❌ دریافت اطلاعات ربات ممکن نشد. کمی بعد دوباره تلاش کنید." };
  const botMember = await tg(env, "getChatMember", { chat_id: c.id, user_id: bot.id });
  if (!botMember?.ok || botMember.result?.status !== "administrator") {
    return { ok: false, msg: "❌ ربات باید در این چت <b>ادمین</b> باشد. ابتدا ربات را ادمین کنید و دوباره تلاش نمایید." };
  }
  const actorMember = await tg(env, "getChatMember", { chat_id: c.id, user_id: actorId });
  if (!actorMember?.ok || !["creator", "administrator"].includes(actorMember.result?.status)) {
    return { ok: false, msg: "❌ شما باید در همین چت ادمین یا مالک باشید تا بتوانید آن را به عضویت اجباری اضافه کنید." };
  }
  let invite = c.username ? `https://t.me/${c.username}` : (c.invite_link || null);
  if (!invite) {
    if (botMember.result?.can_invite_users === false) {
      return { ok: false, msg: "❌ این چت خصوصی است و ربات اجازه‌ی «دعوت کاربران با لینک» ندارد. این دسترسی را به ربات بدهید." };
    }
    const exp = await tg(env, "exportChatInviteLink", { chat_id: c.id });
    if (!exp?.ok) return { ok: false, msg: `❌ ساخت لینک دعوت ممکن نشد.\n${esc(exp?.description || "")}` };
    invite = exp.result;
  }
  if (!/^https:\/\/t\.me\/[\w+\-\/]+$/.test(invite)) return { ok: false, msg: "❌ لینک دعوت معتبر نیست." };
  const existing = await env.DB.prepare("SELECT id FROM required_chats WHERE chat_id=?").bind(String(c.id)).first();
  if (existing) {
    await env.DB.prepare("UPDATE required_chats SET title=?, username=?, type=?, invite_link=?, enabled=1 WHERE id=?").bind(c.title || ref, c.username || null, c.type, invite, existing.id).run();
    return { ok: true, msg: `✅ «${esc(c.title || ref)}» از قبل وجود داشت؛ اطلاعات آن به‌روزرسانی و فعال شد.` };
  }
  const mx = await env.DB.prepare("SELECT COALESCE(MAX(sort_order),0) AS m FROM required_chats").first();
  await env.DB.prepare("INSERT INTO required_chats(chat_id, title, username, type, invite_link, enabled, sort_order, created_at, created_by) VALUES(?,?,?,?,?,1,?,?,?)")
    .bind(String(c.id), c.title || ref, c.username || null, c.type, invite, (mx?.m || 0) + 1, Date.now(), String(actorId)).run();
  return { ok: true, msg: `✅ «${esc(c.title || ref)}» با موفقیت تأیید و به عضویت اجباری اضافه شد.` };
}
async function checkForceJoinGate(env, userId) {
  if (isUserAdmin(env, userId)) return { ok: true, pendingChats: [] };
  const required = await env.DB.prepare("SELECT * FROM required_chats WHERE enabled=1 ORDER BY sort_order ASC").all();
  const chats = required?.results || [];
  if (!chats.length) return { ok: true, pendingChats: [] };
  const verdicts = await Promise.all(chats.map(async c => {
    const cacheKey = `fjoin_${userId}_${c.chat_id}`;
    if (getMemoryCache(cacheKey, 300) === true) return null;
    const res = await tg(env, "getChatMember", { chat_id: c.chat_id, user_id: userId });
    if (!res?.ok) {
      const permanent = res?.error_code === 400 || res?.error_code === 403;
      if (permanent) {
        await notifyAdmins(env, `⚠️ بررسی عضویت در «${esc(c.title || c.chat_id)}» ممکن نیست (${esc(res?.description || "خطا")}).\nاحتمالاً ربات دیگر ادمین نیست. تا رفع مشکل، این مقصد برای کاربران نادیده گرفته می‌شود.`, `fj_${c.chat_id}`);
        await logEvent(env, `ForceJoin misconfigured ${c.chat_id}: ${res?.description}`, "warn");
        return null;
      }
      return c;
    }
    const isMember = ["creator", "administrator", "member", "restricted"].includes(res.result?.status);
    if (isMember) {
      setMemoryCache(cacheKey, true);
      return null;
    }
    return c;
  }));
  const pendingChats = verdicts.filter(Boolean);
  return { ok: pendingChats.length === 0, pendingChats };
}
async function isGroupAuthorized(env, chat) {
  const key = `grp_ok_${chat.id}`;
  const cached = getMemoryCache(key, 120);
  if (cached !== null) return cached === true;
  const row = await env.DB.prepare("SELECT is_active FROM chats WHERE chat_id=?").bind(String(chat.id)).first();
  let ok;
  if (row) {
    ok = row.is_active === 1;
  } else {
    const bot = await getBotInfo(env);
    const m = bot ? await tg(env, "getChatMember", { chat_id: chat.id, user_id: bot.id }) : null;
    ok = m?.ok && m.result?.status === "administrator";
    await env.DB.prepare("INSERT OR IGNORE INTO chats (chat_id, type, title, username, is_active, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)")
      .bind(String(chat.id), chat.type || "group", chat.title || "", chat.username || "", ok ? 1 : 0, Date.now(), Date.now()).run();
  }
  setMemoryCache(key, ok === true);
  return ok === true;
}
async function handleMyChatMember(env, memberUpdate) {
  const chat = memberUpdate.chat;
  const newMember = memberUpdate.new_chat_member;
  const actor = memberUpdate.from;
  if (!chat || !newMember) return;
  const status = newMember.status;
  if (chat.type === "private") {
    if (status === "kicked") await env.DB.prepare("UPDATE users SET is_blocked=1 WHERE chat_id=?").bind(String(chat.id)).run();
    else if (status === "member") await env.DB.prepare("UPDATE users SET is_blocked=0 WHERE chat_id=?").bind(String(chat.id)).run();
    return;
  }
  MEMORY_CACHE.delete(`grp_ok_${chat.id}`);
  const upsert = async active => {
    await env.DB.prepare(`
      INSERT INTO chats (chat_id, type, title, username, is_active, created_at, updated_at)
      VALUES (?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(chat_id) DO UPDATE SET is_active=excluded.is_active, title=excluded.title, username=excluded.username, updated_at=excluded.updated_at
    `).bind(String(chat.id), chat.type || "group", chat.title || "", chat.username || "", active, Date.now(), Date.now()).run();
  };
  if (status === "left" || status === "kicked" || status === "restricted") {
    await upsert(0);
    const req = await env.DB.prepare("SELECT id, title FROM required_chats WHERE chat_id=? AND enabled=1").bind(String(chat.id)).first();
    if (req) await notifyAdmins(env, `⚠️ ربات از «${esc(req.title || chat.id)}» حذف شد؛ عضویت اجباری این مقصد دیگر قابل بررسی نیست.`, `fjrm_${chat.id}`);
    return;
  }
  if (status !== "administrator" && status !== "member") return;
  let allowed = isUserAdmin(env, actor?.id);
  if (!allowed) {
    if (!actor?.id) {
      allowed = false;
    } else {
      const actorMember = await tg(env, "getChatMember", { chat_id: chat.id, user_id: actor.id });
      allowed = !!(actorMember?.ok && ["creator", "administrator"].includes(actorMember.result?.status));
    }
  }
  if (!allowed) {
    await upsert(0);
    await tg(env, "leaveChat", { chat_id: chat.id });
    return;
  }
  if (status === "administrator") {
    await upsert(1);
    return;
  }
  await upsert(0);
  if (chat.type !== "channel") {
    await safeSendMessage(env, chat.id, bq("🔐 برای فعال‌سازی ربات در این گروه، لطفاً ربات را <b>ادمین</b> کنید."));
  }
}
async function sendWithRetry(env, chatId, text) {
  let retryAfter = 0;
  for (let attempt = 0; attempt < 3; attempt++) {
    const res = await safeSendMessage(env, chatId, text);
    if (res?.ok) return { ok: true, retryAfter };
    const code = res?.error_code || 0;
    if (code === 403 || code === 400) return { ok: false, blocked: code === 403, retryAfter };
    if (code === 429) retryAfter = Math.max(retryAfter, res?.parameters?.retry_after || 1);
    else await sleep(400 * (attempt + 1));
  }
  return { ok: false, retryAfter };
}
async function processBroadcastChunk(env, bid) {
  const now = Date.now();
  const lock = await env.DB.prepare("UPDATE broadcasts SET status='running', lock_until=?, updated_at=? WHERE id=? AND status IN ('queued','running') AND COALESCE(lock_until,0) < ?")
    .bind(now + 90000, now, bid, now).run();
  if ((lock?.meta?.changes || 0) !== 1) return { done: false, locked: true, delaySec: 3 };
  const b = await env.DB.prepare("SELECT * FROM broadcasts WHERE id=?").bind(bid).first();
  if (!b) return { done: true, delaySec: 0 };
  const busyUntil = parseInt((await getSetting(env, "alerts_busy_until")) || "0", 10);
  if (busyUntil > now) {
    await env.DB.prepare("UPDATE broadcasts SET lock_until=0 WHERE id=?").bind(bid).run();
    return { done: false, delaySec: 3 };
  }
  let chunk = Math.min(25, Math.max(5, parseInt((await getSetting(env, "bc_chunk")) || "20", 10)));
  const usersRes = await env.DB.prepare("SELECT rowid AS rid, chat_id FROM users WHERE is_blocked=0 AND rowid>? ORDER BY rowid LIMIT ?").bind(b.last_rowid || 0, chunk).all();
  const users = usersRes?.results || [];
  const text = bq(esc(b.message));
  let sent = 0;
  let failed = 0;
  let maxRetry = 0;
  const blocked = [];
  const results = await mapLimit(users, 5, async u => {
    const r = await sendWithRetry(env, u.chat_id, text);
    return { u, r };
  });
  for (const item of results) {
    if (!item) {
      failed++;
      continue;
    }
    if (item.r.ok) sent++;
    else {
      failed++;
      if (item.r.blocked) blocked.push(item.u.chat_id);
    }
    maxRetry = Math.max(maxRetry, item.r.retryAfter || 0);
  }
  if (blocked.length) {
    await env.DB.batch(blocked.map(id => env.DB.prepare("UPDATE users SET is_blocked=1 WHERE chat_id=?").bind(String(id))));
  }
  const lastRid = users.length ? users[users.length - 1].rid : (b.last_rowid || 0);
  const finished = users.length < chunk;
  await env.DB.prepare("UPDATE broadcasts SET sent_count=sent_count+?, failed_count=failed_count+?, last_rowid=?, lock_until=0, updated_at=?, status=? WHERE id=?")
    .bind(sent, failed, lastRid, Date.now(), finished ? "done" : "running", bid).run();
  if (maxRetry > 0) await setSetting(env, "bc_chunk", String(Math.max(5, Math.floor(chunk / 2))));
  else if (chunk < 25) await setSetting(env, "bc_chunk", String(chunk + 2));
  if (finished) {
    const fin = await env.DB.prepare("SELECT sent_count, failed_count, total_targets, created_by FROM broadcasts WHERE id=?").bind(bid).first();
    if (fin) await safeSendMessage(env, fin.created_by, bq(`✅ پخش پیام همگانی #${bid} خاتمه یافت.\nموفق: ${fin.sent_count} | ناموفق: ${fin.failed_count} | هدف: ${fin.total_targets}`));
    return { done: true, delaySec: 0 };
  }
  return { done: false, delaySec: Math.max(1, maxRetry) };
}
async function createBroadcast(env, adminId, message) {
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM users WHERE is_blocked=0").first();
  const now = Date.now();
  const ins = await env.DB.prepare("INSERT INTO broadcasts(created_by, audience, message, total_targets, status, created_at, updated_at, last_rowid, lock_until, priority) VALUES(?,?,?,?,?,?,?,0,0,1)")
    .bind(String(adminId), "all", message, cnt?.c || 0, "queued", now, now).run();
  const id = ins?.meta?.last_row_id;
  let queued = false;
  if (env.BROADCAST_QUEUE) {
    try {
      await env.BROADCAST_QUEUE.send({ type: "broadcast", id });
      queued = true;
    } catch (e) {
      await logEvent(env, `queue send failed: ${e.message}`);
    }
  }
  return { id, total: cnt?.c || 0, queued };
}
async function runBroadcastDispatcher(env, t0) {
  const now = Date.now();
  const rows = await env.DB.prepare("SELECT id, updated_at, lock_until FROM broadcasts WHERE status IN ('queued','running') ORDER BY priority DESC, id ASC LIMIT 3").all();
  for (const b of rows?.results || []) {
    if (env.BROADCAST_QUEUE) {
      if (now - b.updated_at > 120000 && (b.lock_until || 0) < now) {
        await env.DB.prepare("UPDATE broadcasts SET updated_at=? WHERE id=?").bind(now, b.id).run();
        await env.BROADCAST_QUEUE.send({ type: "broadcast", id: b.id });
      }
      continue;
    }
    while (Date.now() - t0 < 20000) {
      const r = await processBroadcastChunk(env, b.id);
      if (r.done || r.locked) break;
      await sleep(Math.min(r.delaySec, 5) * 1000);
    }
  }
}
async function renderBroadcastList(env, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT id, status, total_targets, sent_count, failed_count, created_at FROM broadcasts ORDER BY id DESC LIMIT 5").all();
  const statusFa = { queued: "⏳ در صف", running: "🚀 در حال ارسال", done: "✅ پایان", cancelled: "🛑 لغو" };
  const list = rows?.results || [];
  const lines = ["📡 <b>وضعیت پخش‌های همگانی:</b>\n"];
  const kbRows = [];
  for (const b of list) {
    lines.push(`• #${b.id} ${statusFa[b.status] || b.status} — ${b.sent_count}/${b.total_targets} موفق، ${b.failed_count} ناموفق — ${timeAgoFa(b.created_at)}`);
    if (b.status === "queued" || b.status === "running") kbRows.push([{ text: `🛑 لغو #${b.id}`, callback_data: `adm_bcx_${b.id}` }]);
  }
  if (!list.length) lines.push("هنوز پخشی ثبت نشده است.");
  kbRows.push([{ text: "🔄 به‌روزرسانی", callback_data: "adm_bc_list" }, { text: "⬅️ مدیریت", callback_data: "nav_admin" }]);
  await showView(env, chatId, messageId, bq(lines.join("\n")), { inline_keyboard: kbRows });
}
async function handleExtraCallbacks(env, data, chatId, messageId, userId) {
  let m;
  if (data === "nav_games") { await renderGamesHub(env, chatId, messageId); return true; }
  if (data === "nav_quiz") { await renderQuizView(env, userId, chatId, messageId); return true; }
  if ((m = data.match(/^qz_(\d+)_(\d)$/))) { await handleQuizAnswer(env, userId, chatId, messageId, parseInt(m[1], 10), parseInt(m[2], 10)); return true; }
  if (data === "nav_predict") { await renderPredictMenu(env, userId, chatId, messageId); return true; }
  if ((m = data.match(/^pr_sym_([A-Z0-9]+)$/))) {
    const sym = m[1];
    await showView(env, chatId, messageId, bq(`🔮 پیش‌بینی ${sym} در ۲۴ ساعت آینده چیست؟`), {
      inline_keyboard: [
        [{ text: "📈 صعود", callback_data: `pr_dir_${sym}_up` }, { text: "📉 نزول", callback_data: `pr_dir_${sym}_down` }],
        [{ text: "⬅️ بازگشت", callback_data: "nav_predict" }]
      ]
    });
    return true;
  }
  if ((m = data.match(/^pr_dir_([A-Z0-9]+)_(up|down)$/))) { await createPrediction(env, userId, chatId, messageId, m[1], m[2]); return true; }
  if (data === "nav_duels") { await renderDuelsMenu(env, userId, chatId, messageId); return true; }
  if (data === "du_new") {
    const btns = DUEL_SYMBOLS.map(s => ({ text: s, callback_data: `du_sym_${s}` }));
    await showView(env, chatId, messageId, bq("⚔️ نماد دوئل را انتخاب کنید:"), { inline_keyboard: [btns, [{ text: "⬅️ بازگشت", callback_data: "nav_duels" }]] });
    return true;
  }
  if ((m = data.match(/^du_sym_([A-Z0-9]+)$/))) {
    await showView(env, chatId, messageId, bq(`⚔️ انتخاب شما برای ${m[1]} چیست؟ حریف جهت مخالف را می‌گیرد.`), {
      inline_keyboard: [
        [{ text: "📈 صعود", callback_data: `du_dir_${m[1]}_up` }, { text: "📉 نزول", callback_data: `du_dir_${m[1]}_down` }],
        [{ text: "⬅️ بازگشت", callback_data: "du_new" }]
      ]
    });
    return true;
  }
  if ((m = data.match(/^du_dir_([A-Z0-9]+)_(up|down)$/))) { await createDuel(env, userId, chatId, messageId, m[1], m[2]); return true; }
  if (data === "nav_daily") { await claimDailyReward(env, userId, chatId, messageId); return true; }
  if (data === "lb_all") { await renderLeaderboard(env, userId, chatId, messageId, "all"); return true; }
  if (data === "lb_season") { await renderLeaderboard(env, userId, chatId, messageId, "season"); return true; }
  if (data === "nav_achievements") { await renderAchievementsView(env, userId, chatId, messageId); return true; }
  if ((m = data.match(/^ms_claim_(\w+)$/))) {
    const res = await claimMission(env, userId, m[1]);
    if (!res) await safeSendMessage(env, chatId, bq("❌ مأموریت پیدا نشد."));
    else if (res.already) await safeSendMessage(env, chatId, bq("ℹ️ جایزه‌ی این مأموریت قبلاً دریافت شده یا هنوز تکمیل نشده است."));
    else await safeSendMessage(env, chatId, bq(`🎁 جایزه‌ی «${esc(res.mission.title_fa)}» دریافت شد: +${res.mission.xp_reward} XP`));
    if (messageId) await renderMissionsView(env, userId, chatId, messageId);
    return true;
  }
  if (data === "nav_settings") { await renderSettingsView(env, userId, chatId, messageId); return true; }
  if (data === "set_quiet") {
    await env.DB.prepare("UPDATE users SET quiet_hours = CASE WHEN COALESCE(quiet_hours,0)=1 THEN 0 ELSE 1 END WHERE chat_id=?").bind(String(userId)).run();
    await renderSettingsView(env, userId, chatId, messageId);
    return true;
  }
  if ((m = data.match(/^al_pg_(\d+)$/))) { await renderAlertsView(env, userId, chatId, messageId, parseInt(m[1], 10)); return true; }
  if ((m = data.match(/^al_set_([A-Z0-9]{2,12})$/))) { await sendAlertTypeMenu(env, chatId, m[1]); return true; }
  if (data === "al_new_prompt") {
    await setState(env, userId, chatId, "await_alert_sym_new", {});
    await safeSendMessage(env, chatId, bq("نماد یا نام ارزی که قصد ایجاد هشدار برای آن را دارید ارسال کنید (مثلاً BTC یا اتریوم):"), CANCEL_KB);
    return true;
  }
  if ((m = data.match(/^alt_(t|m|tr|v)_([A-Z0-9]{2,12})$/))) {
    await setState(env, userId, chatId, "await_alert_value", { symbol: m[2], atype: m[1] });
    await safeSendMessage(env, chatId, bq(esc(alertPromptText(m[1], m[2]))), CANCEL_KB);
    return true;
  }
  if ((m = data.match(/^alf_(\d+)_([01])$/))) { await finalizeAlert(env, userId, chatId, parseInt(m[1], 10), m[2] === "1"); return true; }
  if ((m = data.match(/^al_del_(\d+)$/))) {
    await env.DB.prepare("DELETE FROM alerts WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).run();
    await renderAlertsView(env, userId, chatId, messageId);
    return true;
  }
  if ((m = data.match(/^al_snz_(\d+)$/))) {
    const a = await env.DB.prepare("SELECT snooze_until FROM alerts WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).first();
    if (a) {
      const until = a.snooze_until > Date.now() ? 0 : Date.now() + 3600000;
      await env.DB.prepare("UPDATE alerts SET snooze_until=? WHERE id=? AND user_id=?").bind(until, parseInt(m[1], 10), String(userId)).run();
    }
    await renderAlertsView(env, userId, chatId, messageId);
    return true;
  }
  if (data === "port_add_prompt" || data === "port_buy" || data === "port_sell") {
    const side = data === "port_sell" ? "sell" : "buy";
    await setState(env, userId, chatId, "await_port_trade", { side });
    await safeSendMessage(env, chatId, bq(side === "buy"
      ? "🟢 <b>خرید آزمایشی</b>\nنماد و مبلغ/مقدار را بفرستید:\n• BTC 500$ (خرید ۵۰۰ دلاری)\n• ETH 0.5 (خرید نیم اتریوم)"
      : "🔴 <b>فروش آزمایشی</b>\nنماد و مقدار را بفرستید:\n• BTC 0.01\n• ETH 50%\n• SOL all"), CANCEL_KB);
    return true;
  }
  if ((m = data.match(/^port_pg_(\d+)$/))) { await renderPortfolioView(env, userId, chatId, messageId, parseInt(m[1], 10)); return true; }
  if ((m = data.match(/^port_h_(\d+)$/))) { await renderHoldingDetail(env, userId, chatId, messageId, parseInt(m[1], 10)); return true; }
  if ((m = data.match(/^port_bm_(\d+)$/))) {
    const h = await env.DB.prepare("SELECT symbol FROM portfolios WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).first();
    if (h) {
      await setState(env, userId, chatId, "await_port_trade", { side: "buy", symbol: h.symbol });
      await safeSendMessage(env, chatId, bq(`🟢 مبلغ (مثلاً 200$) یا مقدار خرید ${h.symbol} را بفرستید:`), CANCEL_KB);
    }
    return true;
  }
  if ((m = data.match(/^port_sa_(\d+)$/))) {
    const h = await env.DB.prepare("SELECT symbol FROM portfolios WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).first();
    if (h) {
      const res = await executePaperTrade(env, userId, "sell", { symbol: h.symbol, all: true });
      await safeSendMessage(env, chatId, bq(res.msg));
    }
    await renderPortfolioView(env, userId, chatId);
    return true;
  }
  if ((m = data.match(/^port_ed_(\d+)$/))) {
    const h = await env.DB.prepare("SELECT symbol FROM portfolios WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).first();
    if (h) {
      await setState(env, userId, chatId, "await_port_edit", { id: parseInt(m[1], 10), symbol: h.symbol });
      await safeSendMessage(env, chatId, bq(`✏️ مقدار جدید و میانگین قیمت خرید ${h.symbol} را بفرستید (مثلاً: 0.5 62000).\nاین ویرایش موجودی نقد را تغییر نمی‌دهد.`), CANCEL_KB);
    }
    return true;
  }
  if ((m = data.match(/^port_rm_(\d+)$/))) {
    await showView(env, chatId, messageId, bq("🗑 این دارایی بدون تسویه (بدون بازگشت پول) از سبد حذف شود؟"), {
      inline_keyboard: [[{ text: "✅ بله، حذف کن", callback_data: `port_rmc_${m[1]}` }, { text: "انصراف", callback_data: "nav_portfolio" }]]
    });
    return true;
  }
  if ((m = data.match(/^port_rmc_(\d+)$/))) {
    const h = await env.DB.prepare("SELECT * FROM portfolios WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).first();
    if (h) {
      await env.DB.prepare("DELETE FROM portfolios WHERE id=?").bind(h.id).run();
      await env.DB.prepare("INSERT INTO portfolio_tx(user_id, symbol, side, amount, price, total_usd, fee_usd, pnl_usd, source, created_at) VALUES(?,?,?,?,?,0,0,0,'manual',?)")
        .bind(String(userId), h.symbol, "remove", h.amount, h.buy_price, Date.now()).run();
    }
    await renderPortfolioView(env, userId, chatId, messageId);
    return true;
  }
  if ((m = data.match(/^port_hist_(\d+)$/))) { await renderTxHistory(env, userId, chatId, messageId, parseInt(m[1], 10)); return true; }
  if (data === "port_reset") {
    await showView(env, chatId, messageId, bq("♻️ کل سبد، تاریخچه و برنامه‌های DCA حذف و موجودی نقد به ۱۰٬۰۰۰ دلار بازگردانده شود؟"), {
      inline_keyboard: [[{ text: "✅ بله، ریست کن", callback_data: "port_resetc" }, { text: "انصراف", callback_data: "nav_portfolio" }]]
    });
    return true;
  }
  if (data === "port_resetc") {
    await env.DB.batch([
      env.DB.prepare("DELETE FROM portfolios WHERE user_id=?").bind(String(userId)),
      env.DB.prepare("DELETE FROM portfolio_tx WHERE user_id=?").bind(String(userId)),
      env.DB.prepare("DELETE FROM dca_plans WHERE user_id=?").bind(String(userId)),
      env.DB.prepare("UPDATE users SET paper_balance=?, realized_pnl=0 WHERE chat_id=?").bind(PAPER_START_BALANCE, String(userId))
    ]);
    await renderPortfolioView(env, userId, chatId, messageId);
    return true;
  }
  if (data === "nav_dca") { await renderDcaView(env, userId, chatId, messageId); return true; }
  if (data === "dca_new") {
    await setState(env, userId, chatId, "await_dca", {});
    await safeSendMessage(env, chatId, bq("🔁 قالب: نماد، مبلغ دلاری، فاصله‌ی ساعت\nمثال: BTC 50 24\n(حداقل ۵ دلار و فاصله‌ی ۱ تا ۷۲۰ ساعت)"), CANCEL_KB);
    return true;
  }
  if ((m = data.match(/^dca_tg_(\d+)$/))) {
    await env.DB.prepare("UPDATE dca_plans SET active = CASE WHEN active=1 THEN 0 ELSE 1 END, next_run = ? WHERE id=? AND user_id=?").bind(Date.now() + 60000, parseInt(m[1], 10), String(userId)).run();
    await renderDcaView(env, userId, chatId, messageId);
    return true;
  }
  if ((m = data.match(/^dca_del_(\d+)$/))) {
    await env.DB.prepare("DELETE FROM dca_plans WHERE id=? AND user_id=?").bind(parseInt(m[1], 10), String(userId)).run();
    await renderDcaView(env, userId, chatId, messageId);
    return true;
  }
  if (data.startsWith("adm_")) {
    if (!isUserAdmin(env, userId)) return true;
    if (await handlePromoCallback(env, data, chatId, messageId, userId)) return true;
    if ((m = data.match(/^adm_users_(\d+)$/))) { await renderUsersDirectory(env, chatId, parseInt(m[1], 10), messageId); return true; }
    if (data === "adm_bcast_prompt") {
      await setState(env, userId, chatId, "await_bcast_msg", {});
      await safeSendMessage(env, chatId, bq("متن پیام همگانی را ارسال کنید. پیام در صف قرار می‌گیرد و با نرخ کنترل‌شده برای همه‌ی کاربران فعال ارسال می‌شود (حداکثر ۳۰۰۰ حرف):"), ADMIN_CANCEL_KB);
      return true;
    }
    if (data === "adm_bcast_go") {
      const st = await getState(env, userId, chatId);
      const message = st?.step === "await_bcast_confirm" ? String(st.data?.message || "") : "";
      const claim = message ? await env.DB.prepare("DELETE FROM states WHERE user_id=? AND chat_id=? AND step='await_bcast_confirm'").bind(String(userId), String(chatId)).run() : null;
      if (!message || (claim?.meta?.changes || 0) !== 1) {
        await safeSendMessage(env, chatId, bq("⌛ این مرحله منقضی شده یا قبلاً ارسال شده است."), { inline_keyboard: [[{ text: "📡 وضعیت پخش‌ها", callback_data: "adm_bc_list" }]] });
        return true;
      }
      const b = await createBroadcast(env, userId, message);
      await safeSendMessage(env, chatId, bq(`📢 پیام همگانی #${b.id} برای ${b.total} کاربر در صف قرار گرفت.${b.queued ? "" : "\nپردازش توسط زمان‌بند (Cron) هر دقیقه انجام می‌شود."}`), {
        inline_keyboard: [[{ text: "📡 وضعیت پخش‌ها", callback_data: "adm_bc_list" }]]
      });
      return true;
    }
    if (data === "adm_bc_list") { await renderBroadcastList(env, chatId, messageId); return true; }
    if ((m = data.match(/^adm_bcx_(\d+)$/))) {
      await env.DB.prepare("UPDATE broadcasts SET status='cancelled' WHERE id=? AND status IN ('queued','running')").bind(parseInt(m[1], 10)).run();
      await renderBroadcastList(env, chatId, messageId);
      return true;
    }
  }
  return false;
}
async function handleExtraStates(env, userId, chatId, text, state) {
  const step = state.step;
  if (step === "await_alert_sym_new") {
    const sym = resolveSymbolInput(text);
    if (!sym) {
      await safeSendMessage(env, chatId, bq("❌ نماد نامعتبر است. دوباره ارسال کنید."));
      return true;
    }
    const pd = await fetchConsensusPrice(env, sym);
    if (!pd) {
      await safeSendMessage(env, chatId, bq(`❌ نماد ${esc(sym)} پیدا نشد. دوباره تلاش کنید.`));
      return true;
    }
    await clearState(env, userId, chatId);
    await sendAlertTypeMenu(env, chatId, sym);
    return true;
  }
  if (step === "await_alert_value" || step === "await_alert_target") {
    await handleAlertValueInput(env, userId, chatId, text, { ...state.data, atype: state.data?.atype || "t" });
    return true;
  }
  if (step === "await_alert_finish") {
    await safeSendMessage(env, chatId, bq("لطفاً یکی از دکمه‌های اعتبار هشدار را انتخاب کنید."));
    return true;
  }
  if (step === "await_port_trade") {
    const side = state.data?.side === "sell" ? "sell" : "buy";
    const input = parseTradeInput(text, state.data?.symbol);
    if (!input) {
      await safeSendMessage(env, chatId, bq("❌ قالب نامعتبر است. مثال: BTC 500$ یا ETH 0.5"));
      return true;
    }
    await clearState(env, userId, chatId);
    const res = await executePaperTrade(env, userId, side, input);
    await safeSendMessage(env, chatId, bq(res.msg), { inline_keyboard: [[{ text: "💼 پرتفوی", callback_data: "nav_portfolio" }]] });
    return true;
  }
  if (step === "await_port_edit") {
    const nums = normalizeDigits(text).split(/[\s,،]+/).map(parseFloat).filter(x => Number.isFinite(x) && x > 0 && x < 1e12);
    if (nums.length < 2) {
      await safeSendMessage(env, chatId, bq("❌ دو عدد مثبت بفرستید: مقدار و میانگین قیمت. مثال: 0.5 62000"));
      return true;
    }
    const h = await env.DB.prepare("SELECT id, symbol FROM portfolios WHERE id=? AND user_id=?").bind(state.data?.id, String(userId)).first();
    await clearState(env, userId, chatId);
    if (h) {
      await env.DB.prepare("UPDATE portfolios SET amount=?, buy_price=? WHERE id=?").bind(nums[0], nums[1], h.id).run();
      await env.DB.prepare("INSERT INTO portfolio_tx(user_id, symbol, side, amount, price, total_usd, fee_usd, pnl_usd, source, created_at) VALUES(?,?,?,?,?,0,0,0,'manual',?)")
        .bind(String(userId), h.symbol, "adjust", nums[0], nums[1], Date.now()).run();
      await safeSendMessage(env, chatId, bq(`✅ ${h.symbol} ویرایش شد.`));
    }
    await renderPortfolioView(env, userId, chatId);
    return true;
  }
  if (step === "await_dca") {
    const parts = normalizeQueryText(text).split(/\s+/);
    const sym = resolveSymbolInput(parts[0] || "");
    const usd = parseFloat(parts[1]);
    const hours = parseInt(parts[2], 10);
    if (!sym || !(usd >= 5 && usd <= 1e7) || !(hours >= 1 && hours <= 720)) {
      await safeSendMessage(env, chatId, bq("❌ قالب نامعتبر است. مثال: BTC 50 24 (حداقل ۵ دلار، فاصله ۱ تا ۷۲۰ ساعت)"));
      return true;
    }
    const cnt = await env.DB.prepare("SELECT COUNT(*) AS c FROM dca_plans WHERE user_id=?").bind(String(userId)).first();
    await clearState(env, userId, chatId);
    if ((cnt?.c || 0) >= MAX_DCA_PLANS) {
      await safeSendMessage(env, chatId, bq(`⛔️ حداکثر ${MAX_DCA_PLANS} برنامه‌ی DCA مجاز است.`));
      return true;
    }
    await env.DB.prepare("INSERT INTO dca_plans(user_id, symbol, amount_usd, interval_hours, next_run, active, runs, created_at) VALUES(?,?,?,?,?,1,0,?)")
      .bind(String(userId), sym, usd, hours, Date.now() + hours * 3600000, Date.now()).run();
    await safeSendMessage(env, chatId, bq(`✅ برنامه‌ی DCA برای ${sym} ثبت شد: $${formatMagnitude(usd, 2)} هر ${hours} ساعت.`));
    await renderDcaView(env, userId, chatId);
    return true;
  }
  if (step === "await_fj_id") {
    if (!isUserAdmin(env, userId)) return true;
    const res = await validateAndAddRequiredChat(env, userId, text);
    if (res.ok) await clearState(env, userId, chatId);
    await safeSendMessage(env, chatId, bq(res.msg));
    if (res.ok) await renderForceJoinManager(env, chatId);
    return true;
  }
  if (step === "await_promo") {
    if (!isUserAdmin(env, userId)) return true;
    await handlePromoInput(env, userId, chatId, text);
    return true;
  }
  if (step === "await_bcast_msg") {
    if (!isUserAdmin(env, userId)) return true;
    if (!text) return true;
    if (text.length > 3000 || esc(text).length > 3400) {
      await safeSendMessage(env, chatId, bq("❌ متن پیام بیش از حد طولانی است. متن کوتاه‌تری (حداکثر ۳۰۰۰ حرف) ارسال کنید."), ADMIN_CANCEL_KB);
      return true;
    }
    await setState(env, userId, chatId, "await_bcast_confirm", { message: text });
    const audience = await env.DB.prepare("SELECT COUNT(*) AS c FROM users WHERE is_blocked=0").first();
    await safeSendMessage(env, chatId, bq(`📢 <b>پیش‌نمایش پیام همگانی</b>\n${hr()}\n${esc(text)}\n${hr()}\nارسال برای ${audience?.c || 0} کاربر فعال؟`), {
      inline_keyboard: [[{ text: "✅ ارسال نهایی", callback_data: "adm_bcast_go" }, { text: "✖️ انصراف", callback_data: "nav_admin" }]]
    });
    return true;
  }
  if (step === "await_bcast_confirm") {
    if (!isUserAdmin(env, userId)) return true;
    await safeSendMessage(env, chatId, bq("لطفاً یکی از دکمه‌های «ارسال نهایی» یا «انصراف» را انتخاب کنید."));
    return true;
  }
  return false;
}
async function handleQueueBatch(batch, env) {
  for (const msg of batch.messages) {
    try {
      const body = msg.body || {};
      if (body.type === "broadcast") {
        const r = await processBroadcastChunk(env, body.id);
        if (!r.done) {
          await env.BROADCAST_QUEUE.send({ type: "broadcast", id: body.id }, { delaySeconds: Math.min(Math.max(1, Math.ceil(r.delaySec)), 60) });
        }
      }
      msg.ack();
    } catch (e) {
      await logEvent(env, `queue consumer: ${e.message}`);
      msg.retry({ delaySeconds: 5 });
    }
  }
}
async function runCronAlertScan(env) {
  const t0 = Date.now();
  const tasks = [
    ["alerts", () => runAlertEngine(env)],
    ["predictions", () => resolvePredictions(env)],
    ["duels", () => resolveDuels(env)],
    ["dca", () => runDcaPlans(env)],
    ["season", () => maybeCloseSeason(env)],
    ["cleanup", async () => {
      if (Math.random() < 0.1) await env.DB.prepare("DELETE FROM processed_updates WHERE ts < ?").bind(Date.now() - 6 * 3600000).run();
    }],
    ["maintenance", () => runDailyMaintenance(env)]
  ];
  for (const [name, fn] of tasks) {
    try {
      await fn();
    } catch (e) {
      await logEvent(env, `cron ${name}: ${e.message}`);
    }
  }
  try {
    await runBroadcastDispatcher(env, t0);
  } catch (e) {
    await logEvent(env, `cron broadcast: ${e.message}`);
  }
}
function bq(text) {
  return `<blockquote>${text}</blockquote>`;
}
function bqb(text) {
  return `<blockquote><b>${text}</b></blockquote>`;
}
function hr() {
  return "┈┈┈┈┈┈┈┈┈┈┈┈";
}
function trimNum(n, maxDecs) {
  return formatMagnitude(n, maxDecs).replace(/(\.\d*?)0+$/, "$1").replace(/\.$/, "");
}
function tomanSmart(v) {
  if (!Number.isFinite(v)) return "0";
  if (v >= 1000) return formatMagnitude(v, 0);
  if (v >= 1) return formatMagnitude(v, 2);
  if (v >= 0.01) return formatMagnitude(v, 4);
  return formatMagnitude(v, 6);
}
function usdSmart(v) {
  if (!Number.isFinite(v)) return "$0";
  return `$${formatMagnitude(v, autoDecimals(v))}`;
}
function displayStyle(change) {
  if (!Number.isFinite(change)) return "primary";
  return change >= 0 ? "success" : "danger";
}
async function getPromoButtons(env) {
  const cached = getMemoryCache("promo_btns", 60);
  if (cached) return cached;
  let list = [];
  try {
    const r = await env.DB.prepare("SELECT id, text, url, style FROM promo_buttons WHERE enabled=1 ORDER BY sort_order ASC, id ASC LIMIT 8").all();
    list = r?.results || [];
  } catch (_) {}
  setMemoryCache("promo_btns", list);
  return list;
}
async function buildInfoRows(env, usd, toman, change) {
  const style = displayStyle(change);
  const priceRow = [];
  if (Number.isFinite(toman)) priceRow.push({ text: `${tomanSmart(toman)} تومان`, callback_data: "noop", style });
  priceRow.push({ text: `${usdSmart(usd)} دلار`, callback_data: "noop", style });
  const rows = [priceRow];
  const bot = await getBotInfo(env);
  if (bot?.username) {
    rows.push([{ text: "➕ افزودن به گروه", url: `https://t.me/${bot.username}?startgroup&admin=delete_messages+invite_users+pin_messages`, style: "success" }]);
  }
  for (const p of await getPromoButtons(env)) {
    const btn = { text: p.text, url: p.url };
    if (["primary", "success", "danger"].includes(p.style)) btn.style = p.style;
    else btn.nostyle = true;
    rows.push([btn]);
  }
  return rows;
}
function priceFooter(d) {
  const chg = Number.isFinite(d.changePercent) ? d.changePercent : 0;
  return `📊 نوسان ۲۴ ساعته: ${chg >= 0 ? "🟢 +" : "🔴 "}${chg.toFixed(2)}%\n` +
    `📡 منبع استعلام: ${esc(d.source)}\n` +
    `🛡 ضریب اطمینان نرخ: %${d.confidence}\n` +
    `⏱ سن داده: ${Math.round((d.ageMs || 0) / 1000)} ثانیه قبل`;
}
function greetingFa() {
  const h = new Date(Date.now() + TEHRAN_OFFSET_MS).getUTCHours();
  if (h >= 5 && h < 12) return "🌤 صبح بخیر";
  if (h >= 12 && h < 17) return "☀️ ظهر بخیر";
  if (h >= 17 && h < 21) return "🌆 عصر بخیر";
  return "🌙 شب بخیر";
}
const DAILY_TIPS = [
  "با ارسال «۵۰ میلیون تومان چند بیت کوین» مبلغ را مستقیم به ارز دیجیتال تبدیل کنید.",
  "هشدار تعقیبی (Trailing) سود شما را در روند صعودی دنبال می‌کند.",
  "کوئیز روزانه تا ۶۵ XP امتیاز دارد؛ فقط ۳ سؤال!",
  "در پرتفوی مجازی می‌توانید با DCA خرید دوره‌ای خودکار بسازید.",
  "دوستانتان را به دوئل دعوت کنید؛ برنده ۱۰۰ XP می‌گیرد.",
  "ساعت سکوت در تنظیمات، هشدارها را شب‌ها ساکت می‌کند.",
  "ربات را در گروه ادمین کنید تا با ارسال نام هر ارز، قیمتش را ببینید."
];
function levelProgress(user) {
  const level = user.level || 1;
  const xp = user.xp || 0;
  const base = Math.pow(level - 1, 2) * 100;
  const next = Math.pow(level, 2) * 100;
  return { cur: Math.max(0, xp - base), need: next - base, bar: progressBar(Math.max(0, xp - base), next - base, 10) };
}
const INLINE_STYLE_RULES = [
  [/^(al_del_|port_sell$|port_sa_|port_rm_|port_rmc_|port_reset$|port_resetc$|dca_del_|adm_fj_del_|adm_bcx_|wl_rem_)/, "danger"],
  [/^(pr_dir_|du_dir_).*_down$/, "danger"],
  [/^(pr_dir_|du_dir_).*_up$/, "success"],
  [/^(port_buy$|port_bm_|port_add_prompt$|ms_claim_|nav_daily$|alf_|verify_force_join$|wl_add_|al_new_prompt$|dca_new$|adm_rate_set_auto$|adm_fj_add_prompt$|adm_bcast_prompt$|adm_bcast_go$|du_new$)/, "success"],
  [/^(p_ref_|al_set_|alt_|calc_|nav_|lb_|pr_sym_|du_sym_|qz_|al_snz_|dca_tg_|adm_|dbg_|set_quiet$|port_)/, "primary"]
];
const REPLY_STYLE_MAP = {
  "💰 قیمت لحظه‌ای": "primary",
  "⭐ واچ‌لیست من": "primary",
  "🔔 هشدار هوشمند": "danger",
  "🎯 مأموریت‌ها": "success",
  "🎮 بازی و چالش": "success",
  "💼 پرتفوی مجازی": "primary",
  "👤 پروفایل من": "primary",
  "⚙️ تنظیمات": "primary",
  "🧑‍💻 سازنده": "primary"
};
function styleForInline(btn) {
  if (btn.style) return btn.style;
  const t = btn.text || "";
  if (/^(❌|🗑|🛑|حذف|لغو|غیرفعال)/.test(t)) return "danger";
  if (/^(فعال‌سازی|▶️)/.test(t)) return "success";
  if (btn.callback_data) {
    for (const [re, style] of INLINE_STYLE_RULES) if (re.test(btn.callback_data)) return style;
    return "primary";
  }
  if (btn.url) return /share\/url|startgroup|startchannel/.test(btn.url) ? "success" : "primary";
  return "primary";
}
function styleMarkup(rm) {
  if (!rm || typeof rm !== "object") return rm;
  if (Array.isArray(rm.inline_keyboard)) {
    return { ...rm, inline_keyboard: rm.inline_keyboard.map(row => row.map(b => {
      const { nostyle, ...rest } = b;
      if (nostyle) return rest;
      const st = styleForInline(rest);
      return st ? { ...rest, style: st } : rest;
    })) };
  }
  if (Array.isArray(rm.keyboard)) {
    return { ...rm, keyboard: rm.keyboard.map(row => row.map(b => {
      const obj = typeof b === "string" ? { text: b } : b;
      const s = obj.style || REPLY_STYLE_MAP[obj.text] || "primary";
      return s ? { ...obj, style: s } : obj;
    })) };
  }
  return rm;
}
async function tg(env, method, payload) {
  const send = async pl => {
    const res = await fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/${method}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(pl),
      signal: AbortSignal.timeout(20000)
    });
    return await res.json();
  };
  try {
    const styled = payload && payload.reply_markup ? { ...payload, reply_markup: styleMarkup(payload.reply_markup) } : payload;
    let data = await send(styled);
    if (!data?.ok && data?.error_code === 400 && styled !== payload && /style/i.test(data?.description || "")) {
      data = await send(payload);
    }
    if (data?.error_code === 429) {
      const retryAfter = Math.min(data?.parameters?.retry_after || 1, 10);
      await new Promise(r => setTimeout(r, retryAfter * 1000));
    }
    return data;
  } catch (e) {
    return { ok: false, error_code: 0, description: String(e?.message || e) };
  }
}
function formatDashboardView(user, btcData, tomanData) {
  const btcStr = btcData ? usdSmart(btcData.price) : "در دسترس نیست";
  const btcChg = btcData ? `${btcData.changePercent >= 0 ? "🟢 +" : "🔴 "}${btcData.changePercent.toFixed(2)}%` : "";
  const tomanStr = tomanData ? `${formatMagnitude(tomanData.rate, 0)} تومان` : "در دسترس نیست";
  const lp = levelProgress(user);
  const tip = DAILY_TIPS[tehranDayIndex() % DAILY_TIPS.length];
  return bq(
    `${greetingFa()} ${esc(user.first_name || "دوست عزیز")} 👋\n${hr()}\n` +
    `⚡ <b>نبض بازار</b>\n` +
    `🪙 بیت‌کوین: ${btcStr} ${btcChg}\n` +
    `💱 تتر بازار آزاد: ${tomanStr}\n${hr()}\n` +
    `🏆 <b>لول ${user.level || 1}</b>  ${lp.bar}  ${lp.cur}/${lp.need} XP\n` +
    `🔥 استریک: ${user.streak || 1} روز پیاپی\n${hr()}\n` +
    `💡 <i>${tip}</i>`
  );
}
function formatPriceCard(report) {
  const chgSign = report.changePercent >= 0 ? "+" : "";
  const chgEmoji = report.changePercent >= 0 ? "🟢" : "🔴";
  const usdPriceStr = usdSmart(report.price);
  let tomanBlock = "نرخ تومان موقتاً در دسترس نیست";
  if (report.tomanRate) {
    tomanBlock = `${tomanSmart(report.price * report.tomanRate)} تومان\n(نرخ مبنای تتر: ${formatMagnitude(report.tomanRate, 0)} ت)`;
  }
  return bqb(
    `🪙 تحلیل و مظنه لحظه‌ای ${report.symbol}/USDT\n\n` +
    `💵 قیمت دلاری: ${usdPriceStr}\n` +
    `🇮🇷 برآورد تومانی: ${tomanBlock}\n\n` +
    `📊 نوسان ۲۴ ساعته: ${chgEmoji} ${chgSign}${report.changePercent.toFixed(2)}%\n` +
    `📡 منبع استعلام: ${esc(report.source)}\n` +
    `🛡 ضریب اطمینان نرخ: %${report.confidence}\n` +
    `⏱ سن داده: ${Math.round(report.ageMs / 1000)} ثانیه قبل`
  );
}
async function renderSymbolPrice(env, chatId, symbol, messageId = null, opts = {}) {
  const inGroup = Number(chatId) < 0;
  const actorId = opts.userId || (inGroup ? null : chatId);
  const replyParams = opts.replyTo && inGroup ? { message_id: opts.replyTo, allow_sending_without_reply: true } : undefined;
  if (!messageId && !inGroup) tg(env, "sendChatAction", { chat_id: chatId, action: "typing" }).catch(() => {});
  const [cryptoData, tomanData] = await Promise.all([
    fetchConsensusPrice(env, symbol, { fresh: !!opts.fresh }),
    fetchConsensusToman(env)
  ]);
  if (!cryptoData) {
    const errText = bq(`❌ نماد ${esc(symbol)} در هیچ‌یک از صرافی‌های متصل یافت نشد یا ارتباط با شبکه موقتاً دچار اختلال است.`);
    const errKb = inGroup ? undefined : { inline_keyboard: [[{ text: "⬅️ بازگشت", callback_data: "nav_home" }]] };
    if (messageId) await safeEditMessage(env, chatId, messageId, errText, errKb);
    else await safeSendMessage(env, chatId, errText, errKb, replyParams);
    return;
  }
  const report = {
    symbol,
    price: cryptoData.price,
    changePercent: cryptoData.changePercent,
    source: cryptoData.source,
    confidence: cryptoData.confidence,
    ageMs: cryptoData.ageMs,
    tomanRate: tomanData?.rate || null
  };
  if (actorId && await trackAction(env, actorId, "check", symbol)) {
    await bumpMission(env, actorId, "price_check", 1);
    await unlockAchievement(env, actorId, "first_check", { silent: true });
  }
  const text = formatPriceCard(report);
  if (inGroup) {
    const kb = { inline_keyboard: await buildInfoRows(env, report.price, report.tomanRate ? report.price * report.tomanRate : null, report.changePercent) };
    if (messageId) await safeEditMessage(env, chatId, messageId, text, kb);
    else await safeSendMessage(env, chatId, text, kb, replyParams);
    return;
  }
  const isWatched = await env.DB.prepare("SELECT id FROM watchlist WHERE user_id=? AND symbol=?").bind(String(chatId), symbol).first();
  const info = await buildInfoRows(env, report.price, report.tomanRate ? report.price * report.tomanRate : null, report.changePercent);
  const kb = { inline_keyboard: [...info, ...buildPriceCardKeyboard(symbol, !!isWatched).inline_keyboard] };
  if (messageId) await safeEditMessage(env, chatId, messageId, text, kb);
  else await safeSendMessage(env, chatId, text, kb);
}
async function handleConversionQuery(env, chatId, parsed, opts = {}) {
  const inGroup = Number(chatId) < 0;
  const replyParams = opts.replyTo && inGroup ? { message_id: opts.replyTo, allow_sending_without_reply: true } : undefined;
  if (!inGroup) tg(env, "sendChatAction", { chat_id: chatId, action: "typing" }).catch(() => {});
  const reply = (text, kb) => safeSendMessage(env, chatId, text, kb, replyParams);
  const tooBig = v => !Number.isFinite(v) || v > 1e15;
  if (tooBig(parsed.amount) || (parsed.fiatAmount !== null && parsed.fiatAmount !== undefined && tooBig(parsed.fiatAmount))) {
    await reply(bq("❌ عدد واردشده بیش از حد بزرگ است."));
    return;
  }
  if (parsed.mode === "fiat_convert") {
    const tomanData = await fetchConsensusToman(env);
    if (!tomanData) {
      await reply(bq("❌ نرخ تتر در حال حاضر در دسترس نیست."));
      return;
    }
    const usd = parsed.fiatUnit === "TMN" ? parsed.fiatAmount / tomanData.rate : parsed.fiatAmount;
    const tmn = parsed.fiatUnit === "TMN" ? parsed.fiatAmount : parsed.fiatAmount * tomanData.rate;
    await reply(bqb(
      `💱 تبدیل ارز\n\n` +
      `💵 دلار/تتر: ${usdSmart(usd)}\n` +
      `🇮🇷 تومان: ${tomanSmart(tmn)} تومان\n` +
      `(نرخ مبنای تتر: ${formatMagnitude(tomanData.rate, 0)} ت)\n\n` +
      `📡 منبع نرخ تتر: ${esc(tomanData.source)}\n` +
      `🛡 ضریب اطمینان نرخ: %${tomanData.confidence}`
    ), { inline_keyboard: await buildInfoRows(env, usd, tmn, NaN) });
    return;
  }
  const [base, tomanData] = await Promise.all([
    fetchConsensusPrice(env, parsed.symbol),
    fetchConsensusToman(env)
  ]);
  if (!base) {
    await reply(bq(`❌ خطا در استعلام نرخ ${esc(parsed.symbol)}.`));
    return;
  }
  const rate = tomanData?.rate || null;
  const liveKb = { inline_keyboard: [[{ text: `📊 مشاهده زنده ${parsed.symbol}`, callback_data: `p_ref_${parsed.symbol}` }]] };
  const finish = async (text, usd, tmn) => {
    const info = await buildInfoRows(env, usd, tmn, base.changePercent);
    await reply(text, { inline_keyboard: inGroup ? info : [...info, ...liveKb.inline_keyboard] });
  };
  if (parsed.mode === "fiat_to_coin") {
    let usd = parsed.fiatAmount;
    if (parsed.fiatUnit === "TMN") {
      if (!rate) {
        await reply(bq("❌ نرخ تتر در حال حاضر در دسترس نیست."));
        return;
      }
      usd = parsed.fiatAmount / rate;
    }
    const qty = usd / base.price;
    const tmn = rate ? usd * rate : null;
    await finish(bqb(
      `🧮 خرید ${parsed.symbol} با مبلغ مشخص\n\n` +
      `💵 مبلغ: ${usdSmart(usd)}\n` +
      (tmn !== null ? `🇮🇷 معادل تومانی: ${tomanSmart(tmn)} تومان\n` : "") +
      `🪙 مقدار ${parsed.symbol}: ${trimNum(qty, qty < 1 ? 8 : 4)}\n\n` +
      `💠 قیمت هر واحد: ${usdSmart(base.price)}\n${priceFooter(base)}`
    ), usd, tmn);
    return;
  }
  const totalUsd = base.price * parsed.amount;
  const totalTmn = rate ? totalUsd * rate : null;
  const amountStr = trimNum(parsed.amount, parsed.amount < 1 ? 8 : 4);
  if (parsed.convertTo && parsed.convertTo !== "TMN" && parsed.convertTo !== "USD") {
    const target = await fetchConsensusPrice(env, parsed.convertTo);
    if (target && target.price > 0) {
      const targetAmount = totalUsd / target.price;
      await finish(bqb(
        `🧮 تبدیل ${amountStr} ${parsed.symbol} به ${parsed.convertTo}\n\n` +
        `🪙 مقدار ${parsed.convertTo}: ${trimNum(targetAmount, targetAmount < 1 ? 8 : 4)}\n` +
        `💵 ارزش دلاری: ${usdSmart(totalUsd)}\n` +
        (totalTmn !== null ? `🇮🇷 ارزش تومانی: ${tomanSmart(totalTmn)} تومان\n` : "") +
        `🔁 نرخ مبادله: هر ۱ ${parsed.symbol} = ${trimNum(base.price / target.price, 8)} ${parsed.convertTo}\n\n` +
        priceFooter(base)
      ), totalUsd, totalTmn);
      return;
    }
  }
  await finish(bqb(
    `🧮 محاسبه‌ی هوشمند ${amountStr} ${parsed.symbol}/USDT\n\n` +
    `💵 معادل دلاری: ${usdSmart(totalUsd)}\n` +
    (totalTmn !== null ? `🇮🇷 معادل تومانی: ${tomanSmart(totalTmn)} تومان\n(نرخ مبنای تتر: ${formatMagnitude(rate, 0)} ت)\n` : `🇮🇷 نرخ تومان موقتاً در دسترس نیست\n`) +
    `\n💠 قیمت هر واحد: ${usdSmart(base.price)}\n${priceFooter(base)}`
  ), totalUsd, totalTmn);
}
async function renderProfileView(env, userId, chatId, messageId = null) {
  const user = await getUser(env, userId);
  if (!user) return;
  const [rankRow, achRow, achTotal] = await Promise.all([
    env.DB.prepare("SELECT COUNT(*) AS c FROM users WHERE xp > ?").bind(user.xp || 0).first(),
    env.DB.prepare("SELECT COUNT(*) AS c FROM user_achievements WHERE user_id=?").bind(String(userId)).first(),
    env.DB.prepare("SELECT COUNT(*) AS c FROM achievements").first()
  ]);
  const lp = levelProgress(user);
  const content = bq(
    `👤 <b>${esc(user.first_name || "پروفایل شما")}</b>${user.username ? ` (@${esc(user.username)})` : ""}\n` +
    `🆔 <code>${user.chat_id}</code>\n${hr()}\n` +
    `🏆 <b>لول ${user.level || 1}</b>  ${lp.bar}  ${lp.cur}/${lp.need}\n` +
    `✨ کل امتیاز: ${user.xp || 0} XP | 🥇 رتبه: ${(rankRow?.c || 0) + 1}\n` +
    `🔥 استریک: ${user.streak || 1} روز | 🧊 یخ‌زن: ${user.streak_freezes || 0}\n${hr()}\n` +
    `🏅 اچیومنت: ${achRow?.c || 0}/${achTotal?.c || 0}\n` +
    `🧠 پاسخ درست کوئیز: ${user.quiz_correct || 0}\n` +
    `🔮 پیش‌بینی درست: ${user.pred_wins || 0}\n` +
    `⚔️ برد دوئل: ${user.duel_wins || 0}\n` +
    `💰 موجودی آزمایشی: $${formatMagnitude(user.paper_balance ?? PAPER_START_BALANCE, 2)}`
  );
  const kb = {
    inline_keyboard: [
      [{ text: "🎯 مأموریت‌ها", callback_data: "nav_missions" }, { text: "💼 پرتفوی", callback_data: "nav_portfolio" }],
      [{ text: "🏅 اچیومنت‌ها", callback_data: "nav_achievements" }, { text: "🏆 لیدربرد", callback_data: "lb_all" }],
      [{ text: "⚙️ تنظیمات", callback_data: "nav_settings" }],
      [{ text: "⬅️ بازگشت به خانه", callback_data: "nav_home" }]
    ]
  };
  await showView(env, chatId, messageId, content, kb);
}
async function unlockAchievement(env, userId, code, opts = {}) {
  const exists = await env.DB.prepare("SELECT id FROM user_achievements WHERE user_id=? AND achievement_code=?").bind(String(userId), code).first();
  if (exists) return false;
  const ins = await env.DB.prepare("INSERT OR IGNORE INTO user_achievements(user_id, achievement_code, unlocked_at) VALUES(?,?,?)").bind(String(userId), code, Date.now()).run();
  if ((ins?.meta?.changes || 0) !== 1) return false;
  const ach = await env.DB.prepare("SELECT * FROM achievements WHERE code=?").bind(code).first();
  if (!ach) return true;
  await awardXP(env, userId, ach.xp || 0, `Achievement ${code}`, { noCap: true });
  if (!opts.silent) await pushUser(env, userId, `🏆 <b>اچیومنت جدید باز شد!</b>\n\n${ach.icon || "🏅"} ${esc(ach.title_fa)}\n+${ach.xp || 0} XP`);
  return true;
}
const CALLBACK_TOASTS = [
  [/^p_ref_/, "🔄 در حال به‌روزرسانی…"],
  [/^nav_portfolio$/, "💼 در حال محاسبه ارزش سبد…"],
  [/^nav_watchlist$/, "⭐ در حال بارگذاری قیمت‌ها…"],
  [/^wl_add_(?!prompt)/, "⭐ به واچ‌لیست اضافه شد"],
  [/^wl_rem_/, "➖ از واچ‌لیست حذف شد"],
  [/^al_del_/, "🗑 هشدار حذف شد"],
  [/^nav_daily$/, "🎁 در حال باز کردن جعبه…"],
  [/^port_sa_/, "🔴 در حال ثبت فروش…"],
  [/^lb_/, "🏆 در حال بارگذاری…"],
  [/^(pr_dir_|du_dir_)/, "⏳ در حال ثبت با قیمت لحظه‌ای…"],
  [/^alf_/, "⏳ در حال ثبت هشدار…"],
  [/^verify_force_join$/, "🔎 در حال بررسی عضویت…"],
  [/^adm_maint_run$/, "🧹 پاک‌سازی شروع شد…"]
];
function toastFor(data) {
  for (const [re, text] of CALLBACK_TOASTS) if (re.test(data)) return text;
  return undefined;
}
const WELCOME_TOUR = "🎉 <b>خوش آمدید!</b> چند نمونه برای شروع:\n\n• <code>BTC</code> یا <code>اتریوم</code> ← قیمت لحظه‌ای\n• <code>2 سولانا</code> ← ارزش دو واحد\n• <code>۵۰ میلیون تومان چند بیت کوین</code> ← تبدیل مبلغ به ارز\n• <code>100 دلار چند تومان</code> ← تبدیل ارز\n\nاز منوی پایین هم می‌توانید هشدار، پرتفوی و بازی‌ها را باز کنید. 🚀";
const SOURCE_FOOTER = '<blockquote><b><a href="https://t.me/Siko_TMT">㊙️ سایکو | سورس</a></b></blockquote>';
function withFooter(text) {
  const t = String(text ?? "");
  if (t.includes("t.me/Siko_TMT")) return t;
  const out = `${t}\n${SOURCE_FOOTER}`;
  return out.length > 4096 ? t : out;
}
async function getDisplayTtlMs(env) {
  const cached = getMemoryCache("disp_ttl", 30);
  if (cached) return cached;
  let v = parseInt((await getSetting(env, "price_cache_ttl")) || "300", 10);
  if (!(v >= 15 && v <= 900)) v = 300;
  setMemoryCache("disp_ttl", v * 1000);
  return v * 1000;
}
const TTL_STEPS = [60, 180, 300, 600];
function ttlLabel(ms) {
  const sec = Math.round(ms / 1000);
  return sec >= 60 ? `${Math.round((sec / 60) * 10) / 10} دقیقه` : `${sec} ثانیه`;
}
async function fetchConsensusPrice(env, symbol, opts = {}) {
  if (!isValidSymbol(symbol)) return null;
  const ttlMs = opts.fresh ? 15000 : await getDisplayTtlMs(env);
  return await runSingleFlight(`price_${symbol}_${opts.fresh ? "f" : "d"}`, async () => {
    const memItem = MEMORY_CACHE.get(`price_val_${symbol}`);
    if (memItem && Date.now() - memItem.val.ts < ttlMs) return { ...memItem.val, ageMs: Date.now() - memItem.val.ts };
    const row = await env.DB.prepare("SELECT price, change_pct, source, ts, confidence FROM price_cache WHERE symbol=?").bind(symbol).first();
    if (row && Date.now() - row.ts < ttlMs) {
      const payload = { price: row.price, changePercent: Number.isFinite(row.change_pct) ? row.change_pct : 0, source: row.source, ts: row.ts, confidence: row.confidence || 90 };
      setMemoryCache(`price_val_${symbol}`, payload);
      return { ...payload, ageMs: Date.now() - row.ts };
    }
    const health = await loadProviderHealth(env, "usd");
    const ranked = rankProviders(USD_PROVIDERS, health, Date.now());
    const probe = async x => {
      const t0 = Date.now();
      try {
        const res = await x.p.fetch(symbol, env);
        return { ok: true, name: x.p.name, price: res.price, change: res.changePercent, latency: Date.now() - t0, score: x.score };
      } catch (e) {
        return { ok: false, name: x.p.name, error: e.message, latency: Date.now() - t0, score: x.score };
      }
    };
    let results = await Promise.all(ranked.slice(0, 5).map(probe));
    let valid = results.filter(r => r.ok && r.price > 0);
    if (valid.length < 2) {
      const more = await Promise.all(ranked.slice(5, 9).map(probe));
      results = results.concat(more);
      valid = results.filter(r => r.ok && r.price > 0);
    }
    await recordProviderResults(env, "usd", results, health);
    if (!valid.length) {
      if (row) {
        return { price: row.price, changePercent: Number.isFinite(row.change_pct) ? row.change_pct : 0, source: `${row.source} (Stale)`, ageMs: Date.now() - row.ts, confidence: 40 };
      }
      return null;
    }
    const agg = aggregatePrices(valid);
    const now = Date.now();
    const finalResult = {
      price: agg.price,
      changePercent: agg.change,
      source: agg.count > 1 ? `${agg.best} +${agg.count - 1}` : agg.best,
      ts: now,
      confidence: agg.confidence
    };
    setMemoryCache(`price_val_${symbol}`, finalResult);
    await env.DB.prepare("INSERT INTO price_cache(symbol, price, change_pct, source, ts, confidence) VALUES(?,?,?,?,?,?) ON CONFLICT(symbol) DO UPDATE SET price=excluded.price, change_pct=excluded.change_pct, source=excluded.source, ts=excluded.ts, confidence=excluded.confidence")
      .bind(symbol, agg.price, agg.change, finalResult.source, now, agg.confidence).run().catch(() => {});
    return { ...finalResult, ageMs: 0 };
  });
}
async function purgeRows(env, table, where, params = []) {
  let total = 0;
  for (let i = 0; i < 25; i++) {
    const r = await env.DB.prepare(`DELETE FROM ${table} WHERE rowid IN (SELECT rowid FROM ${table} WHERE ${where} LIMIT 2000)`).bind(...params).run();
    const n = r?.meta?.changes || 0;
    total += n;
    if (n < 2000) break;
  }
  return total;
}
async function runDailyMaintenance(env, force = false) {
  const nowTeh = new Date(Date.now() + TEHRAN_OFFSET_MS);
  const today = dayKey();
  if (!force) {
    if (nowTeh.getUTCHours() < 4) return null;
    const last = await getSetting(env, "last_maintenance_day");
    if (last === today) return null;
    const gate = last
      ? await env.DB.prepare("UPDATE settings SET value=? WHERE key='last_maintenance_day' AND value=?").bind(today, last).run()
      : await env.DB.prepare("INSERT OR IGNORE INTO settings(key, value) VALUES('last_maintenance_day', ?)").bind(today).run();
    if ((gate?.meta?.changes || 0) !== 1) return null;
  }
  const now = Date.now();
  const day = 86400000;
  const plan = [
    ["کش قیمت", "price_cache", "ts < ?", [now - day]],
    ["تاریخچه قیمت", "price_history", "ts < ?", [now - 3 * day]],
    ["لاگ‌ها", "logs", "(ts < ? AND level != 'error') OR ts < ?", [now - 7 * day, now - 14 * day]],
    ["آپدیت‌های پردازش‌شده", "processed_updates", "ts < ?", [now - day]],
    ["وضعیت‌های رهاشده", "states", "updated_at < ?", [now - day]],
    ["ثبت اقدام‌های روزانه", "daily_actions", "day_key < ?", [dayKey(now - 7 * day)]],
    ["رویدادهای هشدار", "alert_events", "created_at < ?", [now - 30 * day]],
    ["هشدارهای پایان‌یافته", "alerts", "active=0 AND COALESCE(NULLIF(triggered_at,0), created_at, 0) < ?", [now - 30 * day]],
    ["پیش‌بینی‌های قدیمی", "predictions", "resolved=1 AND resolve_at < ?", [now - 60 * day]],
    ["دوئل‌های قدیمی", "duels", "status IN ('done','expired') AND created_at < ?", [now - 60 * day]],
    ["پیشرفت مأموریت‌های قدیمی", "user_missions", "updated_at < ?", [now - 60 * day]],
    ["دفتر XP قدیمی", "xp_ledger", "created_at < ?", [now - 65 * day]],
    ["برادکست‌های قدیمی", "broadcasts", "status IN ('done','cancelled') AND created_at < ?", [now - 60 * day]],
    ["چت‌های غیرفعال", "chats", "is_active=0 AND updated_at < ?", [now - 90 * day]]
  ];
  const report = [];
  for (const [label, table, where, params] of plan) {
    try {
      const n = await purgeRows(env, table, where, params);
      if (n > 0) report.push(`• ${label}: ${n}`);
    } catch (e) {
      await logEvent(env, `maintenance ${table}: ${e.message}`);
    }
  }
  try {
    await env.DB.prepare("PRAGMA optimize").run();
  } catch (_) {}
  const summary = report.length ? report.join("\n") : "چیزی برای پاک‌سازی نبود.";
  await logEvent(env, `maintenance done: ${report.length} tables`, "info");
  await notifyAdmins(env, `🧹 <b>نگهداری روزانه‌ی دیتابیس انجام شد</b>\n\n${summary}`);
  return summary;
}
function parsePromoColor(raw) {
  const x = String(raw || "").trim().toLowerCase();
  if (!x) return "primary";
  if (/^(آبی|ابی|blue|primary)$/.test(x)) return "primary";
  if (/^(سبز|green|success)$/.test(x)) return "success";
  if (/^(قرمز|red|danger)$/.test(x)) return "danger";
  if (/^(بدون|بدون رنگ|بدون‌رنگ|none|default|-)$/.test(x)) return "none";
  return null;
}
function normalizePromoUrl(raw) {
  let x = String(raw || "").trim();
  if (/^@[A-Za-z][A-Za-z0-9_]{4,31}$/.test(x)) x = `https://t.me/${x.slice(1)}`;
  if (/^(t\.me|telegram\.me)\//i.test(x)) x = `https://${x}`;
  if (!/^(https:\/\/|tg:\/\/)[^\s]+$/i.test(x)) return null;
  return x.slice(0, 500);
}
const PROMO_COLOR_FA = { primary: "🔵 آبی", success: "🟢 سبز", danger: "🔴 قرمز", none: "⚪️ بدون رنگ" };
async function renderPromoManager(env, chatId, messageId = null) {
  const rows = await env.DB.prepare("SELECT * FROM promo_buttons ORDER BY sort_order ASC, id ASC").all();
  const list = rows?.results || [];
  const lines = ["📣 <b>دکمه‌های اسپانسر و تبلیغات</b>\n", "این دکمه‌ها زیر دکمه‌ی «افزودن به گروه» و هر کدام در یک ردیف نمایش داده می‌شوند (حداکثر ۸ دکمه).\n"];
  const kbRows = [];
  list.forEach((p, i) => {
    lines.push(`${i + 1}. <b>${esc(p.text)}</b> — ${PROMO_COLOR_FA[p.style] || PROMO_COLOR_FA.none} — ${p.enabled ? "فعال ✅" : "غیرفعال ⏸"}\n<code>${esc(shortText(p.url, 60))}</code>`);
    kbRows.push([
      { text: `🎨 رنگ ${i + 1}`, callback_data: `adm_promo_col_${p.id}` },
      { text: p.enabled ? `⏸ غیرفعال ${i + 1}` : `▶️ فعال ${i + 1}`, callback_data: `adm_promo_tg_${p.id}` },
      { text: `🗑 حذف ${i + 1}`, callback_data: `adm_promo_del_${p.id}` }
    ]);
  });
  if (!list.length) lines.push("هنوز دکمه‌ای ثبت نشده است.");
  if (list.length < 8) kbRows.push([{ text: "➕ افزودن دکمه‌ی جدید", callback_data: "adm_promo_add" }]);
  kbRows.push([{ text: "⬅️ بازگشت به مدیریت", callback_data: "nav_admin" }]);
  await showView(env, chatId, messageId, bq(lines.join("\n")), { inline_keyboard: kbRows });
}
async function handlePromoCallback(env, data, chatId, messageId, userId) {
  let m;
  if (data === "adm_promo") { await renderPromoManager(env, chatId, messageId); return true; }
  if (data === "adm_promo_add") {
    await setState(env, userId, chatId, "await_promo", {});
    await safeSendMessage(env, chatId, bq("➕ دکمه را با این قالب بفرستید:\n<code>اسم دکمه | لینک دکمه | رنگ دکمه</code>\n\nرنگ: آبی، سبز، قرمز یا بدون‌رنگ (اختیاری، پیش‌فرض آبی)\nمثال:\n<code>🔥 کانال اسپانسر | https://t.me/example | سبز</code>"), ADMIN_CANCEL_KB);
    return true;
  }
  if ((m = data.match(/^adm_promo_del_(\d+)$/))) {
    await env.DB.prepare("DELETE FROM promo_buttons WHERE id=?").bind(parseInt(m[1], 10)).run();
    MEMORY_CACHE.delete("promo_btns");
    await renderPromoManager(env, chatId, messageId);
    return true;
  }
  if ((m = data.match(/^adm_promo_tg_(\d+)$/))) {
    await env.DB.prepare("UPDATE promo_buttons SET enabled = CASE WHEN enabled=1 THEN 0 ELSE 1 END WHERE id=?").bind(parseInt(m[1], 10)).run();
    MEMORY_CACHE.delete("promo_btns");
    await renderPromoManager(env, chatId, messageId);
    return true;
  }
  if ((m = data.match(/^adm_promo_col_(\d+)$/))) {
    const order = ["primary", "success", "danger", "none"];
    const row = await env.DB.prepare("SELECT style FROM promo_buttons WHERE id=?").bind(parseInt(m[1], 10)).first();
    if (row) {
      const next = order[(order.indexOf(row.style) + 1) % order.length];
      await env.DB.prepare("UPDATE promo_buttons SET style=? WHERE id=?").bind(next, parseInt(m[1], 10)).run();
      MEMORY_CACHE.delete("promo_btns");
    }
    await renderPromoManager(env, chatId, messageId);
    return true;
  }
  if (data === "adm_ttl_cycle") {
    const cur = Math.round((await getDisplayTtlMs(env)) / 1000);
    const next = TTL_STEPS[(TTL_STEPS.indexOf(cur) + 1) % TTL_STEPS.length];
    await setSetting(env, "price_cache_ttl", next);
    MEMORY_CACHE.delete("disp_ttl");
    await renderAdminDashboard(env, chatId, messageId);
    return true;
  }
  if (data === "adm_maint_run") {
    await safeSendMessage(env, chatId, bq("🧹 پاک‌سازی دستی شروع شد…"));
    await runDailyMaintenance(env, true);
    return true;
  }
  return false;
}
async function handlePromoInput(env, userId, chatId, text) {
  const parts = String(text || "").split(/[|｜]/).map(x => x.trim());
  if (parts.length < 2 || !parts[0] || parts[0].length > 40) {
    await safeSendMessage(env, chatId, bq("❌ قالب نامعتبر است. مثال:\n<code>اسم دکمه | https://t.me/example | سبز</code>\n(نام حداکثر ۴۰ حرف)"));
    return;
  }
  const url = normalizePromoUrl(parts[1]);
  if (!url) {
    await safeSendMessage(env, chatId, bq("❌ لینک باید با https:// شروع شود (یا t.me/... یا @username)."));
    return;
  }
  const color = parsePromoColor(parts[2]);
  if (!color) {
    await safeSendMessage(env, chatId, bq("❌ رنگ نامعتبر است. یکی از این‌ها را بنویسید: آبی، سبز، قرمز، بدون‌رنگ"));
    return;
  }
  const cnt = await env.DB.prepare("SELECT COUNT(*) AS c, COALESCE(MAX(sort_order),0) AS m FROM promo_buttons").first();
  if ((cnt?.c || 0) >= 8) {
    await clearState(env, userId, chatId);
    await safeSendMessage(env, chatId, bq("⛔️ حداکثر ۸ دکمه مجاز است؛ ابتدا یکی را حذف کنید."));
    return;
  }
  await env.DB.prepare("INSERT INTO promo_buttons(text, url, style, enabled, sort_order, created_at) VALUES(?,?,?,1,?,?)").bind(parts[0], url, color, (cnt?.m || 0) + 1, Date.now()).run();
  MEMORY_CACHE.delete("promo_btns");
  await clearState(env, userId, chatId);
  await safeSendMessage(env, chatId, bq("✅ دکمه اضافه شد و از همین لحظه (حداکثر تا ۶۰ ثانیه) زیر دکمه‌ی «افزودن به گروه» نمایش داده می‌شود."));
  await renderPromoManager(env, chatId);
}
async function handleChannelPost(env, post) {
  const chat = post?.chat;
  const text = String(post?.text || "").trim();
  if (!chat || chat.type !== "channel" || !text || text.startsWith("/")) return;
  if (isRateLimited(`ch${chat.id}`, 6)) return;
  if (!(await isGroupAuthorized(env, chat))) return;
  const q = parseNaturalCryptoQuery(text, false);
  if (!q) return;
  const opts = { replyTo: post.message_id };
  if (q.mode !== "coin" || q.amount !== 1 || q.convertTo) await handleConversionQuery(env, chat.id, q, opts);
  else await renderSymbolPrice(env, chat.id, q.symbol, null, opts);
}
async function renderSetupHtml(env, isOk, logs) {
  const adminIds = parseAdminIds(env.ADMIN_ID).join(", ") || "مشخص‌نشده";
  return `<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>نصب و راه‌اندازی ربات کریپتو</title>
  <style>
    body { background: #0c0f17; color: #f0f4f8; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; margin: 0; padding: 16px; }
    .card { background: #161c28; border: 1px solid #232d42; border-radius: 16px; max-width: 600px; width: 100%; padding: 32px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
    h1 { font-size: 22px; margin-bottom: 8px; color: ${isOk ? "#10b981" : "#ef4444"}; }
    .badge { background: #1f293d; color: #94a3b8; padding: 4px 10px; border-radius: 999px; font-size: 13px; display: inline-block; margin-bottom: 20px; }
    .log-box { background: #080a0f; border: 1px solid #1c2436; border-radius: 8px; padding: 14px; font-family: monospace; font-size: 13px; color: #38bdf8; max-height: 240px; overflow-y: auto; line-height: 1.6; }
    .details { margin-top: 20px; font-size: 14px; color: #94a3b8; }
    .btn { display: inline-block; background: #2563eb; color: #fff; padding: 10px 20px; border-radius: 8px; text-decoration: none; margin-top: 16px; font-weight: bold; }
  </style>
</head>
<body>
  <div class="card">
    <h1>${isOk ? "✅ سامانه با موفقیت راه‌اندازی گردید" : "❌ خطایی در فرایند راه‌اندازی رخ داد"}</h1>
    <div class="badge">پایگاه داده D1 و هوش امنیتی فعال</div>
    <div class="log-box">${esc(logs.join("\n"))}</div>
    <div class="details">
      ${isOk ? `<p><b>شناسه مدیران:</b> ${esc(adminIds)}</p>` : ""}
    </div>
    <a href="https://t.me" target="_blank" rel="noopener noreferrer" class="btn">بازگشت به تلگرام</a>
  </div>
</body>
</html>`;
}
async function handleSetupRequest(request, env) {
  const url = new URL(request.url);
  const key = url.searchParams.get("key");
  if (!env.setup_key || !key || !safeEqual(key, env.setup_key)) {
    return new Response(await renderSetupHtml(env, false, ["خطای دسترسی: setup_key واردشده نامعتبر است."]), {
      status: 403,
      headers: HTML_HEADERS
    });
  }
  const logs = [];
  try {
    await executeMigrations(env);
    logs.push("ساختار جداول، نمایه‌ها و ایندکس‌های D1 همگام‌سازی شدند.");
    const origin = url.origin;
    const webhookEndpoint = `${origin}/webhook`;
    const secret = await computeWebhookSecret(env.BOT_TOKEN, env.setup_key);
    const setRes = await tg(env, "setWebhook", {
      url: webhookEndpoint,
      secret_token: secret,
      drop_pending_updates: true,
      allowed_updates: ["message", "callback_query", "my_chat_member", "channel_post"]
    });
    if (setRes?.ok) {
      logs.push(`وب‌هوک امن با Secret Token با موفقیت ثبت شد: ${webhookEndpoint}`);
    } else {
      logs.push(`خطا در ثبت وب‌هوک: ${JSON.stringify(setRes)}`);
    }
    const commandsPayload = {
      commands: [
        { command: "start", description: "شروع مجدد و داشبورد اصلی" },
        { command: "price", description: "قیمت لحظه‌ای و مبدل رمزارز" },
        { command: "watchlist", description: "واچ‌لیست و دیده‌بان ارزها" },
        { command: "alerts", description: "مدیریت هشدارهای قیمتی" },
        { command: "portfolio", description: "پورتفولیو و سبد مجازی" },
        { command: "mission", description: "مأموریت‌ها و ارتقای لول" },
        { command: "profile", description: "پروفایل، امتیاز و آمار" },
        { command: "games", description: "مرکز بازی: کوئیز، پیش‌بینی، دوئل" },
        { command: "leaderboard", description: "لیدربرد و فصل ماهانه" },
        { command: "settings", description: "تنظیمات و ساعت سکوت" },
        { command: "help", description: "راهنمای استفاده از سامانه" }
      ]
    };
    await tg(env, "setMyCommands", commandsPayload);
    logs.push("منوی دستورات رسمی ربات با موفقیت در کلاینت‌های تلگرام بروزرسانی شد.");
    return new Response(await renderSetupHtml(env, true, logs), {
      status: 200,
      headers: HTML_HEADERS
    });
  } catch (err) {
    logs.push(`استثنای سیستمی: ${err.message}`);
    return new Response(await renderSetupHtml(env, false, logs), {
      status: 500,
      headers: HTML_HEADERS
    });
  }
}
export default {
  async fetch(request, env, ctx) {
    try {
      const url = new URL(request.url);
      if (url.pathname === "/setup") {
        return await handleSetupRequest(request, env);
      }
      if (url.pathname === "/webhook" && request.method === "POST") {
        const secretHeader = request.headers.get("X-Telegram-Bot-Api-Secret-Token");
        const expectedSecret = await computeWebhookSecret(env.BOT_TOKEN, env.setup_key);
        if (!env.setup_key || !secretHeader || !safeEqual(secretHeader, expectedSecret)) {
          return new Response("Unauthorized", { status: 401 });
        }
        let update;
        try {
          update = await request.json();
        } catch (_) {
          return new Response("Bad Request", { status: 400 });
        }
        if (!update || typeof update !== "object") return new Response("Bad Request", { status: 400 });
        if (update?.update_id) {
          try {
            const ins = await env.DB.prepare("INSERT OR IGNORE INTO processed_updates(update_id, ts) VALUES(?,?)").bind(update.update_id, Date.now()).run();
            if (ins?.meta?.changes === 0) {
              return new Response("OK", { status: 200 });
            }
          } catch (e) {
            await logEvent(env, `processed_updates insert failed: ${e.message}`);
          }
        }
        ctx.waitUntil((async () => {
          try {
            if (update.message) {
              await handleMessage(env, update.message);
            } else if (update.callback_query) {
              await handleCallback(env, update.callback_query);
            } else if (update.my_chat_member) {
              await handleMyChatMember(env, update.my_chat_member);
            } else if (update.channel_post) {
              await handleChannelPost(env, update.channel_post);
            }
          } catch (e) {
            await logEvent(env, `Update Execution Err: ${e.message}`);
          }
        })());
        return new Response("OK", { status: 200 });
      }
      return new Response("SIKO Autonomous Crypto Companion Core Active.", { status: 200 });
    } catch (_) {
      return new Response("Internal Server Error", { status: 500 });
    }
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(runCronAlertScan(env));
  },
  async queue(batch, env, ctx) {
    await handleQueueBatch(batch, env);
  }
};
