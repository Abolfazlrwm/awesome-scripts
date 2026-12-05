import pytest
from config.settings import Settings
from handlers.admin import is_admin, build_dashboard_text


def test_is_admin():
    settings = Settings(
        bot_token="123456:FAKE_TOKEN_FOR_TESTING_PURPOSES_ONLY_00",
        gfw_api_key="FAKE_KEY",
        ADMIN_IDS="1767772733, 999888"
    )
    assert is_admin(1767772733, settings) is True
    assert is_admin(999888, settings) is True
    assert is_admin(12345, settings) is False


@pytest.mark.asyncio
async def test_dashboard_text():
    settings = Settings(
        bot_token="123456:FAKE_TOKEN_FOR_TESTING_PURPOSES_ONLY_00",
        gfw_api_key="FAKE_KEY",
        developer_team="GFw Team"
    )
    text = await build_dashboard_text(settings)
    assert "GFw Team" in text
    assert "پنل مدیریت" in text
