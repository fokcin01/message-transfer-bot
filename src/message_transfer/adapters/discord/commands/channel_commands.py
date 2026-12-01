
import discord
from discord import app_commands
from discord.ext import commands

from message_transfer.repository.channel_repository import ChannelRepository
from message_transfer.repository.sync_group_repository import SyncGroupRepository


@app_commands.guild_only()
class ChannelCommands(commands.GroupCog, group_name="channel"):
    def __init__(self,channel_repository: ChannelRepository,group_repository: SyncGroupRepository):
        self.channel_repository = channel_repository
        self.group_repository = group_repository

    @app_commands.command(name="add", description="Add this channel to a synchronization group")
    async def add(self, interaction: discord.Interaction, group_name: str) -> None:
        await interaction.response.defer(ephemeral=True)

        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send(
                "Only the bot owner can use this command.",
                ephemeral=True
            )
            return

        if interaction.channel_id is None or interaction.guild_id is None:
            await interaction.followup.send(
                "This command is only available in server channels.",
                ephemeral=True
            )
            return

        group_name = group_name.strip()

        group_id = await self.group_repository.get_group_by_name(group_name)

        if group_id is None:
            await interaction.followup.send(
                f"Group '{group_name}' does not exist. Create it first.",
                ephemeral=True
            )
            return

        existing = await self.channel_repository.get_channel("discord",str(interaction.channel_id))

        if existing is not None:
            if existing["group_id"] == group_id:
                response = "This channel is already in this group."
            else:
                response = (
                    f"This channel already belongs to group ID "
                    f"{existing['group_id']}."
                )

            await interaction.followup.send(response, ephemeral=True)
            return

        added = await self.channel_repository.add_channel("discord",str(interaction.channel_id),str(interaction.guild_id),group_id)

        if added:
            response = f"Channel added to group '{group_name}'."
        else:
            response = "Channel could not be added. It may already be registered."

        await interaction.followup.send(response, ephemeral=True)

    @app_commands.command(name="remove", description="Remove this channel from synchronization")
    async def remove(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)

        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send(
                "Only the bot owner can use this command.",
                ephemeral=True
            )
            return

        if interaction.channel_id is None:
            await interaction.followup.send("Channel ID is unavailable.",ephemeral=True )
            return

        removed = await self.channel_repository.remove_channel("discord",str(interaction.channel_id))

        response = (
            "Channel removed from synchronization."
            if removed
            else "This channel is not registered."
        )

        await interaction.followup.send(response, ephemeral=True)

    @app_commands.command(name="list", description="List registered channels")
    async def list_channels(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True)

        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send("Only the bot owner can use this command.",ephemeral=True )
            return

        channels = await self.channel_repository.get_enabled_channels()

        if not channels:
            await interaction.followup.send(  "No registered channels.", ephemeral=True )
            return

        lines = [
            f"{channel['platform']} / {channel['channel_id']} / group ID {channel['group_id']}"
            for channel in channels[:15]
        ]

        if len(channels) > 15:
            lines.append(f"...and {len(channels) - 15} more channels.")

        await interaction.followup.send(
            "\n".join(lines),
            ephemeral=True
        )
