
from message_transfer.repository.channel_repository import (ChannelRepository,ChannelRecord,)


class MessageRouter:
    def __init__(self, channel_repository: ChannelRepository):
        self.channel_repository = channel_repository

    async def get_target_channels(self,platform: str,channel_id: str) -> list[ChannelRecord]:

        source_channel = await self.channel_repository.get_channel(platform, channel_id)

        if source_channel is None:
            return []

        group_id = source_channel["group_id"]

        channels = await self.channel_repository.get_channels_by_group(group_id)

        target_channels = [
            channel
            for channel in channels
            if not (channel["platform"] == platform and channel["channel_id"] == channel_id)
        ]

        return target_channels
