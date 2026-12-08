
import asyncio
import io

import aiohttp
import discord
from discord.ext import commands

from message_transfer.service.attachment_downloader import AttachmentDownloader
from message_transfer.models.transfer_message import TransferMessage


class DiscordMessageSender:
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.downloader = AttachmentDownloader()

        self.webhook_cache: dict[int, discord.Webhook] = {}
        self.webhook_locks: dict[int, asyncio.Lock] = {}

    async def send_message(self,target_channel_id: int, transfer_message: TransferMessage) -> discord.WebhookMessage | None:

        if not transfer_message.content and not transfer_message.attachments:
            return None

        downloaded_files: list[tuple[str, bytes]] = []

        try:
            for attachment in transfer_message.attachments:
                data = await self.downloader.download_file(attachment)
                downloaded_files.append((attachment.filename, data))

        except (aiohttp.ClientError, TimeoutError, ValueError) as error:
            print(f"Failed to download attachments: {error}")
            return None

        for attempt in range(2):
            webhook: discord.Webhook | None = None

            try:
                webhook = await self.get_cached_webhook(target_channel_id)

                if webhook is None:
                    return None

                return await self.send_via_webhook(webhook,transfer_message, downloaded_files)

            except discord.NotFound as error:
                if error.code == 10015 and attempt == 0 and webhook is not None:
                    print(f"Webhook for channel {target_channel_id} was deleted.")

                    await self.invalidate_cached_webhook(target_channel_id, webhook )
                    continue

                print(f"Discord resource not found: {error}")
                return None

            except discord.HTTPException and ValueError as error:
                print(f"Failed to forward message to {target_channel_id}: {error}")
                return None

        return None

    async def get_cached_webhook( self, target_channel_id: int) -> discord.Webhook | None:

        webhook = self.webhook_cache.get(target_channel_id)

        if webhook is not None:
            return webhook

        lock = self.webhook_locks.setdefault(  target_channel_id, asyncio.Lock())

        async with lock:
            webhook = self.webhook_cache.get(target_channel_id)

            if webhook is not None:
                return webhook

            channel = await self.bot.fetch_channel(target_channel_id)

            if not isinstance(channel, discord.TextChannel):
                return None

            webhook = await self.get_or_create_webhook(channel)

            self.webhook_cache[target_channel_id] = webhook

            return webhook

    async def invalidate_cached_webhook(self, target_channel_id: int, failed_webhook: discord.Webhook) -> None:

        lock = self.webhook_locks.setdefault(target_channel_id,asyncio.Lock())

        async with lock:
            cached_webhook = self.webhook_cache.get(target_channel_id)

            if cached_webhook is failed_webhook:
                self.webhook_cache.pop(target_channel_id, None)

    async def get_or_create_webhook(self, channel: discord.TextChannel) -> discord.Webhook:

        webhooks = await channel.webhooks()

        for webhook in webhooks:
            if ( webhook.name == "MessageTransfer" and webhook.user is not None
                and self.bot.user is not None and webhook.user.id == self.bot.user.id):
                return webhook

        return await channel.create_webhook(name="MessageTransfer")

    async def send_via_webhook(self,webhook: discord.Webhook, transfer_message: TransferMessage, downloaded_files: list[tuple[str, bytes]]) -> discord.WebhookMessage:

        files: list[discord.File] = []

        try:
            for filename, data in downloaded_files:
                files.append( discord.File(fp=io.BytesIO(data), filename=filename))

            return await webhook.send(
                content=transfer_message.content or None,
                username=f"{transfer_message.author_name} [{transfer_message.platform.capitalize()}]",
                avatar_url=transfer_message.author_avatar_url,
                files=files,
                wait=True,
                allowed_mentions=discord.AllowedMentions.none()
            )

        finally:
            for file in files:
                file.close()
