
import discord
from discord.ext import commands

from message_transfer.models.transfer_message import TransferMessage


class DiscordMessageSender:
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def send_message(self, target_channel_id : int, transfer_message : TransferMessage) -> discord.WebhookMessage | None:
        if not transfer_message.content:
            return None
        try:
            target_channel = await self.bot.fetch_channel(target_channel_id)

            if not isinstance(target_channel, discord.TextChannel):
                return None
        except discord.NotFound:
            print(f"Channel was not found {target_channel_id}")
            return None
        except discord.Forbidden:
            print(f"Missing permissions for channel {target_channel_id}")
            return None
        except discord.HTTPException as error:
            print(f"Failed to send message: {error}")
            return None

        try:
            webhook = await self.get_or_create_webhook(target_channel)
            message = await webhook.send(content=transfer_message.content, username=transfer_message.author_name,
                                         avatar_url=transfer_message.author_avatar_url, wait=True)

            return message

        except discord.Forbidden:
            print(f"Missing permissions for channel {target_channel_id}")
            return None

        except discord.NotFound:
            print(f"Channel {target_channel_id} was not found")
            return None

        except discord.HTTPException as error:
            print(f"Failed to send message: {error}")
            return None


    async def get_or_create_webhook(self, channel: discord.TextChannel) -> discord.Webhook:
        webhooks = await channel.webhooks()
        for webhook in webhooks:
            if (webhook.name == "MessageTransfer" and webhook.user is not None
                    and self.bot.user is not None and webhook.user.id == self.bot.user.id):
                return webhook

        return await channel.create_webhook(name="MessageTransfer")
