import pytest
from services.query_parser import MusicQueryParser


@pytest.fixture
def parser():
    return MusicQueryParser(bot_username="GFwMusicBot")


def test_valid_music_queries(parser):
    cases = [
        ("آهنگ پرواز", "پرواز"),
        ("آهنگ‌ کعبه معین", "کعبه معین"),
        ("آهنگ\u200cکعبه معین", "کعبه معین"),
        ("آهنگ امیر تتلو", "امیر تتلو"),
        ("آهنگ پرواز امیر تتلو", "پرواز امیر تتلو"),
        ("پرواز امیر تتلو", "پرواز امیر تتلو"),
        ("یه آهنگ شاد بفرست", "آهنگ شاد"),
        ("پرواز تتلو رو بفرست", "پرواز تتلو"),
    ]
    for text, expected_query in cases:
        res = parser.parse_group_message(text)
        assert res.is_music_request is True, f"Failed on '{text}'"
        assert res.query == expected_query, f"Expected '{expected_query}', got '{res.query}'"


def test_conversational_chatter_ignored(parser):
    cases = [
        "سلام",
        "خوبی؟",
        "سلام آهنگ چی داریم؟",
        "چه آهنگهایی داری؟",
        "امروز هوا چطوره؟",
        "کسی آهنگ گوش میده؟",
    ]
    for text in cases:
        res = parser.parse_group_message(text)
        assert res.is_music_request is False, f"Expected False for '{text}', got True (reason: {res.reason})"


def test_slang_and_banter_ignored(parser):
    cases = [
        "بگا دادی بات رو",
        "نگفتم چوجکش حرف بزنه",
        "این چرا هرچی میگیم اهنگ میکنه؟",
        "اهنگو",
        "این چیه اصلا من فقط هدفم گوش دادن به اهنگه",
        "دمت گرم با این موزیک خوبت",
        "حسام جان اهنگو فرستادی؟",
        "هماهنگ کنید با هم",
        "فرهنگ اصیل ایرانی",
        "این چیه فرستادی",
    ]
    for text in cases:
        res = parser.parse_group_message(text)
        assert res.is_music_request is False, f"Expected False for '{text}', got True (q={res.query}, reason={res.reason})"


def test_bot_mentions_and_commands(parser):
    res1 = parser.parse_group_message("@GFwMusicBot تتلو")
    assert res1.is_music_request is True
    assert res1.query == "تتلو"

    res2 = parser.parse_group_message("/play Taghdir Shadmehr")
    assert res2.is_music_request is True
    assert res2.query == "Taghdir Shadmehr"

    res3 = parser.parse_group_message("/song ebi")
    assert res3.is_music_request is True
    assert res3.query == "ebi"


def test_conversational_opinions_rejected(parser):
    """
    Statements and opinions about songs should not trigger searches.
    """
    opinions = [
        "آهنگش خیلی قشنگه",
        "این آهنگ چرته",
        "آهنگ قبلی چی بود؟",
        "من این آهنگ رو دوست دارم",
        "سراغ داری آهنگ شاد؟",
    ]
    for op in opinions:
        res = parser.parse_group_message(op)
        assert res.is_music_request is False, f"Expected False for opinion: '{op}', got True"


def test_clean_query_prefixes_and_suffixes(parser):
    """
    Tests cleaning of polite request phrases.
    """
    assert parser._clean_query("لطفا آهنگ پرواز رو بفرست") == "پرواز"
    assert parser._clean_query("بی زحمت یه آهنگ شاد بذار") == "آهنگ شاد"
    assert parser._clean_query("موزیک تتلو رو دانلود کن") == "تتلو"
