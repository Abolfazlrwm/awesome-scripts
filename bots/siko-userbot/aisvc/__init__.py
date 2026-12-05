"""AI service engine: providers, models, per-provider smart queue, prompts and rendering.

Pure engine: no dependency on `core` or pyrogram (unit-testable). Telegram glue lives in
ext/ai.py (userbot commands + secretary) and ext/ai_admin.py (manager-bot admin UI).
"""
