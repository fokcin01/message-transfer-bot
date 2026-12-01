
import discord
from discord import app_commands
from discord.ext import commands

from message_transfer.repository.sync_group_repository import SyncGroupRepository


@app_commands.guild_only()
class GroupCommands(commands.GroupCog, group_name="group"):
    def __init__(self, group_repository: SyncGroupRepository):
        self.group_repository = group_repository

    @app_commands.command(name="create", description="Create a synchronization group")
    async def create(self, interaction: discord.Interaction, name: str) -> None:
        await interaction.response.defer(ephemeral=True)

        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send(
                "Only the bot owner can use this command.",
                ephemeral=True
            )
            return

        name = name.strip()

        if not name:
            await interaction.followup.send(
                "Group name cannot be empty.",
                ephemeral=True
            )
            return

        created = await self.group_repository.create_group(name)

        if created:
            response = f"Group '{name}' was successfully created."
        else:
            response = f"Group '{name}' already exists."

        await interaction.followup.send(response, ephemeral=True)
