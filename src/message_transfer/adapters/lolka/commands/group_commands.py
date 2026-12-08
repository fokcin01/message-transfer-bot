import lolka
from lolka import app_commands
from lolka.ext import commands

from message_transfer.repository.sync_group_repository import SyncGroupRepository


@app_commands.guild_only()
class GroupCommands(commands.GroupCog, group_name="group"):
    def __init__(self, group_repository: SyncGroupRepository) -> None:
        self.group_repository = group_repository

    @app_commands.command(name="create", description="Create a synchronization group")
    async def create(self, interaction: lolka.Interaction, group_name: str) -> None:
        await interaction.response.defer(ephemeral=True)
        if not await interaction.client.is_owner(interaction.user):
            await interaction.followup.send("Only the bot owner can use this command.", ephemeral=True)
            return

        group_name = group_name.strip()
        if not group_name:
            await interaction.followup.send("Group name cannot be empty.", ephemeral=True)
            return

        created = await self.group_repository.create_group(group_name)
        await interaction.followup.send(
            f"Group '{group_name}' created."
            if created else f"Group '{group_name}' already exists.",
            ephemeral=True,
        )
