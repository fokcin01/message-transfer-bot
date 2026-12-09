import asyncio
from collections import defaultdict

from lolka.ext import commands

from message_transfer.repository.lolka_webhook_repository import LolkaWebhookRepository


class LolkaWebhookService:

    def __init__(self, bot: commands.Bot, repository: LolkaWebhookRepository) -> None:
        self.bot = bot
        self.repository = repository
        self._locks: dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def ensure_webhook(self, channel_id: int) -> tuple[int, str]:
        async with self._locks[channel_id]:
            existing = await self.repository.get(channel_id)
            if existing is not None:
                return existing

            data = await self.bot.http.create_webhook(
                channel_id, name="Message Transfer"
            )
            webhook_id = data.get("id")
            webhook_token = data.get("token")

            if not webhook_id or not webhook_token:
                raise RuntimeError(
                    "Lolka did not return a usable webhook ID and token for "
                    f"channel {channel_id}."
                )

            result = (int(webhook_id), str(webhook_token))
            await self.repository.save(channel_id, *result)
            return result

    async def invalidate(self, channel_id: int, webhook_id: int) -> None:
        async with self._locks[channel_id]:
            await self.repository.delete_if_matches(channel_id, webhook_id)
