import os

from dotenv import load_dotenv


class LolkaBotSettings:
    def __init__(self) -> None:
        load_dotenv()

        self.lolka_bot_token = os.getenv("LOLKA_BOT_TOKEN")
        self.database_path = os.getenv("DATABASE_PATH")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        guild_id = os.getenv("LOLKA_GUILD_ID")

        self.guild_id = int(guild_id) if guild_id else None

        self.validate()

    def validate(self) -> None:
        if not self.lolka_bot_token:
            raise ValueError("LOLKA_BOT_TOKEN is missing")
        if not self.database_path:
            raise ValueError("DATABASE_PATH is missing")
