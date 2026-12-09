import lolka
from lolka.ext import commands

from message_transfer.adapters.lolka.commands.channel_commands import ChannelCommands
from message_transfer.adapters.lolka.commands.group_commands import GroupCommands
from message_transfer.adapters.lolka.message_listener import LolkaMessageListener
from message_transfer.config.lolka_settings import LolkaBotSettings
from message_transfer.repository.channel_repository import ChannelRepository
from message_transfer.repository.sync_group_repository import SyncGroupRepository
from message_transfer.service.lolka_webhook_service import LolkaWebhookService
from message_transfer.service.message_service import MessageService


class LolkaBot(commands.Bot):
    def __init__(
        self,
        settings: LolkaBotSettings,
        channel_repository: ChannelRepository,
        group_repository: SyncGroupRepository,
    ) -> None:
        intents = lolka.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

        self.settings = settings
        self.channel_repository = channel_repository
        self.group_repository = group_repository
        self.message_service: MessageService | None = None
        self.webhook_service: LolkaWebhookService | None = None

    def set_message_service(self, message_service: MessageService) -> None:
        self.message_service = message_service

    def set_webhook_service(self, webhook_service: LolkaWebhookService) -> None:
        self.webhook_service = webhook_service

    async def setup_hook(self) -> None:
        if self.message_service is None:
            raise RuntimeError("MessageService must be configured before bot.start()")
        if self.webhook_service is None:
            raise RuntimeError("LolkaWebhookService must be configured before bot.start()")

        await self.add_cog(LolkaMessageListener(self.message_service))

        channel_commands = ChannelCommands(
            self.channel_repository, self.group_repository, self.webhook_service
        )
        group_commands = GroupCommands(self.group_repository)

        if self.settings.guild_id is None:
            await self.add_cog(channel_commands)
            await self.add_cog(group_commands)
            synced = await self.tree.sync()
        else:
            guild = lolka.Object(id=self.settings.guild_id)
            await self.add_cog(channel_commands, guild=guild)
            await self.add_cog(group_commands, guild=guild)
            synced = await self.tree.sync(guild=guild)

        print(f"Lolka: synced {len(synced)} application command groups")
