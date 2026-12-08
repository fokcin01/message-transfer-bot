
import discord
from discord.ext import commands

from message_transfer.adapters.discord.commands.channel_commands import ChannelCommands
from message_transfer.adapters.discord.commands.group_commands import GroupCommands
from message_transfer.adapters.discord.message_listener import DiscordMessageListener
from message_transfer.config.discord_settings import DiscordBotSettings
from message_transfer.repository.channel_repository import ChannelRepository
from message_transfer.repository.sync_group_repository import SyncGroupRepository
from message_transfer.service.message_service import MessageService


class DiscordBot(commands.Bot):
    def __init__(
        self,
        settings: DiscordBotSettings,
        channel_repository: ChannelRepository,
        group_repository: SyncGroupRepository,
    ) -> None:
        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(command_prefix="!", intents=intents)

        self.settings = settings
        self.channel_repository = channel_repository
        self.group_repository = group_repository
        self.message_service: MessageService | None = None

    def set_message_service(self, message_service: MessageService) -> None:
        self.message_service = message_service

    async def setup_hook(self) -> None:
        if self.message_service is None:
            raise RuntimeError("MessageService is not configured")

        await self.add_cog(DiscordMessageListener(self.message_service))

        await self.add_cog(
            ChannelCommands(self.channel_repository, self.group_repository)
        )

        await self.add_cog(GroupCommands(self.group_repository))

        synced = await self.tree.sync()
        print(f"Discord globally synced commands: {[cmd.name for cmd in synced]}")

