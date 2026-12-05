import logging
import sys
import re


class SensitiveFilter(logging.Filter):
    """
    Log filter that masks bot tokens and API keys from logs.
    """

    def __init__(self, sensitive_patterns=None):
        super().__init__()
        self.patterns = sensitive_patterns or []

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        for pattern, replacement in self.patterns:
            if pattern and pattern in msg:
                msg = msg.replace(pattern, replacement)
        record.msg = msg
        record.args = ()
        return True


def setup_logger(bot_token: str = "", api_key: str = "", log_level: int = logging.INFO):
    """
    Sets up application logging with sensitive information masking.
    """
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)

    patterns = []
    if bot_token:
        patterns.append((bot_token, "BOT_TOKEN_REDACTED"))
    if api_key:
        patterns.append((api_key, "API_KEY_REDACTED"))

    if patterns:
        handler.addFilter(SensitiveFilter(patterns))

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Avoid duplicate handlers if called multiple times
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Silence overly verbose external libraries
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    logging.getLogger("aiohttp.access").setLevel(logging.WARNING)
