import discord
import mimetypes

from message_transfer.models.transfer_message import TransferMessage
from message_transfer.models.transfer_attachment import TransferAttachment
from message_transfer.models.media_type import MediaType




def map_message(message: discord.Message) -> TransferMessage:
    parts = []
    attachments = list(message.attachments)

    if message.clean_content:
        parts.append(message.clean_content)

    for snapshot in message.message_snapshots:
        forwarded_parts = []

        if snapshot.content:
            forwarded_parts.append(snapshot.content)

        for embed in snapshot.embeds:
            for value in (
                embed.title,
                embed.description,
                embed.url,
                getattr(embed.image, "url", None),
                getattr(embed.video, "url", None),
                getattr(embed.thumbnail, "url", None),
            ):
                if value and value not in forwarded_parts:
                    forwarded_parts.append(value)

        forwarded_content = "\n".join(forwarded_parts)

        parts.append(
            f"↪ Пересланное сообщение\n{forwarded_content}".strip()
        )

        attachments.extend(snapshot.attachments)

    content = "\n\n".join(parts)

    print(
        f"[DISCORD MAPPER] "
        f"snapshots={len(message.message_snapshots)}, "
        f"attachments={len(attachments)}, "
        f"content={content!r}"
    )

    return TransferMessage(
        message_id=str(message.id),
        platform="discord",
        channel_id=str(message.channel.id),
        author_id=str(message.author.id),
        author_name=message.author.display_name,
        author_avatar_url=message.author.display_avatar.url,
        content=content,
        attachments=[
            map_attachment(attachment)
            for attachment in attachments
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
