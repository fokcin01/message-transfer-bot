
import aiohttp

from message_transfer.models.transfer_attachment import TransferAttachment


class DiscordAttachmentDownloader:
    MAX_FILE_SIZE = 20 * 1024 * 1024
    CHUNK_SIZE = 65536

    async def download_file(self, transfer_attachment: TransferAttachment) -> bytes:
        if transfer_attachment.size > self.MAX_FILE_SIZE:
            raise ValueError("File exceeds maximum allowed size")

        timeout = aiohttp.ClientTimeout(total=60)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(transfer_attachment.url) as response:
                response.raise_for_status()

                data = bytearray()

                async for chunk in response.content.iter_chunked(self.CHUNK_SIZE):
                    if len(data) + len(chunk) > self.MAX_FILE_SIZE:
                        raise ValueError("File exceeds maximum allowed size")

                    data.extend(chunk)

                return bytes(data)
