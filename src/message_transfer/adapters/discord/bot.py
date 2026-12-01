
import discord
from discord.ext import commands

from message_transfer.config.settings import DiscordBotSettings
from message_transfer.repository.database import Database
from message_transfer.repository.channel_repository import ChannelRepository
from message_transfer.repository.sync_group_repository import SyncGroupRepository
from message_transfer.adapters.discord.message_listener import DiscordMessageListener
from message_transfer.adapters.discord.message_sender import DiscordMessageSender
from message_transfer.service.message_service import MessageService
from message_transfer.service.message_router import MessageRouter
from message_transfer.adapters.discord.commands.channel_commands import ChannelCommands
from message_transfer.adapters.discord.commands.group_commands import GroupCommands


class DiscordBot(commands.Bot):
    def __init__(self, settings: DiscordBotSettings):
        self.settings = settings
        self.database: Database | None = None

        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix="!",
            intents=intents
        )

    async def setup_hook(self):
        self.database = Database(self.settings.database_path)
        await self.database.connect()
        await self.database.initialize()

        channel_repository = ChannelRepository(self.database)
        group_repository = SyncGroupRepository(self.database)

        sender = DiscordMessageSender(self)
        router = MessageRouter(channel_repository)
        message_service = MessageService(sender, router)

        listener = DiscordMessageListener(message_service)
        await self.add_cog(listener)

        guild = discord.Object(id=1576594463579443281)

        await self.add_cog(
            ChannelCommands(channel_repository, group_repository),
            guild=guild
        )

        await self.add_cog(
            GroupCommands(group_repository),
            guild=guild
        )

        synced = await self.tree.sync(guild=guild)
        print(f"Synced {len(synced)} command groups")

