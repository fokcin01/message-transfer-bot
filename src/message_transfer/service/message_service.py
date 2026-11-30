from message_transfer.adapters.discord.message_sender import DiscordMessageSender

class MessageService:
    def __init__(self, message_sender: DiscordMessageSender, target_channel_id: int) -> None:
        self.message_sender = message_sender
        self.target_channel_id = target_channel_id

    async def process_message(self, source_channel_id: int, content: str) -> None:
        if source_channel_id == 1576594464011452509:
            await self.message_sender.send_message(self.target_channel_id, content)

