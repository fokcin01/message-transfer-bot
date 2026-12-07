
import io

import aiohttp
import discord
from discord.ext import commands

from message_transfer.adapters.discord.attachment_downloader import DiscordAttachmentDownloader
from message_transfer.models.transfer_message import TransferMessage


class DiscordMessageSender:
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.downloader = DiscordAttachmentDownloader()

    async def send_message(self,  target_channel_id: int,transfer_message: TransferMessage) -> discord.WebhookMessage | None:

        if not transfer_message.content and not transfer_message.attachments:
            return None

        files: list[discord.File] = []

        try:
            target_channel = await self.bot.fetch_channel(target_channel_id)

            if not isinstance(target_channel, discord.TextChannel):
                return None

            webhook = await self.get_or_create_webhook(target_channel)

            for attachment in transfer_message.attachments:
                data = await self.downloader.download_file(attachment)

                file = discord.File(fp=io.BytesIO(data),filename=attachment.filename)

                files.append(file)

            message = await webhook.send(
                content=transfer_message.content or None,
                username=transfer_message.author_name,
                avatar_url=transfer_message.author_avatar_url,
                files=files,
                wait=True,
                allowed_mentions=discord.AllowedMentions.none()
            )

            return message

        except (discord.HTTPException, aiohttp.ClientError,TimeoutError,  ValueError) as error:
            print(f"Failed to forward message to {target_channel_id}: {error}")
            return None

        finally:
            for file in files:
                file.close()

    async def get_or_create_webhook(self,  channel: discord.TextChannel) -> discord.Webhook:

        webhooks = await channel.webhooks()

        for webhook in webhooks:
            if (webhook.name == "MessageTransfer"   and webhook.user is not None
                    and self.bot.user is not None and webhook.user.id == self.bot.user.id ):
                return webhook

        return await channel.create_webhook(name="MessageTransfer")
