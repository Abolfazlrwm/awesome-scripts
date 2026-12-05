import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class QueryParseResult:
    is_music_request: bool
    query: Optional[str] = None
    confidence: float = 0.0
    reason: str = ""


class MusicQueryParser:
    """
    Parser to identify and extract music search requests in Telegram chats.
    """

    GENERIC_WORDS = {'آهنگ', 'اهنگ', 'موزیک', 'ترانه', 'اهنگو', 'آهنگو', 'موزیکو'}

    KNOWN_ARTISTS = {
        'تتلو', 'امیر تتلو', 'شادمهر', 'شادمهر عقیلی', 'معین', 'ابی', 'داریوش',
        'هایده', 'مهستی', 'حمیرا', 'گوگوش', 'سیاوش قمیشی', 'قمیشی', 'چاوشی',
        'محسن چاوشی', 'یگانه', 'محسن یگانه', 'صادقی', 'رضا صادقی', 'پاشایی',
        'مرتضی پاشایی', 'احمدوند', 'مهدی احمدوند', 'حامیم', 'شایع', 'یاس',
        'هیچکس', 'پیشرو', 'رضا پیشرو', 'زدبازی', 'لیتو', 'خلسه', 'مهراد هیدن',
        'هیدن', 'سیجل', 'مهراد جم', 'ماکان بند', 'پازل بند', 'هوروش بند',
        'بهنام بانی', 'بانی', 'محسن ابراهیم زاده', 'ساسی', 'حمید هیراد', 'هیراد',
        'اشوان', 'علی یاسینی', 'یاسینی', 'سینا درخشنده', 'مسعود صادقلو',
        'صادقلو', 'کسری زاهدی', 'ایهام', 'زانیار', 'سیروان خسروی', 'فرزاد فرزین',
        'علیرضا طلیسچی', 'طلیسچی', 'مجید رضوی', 'رضوی', 'آرمین زارعی', 'امید', 'اندی'
    }

    def __init__(self, bot_username: str = "GFwMusicBot"):
        self.bot_username = bot_username.lower().lstrip("@")

    def parse_group_message(self, text: str) -> QueryParseResult:
        if not text or not text.strip():
            return QueryParseResult(False, reason="empty")

        # Normalize Persian half-spaces (ZWNJ) and Arabic characters
        raw_text = re.sub(r"[\u200c\u200b\u200e\u200f\xa0]+", " ", text).strip()
        raw_text = raw_text.replace("ك", "ک").replace("ي", "ی").replace("ى", "ی")
        raw_text = re.sub(r"\s+", " ", raw_text)

        if len(raw_text) < 2 or len(raw_text) > 80:
            return QueryParseResult(False, reason="length_out_of_range")

        # Ignore conversational questions
        if any(q in raw_text for q in ['?', '؟', 'چرا', 'چطور', 'چگونه', 'کیست', 'چی داری', 'سراغ داری']):
            return QueryParseResult(False, reason="question")

        # 1. Direct bot mention: e.g. '@GFwMusicBot پرواز'
        mention_match = re.match(rf'^@{self.bot_username}\s+(.+)$', raw_text, re.IGNORECASE)
        if mention_match:
            q = self.clean_query(mention_match.group(1))
            if len(q) >= 2 and q not in self.GENERIC_WORDS:
                return QueryParseResult(True, query=q, confidence=1.0, reason="mention")

        # 2. Slash commands: /play, /music, /song, /ahang
        cmd_match = re.match(r'^/(?:play|music|song|ahang)(?:@\w+)?\s+(.+)$', raw_text, re.IGNORECASE)
        if cmd_match:
            q = self.clean_query(cmd_match.group(1))
            if len(q) >= 2 and q not in self.GENERIC_WORDS:
                return QueryParseResult(True, query=q, confidence=1.0, reason="command")

        if raw_text.startswith('/'):
            return QueryParseResult(False, reason="slash_command")

        # 3. Explicit music keyword at the start: «آهنگ پرواز», «موزیک کعبه معین»
        prefix_match = re.match(r'^(?:آهنگ|اهنگ|موزیک|ترانه|ریمیکس)\s+(.+)$', raw_text, re.IGNORECASE)
        if prefix_match:
            candidate = prefix_match.group(1).strip()
            # Reject conversational opinions like «آهنگش خیلی قشنگه»
            if not re.search(r'\b(خیلی|چقدر|چرته|قشنگه|خوبه|بده|بود|بودی|نیست|هست|رو دوست دارم)\b', candidate):
                q = self.clean_query(raw_text)
                if q and q not in self.GENERIC_WORDS and len(q) >= 2:
                    return QueryParseResult(True, query=q, confidence=0.95, reason="music_prefix")

        # 4. Explicit action verbs: «یه آهنگ شاد بفرست», «پرواز تتلو رو دانلود کن»
        action_match = re.search(r'\b(بفرست|بفرستید|بذار|بزار|پخش کن|پلی کن|دانلود کن)\b', raw_text)
        if action_match:
            # Reject negated expressions
            if not re.search(r'\b(نگفتم|نفرست|چرا|واسه چی)\b', raw_text):
                q = self.clean_query(raw_text)
                if q and q not in self.GENERIC_WORDS and len(q) >= 2:
                    return QueryParseResult(True, query=q, confidence=0.90, reason="action_verb")

        # 5. Song title with recognized artist (e.g. «پرواز امیر تتلو»)
        words = raw_text.split()
        if 2 <= len(words) <= 4:
            text_lower = raw_text.lower()
            if any(artist in text_lower for artist in self.KNOWN_ARTISTS):
                if not re.search(r'\b(این|اون|من|تو|ما|شما|چرا|کجا|بود|شد|شدید|رفت|اومد)\b', raw_text):
                    q = self.clean_query(raw_text)
                    if len(q) >= 3 and q not in self.GENERIC_WORDS:
                        return QueryParseResult(True, query=q, confidence=0.85, reason="artist_match")

        return QueryParseResult(False, reason="not_music_request")

    def clean_query(self, raw_text: str) -> str:
        text = raw_text.strip()

        # Remove bot mention
        text = re.sub(rf"@{self.bot_username}\b", "", text, flags=re.IGNORECASE).strip()

        # Remove leading commands
        text = re.sub(r"^/(?:play|music|song|ahang)\s+", "", text, flags=re.IGNORECASE).strip()

        # Strip prefixes iteratively
        prefixes = [
            r"^(?:لطف[ااً]|بی\s*زحمت|میشه)\s+",
            r"^(?:یه|یک)\s+(?:آهنگ|اهنگ|موزیک|ترانه)?\s*",
            r"^(?:آهنگ|اهنگ|موزیک|ترانه|ریمیکس)\s+(?:از\s+)?",
        ]
        changed = True
        while changed:
            changed = False
            for p in prefixes:
                new_text = re.sub(p, "", text, flags=re.IGNORECASE).strip()
                if new_text != text:
                    text = new_text
                    changed = True

        # Strip suffixes iteratively
        suffixes = [
            r"\s+(?:رو\s+)?(?:بفرست|بفرستید|ارسال\s*کن|بذار|بزار|پخش\s*کن|پلی\s*کن|دانلود\s*کن|میخوام|میخام|لطف[ااً])$",
        ]
        changed = True
        while changed:
            changed = False
            for s in suffixes:
                new_text = re.sub(s, "", text, flags=re.IGNORECASE).strip()
                if new_text != text:
                    text = new_text
                    changed = True

        text = re.sub(r'["\'«»()]+', '', text)
        text = re.sub(r'\s+', ' ', text).strip()

        if text in ["شاد", "غمگین", "قدیمی", "جدید", "بیس دار", "ریمیکس", "سنتی"]:
            return f"آهنگ {text}"

        return text

    def _clean_query(self, raw_text: str) -> str:
        return self.clean_query(raw_text)
