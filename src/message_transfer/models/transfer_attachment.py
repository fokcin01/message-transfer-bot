from dataclasses import dataclass
from message_transfer.models.media_type import MediaType

@dataclass
class TransferAttachment:
    filename: str
    content_type: str | None
    size: int
    url: str
    media_type: MediaType