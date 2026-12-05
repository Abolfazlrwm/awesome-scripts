import pytest
from services.gfw_api import GFwMusicClient, mask_sensitive_url, MusicTrack
from config.settings import Settings


def test_mask_sensitive_url():
    key = "1234567890:SECRET_KEY@GFwAPIBOT"
    url = f"https://api.gfwdev.ir/music/search?q=test&api_key={key}"
    masked = mask_sensitive_url(url, key)
    assert key not in masked
    assert "api_key=******" in masked


def test_parse_track_item():
    settings = Settings(
        bot_token="123456:FAKE_TOKEN_FOR_TESTING_PURPOSES_ONLY_00",
        gfw_api_key="FAKE_KEY",
        gfw_api_base_url="https://api.gfwdev.ir"
    )
    client = GFwMusicClient(settings)

    raw_item = {
        "id": "eV5AZ415wmxZlxOY",
        "title": "Parvaz",
        "artist": "Amir Tataloo",
        "duration": 392,
        "file_name": "Parvaz.mp3",
        "mime_type": "audio/mpeg",
        "download_url": "https://api.gfwdev.ir/music/download/eV5AZ415wmxZlxOY"
    }

    track = client._parse_track_item(raw_item)
    assert track is not None
    assert track.id == "eV5AZ415wmxZlxOY"
    assert track.clean_title == "Parvaz"
    assert track.clean_artist == "Amir Tataloo"
    assert track.duration == 392
    assert track.formatted_duration == "06:32"
    assert track.stream_url == "https://api.gfwdev.ir/music/stream/eV5AZ415wmxZlxOY"


def test_music_track_properties():
    t = MusicTrack(
        id="123",
        title="  My Song  ",
        artist="  The Artist  ",
        duration=125,
        file_name="mysong.mp3",
        mime_type="audio/mpeg",
        download_url=None,
        stream_url="https://api.gfwdev.ir/music/stream/123"
    )
    assert t.clean_title == "My Song"
    assert t.clean_artist == "The Artist"
    assert t.formatted_duration == "02:05"
