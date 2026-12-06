from enum import Enum

class MediaType(Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    GIF = "gif"
    FILE = "file"
    UNKNOWN = "unknown"