from dataclasses import dataclass, field
from message_transfer.models.transfer_attachment import TransferAttachment
@dataclass
class TransferMessage:

    message_id: str
    platform: str
    channel_id: str
    author_id: str
    author_name: str
    author_avatar_url: str | None
    content: str
    attachments: list[TransferAttachment] = field(default_factory=list)
