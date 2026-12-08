from message_transfer.adapters.discord.message_sender import DiscordMessageSender
from message_transfer.adapters.lolka.message_sender import LolkaMessageSender
from message_transfer.models.transfer_message import TransferMessage
from message_transfer.service.message_router import MessageRouter


class MessageService:
    def __init__(
        self,
        discord_message_sender: DiscordMessageSender,
        lolka_message_sender: LolkaMessageSender,
        message_router: MessageRouter,
    ) -> None:
        self.discord_message_sender = discord_message_sender
        self.lolka_message_sender = lolka_message_sender
        self.message_router = message_router

    async def process_message(self, transfer_message: TransferMessage) -> None:
        targets = await self.message_router.get_target_channels(
            transfer_message.platform, transfer_message.channel_id
        )

        print(
            f"[SERVICE] {transfer_message.platform} / "
            f"{transfer_message.channel_id}",
            flush=True
        )

        for target in targets:
            platform = target["platform"]
            channel_id = target["channel_id"]

            print(f"SOURCE: {transfer_message.platform} / {transfer_message.channel_id}")
            print(f"TARGETS: {targets}")

            print(
                f"[SENDING] target={platform} / {channel_id}",
                flush=True
            )

            if platform == "discord":
                await self.discord_message_sender.send_message(int(channel_id), transfer_message)
            elif platform == "lolka":
                await self.lolka_message_sender.send_message(int(channel_id), transfer_message)
            else:
                raise ValueError(f"Unknown target platform: {platform}")

            print(f"SOURCE: {transfer_message.platform} / {transfer_message.channel_id}")
            print(f"TARGETS: {targets}")
