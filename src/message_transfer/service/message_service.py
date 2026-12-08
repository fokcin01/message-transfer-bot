
from message_transfer.adapters.discord.message_sender import DiscordMessageSender
from message_transfer.service.message_router import MessageRouter
from message_transfer.models.transfer_message import TransferMessage



class MessageService:
    def __init__(self, discord_message_sender: DiscordMessageSender,lolka_message_sender: lolkaMessageSender, message_router: MessageRouter) -> None:
        self.discord_message_sender = discord_message_sender
        self.message_router = message_router
        self.lolka_message_sender = lolka_message_sender

    async def process_message( self, transfer_message : TransferMessage) -> None:
        targets = await self.message_router.get_target_channels(transfer_message.platform, transfer_message.channel_id)

        for target in targets:
            if target["platform"] == "discord":
                await self.discord_message_sender.send_message(int(target["channel_id"]), transfer_message)
            elif target["platform"] == "lolka":
                await self.lolka_message_sender.send_message(int(target["channel_id"]), transfer_message)
            else:
                raise Exception(f"Unknown target platform: {target['platform']}")

