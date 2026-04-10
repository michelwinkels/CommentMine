from pydantic_settings import BaseSettings
from typing import Literal


import os

_backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Settings(BaseSettings):
    # AI
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    ai_provider: Literal["openai", "anthropic"] = "openai"

    # Reddit
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "CommentMine/0.1"

    # Database
    database_url: str = f"sqlite:///{os.path.join(_backend_dir, 'commentmine.db')}"

    # Scraping
    scrape_interval_minutes: int = 60

    # Logging
    log_level: str = "info"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
