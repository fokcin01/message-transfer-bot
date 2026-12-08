import aiohttp

from message_transfer.models.transfer_attachment import TransferAttachment


class AttachmentDownloader:
    """HTTP-only downloader shared by both platforms; never writes to disk."""

    MAX_FILE_SIZE = 20 * 1024 * 1024
    CHUNK_SIZE = 64 * 1024

    async def download_file(self, attachment: TransferAttachment) -> bytes:
        if attachment.size > self.MAX_FILE_SIZE:
            raise ValueError(f"Attachment exceeds {self.MAX_FILE_SIZE} bytes: {attachment.filename}")

        timeout = aiohttp.ClientTimeout(total=60)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(attachment.url) as response:
                response.raise_for_status()
                if response.content_length is not None and response.content_length > self.MAX_FILE_SIZE:
                    raise ValueError(f"Attachment is too large: {attachment.filename}")

                result = bytearray()
                async for chunk in response.content.iter_chunked(self.CHUNK_SIZE):
                    if len(result) + len(chunk) > self.MAX_FILE_SIZE:
                        raise ValueError(f"Attachment is too large: {attachment.filename}")
                    result.extend(chunk)

                return bytes(result)
