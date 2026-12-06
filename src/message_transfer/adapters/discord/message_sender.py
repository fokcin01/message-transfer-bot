
import discord
from discord.ext import commands

from message_transfer.models.transfer_message import TransferMessage


class DiscordMessageSender:
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def send_message(self, transfer_message : TransferMessage) -> discord.Message | None:
        try:
            channel = self.bot.get_channel(transfer_message.channel_id)
            message = await channel.send(transfer_message.content)

            return message

        except discord.Forbidden:
            print(f"Missing permissions for channel {channel_id}")

        except discord.NotFound:
            print(f"Channel {channel_id} was not found")

        except discord.HTTPException as error:
            print(f"Failed to send message: {error}")

        return None
