import lolka
from lolka.ext import commands

from message_transfer.adapters.lolka.message_mapper import map_message
from message_transfer.service.message_service import MessageService


class LolkaMessageListener(commands.Cog):
    def __init__(self, message_service: MessageService) -> None:
        self.message_service = message_service

    @commands.Cog.listener()
    async def on_message(self, message: lolka.Message) -> None:
        if message.author.bot or message.guild is None or message.webhook_id is not None:
            return

        mapped_message = map_message(message)
        await self.message_service.process_message(mapped_message)
