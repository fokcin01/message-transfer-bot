import io
import logging

import aiohttp
import lolka
from lolka.ext import commands

from message_transfer.models.transfer_message import TransferMessage
from message_transfer.service.attachment_downloader import AttachmentDownloader
from message_transfer.service.lolka_webhook_service import LolkaWebhookService

logger = logging.getLogger(__name__)


class LolkaMessageSender:
    def __init__(self, bot: commands.Bot, webhook_service: LolkaWebhookService) -> None:
        self.bot = bot
        self.webhook_service = webhook_service
        self.downloader = AttachmentDownloader()

    async def send_message(
        self, target_channel_id: int, transfer_message: TransferMessage
    ) -> None:
        if not transfer_message.content and not transfer_message.attachments:
            return

        downloaded_files: list[tuple[str, bytes]] = []
        for attachment in transfer_message.attachments:
            try:
                data = await self.downloader.download_file(attachment)
                downloaded_files.append((attachment.filename, data))
            except (aiohttp.ClientError, TimeoutError, ValueError) as error:
                logger.warning(
                    "Lolka: could not download %s: %s", attachment.filename, error
                )

        if not transfer_message.content and not downloaded_files:
            logger.warning("Lolka: nothing to send after attachment downloads")
            return

        webhook_id: int | None = None
        try:
            webhook_id, webhook_token = await self.webhook_service.ensure_webhook(
                target_channel_id
            )
            webhook = lolka.Webhook.partial(
                webhook_id, webhook_token, client=self.bot
            )
            await self.send_via_webhook(webhook, transfer_message, downloaded_files)
            logger.info("Lolka: forwarded message to channel %s", target_channel_id)
        except lolka.NotFound:
            if webhook_id is not None:
                await self.webhook_service.invalidate(target_channel_id, webhook_id)
            logger.exception(
                "Lolka: webhook no longer exists for channel %s", target_channel_id
            )
        except (aiohttp.ClientError, TimeoutError, lolka.HTTPException, ValueError, RuntimeError):
            logger.exception("Lolka: could not send to channel %s", target_channel_id)

    async def send_via_webhook(
        self,
        webhook: lolka.Webhook,
        transfer_message: TransferMessage,
        downloaded_files: list[tuple[str, bytes]],
    ) -> None:
        files: list[lolka.File] = []
        try:
            for filename, data in downloaded_files:
                files.append(lolka.File(fp=io.BytesIO(data), filename=filename))

            await webhook.send(
                content=transfer_message.content or None,
                username=(
                    f"{transfer_message.author_name} "
                    f"[{transfer_message.platform.capitalize()}]"
                ),
                avatar_url=transfer_message.author_avatar_url,
                files=files,
                wait=False,
                allowed_mentions=lolka.AllowedMentions.none(),
            )
        finally:
            for file in files:
                file.close()
