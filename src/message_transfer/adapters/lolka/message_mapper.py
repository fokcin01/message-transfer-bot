import mimetypes

import lolka

from message_transfer.models.media_type import MediaType
from message_transfer.models.transfer_attachment import TransferAttachment
from message_transfer.models.transfer_message import TransferMessage



def map_message(message: lolka.Message) -> TransferMessage:
    content = message.clean_content
    attachments = list(message.attachments)

    if message.message_snapshots:
        snapshot = message.message_snapshots[0]

        forwarded_parts = []

        if snapshot.content:
            forwarded_parts.append(snapshot.content)

        for embed in snapshot.embeds:
            if embed.description:
                forwarded_parts.append(embed.description)

            for url in (
                embed.url,
                embed.image.url,
                embed.video.url,
                embed.thumbnail.url,
            ):
                if url and url not in forwarded_parts:
                    forwarded_parts.append(url)

        forwarded_content = "\n".join(forwarded_parts)

        content = "\n\n".join(
            part for part in (
                content,
                f"↪ Пересланное сообщение\n{forwarded_content}".strip()
            )
            if part
        )

        attachments.extend(snapshot.attachments)

    return TransferMessage(
        message_id=str(message.id),
        platform="lolka",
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



def map_attachment(attachment: lolka.Attachment) -> TransferAttachment:
    return TransferAttachment(
        filename=attachment.filename,
        content_type=attachment.content_type,
        size=attachment.size,
        url=attachment.url,
        media_type=detect_media_type(attachment.content_type, attachment.filename),
    )


def detect_media_type(content_type: str | None, filename: str) -> MediaType:
    media_type = content_type or mimetypes.guess_type(filename)[0]
    if media_type is None:
        return MediaType.UNKNOWN

    media_type = media_type.lower()
    if media_type == "image/gif":
        return MediaType.GIF
    if media_type.startswith("image/"):
        return MediaType.IMAGE
    if media_type.startswith("video/"):
        return MediaType.VIDEO
    if media_type.startswith("audio/"):
        return MediaType.AUDIO
    return MediaType.FILE
