
import io
import os

import aiohttp
import lolka
from dotenv import load_dotenv
from lolka.ext import commands

from message_transfer.models.transfer_message import TransferMessage
from message_transfer.service.attachment_downloader import AttachmentDownloader



class LolkaMessageSender:
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.downloader = AttachmentDownloader()

        load_dotenv()

        self.webhook_urls: dict[int, str] = {}

        webhooks = os.getenv("LOLKA_WEBHOOKS")

        if not webhooks:
            raise ValueError("LOLKA_WEBHOOKS is missing in .env")

        for entry in webhooks.split(";"):
            entry = entry.strip()

            if not entry:
                continue

            channel_id, webhook_url = entry.split("|", 1)
            self.webhook_urls[int(channel_id.strip())] = webhook_url.strip()

    async def send_message(
        self,
        target_channel_id: int,
        transfer_message: TransferMessage
    ) -> None:

        if not transfer_message.content and not transfer_message.attachments:
            return

        webhook_url = self.webhook_urls.get(target_channel_id)

        if webhook_url is None:
            print(f"Lolka: no webhook configured for channel {target_channel_id}")
            return

        downloaded_files: list[tuple[str, bytes]] = []

        try:
            for attachment in transfer_message.attachments:
                try:
                    data = await self.downloader.download_file(attachment)
                    downloaded_files.append((attachment.filename, data))

                except (aiohttp.ClientError, TimeoutError, ValueError) as error:
                    print(f"[LOLKA] Failed to download {attachment.filename}: {error}")

            if not transfer_message.content and not downloaded_files:
                print("Lolka: nothing to send after downloading attachments")
                return

            webhook = lolka.Webhook.from_url(
                webhook_url,
                client=self.bot
            )

            await self.send_via_webhook(
                webhook,
                transfer_message,
                downloaded_files
            )

            print(f"Lolka: message forwarded to {target_channel_id}")

        except (aiohttp.ClientError, TimeoutError, lolka.HTTPException, ValueError) as error:
            print(f"Lolka: failed to forward message to {target_channel_id}: {error}")

    async def send_via_webhook(
        self,
        webhook: lolka.Webhook,
        transfer_message: TransferMessage,
        downloaded_files: list[tuple[str, bytes]]
    ) -> None:

        files: list[lolka.File] = []

        try:
            for filename, data in downloaded_files:
                files.append(
                    lolka.File(
                        fp=io.BytesIO(data),
                        filename=filename
                    )
                )

            await webhook.send(
                content=transfer_message.content or None,
                username=f"{transfer_message.author_name} [{transfer_message.platform.capitalize()}]",
                avatar_url=transfer_message.author_avatar_url,
                files=files,
                wait=False,
                allowed_mentions=lolka.AllowedMentions.none()
            )

        finally:
            for file in files:
                file.close()
