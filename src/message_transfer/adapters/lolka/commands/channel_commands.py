import logging

import lolka
from lolka import app_commands
from lolka.ext import commands

from message_transfer.repository.channel_repository import ChannelRepository
from message_transfer.repository.sync_group_repository import SyncGroupRepository
from message_transfer.service.lolka_webhook_service import LolkaWebhookService

logger = logging.getLogger(__name__)


@app_commands.guild_only()
class ChannelCommands(commands.GroupCog, group_name="channel"):
    def __init__(
        self,
        channel_repository: ChannelRepository,
        group_repository: SyncGroupRepository,
        webhook_service: LolkaWebhookService,
    ) -> None:
        self.channel_repository = channel_repository
        self.group_repository = group_repository
        self.webhook_service = webhook_service

    @app_commands.command(name="add", description="Add this channel to a synchronization group")
    async def add(self, interaction: lolka.Interaction, group_name: str) -> None:
        await interaction.response.defer(ephemeral=True)
        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send("Only the bot owner can use this command.", ephemeral=True)
            return
        if interaction.channel_id is None or interaction.guild_id is None:
            await interaction.followup.send("This command is only available in server channels.", ephemeral=True)
            return

        group_name = group_name.strip()
        if not group_name:
            await interaction.followup.send("Group name cannot be empty.", ephemeral=True)
            return

        group_id = await self.group_repository.get_group_by_name(group_name)
        if group_id is None:
            await interaction.followup.send(
                f"Group '{group_name}' does not exist. Create it first.", ephemeral=True
            )
            return

        existing = await self.channel_repository.get_channel("lolka", interaction.channel_id)
        if existing is not None:
            response = (
                "This channel is already in this group."
                if existing["group_id"] == group_id
                else f"This channel already belongs to group ID {existing['group_id']}."
            )
            await interaction.followup.send(response, ephemeral=True)
            return

        try:
            await self.webhook_service.ensure_webhook(int(interaction.channel_id))
        except (lolka.HTTPException, RuntimeError, ValueError):
            logger.exception("Lolka: cannot prepare webhook for channel %s", interaction.channel_id)
            await interaction.followup.send(
                "Cannot create this channel's webhook. Check bot permissions "
                "(Manage Webhooks) and server logs.", ephemeral=True
            )
            return

        added = await self.channel_repository.add_channel(
            "lolka", interaction.channel_id, interaction.guild_id, group_id
        )
        await interaction.followup.send(
            f"Channel added to group '{group_name}'."
            if added else "Channel could not be added; it may already be registered.",
            ephemeral=True,
        )

    @app_commands.command(name="remove", description="Remove this channel from synchronization")
    async def remove(self, interaction: lolka.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)
        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send("Only the bot owner can use this command.", ephemeral=True)
            return
        if interaction.channel_id is None:
            await interaction.followup.send("Channel ID is unavailable.", ephemeral=True)
            return

        removed = await self.channel_repository.remove_channel("lolka", interaction.channel_id)
        await interaction.followup.send(
            "Channel removed from synchronization."
            if removed else "This channel is not registered.", ephemeral=True
        )

    @app_commands.command(name="list", description="List registered channels")
    async def list_channels(self, interaction: lolka.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)
        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send("Only the bot owner can use this command.", ephemeral=True)
            return

        channels = await self.channel_repository.get_channels_with_group_names()
        if not channels:
            await interaction.followup.send("No registered channels.", ephemeral=True)
            return

        lines = []
        for record in channels[:15]:
            platform = record["platform"]
            channel_id = record["channel_id"]
            group_id = record["group_id"]
            group_name = record["group_name"]
            channel_display = f"`{channel_id}`"

            if platform == "lolka":
                try:
                    numeric_id = int(channel_id)
                    channel = interaction.client.get_channel(numeric_id)
                    if channel is None:
                        channel = await interaction.client.fetch_channel(numeric_id)
                    mention = getattr(channel, "mention", f"#{getattr(channel, 'name', channel_id)}")
                    channel_display = f"{mention} (`{channel_id}`)"
                except (lolka.NotFound, lolka.Forbidden, lolka.HTTPException, ValueError):
                    channel_display = f"Unavailable (`{channel_id}`)"

            lines.append(f"{platform} / {channel_display} / {group_name} (group ID {group_id})")

        if len(channels) > 15:
            lines.append(f"...and {len(channels) - 15} more channels.")

        await interaction.followup.send("\n".join(lines)[:2000], ephemeral=True)
