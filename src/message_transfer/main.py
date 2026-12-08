import asyncio
import logging

from message_transfer.adapters.discord.bot import DiscordBot
from message_transfer.adapters.discord.message_sender import DiscordMessageSender
from message_transfer.adapters.lolka.bot import LolkaBot
from message_transfer.adapters.lolka.message_sender import LolkaMessageSender
from message_transfer.config.discord_settings import DiscordBotSettings
from message_transfer.config.lolka_settings import LolkaBotSettings
from message_transfer.repository.channel_repository import ChannelRepository
from message_transfer.repository.database import Database
from message_transfer.repository.sync_group_repository import SyncGroupRepository
from message_transfer.service.message_router import MessageRouter
from message_transfer.service.message_service import MessageService


async def main() -> None:
    discord_settings = DiscordBotSettings()
    lolka_settings = LolkaBotSettings()
    if discord_settings.database_path != lolka_settings.database_path:
        raise ValueError("Discord and Lolka must use the same DATABASE_PATH")

    logging.basicConfig(level=getattr(logging, discord_settings.log_level.upper(), logging.INFO))

    database = Database(discord_settings.database_path)
    await database.connect()
    try:
        await database.initialize()
        channel_repository = ChannelRepository(database)
        group_repository = SyncGroupRepository(database)

        discord_bot = DiscordBot(discord_settings, channel_repository, group_repository)
        lolka_bot = LolkaBot(lolka_settings, channel_repository, group_repository)

        message_service = MessageService(
            DiscordMessageSender(discord_bot),
            LolkaMessageSender(lolka_bot),
            MessageRouter(channel_repository),
        )
        discord_bot.set_message_service(message_service)
        lolka_bot.set_message_service(message_service)

        async with discord_bot, lolka_bot:
            await asyncio.gather(
                discord_bot.start(discord_settings.discord_bot_token),
                lolka_bot.start(lolka_settings.lolka_bot_token),
            )
    finally:
        await database.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
