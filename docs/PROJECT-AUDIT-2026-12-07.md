# Project verification register — 2026-12-07

Follow-up to v1.33.0. Base: `c9f81698`. [Changes and Linux CI](https://github.com/Abolfazlrwm/awesome-scripts/pull/21).

**Read the table as evidence, not certification.** Every catalog folder went through the repository validator (README/entry-point presence, literal PHP include checks and rule-based text hygiene). File counts describe tracked non-vendor code; zero means no files of the indicated type, not an error. Python compilation, standalone JS syntax and non-vendor PHP lint check parsing, not behavior. An additional local parser pass checked 87 inline JavaScript blocks without executing archived pages. No Telegram accounts, production databases, payment gateways, credentials or public scan targets were used. Tools that automate account checking, intrusive actions or mass messaging were not functionally exercised or enhanced.

**Behavioral results.** Windows: 114 pipeline tests; 25 music bot tests; keyboard smoke; 3 voice-call source-safety assertions; 212 emoji tests passed plus 32 subtests, 16 skipped. The latter skips are conditional on missing ffmpeg, fonts or original media/ID fixtures. The PHP 8.5 lint pass originally emitted 38 compile deprecations in 24 files; both PHP versions are now gated in CI. The XLSX smoke uses a real writer/reader over synthetic database rows; it does not exercise Telegram or a live installation. File deletion and recovery tests operate only in private temporary directories.

**Outstanding work.** “Not runtime tested” means a project still needs a functional specification, fixtures and an isolated acceptance suite; it is not a finding that the project is broken. Live integrations, Lua runtime behavior and visual review across all web apps remain unverified. The optional image endpoint is unavailable without its non-bundled resources, and no sample image is proof of payment. File utilities should be run against a quiet, backed-up directory: verifying content and changing a pathname are not atomic against another process. A clean patterns-based secret scan is not evidence that no credentials have ever been exposed.

## Per-project coverage

| Project | Python | JS | PHP | Beyond the common repository checks |
|---|---:|---:|---:|---|
| [bots/advanced-shop-bot](../bots/advanced-shop-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/ai-chat-assistant-bot](../bots/ai-chat-assistant-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/ai-self-coding-bot](../bots/ai-self-coding-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/anonymous-message-bot](../bots/anonymous-message-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/anonymous-platform](../bots/anonymous-platform/) | 0 | 0 | 18 | Not runtime tested |
| [bots/anti-login-selfbot](../bots/anti-login-selfbot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/auction-house-bot](../bots/auction-house-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/audio-tools-bot](../bots/audio-tools-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/blackdiamond-userbot](../bots/blackdiamond-userbot/) | 0 | 0 | 0 | Not runtime tested |
| [bots/botbiso-wheel-game-bot](../bots/botbiso-wheel-game-bot/) | 0 | 0 | 3 | Not runtime tested |
| [bots/channel-likes-bot](../bots/channel-likes-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/channel-media-manager-bot](../bots/channel-media-manager-bot/) | 0 | 0 | 4 | Not runtime tested |
| [bots/channel-mirror-bot](../bots/channel-mirror-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/channel-submission-bot](../bots/channel-submission-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/channel-tools-bot](../bots/channel-tools-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/channel-translate-worker](../bots/channel-translate-worker/) | 0 | 1 | 0 | Not runtime tested |
| [bots/channel-username-tool](../bots/channel-username-tool/) | 1 | 0 | 0 | Not runtime tested |
| [bots/chronicle-selfbot](../bots/chronicle-selfbot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/city-builder-bot](../bots/city-builder-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/clash-clan-bot](../bots/clash-clan-bot/) | 0 | 0 | 3 | Not runtime tested |
| [bots/clock-bio-userbot](../bots/clock-bio-userbot/) | 2 | 0 | 0 | Not runtime tested |
| [bots/cloudflare-ip-bot](../bots/cloudflare-ip-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/cloudflare-manager-bot](../bots/cloudflare-manager-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/code-share-bot](../bots/code-share-bot/) | 3 | 0 | 0 | Not runtime tested |
| [bots/coin-bet-game-bot](../bots/coin-bet-game-bot/) | 0 | 0 | 7 | Not runtime tested |
| [bots/connect4-minesweeper-bot](../bots/connect4-minesweeper-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/currency-rate-php-bot](../bots/currency-rate-php-bot/) | 0 | 1 | 1 | Not runtime tested |
| [bots/darkself-bot](../bots/darkself-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/dice-duel-bot](../bots/dice-duel-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/digiato-article-bot](../bots/digiato-article-bot/) | 3 | 0 | 0 | Not runtime tested |
| [bots/digit-id-bot](../bots/digit-id-bot/) | 8 | 0 | 0 | Not runtime tested |
| [bots/dio-selfbot](../bots/dio-selfbot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/duel-game-bot](../bots/duel-game-bot/) | 3 | 0 | 0 | Not runtime tested |
| [bots/emoji-forge-bot](../bots/emoji-forge-bot/) | 105 | 0 | 2 | 212 passed, 16 skipped on Windows with VTracer 0.6.15; asset/FFmpeg/font-dependent checks remain |
| [bots/esrrar-chat-bot](../bots/esrrar-chat-bot/) | 1 | 0 | 2 | Not runtime tested |
| [bots/expense-splitter-bot](../bots/expense-splitter-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/faker-profile-bot](../bots/faker-profile-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/faoxima-panel-bot](../bots/faoxima-panel-bot/) | 0 | 38 | 204 | synthetic SQLite rows, real XLSX round-trip and successful/failed delivery cleanup |
| [bots/file-store-bot](../bots/file-store-bot/) | 0 | 1 | 0 | Not runtime tested |
| [bots/flashcard-srs-bot](../bots/flashcard-srs-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/fortune-teller-bot](../bots/fortune-teller-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/forward-info-bot](../bots/forward-info-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/freedomnet-vpn-bot](../bots/freedomnet-vpn-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/gfw-music-bot](../bots/gfw-music-bot/) | 36 | 0 | 0 | 25 offline tests; memory/temporary SQLite and mocked integrations |
| [bots/giftix-premium-shop-bot](../bots/giftix-premium-shop-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/giftix-stars-shop-bot](../bots/giftix-stars-shop-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/github-search-bot](../bots/github-search-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/group-broadcast-bot](../bots/group-broadcast-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/group-guardian-bot](../bots/group-guardian-bot/) | 0 | 1 | 0 | Not runtime tested |
| [bots/happydog-economy-bot](../bots/happydog-economy-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/her-self-builder](../bots/her-self-builder/) | 1 | 0 | 0 | Not runtime tested |
| [bots/hideme-chat-bot](../bots/hideme-chat-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/hxd-post-copier](../bots/hxd-post-copier/) | 1 | 0 | 0 | Not runtime tested |
| [bots/hxd3-selfbot](../bots/hxd3-selfbot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/instagram-downloader-bot](../bots/instagram-downloader-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/iran-market-rate-bot](../bots/iran-market-rate-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/jackmor-selfbot](../bots/jackmor-selfbot/) | 6 | 0 | 0 | Not runtime tested |
| [bots/kaj-anonymous-bot](../bots/kaj-anonymous-bot/) | 0 | 0 | 9 | Not runtime tested |
| [bots/krals-selfbot](../bots/krals-selfbot/) | 4 | 0 | 0 | Not runtime tested |
| [bots/life-simulator-bot](../bots/life-simulator-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/likes-challenges-php-bot](../bots/likes-challenges-php-bot/) | 0 | 0 | 14 | Not runtime tested |
| [bots/link-summarizer-bot](../bots/link-summarizer-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/lottery-account-php-bot](../bots/lottery-account-php-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/lottery-giveaway-bot](../bots/lottery-giveaway-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/madeline-tabchi-php](../bots/madeline-tabchi-php/) | 0 | 0 | 2 | Not runtime tested |
| [bots/mafia-game-bot](../bots/mafia-game-bot/) | 0 | 0 | 7 | Not runtime tested |
| [bots/makoran-chat-bot](../bots/makoran-chat-bot/) | 0 | 8 | 16 | Not runtime tested |
| [bots/markov-text-model](../bots/markov-text-model/) | 3 | 0 | 0 | Not runtime tested |
| [bots/media-compressor-bot](../bots/media-compressor-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/member-tag-manager-bot](../bots/member-tag-manager-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/meow-point-bot](../bots/meow-point-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/military-alliance-bot](../bots/military-alliance-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/multi-account-manager](../bots/multi-account-manager/) | 1 | 0 | 0 | Not runtime tested |
| [bots/neon-assistant-selfbot](../bots/neon-assistant-selfbot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/nextpay-vpn-seller](../bots/nextpay-vpn-seller/) | 0 | 0 | 5 | Not runtime tested |
| [bots/numberland-checker](../bots/numberland-checker/) | 1 | 0 | 0 | Not runtime tested |
| [bots/parsi-ai-chat-bot](../bots/parsi-ai-chat-bot/) | 0 | 0 | 3 | Not runtime tested |
| [bots/parsi-editor-bot](../bots/parsi-editor-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/parsi-support-bot](../bots/parsi-support-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/perfect-ai-chat-bot](../bots/perfect-ai-chat-bot/) | 0 | 0 | 5 | Not runtime tested |
| [bots/php-bot-maker](../bots/php-bot-maker/) | 0 | 0 | 8 | Not runtime tested |
| [bots/php-coin-manager-bot](../bots/php-coin-manager-bot/) | 0 | 0 | 4 | Not runtime tested |
| [bots/php-uploader-bot](../bots/php-uploader-bot/) | 0 | 0 | 6 | Not runtime tested |
| [bots/pinterest-downloader-bot](../bots/pinterest-downloader-bot/) | 0 | 0 | 6 | Not runtime tested |
| [bots/pirce-currency-bot](../bots/pirce-currency-bot/) | 0 | 0 | 4 | Not runtime tested |
| [bots/poll-vote-bot](../bots/poll-vote-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/post-manager-bot](../bots/post-manager-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/prayer-times-bot](../bots/prayer-times-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/premium-emoji-poster-cfworker](../bots/premium-emoji-poster-cfworker/) | 0 | 1 | 0 | Not runtime tested |
| [bots/price-ticker-bot](../bots/price-ticker-bot/) | 0 | 1 | 0 | Not runtime tested |
| [bots/proxy-join-toolkit](../bots/proxy-join-toolkit/) | 0 | 0 | 2 | Not runtime tested |
| [bots/proxy-scraper-bot](../bots/proxy-scraper-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/ptb-group-manager-bot](../bots/ptb-group-manager-bot/) | 8 | 0 | 0 | Not runtime tested |
| [bots/pyrogram-self-plus](../bots/pyrogram-self-plus/) | 3 | 0 | 0 | Not runtime tested |
| [bots/pyrogram-selfbot-manager](../bots/pyrogram-selfbot-manager/) | 1 | 0 | 0 | Not runtime tested |
| [bots/python-uploader-bot](../bots/python-uploader-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/quick-search-bot](../bots/quick-search-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/quiz-trivia-bot](../bots/quiz-trivia-bot/) | 0 | 0 | 0 | Java compilation on Linux CI, no Telegram runtime test |
| [bots/reminder-task-bot](../bots/reminder-task-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/remote-admin-bot](../bots/remote-admin-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/rss-news-bot](../bots/rss-news-bot/) | 0 | 0 | 0 | C++ compile and link on Linux CI, no network runtime test |
| [bots/save-media-bot](../bots/save-media-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/self-cli-php-bot](../bots/self-cli-php-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/self-reload-bot](../bots/self-reload-bot/) | 2 | 0 | 0 | Not runtime tested |
| [bots/selfsaz-plugin-selfbot](../bots/selfsaz-plugin-selfbot/) | 106 | 0 | 0 | Not runtime tested |
| [bots/siko-crypto-worker](../bots/siko-crypto-worker/) | 0 | 1 | 0 | Not runtime tested |
| [bots/siko-reaction-worker](../bots/siko-reaction-worker/) | 0 | 1 | 0 | Not runtime tested |
| [bots/siko-userbot](../bots/siko-userbot/) | 57 | 0 | 0 | Not runtime tested |
| [bots/slow-bet-bot](../bots/slow-bet-bot/) | 0 | 0 | 4 | Not runtime tested |
| [bots/slow-clan-game-bot](../bots/slow-clan-game-bot/) | 0 | 0 | 17 | Not runtime tested |
| [bots/slow-finder-bot](../bots/slow-finder-bot/) | 0 | 0 | 7 | Not runtime tested |
| [bots/slow-like-bot](../bots/slow-like-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/slow-seen-bot](../bots/slow-seen-bot/) | 0 | 8 | 9 | Not runtime tested |
| [bots/slow-uploader-bot](../bots/slow-uploader-bot/) | 0 | 0 | 3 | Not runtime tested |
| [bots/source-arz-selfbot](../bots/source-arz-selfbot/) | 186 | 0 | 0 | Not runtime tested |
| [bots/spotify-music-bot](../bots/spotify-music-bot/) | 4 | 0 | 0 | Not runtime tested |
| [bots/staking-deposit-bot](../bots/staking-deposit-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/stars-game-miniapp](../bots/stars-game-miniapp/) | 0 | 0 | 2 | Not runtime tested |
| [bots/starzify-shop-bot](../bots/starzify-shop-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/story-downloader-bot](../bots/story-downloader-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/subscription-shop-bot](../bots/subscription-shop-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/supertabchi-copy-bot](../bots/supertabchi-copy-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/support-ticket-bot](../bots/support-ticket-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/tabchi-forwarder-bot](../bots/tabchi-forwarder-bot/) | 0 | 0 | 2 | Not runtime tested |
| [bots/telegram-post-worker](../bots/telegram-post-worker/) | 0 | 1 | 0 | Not runtime tested |
| [bots/telegram-selfbot-panel](../bots/telegram-selfbot-panel/) | 1 | 0 | 0 | Not runtime tested |
| [bots/telethon-pro-selfbot](../bots/telethon-pro-selfbot/) | 2 | 0 | 0 | Not runtime tested |
| [bots/telethon-session-manager](../bots/telethon-session-manager/) | 1 | 0 | 0 | Not runtime tested |
| [bots/telethon-tabchi-cli](../bots/telethon-tabchi-cli/) | 1 | 0 | 0 | Not runtime tested |
| [bots/temp-mail-bot](../bots/temp-mail-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/timed-lock-bot](../bots/timed-lock-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/todo-miniapp-worker](../bots/todo-miniapp-worker/) | 0 | 1 | 0 | Not runtime tested |
| [bots/translator-bot](../bots/translator-bot/) | 0 | 1 | 0 | Not runtime tested |
| [bots/tron-deposit-bot](../bots/tron-deposit-bot/) | 6 | 0 | 0 | Not runtime tested |
| [bots/ultra-self-bot](../bots/ultra-self-bot/) | 3 | 0 | 0 | Not runtime tested |
| [bots/uptime-monitor-bot](../bots/uptime-monitor-bot/) | 0 | 0 | 0 | .NET 8 Release build on Linux CI, no remote probes |
| [bots/url-shortener-bot](../bots/url-shortener-bot/) | 0 | 1 | 0 | Not runtime tested |
| [bots/url-shortener-php-bot](../bots/url-shortener-php-bot/) | 1 | 0 | 1 | Not runtime tested |
| [bots/v2ray-shop-bot](../bots/v2ray-shop-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/vak-sms-bot](../bots/vak-sms-bot/) | 0 | 0 | 1 | Not runtime tested |
| [bots/virtual-number-shop](../bots/virtual-number-shop/) | 0 | 8 | 11 | Not runtime tested |
| [bots/voicecall-userbot](../bots/voicecall-userbot/) | 6 | 0 | 0 | 3 AST safety assertions; no Telegram client started |
| [bots/what-i-own-bot](../bots/what-i-own-bot/) | 2 | 0 | 0 | standalone keyboard snapshot smoke passed |
| [bots/whisper-group-bot](../bots/whisper-group-bot/) | 2 | 0 | 0 | Not runtime tested |
| [bots/winland-giveaway-bot](../bots/winland-giveaway-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/wordle-fa-bot](../bots/wordle-fa-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/world-war-game-bot](../bots/world-war-game-bot/) | 1 | 0 | 0 | Not runtime tested |
| [bots/xshare2bot](../bots/xshare2bot/) | 0 | 0 | 24 | Not runtime tested |
| [bots/youtube-downloader-bot](../bots/youtube-downloader-bot/) | 0 | 0 | 1 | Not runtime tested |
| [desktop/bulk-renamer-cli](../desktop/bulk-renamer-cli/) | 1 | 0 | 0 | 5 temporary-file tests (incl. log/target collision, old logs, recovery) |
| [desktop/c-practice-projects](../desktop/c-practice-projects/) | 0 | 0 | 0 | both programs compiled; 11 arithmetic, bounds and input/EOF tests |
| [desktop/clipboard-history-manager](../desktop/clipboard-history-manager/) | 1 | 0 | 0 | Not runtime tested |
| [desktop/downloads-organizer](../desktop/downloads-organizer/) | 0 | 0 | 0 | PowerShell parser, no changes to real downloads |
| [desktop/dupe-file-finder](../desktop/dupe-file-finder/) | 1 | 0 | 0 | 5 temporary-file tests (incl. hard links, content changes, missing keeper, output collision) |
| [desktop/nullx-scanner](../desktop/nullx-scanner/) | 1 | 0 | 0 | Not runtime tested |
| [desktop/pyautogui-automation-demo](../desktop/pyautogui-automation-demo/) | 1 | 0 | 0 | Not runtime tested |
| [desktop/system-monitor-gui](../desktop/system-monitor-gui/) | 1 | 0 | 0 | Not runtime tested |
| [web/2048-web](../web/2048-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/ai-chat-webapp-php](../web/ai-chat-webapp-php/) | 0 | 0 | 1 | Not runtime tested |
| [web/arzdigital-price-api](../web/arzdigital-price-api/) | 0 | 0 | 1 | Not runtime tested |
| [web/ascii-art-generator-web](../web/ascii-art-generator-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/backend-dev-portfolio](../web/backend-dev-portfolio/) | 0 | 0 | 0 | Not runtime tested |
| [web/breakout-web](../web/breakout-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/caller-lookup-app](../web/caller-lookup-app/) | 1 | 0 | 0 | Not runtime tested |
| [web/canvas-paint-studio](../web/canvas-paint-studio/) | 0 | 0 | 0 | Not runtime tested |
| [web/color-palette-studio](../web/color-palette-studio/) | 0 | 0 | 0 | Not runtime tested |
| [web/control-room-dashboard](../web/control-room-dashboard/) | 0 | 0 | 0 | Not runtime tested |
| [web/cron-explainer-web](../web/cron-explainer-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/drum-machine-web](../web/drum-machine-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/fake-avatar-fetcher](../web/fake-avatar-fetcher/) | 0 | 0 | 1 | Not runtime tested |
| [web/fractal-explorer](../web/fractal-explorer/) | 0 | 0 | 0 | Not runtime tested |
| [web/game-of-life-web](../web/game-of-life-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/image-compressor-web](../web/image-compressor-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/jalali-date-tools](../web/jalali-date-tools/) | 0 | 0 | 0 | Not runtime tested |
| [web/js-practice-playground](../web/js-practice-playground/) | 0 | 1 | 0 | Not runtime tested |
| [web/json-formatter-web](../web/json-formatter-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/login-form-template](../web/login-form-template/) | 0 | 0 | 0 | Not runtime tested |
| [web/markdown-editor-web](../web/markdown-editor-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/matrix-rain-web](../web/matrix-rain-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/minesweeper-web](../web/minesweeper-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/mobile-app-intro-template](../web/mobile-app-intro-template/) | 0 | 0 | 0 | Not runtime tested |
| [web/noise-art-web](../web/noise-art-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/password-forge](../web/password-forge/) | 0 | 0 | 0 | Not runtime tested |
| [web/persian-gpt-ui](../web/persian-gpt-ui/) | 0 | 0 | 0 | Not runtime tested |
| [web/pixel-art-studio](../web/pixel-art-studio/) | 0 | 0 | 0 | Not runtime tested |
| [web/pomodoro-focus](../web/pomodoro-focus/) | 0 | 0 | 0 | Not runtime tested |
| [web/public-api-suite](../web/public-api-suite/) | 0 | 0 | 14 | optional renderer missing-resource response only; no third-party image or finance service used |
| [web/qr-code-studio](../web/qr-code-studio/) | 0 | 1 | 0 | Not runtime tested |
| [web/regex-playground](../web/regex-playground/) | 0 | 0 | 0 | Not runtime tested |
| [web/shomal-vip-landing](../web/shomal-vip-landing/) | 0 | 0 | 0 | Not runtime tested |
| [web/snake-game-web](../web/snake-game-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/solar-explorer-3d](../web/solar-explorer-3d/) | 0 | 0 | 0 | Not runtime tested |
| [web/sudoku-game-web](../web/sudoku-game-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/synthwave-keys](../web/synthwave-keys/) | 0 | 0 | 0 | Not runtime tested |
| [web/telegram-channel-landing-page](../web/telegram-channel-landing-page/) | 0 | 0 | 0 | Not runtime tested |
| [web/temp-mail-api](../web/temp-mail-api/) | 0 | 0 | 1 | Not runtime tested |
| [web/tetris-web](../web/tetris-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/text-diff-web](../web/text-diff-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/tic-tac-toe-game](../web/tic-tac-toe-game/) | 0 | 1 | 0 | Not runtime tested |
| [web/ton-nft-marketplace](../web/ton-nft-marketplace/) | 0 | 0 | 0 | Not runtime tested |
| [web/twitter-media-api](../web/twitter-media-api/) | 0 | 0 | 2 | Not runtime tested |
| [web/typing-speed-race](../web/typing-speed-race/) | 0 | 0 | 0 | Not runtime tested |
| [web/unit-converter-web](../web/unit-converter-web/) | 0 | 0 | 0 | Not runtime tested |
| [web/vpn-service-landing](../web/vpn-service-landing/) | 0 | 0 | 0 | Not runtime tested |
| [web/web-services-directory](../web/web-services-directory/) | 0 | 0 | 2 | Not runtime tested |
| [web/wheel-of-actions](../web/wheel-of-actions/) | 0 | 0 | 0 | Not runtime tested |
| [web/wireguard-config-panel](../web/wireguard-config-panel/) | 0 | 0 | 0 | Not runtime tested |
| [web/world-clock-planner](../web/world-clock-planner/) | 0 | 0 | 0 | Not runtime tested |
