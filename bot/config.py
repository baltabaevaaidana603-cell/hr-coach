import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str
    ai_provider: str
    openai_api_key: str
    openai_model: str
    gemini_api_key: str
    gemini_model: str
    min_answer_length: int = 30
    max_answer_length: int = 4000


def get_settings() -> Settings:
    bot_token = os.getenv("BOT_TOKEN", "")
    if not bot_token:
        BOT_TOKEN = "8771249059:AAFC1TUIdgJK26MMv2au2R6jHzbjAq8wJCo"

    ai_provider = os.getenv("AI_PROVIDER", "openai").lower()
    if ai_provider not in {"openai", "gemini"}:
        raise ValueError("AI_PROVIDER must be 'openai' or 'gemini'.")

    return Settings(
        bot_token=bot_token,
        ai_provider=ai_provider,
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
    )
