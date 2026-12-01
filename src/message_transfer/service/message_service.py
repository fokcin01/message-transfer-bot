
from message_transfer.adapters.discord.message_sender import DiscordMessageSender
from message_transfer.service.message_router import MessageRouter


class MessageService:
    def __init__(  self, message_sender: DiscordMessageSender,message_router: MessageRouter ) -> None:
        self.message_sender = message_sender
        self.message_router = message_router

    async def process_message( self,  source_channel_id: int,  content: str) -> None:
        targets = await self.message_router.get_target_channels("discord", str(source_channel_id))

        for target in targets:
            if target["platform"] != "discord":
                continue

            await self.message_sender.send_message(int(target["channel_id"]), content)
