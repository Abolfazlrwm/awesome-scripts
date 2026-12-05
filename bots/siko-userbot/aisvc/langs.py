"""Language name -> canonical English name (Persian names, English names and ISO codes)."""
import re
from typing import Optional, Tuple
LANGS = {
    "Persian": ["fa", "fas", "per", "فارسی", "پارسی", "persian", "farsi"],
    "English": ["en", "eng", "انگلیسی", "انگلیش", "english"],
    "Arabic": ["ar", "ara", "عربی", "arabic"],
    "Turkish": ["tr", "tur", "ترکی", "ترکی استانبولی", "ترکیه ای", "turkish"],
    "Russian": ["ru", "rus", "روسی", "russian"],
    "German": ["de", "ger", "deu", "آلمانی", "german", "deutsch"],
    "French": ["fr", "fra", "fre", "فرانسوی", "فرانسه", "french"],
    "Spanish": ["es", "spa", "اسپانیایی", "اسپانیولی", "spanish"],
    "Italian": ["it", "ita", "ایتالیایی", "italian"],
    "Portuguese": ["pt", "por", "پرتغالی", "portuguese"],
    "Dutch": ["nl", "nld", "dut", "هلندی", "dutch"],
    "Chinese": ["zh", "zho", "chi", "چینی", "chinese", "mandarin"],
    "Japanese": ["ja", "jpn", "ژاپنی", "ژاپن", "japanese"],
    "Korean": ["ko", "kor", "کره ای", "کره‌ای", "کره ای", "korean"],
    "Hindi": ["hi", "hin", "هندی", "hindi"],
    "Urdu": ["ur", "urd", "اردو", "urdu"],
    "Bengali": ["bn", "ben", "بنگالی", "bengali"],
    "Hebrew": ["he", "heb", "iw", "عبری", "hebrew"],
    "Greek": ["el", "ell", "gre", "یونانی", "greek"],
    "Swedish": ["sv", "swe", "سوئدی", "swedish"],
    "Norwegian": ["no", "nor", "نروژی", "norwegian"],
    "Danish": ["da", "dan", "دانمارکی", "danish"],
    "Finnish": ["fi", "fin", "فنلاندی", "finnish"],
    "Polish": ["pl", "pol", "لهستانی", "polish"],
    "Ukrainian": ["uk", "ukr", "اوکراینی", "ukrainian"],
    "Czech": ["cs", "ces", "cze", "چکی", "czech"],
    "Romanian": ["ro", "ron", "rum", "رومانیایی", "romanian"],
    "Hungarian": ["hu", "hun", "مجاری", "hungarian"],
    "Thai": ["th", "tha", "تایلندی", "thai"],
    "Vietnamese": ["vi", "vie", "ویتنامی", "vietnamese"],
    "Indonesian": ["id", "ind", "اندونزیایی", "اندونزی", "indonesian"],
    "Malay": ["ms", "msa", "may", "مالایی", "malay"],
    "Azerbaijani": ["az", "aze", "آذری", "آذربایجانی", "azerbaijani", "azeri"],
    "Kurdish": ["ku", "kur", "کردی", "kurdish"],
    "Pashto": ["ps", "pus", "پشتو", "pashto"],
    "Armenian": ["hy", "hye", "arm", "ارمنی", "armenian"],
    "Georgian": ["ka", "kat", "geo", "گرجی", "georgian"],
    "Latin": ["la", "lat", "لاتین", "latin"],
}
_INDEX = {}
for _name, _al in LANGS.items():
    for _a in _al:
        _INDEX[_a.replace("\u200c", " ")] = _name

def norm_lang(t: str) -> str:
    t = (t or "").lower().replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    t = re.sub(r"^(?:به|زبان|to|into|language)\s+", "", t.strip())
    t = re.sub(r"\s+", " ", t).strip(" .،:؛!؟?")
    return t

def resolve_language(arg: str) -> Optional[str]:
    """-> English language name, or the user's own text for an unknown-but-plausible language name, or None."""
    n = norm_lang(arg)
    if not n:
        return None
    if n in _INDEX:
        return _INDEX[n]
    n2 = re.sub(r"^(?:زبان|به زبان)\s+", "", n)
    if n2 in _INDEX:
        return _INDEX[n2]
    if 2 <= len(n) <= 30 and not re.search(r"\d", n) and re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+){0,2}", n):
        return n.title() if n.isascii() else n
    return None

_RTL = re.compile(r"[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff]")
_LATIN = re.compile(r"[A-Za-z]")

def default_target(text: str) -> str:
    """No language given: Persian/Arabic-script text -> English, anything else -> Persian."""
    r, l = len(_RTL.findall(text or "")), len(_LATIN.findall(text or ""))
    return "English" if r > l else "Persian"

def parse_translate_args(arg: str, source_text: str) -> Tuple[str, bool]:
    """-> (target language, explicit?). Raises ValueError for an unusable language argument."""
    if not (arg or "").strip():
        return default_target(source_text), False
    lang = resolve_language(arg)
    if not lang:
        raise ValueError("bad language")
    return lang, True
