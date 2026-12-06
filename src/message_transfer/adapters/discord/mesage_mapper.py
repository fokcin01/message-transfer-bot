import discord
import mimetypes

from message_transfer.models.transfer_message import TransferMessage
from message_transfer.models.transfer_attachment import TransferAttachment
from message_transfer.models.media_type import MediaType


def map_message(message: discord.Message) -> TransferMessage:
    return TransferMessage(
        message_id=str(message.id),
        platform="discord",
        channel_id=str(message.channel.id),
        author_id=str(message.author.id),
        author_name=message.author.display_name,
        author_avatar_url=message.author.display_avatar.url,
        content=message.content,
        attachments=[
            map_attachment(attachment)
            for attachment in message.attachments
        ]
    )


def map_attachment(attachment: discord.Attachment) -> TransferAttachment:
    return TransferAttachment(
        filename=attachment.filename,
        content_type=attachment.content_type,
        size=attachment.size,
        url=attachment.url,
        media_type=detect_media_type(
            attachment.content_type,
            attachment.filename
        )
    )


def detect_media_type(content_type: str | None, filename: str) -> MediaType:

    if content_type is None:
        content_type = mimetypes.guess_type(filename)[0]

    if content_type is None:
        return MediaType.UNKNOWN

    content_type = content_type.lower()

    if content_type == "image/gif":
        return MediaType.GIF

    if content_type.startswith("image/"):
        return MediaType.IMAGE

    if content_type.startswith("video/"):
        return MediaType.VIDEO

    if content_type.startswith("audio/"):
        return MediaType.AUDIO

    return MediaType.FILE
